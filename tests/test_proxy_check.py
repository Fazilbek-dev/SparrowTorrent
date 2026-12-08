"""Проверка SOCKS5-прокси: вход, отказ, поддержка UDP (на тестовом прокси 127.0.0.1)."""

import socket
import threading
import time

from socks5_server import Socks5Server

from torrentclient.proxy_check import ProxyCheck, check_proxy


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _listener(reply: bytes | None):
    """TCP-сервер: отвечает `reply` (None — принимает и молчит)."""
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen()
    held = []

    def loop():
        while True:
            try:
                conn, _ = srv.accept()
            except OSError:
                return
            held.append(conn)
            if reply is not None:
                try:
                    conn.recv(16)
                    conn.sendall(reply)
                except OSError:
                    pass

    threading.Thread(target=loop, daemon=True).start()
    return srv


def test_ok_with_udp():
    with Socks5Server(udp=True) as srv:
        assert check_proxy("127.0.0.1", srv.port, "", "") == ProxyCheck("ok")


def test_no_udp():
    with Socks5Server(udp=False) as srv:
        assert check_proxy("127.0.0.1", srv.port, "", "").kind == "no_udp"


def test_login_ok():
    with Socks5Server(udp=True, user="u", password="p") as srv:
        assert check_proxy("127.0.0.1", srv.port, "u", "p").kind == "ok"


def test_auth_failed():
    with Socks5Server(udp=True, user="u", password="p") as srv:
        assert check_proxy("127.0.0.1", srv.port, "u", "wrong").kind == "auth_failed"


def test_login_required_but_not_given():
    with Socks5Server(udp=True, user="u", password="p") as srv:
        assert check_proxy("127.0.0.1", srv.port, "", "").kind == "auth_failed"


def test_unreachable():
    result = check_proxy("127.0.0.1", _free_port(), "", "", timeout=2)
    assert result.kind == "unreachable" and result.detail


def test_not_socks5():
    srv = _listener(b"HTTP/1.1 400 Bad Request\r\n\r\n")
    try:
        assert check_proxy("127.0.0.1", srv.getsockname()[1], "", "").kind == "not_socks5"
    finally:
        srv.close()


def test_detail_never_contains_password():
    with Socks5Server(udp=True, user="u", password="p") as srv:
        result = check_proxy("127.0.0.1", srv.port, "u", "сверхсекрет")
    assert "сверхсекрет" not in result.detail and "сверхсекрет" not in repr(result)
    result = check_proxy("127.0.0.1", _free_port(), "u", "сверхсекрет", timeout=1)
    assert "сверхсекрет" not in result.detail


def test_timeout_is_respected():
    srv = _listener(None)
    try:
        start = time.monotonic()
        result = check_proxy("127.0.0.1", srv.getsockname()[1], "", "", timeout=0.5)
        assert time.monotonic() - start < 2.0
        assert result.kind in ("unreachable", "not_socks5")
    finally:
        srv.close()


def test_unknown_host():
    assert check_proxy("no-such-host.invalid", 1080, "", "", timeout=2).kind == "unreachable"
