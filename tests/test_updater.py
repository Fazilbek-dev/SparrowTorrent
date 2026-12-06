import hashlib
import http.client
import io
import json
import urllib.request

import pytest

from torrentclient import ed25519
from torrentclient.update_check import IntegrityError, NetworkError, UpdateCancelled
from torrentclient.updater import (
    API_URL, Http, Update, _CheckedRedirect, check_for_update, check_url,
    download_update, update_dir,
)

SEED = bytes(range(32))
PUB = ed25519.public_key(SEED)
BASE = "https://github.com/Fazilbek-dev/TorrentClient/releases/download"
INSTALLER = b"installer-bytes" * 100


def manifest_bytes(ver, **overrides):
    m = {"version": ver, "file": f"TorrentClient-Setup-{ver}.exe",
         "sha256": hashlib.sha256(INSTALLER).hexdigest(), "size": len(INSTALLER)}
    m.update(overrides)
    return json.dumps(m, sort_keys=True, separators=(",", ":")).encode()


class FakeHttp:
    def __init__(self, responses):
        self.responses = responses
        self.requested = []

    def get(self, url, *, max_bytes):
        self.requested.append(url)
        r = self.responses[url]
        if isinstance(r, Exception):
            raise r
        return r

    def download(self, url, dest, *, max_bytes, progress, cancelled):
        self.requested.append(url)
        r = self.responses[url]
        if isinstance(r, Exception):
            raise r
        dest.write_bytes(r)
        progress(len(r), len(r))


def release_json(tag, ver, with_sig=True, size=len(INSTALLER)):
    def asset(name, n):
        return {"name": name, "browser_download_url": f"{BASE}/{tag}/{name}", "size": n}
    assets = [asset("update.json", 10), asset(f"TorrentClient-Setup-{ver}.exe", size)]
    if with_sig:
        assets.append(asset("update.json.sig", 64))
    return json.dumps({"tag_name": tag, "body": "notes", "assets": assets}).encode()


def make_http(tag, ver, manifest_ver=None, **kw):
    mver = manifest_ver or ver
    data = manifest_bytes(mver)
    return FakeHttp({
        API_URL: release_json(tag, ver, **kw),
        f"{BASE}/{tag}/update.json": data,
        f"{BASE}/{tag}/update.json.sig": ed25519.sign(SEED, data),
        f"{BASE}/{tag}/TorrentClient-Setup-{ver}.exe": INSTALLER,
    })


def test_check_url_allowlist():
    check_url("https://api.github.com/repos/x")
    check_url("https://release-assets.githubusercontent.com/a")
    for bad in ["http://github.com/a", "https://github.com.evil.io/a", "https://evil.io/a",
                "https://githubusercontent.com.evil.io/a", "file:///C:/a",
                "https://github.com@evil.io/a", "https://github.com:8443/a",
                "https://evil.io\\@github.com/x", "https://evil.io%2f@github.com/",
                "https://a..githubusercontent.com/x"]:
        with pytest.raises(NetworkError):
            check_url(bad)


def test_no_update_when_not_newer():
    http = make_http("v0.1.0", "0.1.0")
    assert check_for_update("0.1.0", http=http, public_key=PUB) is None
    assert http.requested == [API_URL]


def test_no_releases_404_returns_none():
    http = FakeHttp({API_URL: FileNotFoundError()})
    assert check_for_update("0.1.0", http=http, public_key=PUB) is None


def test_update_found():
    http = make_http("v0.2.0", "0.2.0")
    u = check_for_update("0.1.0", http=http, public_key=PUB)
    assert u.version == "0.2.0" and u.notes == "notes"
    assert u.manifest.file == "TorrentClient-Setup-0.2.0.exe"
    assert u.url.endswith("TorrentClient-Setup-0.2.0.exe")


def test_missing_signature_asset():
    http = make_http("v0.2.0", "0.2.0", with_sig=False)
    with pytest.raises(IntegrityError):
        check_for_update("0.1.0", http=http, public_key=PUB)


def test_manifest_version_differs_from_tag():
    http = make_http("v0.3.0", "0.3.0", manifest_ver="0.2.0")
    with pytest.raises(IntegrityError):
        check_for_update("0.1.0", http=http, public_key=PUB)


def test_asset_size_differs_from_manifest():
    http = make_http("v0.2.0", "0.2.0", size=len(INSTALLER) + 1)
    with pytest.raises(IntegrityError):
        check_for_update("0.1.0", http=http, public_key=PUB)


def test_signature_by_foreign_key_rejected():
    http = make_http("v0.2.0", "0.2.0")
    with pytest.raises(IntegrityError):
        check_for_update("0.1.0", http=http, public_key=ed25519.public_key(bytes(32)))


def test_network_error_propagates():
    http = FakeHttp({API_URL: NetworkError("нет связи")})
    with pytest.raises(NetworkError):
        check_for_update("0.1.0", http=http, public_key=PUB)


def _update(ver="0.2.0", data=INSTALLER):
    http = make_http(f"v{ver}", ver)
    u = check_for_update("0.1.0", http=http, public_key=PUB)
    return u, FakeHttp({u.url: data})


def test_download_checks_sha_and_cleans(tmp_path):
    u, http = _update()
    dest_dir = tmp_path / "update"
    dest_dir.mkdir()
    (dest_dir / "old.exe").write_bytes(b"old")
    path = download_update(u, dest_dir, http=http)
    assert path.read_bytes() == INSTALLER and not (dest_dir / "old.exe").exists()

    u, http = _update(data=b"x" * len(INSTALLER))
    with pytest.raises(IntegrityError):
        download_update(u, dest_dir, http=http)
    assert not list(dest_dir.iterdir())


def test_download_rejects_wrong_size(tmp_path):
    u, http = _update(data=INSTALLER[:-1])
    with pytest.raises(IntegrityError):
        download_update(u, tmp_path / "update", http=http)
    assert not list((tmp_path / "update").iterdir())


def test_update_dir(monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", "C:/L")
    assert update_dir().parts[-2:] == ("TorrentClient", "update")


class _Opener:
    def __init__(self, data):
        self.data = data

    def open(self, req, timeout=None):
        return io.BytesIO(self.data)


def test_real_http_download_cancel_removes_part(tmp_path):
    http = Http()
    http._opener = _Opener(b"a" * 200 * 1024)
    dest = tmp_path / "f.exe"
    with pytest.raises(UpdateCancelled):
        http.download("https://github.com/x", dest, max_bytes=10**6,
                      progress=lambda d, t: None, cancelled=lambda: True)
    assert not dest.exists() and not (tmp_path / "f.exe.part").exists()


def test_real_http_download_ok_and_too_big(tmp_path):
    http = Http()
    http._opener = _Opener(b"a" * 200 * 1024)
    dest = tmp_path / "f.exe"
    seen = []
    http.download("https://github.com/x", dest, max_bytes=10**6,
                  progress=lambda d, t: seen.append(d), cancelled=lambda: False)
    assert dest.stat().st_size == 200 * 1024 and seen[-1] == 200 * 1024
    assert not (tmp_path / "f.exe.part").exists()
    dest2 = tmp_path / "g.exe"
    with pytest.raises(IntegrityError):
        http.download("https://github.com/x", dest2, max_bytes=1000,
                      progress=lambda d, t: None, cancelled=lambda: False)
    assert not dest2.exists() and not (tmp_path / "g.exe.part").exists()


def test_real_http_rejects_foreign_initial_url(tmp_path):
    with pytest.raises(NetworkError):
        Http().get("https://evil.io/x", max_bytes=10)


def test_redirect_to_foreign_host_rejected():
    handler = _CheckedRedirect()
    req = urllib.request.Request("https://github.com/a")
    with pytest.raises(NetworkError):
        handler.redirect_request(req, None, 302, "Found", {}, "https://evil.io/x")
    new = handler.redirect_request(req, io.BytesIO(), 302, "Found", {},
                                   "https://objects.githubusercontent.com/x")
    assert new.full_url == "https://objects.githubusercontent.com/x"


class _Resp(io.BytesIO):
    def __init__(self, data, headers=None, fail=None):
        super().__init__(data)
        self.headers = headers or {}
        self.fail = fail

    def read(self, n=-1):
        if self.fail:
            raise self.fail
        return super().read(n)


class _RespOpener:
    def __init__(self, resp=None, error=None):
        self.resp, self.error = resp, error

    def open(self, req, timeout=None):
        if self.error:
            raise self.error
        return self.resp


@pytest.mark.parametrize("make", [
    lambda: _RespOpener(_Resp(b"abc", fail=http.client.IncompleteRead(b"a"))),
    lambda: _RespOpener(error=http.client.BadStatusLine("x")),
    lambda: _RespOpener(error=UnicodeError("idna")),
    lambda: _RespOpener(_Resp(b"abc", {"Content-Length": "10"})),
])
def test_http_failures_become_network_error(tmp_path, make):
    http_ = Http()
    http_._opener = make()
    with pytest.raises(NetworkError):
        http_.get("https://github.com/x", max_bytes=100)
    http_._opener = make()
    dest = tmp_path / "f.exe"
    with pytest.raises(NetworkError):
        http_.download("https://github.com/x", dest, max_bytes=100,
                       progress=lambda d, t: None, cancelled=lambda: False)
    assert not dest.exists() and not (tmp_path / "f.exe.part").exists()
