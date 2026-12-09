"""Скачивание .torrent по ссылке (0.6.2): локальный HTTP-сервер и тестовый SOCKS5, без интернета."""

import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from tests.socks5_server import Socks5Server
from torrentclient import link_fetch
from torrentclient.link_fetch import (
    FetchCancelled, FetchError, Fetched, NotTorrent, Route, VpnMissing, fetch, is_link, route_for,
)
from torrentclient.settings import Settings

TORRENT = b"d8:announce0:4:infod4:name1:a6:lengthi1e12:piece lengthi16384e6:pieces20:" \
          + b"x" * 20 + b"ee"
MAGNET = "magnet:?xt=urn:btih:" + "ab" * 20


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass

    def _send(self, code: int, body: bytes = b"", headers: dict | None = None) -> None:
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        srv = self.server
        srv.requests.append((self.path, dict(self.headers), self.client_address[0]))
        p = self.path
        if p == "/t.torrent":
            self._send(200, TORRENT, {"Content-Type": "application/x-bittorrent"})
        elif p == "/r1":
            self._send(302, headers={"Location": "/r2"})
        elif p == "/r2":
            self._send(302, headers={"Location": f"http://127.0.0.1:{srv.server_port}/t.torrent"})
        elif p.startswith("/loop"):
            n = int(p[5:] or 0)
            self._send(302, headers={"Location": f"/loop{n + 1}"})
        elif p == "/magnet":
            self._send(302, headers={"Location": MAGNET})
        elif p == "/ftp":
            self._send(302, headers={"Location": "ftp://example.com/a.torrent"})
        elif p == "/html":
            self._send(200, b"<html><body>Login</body></html>", {"Content-Type": "text/html"})
        elif p == "/big":
            self.send_response(200)
            self.send_header("Content-Length", str(11 * 1024 * 1024))
            self.end_headers()
            chunk = b"d" + b"0" * (64 * 1024 - 1)
            try:
                for _ in range(11 * 16):
                    self.wfile.write(chunk)
                    srv.sent += len(chunk)
            except OSError:
                pass
        elif p == "/slow":
            self.send_response(200)
            self.send_header("Content-Length", "1000000")
            self.end_headers()
            try:
                for _ in range(200):
                    self.wfile.write(b"d")
                    self.wfile.flush()
                    time.sleep(0.05)
            except OSError:
                pass
        else:
            self._send(404, b"not found")


@pytest.fixture
def server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    srv.daemon_threads = True
    srv.requests = []
    srv.sent = 0
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv
    srv.shutdown()
    srv.server_close()


def _url(srv, path: str, host: str = "127.0.0.1") -> str:
    return f"http://{host}:{srv.server_port}{path}"


DIRECT = Route("direct")


def test_torrent_is_downloaded(server):
    assert fetch(_url(server, "/t.torrent"), DIRECT) == Fetched(torrent=TORRENT)


def test_redirects_are_followed(server):
    assert fetch(_url(server, "/r1"), DIRECT).torrent == TORRENT


def test_too_many_redirects(server):
    with pytest.raises(FetchError):
        fetch(_url(server, "/loop0"), DIRECT)
    assert len(server.requests) == 6  # первый запрос и 5 перенаправлений


def test_redirect_to_magnet(server):
    assert fetch(_url(server, "/magnet"), DIRECT) == Fetched(magnet=MAGNET)


def test_redirect_to_other_scheme_is_refused(server):
    with pytest.raises(FetchError):
        fetch(_url(server, "/ftp"), DIRECT)


def test_html_is_not_a_torrent(server):
    with pytest.raises(NotTorrent):
        fetch(_url(server, "/html"), DIRECT)


def test_big_answer_is_cut(server):
    with pytest.raises(FetchError) as e:
        fetch(_url(server, "/big"), DIRECT)
    assert not isinstance(e.value, NotTorrent)


def test_http_error_code_in_reason(server):
    with pytest.raises(FetchError) as e:
        fetch(_url(server, "/nothing"), DIRECT)
    assert "404" in e.value.reason


def test_no_cookies_no_referer_generic_agent(server):
    fetch(_url(server, "/r1"), DIRECT)
    for _, headers, _ in server.requests:
        names = {k.lower() for k in headers}
        assert "cookie" not in names
        assert "referer" not in names
        assert headers["User-Agent"] == "SparrowTorrent"


def test_cancel_stops_download(server):
    cancel = threading.Event()
    threading.Timer(0.3, cancel.set).start()
    started = time.monotonic()
    with pytest.raises(FetchCancelled):
        fetch(_url(server, "/slow"), DIRECT, cancel=cancel)
    assert time.monotonic() - started < 3


def test_timeout_for_the_whole_download(server):
    with pytest.raises(FetchError) as e:
        fetch(_url(server, "/slow"), DIRECT, timeout=0.5)
    assert not isinstance(e.value, FetchCancelled)


def test_unknown_scheme_is_refused():
    with pytest.raises(FetchError):
        fetch("ftp://example.com/a.torrent", DIRECT)


def test_is_link():
    assert is_link("https://example.com/a.torrent")
    assert is_link("HTTP://example.com/a")
    assert is_link("  http://x/y  ")
    assert not is_link("magnet:?xt=urn:btih:" + "ab" * 20)
    assert not is_link("ftp://example.com/a")
    assert not is_link("example.com/a.torrent")


def test_route_for_each_mode():
    assert route_for(Settings(hide_mode="off"), "", []) == Route("direct")
    s = Settings(hide_mode="proxy", proxy_host="127.0.0.1", proxy_port=1080, proxy_user="u")
    assert route_for(s, "secret", []) == Route("proxy", "127.0.0.1", 1080, "u", "secret")
    vpn = route_for(Settings(hide_mode="vpn"), "", ["fe80::1", "10.8.0.2"])
    assert vpn == Route("vpn", bind_address="10.8.0.2")
    assert route_for(Settings(hide_mode="vpn"), "", ["fe80::1"]).bind_address == "fe80::1"
    with pytest.raises(VpnMissing):
        route_for(Settings(hide_mode="vpn"), "", [])


def test_through_proxy_with_host_name(server):
    with Socks5Server(udp=False) as proxy:
        got = fetch(_url(server, "/t.torrent", host="localhost"),
                    Route("proxy", "127.0.0.1", proxy.port))
    assert got.torrent == TORRENT
    assert ("cmd", 1, "localhost", server.server_port) in proxy.log


def test_through_proxy_with_login(server):
    with Socks5Server(udp=False, user="u", password="p") as proxy:
        got = fetch(_url(server, "/t.torrent", host="localhost"),
                    Route("proxy", "127.0.0.1", proxy.port, "u", "p"))
    assert got.torrent == TORRENT
    assert ("auth", True) in proxy.log


def test_proxy_wrong_password(server):
    with Socks5Server(udp=False, user="u", password="p") as proxy:
        with pytest.raises(FetchError) as e:
            fetch(_url(server, "/t.torrent"), Route("proxy", "127.0.0.1", proxy.port, "u", "bad"))
    assert "bad" not in e.value.reason
    assert server.requests == []


def test_proxy_down_never_goes_direct(server):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    dead = s.getsockname()[1]
    s.close()
    with pytest.raises(FetchError):
        fetch(_url(server, "/t.torrent"), Route("proxy", "127.0.0.1", dead))
    assert server.requests == []


def test_vpn_binds_to_its_address(server):
    assert fetch(_url(server, "/t.torrent"),
                 Route("vpn", bind_address="127.0.0.1")).torrent == TORRENT
    assert server.requests[0][2] == "127.0.0.1"


def test_limits():
    assert link_fetch.LIMIT == 10 * 1024 * 1024
    assert link_fetch.TIMEOUT == 30.0
    assert link_fetch.MAX_REDIRECTS == 5


class _UnicodeHandler(_Handler):
    def do_GET(self):  # noqa: N802
        self.server.requests.append((self.path, dict(self.headers), self.client_address[0]))
        if self.path == "/%D1%84%D0%B0%D0%B9%D0%BB.torrent?%D0%B8%D0%BC%D1%8F=%D1%8F":
            self._send(200, TORRENT)
        else:
            self._send(404)


def test_non_ascii_link_is_percent_encoded():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _UnicodeHandler)
    srv.daemon_threads = True
    srv.requests = []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        got = fetch(f"http://127.0.0.1:{srv.server_port}/файл.torrent?имя=я", DIRECT)
        assert got.torrent == TORRENT
        # Уже закодированная ссылка не кодируется второй раз.
        got = fetch(f"http://127.0.0.1:{srv.server_port}"
                    "/%D1%84%D0%B0%D0%B9%D0%BB.torrent?%D0%B8%D0%BC%D1%8F=%D1%8F", DIRECT)
        assert got.torrent == TORRENT
    finally:
        srv.shutdown()
        srv.server_close()


# --- вид причины (0.6.3) ---

def _kind(call):
    with pytest.raises(FetchError) as e:
        call()
    return e.value.kind, e.value.code


def test_error_kinds(server):
    assert _kind(lambda: fetch(_url(server, "/nothing"), DIRECT)) == ("http", 404)
    assert _kind(lambda: fetch(_url(server, "/big"), DIRECT))[0] == "too_big"
    assert _kind(lambda: fetch(_url(server, "/slow"), DIRECT, timeout=0.5))[0] == "timeout"
    assert _kind(lambda: fetch(_url(server, "/loop0"), DIRECT))[0] == "redirects"
    assert _kind(lambda: fetch(_url(server, "/ftp"), DIRECT))[0] == "bad_redirect"
    assert _kind(lambda: fetch(_url(server, "/html"), DIRECT))[0] == "not_torrent"
    assert _kind(lambda: fetch("ftp://example.com/a", DIRECT))[0] == "bad_link"


def test_proxy_error_kinds(server):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    dead = s.getsockname()[1]
    s.close()
    assert _kind(lambda: fetch(_url(server, "/t.torrent"),
                               Route("proxy", "127.0.0.1", dead)))[0] == "proxy_unreachable"
    with Socks5Server(udp=False, user="u", password="p") as proxy:
        assert _kind(lambda: fetch(_url(server, "/t.torrent"),
                                   Route("proxy", "127.0.0.1", proxy.port, "u", "bad")))[0] \
            == "proxy_login"


def test_network_error_keeps_os_text():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    dead = s.getsockname()[1]
    s.close()
    with pytest.raises(FetchError) as e:
        fetch(f"http://127.0.0.1:{dead}/a.torrent", DIRECT)
    assert e.value.kind == "network"
    assert e.value.reason and "Error" not in e.value.reason[:5]


def test_other_kinds():
    assert VpnMissing("x").kind == "vpn"
    assert FetchCancelled("x").kind == "cancelled"
    assert NotTorrent("x").kind == "not_torrent"
    assert FetchError("x").kind == "network"


# --- частые ошибки без текста Windows на языке системы (итоговая проверка 0.6.3) ---

def _raising(exc):
    def connect(*a, **k):
        raise exc
    return connect


def test_site_not_found_kind(monkeypatch):
    monkeypatch.setattr(link_fetch.socket, "create_connection",
                        _raising(socket.gaierror(11001, "getaddrinfo failed")))
    assert _kind(lambda: fetch("http://example.invalid/a.torrent", DIRECT))[0] == "not_found"


def test_certificate_kind(monkeypatch):
    import ssl
    monkeypatch.setattr(link_fetch.socket, "create_connection",
                        _raising(ssl.SSLCertVerificationError(1, "CERTIFICATE_VERIFY_FAILED")))
    assert _kind(lambda: fetch("https://example.com/a.torrent", DIRECT))[0] == "certificate"


def test_bad_host_name_kind(monkeypatch):
    monkeypatch.setattr(link_fetch.socket, "create_connection",
                        _raising(UnicodeError("label too long")))
    assert _kind(lambda: fetch("http://example.com/a.torrent", DIRECT))[0] == "bad_link"


class _HangUp(_Handler):
    def do_GET(self):  # noqa: N802
        self.server.requests.append((self.path, {}, ""))
        self.close_connection = True
        self.connection.shutdown(socket.SHUT_RDWR)


def test_closed_without_answer_kind():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _HangUp)
    srv.daemon_threads = True
    srv.requests = []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        assert _kind(lambda: fetch(f"http://127.0.0.1:{srv.server_port}/a", DIRECT))[0] \
            == "cut_short"
    finally:
        srv.shutdown()
        srv.server_close()
