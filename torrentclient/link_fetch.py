"""Скачивание .torrent по ссылке, которую дал человек (0.6.2). Без Qt и libtorrent.

Третье место программы (кроме BitTorrent), которое ходит в сеть, — и только по этой ссылке и её
перенаправлениям. Путь в сети — как у торрентов (`Settings.hide_mode`): напрямую, только через
SOCKS5-прокси (имя сайта разрешает прокси; напрямую — никогда) или с привязкой к адресу
VPN-подключения. Без cookies, `Referer` и данных человека в `User-Agent`.
"""

from __future__ import annotations

import http.client
import ipaddress
import socket
import ssl
import struct
import threading
import time
from dataclasses import dataclass
from typing import Literal
from urllib.parse import quote, urljoin, urlsplit

LIMIT = 10 * 1024 * 1024
TIMEOUT = 30.0
MAX_REDIRECTS = 5
CHUNK = 64 * 1024
USER_AGENT = "SparrowTorrent"

_REDIRECTS = {301, 302, 303, 307, 308}
_SAFE = "/%:@!$&'()*+,;=?~"


class FetchError(Exception):
    """Не удалось скачать. `kind` — вид причины для текста на языке программы (0.6.3): `http`
    (с `code`), `too_big`, `timeout`, `redirects`, `bad_redirect`, `proxy_unreachable`,
    `proxy_login`, `proxy_refused`, `not_socks5`, `cut_short`, `bad_link`, `network` (тогда
    `reason` — текст ошибки ОС). `reason` — короткая причина для журнала, без пароля прокси."""

    default_kind = "network"

    def __init__(self, reason: str, kind: str | None = None, code: int = 0) -> None:
        super().__init__(reason)
        self.reason = reason
        self.kind = kind or self.default_kind
        self.code = code


class NotTorrent(FetchError):
    """Скачалось, но это не торрент (страница входа, ошибка сайта)."""
    default_kind = "not_torrent"


class VpnMissing(FetchError):
    """Режим «Через VPN», а подключения нет: не скачиваем."""
    default_kind = "vpn"


class FetchCancelled(FetchError):
    """Человек отменил скачивание."""
    default_kind = "cancelled"


@dataclass(frozen=True)
class Route:
    kind: Literal["direct", "proxy", "vpn"]
    proxy_host: str = ""
    proxy_port: int = 0
    proxy_user: str = ""
    proxy_password: str = ""
    bind_address: str = ""


@dataclass(frozen=True)
class Fetched:
    torrent: bytes | None = None
    magnet: str | None = None


def is_link(text: str) -> bool:
    """`http://…` или `https://…` с именем сайта."""
    s = text.strip()
    if not s.lower().startswith(("http://", "https://")):
        return False
    try:
        return bool(urlsplit(s).hostname)
    except ValueError:
        return False


def site_of(url: str) -> str:
    """«https://сайт/…» — для журнала: без пути и параметров (в них бывает личный ключ)."""
    try:
        parts = urlsplit(url.strip())
        return f"{parts.scheme}://{parts.hostname}/…"
    except ValueError:
        return "?"


def route_for(settings, proxy_password: str, vpn_addresses: list[str]) -> Route:
    """Путь в сети из настроек «Скрыть мой адрес». Режим VPN без подключения — `VpnMissing`."""
    if settings.hide_mode == "proxy":
        return Route("proxy", settings.proxy_host, settings.proxy_port, settings.proxy_user,
                     proxy_password)
    if settings.hide_mode == "vpn":
        if not vpn_addresses:
            raise VpnMissing("VPN is not connected")
        v4 = [a for a in vpn_addresses if ":" not in a]
        return Route("vpn", bind_address=(v4 or vpn_addresses)[0])
    return Route("direct")


# --- соединение ---

class _Abort:
    """Сторож: по отмене или по истечении срока закрывает текущее соединение, и чтение,
    ждущее данных, сразу заканчивается."""

    def __init__(self, cancel: threading.Event | None, deadline: float) -> None:
        self.cancel = cancel
        self.deadline = deadline
        self.sock: socket.socket | None = None
        self._done = threading.Event()
        self._thread = threading.Thread(target=self._watch, daemon=True, name="link-fetch-abort")
        self._thread.start()

    def _watch(self) -> None:
        while not self._done.wait(0.05):
            if self.cancelled() or time.monotonic() >= self.deadline:
                sock = self.sock
                if sock is not None:
                    try:
                        sock.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                    try:
                        sock.close()
                    except OSError:
                        pass
                return

    def cancelled(self) -> bool:
        return self.cancel is not None and self.cancel.is_set()

    def left(self) -> float:
        return max(self.deadline - time.monotonic(), 0.001)

    def check(self) -> None:
        if self.cancelled():
            raise FetchCancelled("cancelled")
        if time.monotonic() >= self.deadline:
            raise FetchError("timeout", "timeout")

    def stop(self) -> None:
        self._done.set()


def _recv(sock: socket.socket, n: int) -> bytes:
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise FetchError("proxy closed the connection", "proxy_refused")
        data += chunk
    return data


def _encode(text: str) -> bytes:
    raw = text.encode("utf-8")
    if len(raw) > 255:
        raise FetchError("proxy: login is too long", "proxy_login")
    return bytes([len(raw)]) + raw


def _socks5_connect(sock: socket.socket, host: str, port: int, user: str, password: str) -> None:
    """CONNECT через SOCKS5 (RFC 1928, вход — RFC 1929). Имя сайта отдаётся прокси (ATYP 3)."""
    methods = b"\x00\x02" if user else b"\x00"
    sock.sendall(b"\x05" + bytes([len(methods)]) + methods)
    ver, method = _recv(sock, 2)
    if ver != 5:
        raise FetchError("proxy is not SOCKS5", "not_socks5")
    if method == 2:
        if not user:
            raise FetchError("proxy asks for a login", "proxy_login")
        sock.sendall(b"\x01" + _encode(user) + _encode(password))
        _, status = _recv(sock, 2)
        if status != 0:
            raise FetchError("proxy did not accept the login", "proxy_login")
    elif method == 0xFF:
        raise FetchError("proxy did not accept the login", "proxy_login")
    elif method != 0:
        raise FetchError("proxy is not SOCKS5", "not_socks5")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        try:
            name = host.encode("idna")
        except UnicodeError as e:
            raise FetchError(f"bad host name: {host!r}", "bad_link") from e
        if not 0 < len(name) < 256:
            raise FetchError(f"bad host name: {host!r}", "bad_link")
        addr = b"\x03" + bytes([len(name)]) + name
    else:
        addr = (b"\x01" if ip.version == 4 else b"\x04") + ip.packed
    sock.sendall(b"\x05\x01\x00" + addr + struct.pack(">H", port))
    ver, reply, _, atyp = _recv(sock, 4)
    if ver != 5:
        raise FetchError("proxy is not SOCKS5", "not_socks5")
    if reply != 0:
        raise FetchError(f"proxy could not connect (code {reply})", "proxy_refused")
    if atyp == 1:
        _recv(sock, 4 + 2)
    elif atyp == 3:
        _recv(sock, _recv(sock, 1)[0] + 2)
    elif atyp == 4:
        _recv(sock, 16 + 2)
    else:
        raise FetchError("proxy is not SOCKS5", "not_socks5")


def _open(host: str, port: int, route: Route, abort: _Abort) -> socket.socket:
    if route.kind == "proxy":
        try:
            sock = socket.create_connection((route.proxy_host, route.proxy_port),
                                            timeout=abort.left())
        except OSError as e:
            abort.check()
            raise FetchError(e.strerror or str(e) or type(e).__name__,
                             "proxy_unreachable") from e
        abort.sock = sock
        _socks5_connect(sock, host, port, route.proxy_user, route.proxy_password)
    elif route.kind == "vpn":
        sock = socket.create_connection((host, port), timeout=abort.left(),
                                        source_address=(route.bind_address, 0))
        abort.sock = sock
    else:
        sock = socket.create_connection((host, port), timeout=abort.left())
        abort.sock = sock
    sock.settimeout(abort.left())
    return sock


class _Http(http.client.HTTPConnection):
    def __init__(self, host: str, port: int, route: Route, abort: _Abort) -> None:
        super().__init__(host, port, timeout=abort.left())
        self._route = route
        self._abort = abort

    def connect(self) -> None:
        self.sock = _open(self.host, self.port, self._route, self._abort)


class _Https(http.client.HTTPSConnection):
    def __init__(self, host: str, port: int, route: Route, abort: _Abort) -> None:
        self._ctx = ssl.create_default_context()
        super().__init__(host, port, timeout=abort.left(), context=self._ctx)
        self._route = route
        self._abort = abort

    def connect(self) -> None:
        raw = _open(self.host, self.port, self._route, self._abort)
        self.sock = self._ctx.wrap_socket(raw, server_hostname=self.host)
        self._abort.sock = self.sock


# --- скачивание ---

def _one(url: str, route: Route, abort: _Abort, limit: int) -> tuple[int, str | None, bytes]:
    """Один запрос: (код, Location, тело). Тело читается только у ответа 200."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
        port = parts.port
    except ValueError as e:
        raise FetchError(f"bad link: {e}", "bad_link") from e
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https") or not host:
        raise FetchError("only http and https links are supported", "bad_link")
    cls = _Https if scheme == "https" else _Http
    conn = cls(host, port or (443 if scheme == "https" else 80), route, abort)
    # Русские буквы в адресе — процентной записью; уже закодированное (%XX) не трогается.
    path = quote(parts.path or "/", safe=_SAFE) + (f"?{quote(parts.query, safe=_SAFE)}"
                                                   if parts.query else "")
    try:
        conn.request("GET", path, headers={"User-Agent": USER_AGENT, "Accept": "*/*",
                                           "Accept-Encoding": "identity",
                                           "Connection": "close"})
        resp = conn.getresponse()
        if resp.status in _REDIRECTS:
            return resp.status, resp.getheader("Location"), b""
        if resp.status != 200:
            return resp.status, None, b""
        length = resp.getheader("Content-Length")
        if length and length.isdigit() and int(length) > limit:
            raise FetchError("the file is too big", "too_big")
        body = bytearray()
        while True:
            abort.check()
            chunk = resp.read1(CHUNK)
            if not chunk:
                break
            body += chunk
            if len(body) > limit:
                raise FetchError("the file is too big", "too_big")
        abort.check()
        if length and length.isdigit() and len(body) < int(length):
            raise FetchError("the download was cut short", "cut_short")
        return 200, None, bytes(body)
    finally:
        conn.close()


def _kind_of(e: Exception) -> str:
    """Частые сбои, текст которых Windows-Python даёт по-английски, — свой вид (0.6.3)."""
    if isinstance(e, socket.gaierror):
        return "not_found"
    if isinstance(e, ssl.SSLCertVerificationError):
        return "certificate"
    if isinstance(e, (http.client.RemoteDisconnected, http.client.IncompleteRead)):
        return "cut_short"
    if isinstance(e, UnicodeError):
        return "bad_link"
    return "network"


def fetch(url: str, route: Route, *, timeout: float = TIMEOUT, limit: int = LIMIT,
          cancel: threading.Event | None = None) -> Fetched:
    """Скачивает .torrent по ссылке. Перенаправление на `magnet:?…` — `Fetched.magnet`.
    Ошибки — `FetchError` и его наследники."""
    abort = _Abort(cancel, time.monotonic() + timeout)
    try:
        current = url.strip()
        for redirects in range(MAX_REDIRECTS + 1):
            try:
                status, location, body = _one(current, route, abort, limit)
            except FetchError:
                raise
            except (OSError, http.client.HTTPException, UnicodeError, ValueError) as e:
                abort.check()
                reason = getattr(e, "strerror", None) or str(e) or type(e).__name__
                raise FetchError(reason, _kind_of(e)) from e
            if status == 200:
                if not body.startswith(b"d") or b"4:info" not in body:
                    raise NotTorrent("not a torrent")
                return Fetched(torrent=body)
            if location is None:
                raise FetchError(f"HTTP {status}", "http", status)
            if redirects == MAX_REDIRECTS:
                raise FetchError("too many redirects", "redirects")
            target = urljoin(current, location.strip())
            if target.lower().startswith("magnet:?"):
                return Fetched(magnet=target)
            if not target.lower().startswith(("http://", "https://")):
                raise FetchError("redirect to an unsupported address", "bad_redirect")
            current = target
        raise FetchError("too many redirects", "redirects")  # pragma: no cover — цикл выходит раньше
    finally:
        abort.stop()
