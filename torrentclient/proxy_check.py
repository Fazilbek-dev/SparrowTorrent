"""Проверка SOCKS5-прокси, который указал человек (RFC 1928, вход — RFC 1929). Без Qt.

Единственное место программы, кроме обновлений, которое само ходит в сеть, и только к этому
прокси: соединиться, войти, попросить UDP-канал. Если UDP-канала нет, libtorrent не сможет
искать участников без трекеров и работать по uTP (мимо прокси она ничего не шлёт), — об этом
человеку говорят заранее. Ничего не бросает; в `detail` пароля нет.
"""

from __future__ import annotations

import socket
import struct
from dataclasses import dataclass
from typing import Literal

Kind = Literal["ok", "no_udp", "auth_failed", "unreachable", "not_socks5"]


@dataclass(frozen=True)
class ProxyCheck:
    kind: Kind
    detail: str = ""  # текст ошибки соединения (без пароля)


class _NotSocks(Exception):
    pass


def _recv(sock: socket.socket, n: int) -> bytes:
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise _NotSocks("connection closed")
        data += chunk
    return data


def _encode(text: str) -> bytes:
    raw = text.encode("utf-8")
    if len(raw) > 255:
        raise ValueError("too long")
    return bytes([len(raw)]) + raw


def check_proxy(host: str, port: int, user: str, password: str,
                timeout: float = 5.0) -> ProxyCheck:
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
    except OSError as e:
        return ProxyCheck("unreachable", e.strerror or type(e).__name__)
    try:
        sock.settimeout(timeout)
        methods = b"\x00\x02" if user else b"\x00"
        sock.sendall(b"\x05" + bytes([len(methods)]) + methods)
        ver, method = _recv(sock, 2)
        if ver != 5:
            return ProxyCheck("not_socks5")
        if method == 0xFF:
            return ProxyCheck("auth_failed")
        if method == 2:
            if not user:
                return ProxyCheck("auth_failed")
            try:
                sock.sendall(b"\x01" + _encode(user) + _encode(password))
            except ValueError:
                return ProxyCheck("auth_failed")
            _, status = _recv(sock, 2)
            if status != 0:
                return ProxyCheck("auth_failed")
        elif method != 0:
            return ProxyCheck("not_socks5")
        # UDP ASSOCIATE: адрес, с которого придут пакеты, неизвестен — 0.0.0.0:0.
        sock.sendall(b"\x05\x03\x00\x01" + b"\0" * 4 + struct.pack(">H", 0))
        ver, reply = _recv(sock, 2)
        if ver != 5:
            return ProxyCheck("not_socks5")
        return ProxyCheck("ok") if reply == 0 else ProxyCheck("no_udp")
    except socket.timeout:
        return ProxyCheck("not_socks5", "timeout")
    except _NotSocks as e:
        return ProxyCheck("not_socks5", str(e))
    except OSError as e:
        return ProxyCheck("unreachable", e.strerror or type(e).__name__)
    finally:
        sock.close()
