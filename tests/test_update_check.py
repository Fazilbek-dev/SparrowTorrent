import json

import pytest

from torrentclient import ed25519, update_key
from torrentclient.update_check import (
    IntegrityError, check_due, is_newer, parse_release, parse_version,
    verify_manifest, version_from_tag,
)

SEED = bytes(range(32))
PUB = ed25519.public_key(SEED)


def make_manifest_bytes(ver, /, **overrides):
    manifest = {
        "version": ver,
        "file": f"TorrentClient-Setup-{ver}.exe",
        "sha256": "ab" * 32,
        "size": 1000,
    }
    manifest.update(overrides)
    return json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")


def test_versions_compare_numerically():
    assert is_newer("0.10.0", "0.9.0") and not is_newer("0.2.0", "0.2.0")
    assert version_from_tag("v0.2.0") == "0.2.0"
    with pytest.raises(ValueError):
        parse_version("0.2.0-beta")
    with pytest.raises(IntegrityError):
        version_from_tag("0.2.0")
    for bad in ("0.2.0\n", "٢.٠"):
        with pytest.raises(ValueError):
            parse_version(bad)
    for bad in ("v0.2.0\n", "v٢.٠"):
        with pytest.raises(IntegrityError):
            version_from_tag(bad)


def test_verify_manifest_ok():
    data = make_manifest_bytes("0.2.0")
    m = verify_manifest(data, ed25519.sign(SEED, data), PUB)
    assert m.file == "TorrentClient-Setup-0.2.0.exe"


@pytest.mark.parametrize("change", [
    {"file": "..\\evil.exe"}, {"file": "TorrentClient-Setup-0.2.0.exe.bat"},
    {"sha256": "AB" * 32}, {"size": 0}, {"size": 301 * 2**20}, {"version": "latest"},
    {"extra": 1}, {"file": "TorrentClient-Setup-0.2.0.exe\n"},
    {"sha256": "ab" * 32 + "\n"}, {"version": "0.2.0\n"}, {"version": "٢.٠"},
    {"file": "TorrentClient-Setup-٢.٠.exe"},
])
def test_verify_manifest_rejects_bad_fields(change):
    data = make_manifest_bytes("0.2.0", **change)
    with pytest.raises(IntegrityError):
        verify_manifest(data, ed25519.sign(SEED, data), PUB)


def test_verify_manifest_rejects_foreign_key_and_garbage():
    data = make_manifest_bytes("0.2.0")
    other = ed25519.sign(bytes(32), data)
    with pytest.raises(IntegrityError):
        verify_manifest(data, other, PUB)
    with pytest.raises(IntegrityError):
        verify_manifest(b"{", ed25519.sign(SEED, b"{"), PUB)


def test_parse_release():
    r = parse_release({"tag_name": "v0.2.0", "body": None, "assets": [
        {"name": "update.json", "browser_download_url": "https://github.com/x", "size": 10}]})
    assert r.version == "0.2.0" and r.notes == "" and r.assets["update.json"].size == 10
    with pytest.raises(IntegrityError):
        parse_release({"assets": []})


def test_check_due():
    assert not check_due(False, 0, 10**9)
    assert check_due(True, 0, 86400) and not check_due(True, 1, 86400)
    # Часы ушли назад: прошлая проверка «в будущем» не блокирует автопроверку.
    assert check_due(True, 10**9, 10**9 - 5)
    assert not check_due(False, 10**9, 10**9 - 5)


def test_real_public_key_is_set():
    assert len(update_key.PUBLIC_KEY) == 32
