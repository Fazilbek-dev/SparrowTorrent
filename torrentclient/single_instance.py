"""Один экземпляр: вторая копия передаёт запросы первой через локальный именованный канал."""

from __future__ import annotations

import getpass
import json
import ctypes
import logging
import time
from ctypes import wintypes

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from torrentclient.args import AddRequest
from torrentclient.i18n import t

log = logging.getLogger(__name__)

_TIMEOUT_MS = 2000
_MAX_MESSAGE = 1 << 20
_CLIENT_LIFETIME_MS = 5000
_ERROR_ALREADY_EXISTS = 183
# Сколько клиент ждёт, пока основной экземпляр откроет канал. При холодном запуске основной
# до цикла событий восстанавливает торренты (до engine.RESTORE_WAIT = 5 с) и строит окно.
_CONNECT_RETRY_SECONDS = 15.0
# Сколько клиент ждёт своей очереди на отправку (за ним могут стоять другие копии).
_SEND_LOCK_MS = int((_CONNECT_RETRY_SECONDS + 5) * 1000)


def _kernel32():
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    k32.CreateMutexW.restype = wintypes.HANDLE
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k32.WaitForSingleObject.restype = wintypes.DWORD
    k32.ReleaseMutex.argtypes = [wintypes.HANDLE]
    k32.OpenMutexW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    k32.OpenMutexW.restype = wintypes.HANDLE
    return k32


# Мьютекс «программа работает» на всё время жизни основного экземпляра. Его имя указано в
# installer\TorrentClient.iss (AppMutex): установщик и программа удаления по нему просят
# закрыть программу. Не зависит от имени пользователя, в отличие от server_name().
RUNNING_MUTEX = "TorrentClientRunning"
_SYNCHRONIZE = 0x00100000


def mutex_exists(name: str) -> bool:
    """Есть ли сейчас мьютекс с таким именем (так его ищет Inno Setup)."""
    k32 = _kernel32()
    handle = k32.OpenMutexW(_SYNCHRONIZE, False, name)
    if not handle:
        return False
    k32.CloseHandle(handle)
    return True


_ASFW_ANY = 0xFFFFFFFF  # (DWORD)-1: любой процесс


def _allow_set_foreground_window() -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.AllowSetForegroundWindow.argtypes = [wintypes.DWORD]
    user32.AllowSetForegroundWindow.restype = wintypes.BOOL
    if not user32.AllowSetForegroundWindow(_ASFW_ANY):
        # Не страшно: окно всё равно откроется, просто может не выйти на передний план.
        log.debug("AllowSetForegroundWindow: код %d", ctypes.get_last_error())


def server_name() -> str:
    return "TorrentClient-" + getpass.getuser()


def _encode(reqs: list[AddRequest]) -> bytes:
    return json.dumps([{"kind": r.kind, "value": r.value} for r in reqs]).encode("utf-8")


def _decode(data: bytes) -> list[AddRequest]:
    items = json.loads(data.decode("utf-8"))
    if not isinstance(items, list):
        raise ValueError("a list was expected")
    reqs = []
    for item in items:
        kind, value = item["kind"], item["value"]
        if kind not in ("file", "magnet") or not isinstance(value, str):
            raise ValueError("bad request")
        reqs.append(AddRequest(kind, value))
    return reqs


class _Connection:
    """Читает одно входящее сообщение: 4 байта длины (big-endian) и JSON.

    После получения целого сообщения отвечает одним байтом: клиент не закрывает
    соединение, пока не получит ответ, иначе Windows может потерять ещё не прочитанные данные.
    """

    def __init__(self, sock: QLocalSocket, on_message, on_closed) -> None:
        self._sock = sock
        self._on_message = on_message
        self._on_closed = on_closed
        self._buf = bytearray()
        self._done = False
        sock.readyRead.connect(self._collect)
        sock.disconnected.connect(self._finish)

    def _collect(self) -> None:
        if self._done:
            return
        self._buf += bytes(self._sock.readAll())
        if len(self._buf) < 4:
            return
        size = int.from_bytes(self._buf[:4], "big")
        if size > _MAX_MESSAGE:
            self._done = True
            self._sock.abort()
            return
        if len(self._buf) >= 4 + size:
            self._done = True
            data = bytes(self._buf[4:4 + size])
            self._sock.write(b"")
            self._sock.flush()
            self._on_message(data)

    def _finish(self) -> None:
        self._collect()
        self._sock.deleteLater()
        self._on_closed(self)

    def abort(self) -> None:
        self._sock.abort()


class SingleInstance(QObject):
    received = Signal(list)

    def __init__(self, name: str, running_mutex: str | None = None) -> None:
        """`running_mutex` — имя мьютекса «программа работает» (RUNNING_MUTEX), который
        основной экземпляр держит до close(); None — не создавать (в тестах)."""
        super().__init__()
        self._name = name
        self._running_name = running_mutex
        self._server: QLocalServer | None = None
        self._conns: set[_Connection] = set()
        self.error: str | None = None
        self._mutex = None
        self._running = None

    def try_become_primary(self) -> bool:
        """True - этот процесс основной. False - либо основной уже есть (`error` пуст),
        либо не удалось открыть канал (`error` содержит причину).

        Основным становится владелец именованного мьютекса: создание мьютекса атомарно,
        поэтому одновременно запущенные копии не могут стать основными обе. Мьютекс
        освобождается системой при завершении процесса, даже аварийном.
        """
        self.error = None
        k32 = _kernel32()
        handle = k32.CreateMutexW(None, False, "Local\\" + self._name)
        if not handle:
            self.error = t("app.mutex_failed", code=ctypes.get_last_error())
            log.error(self.error)
            return False
        if ctypes.get_last_error() == _ERROR_ALREADY_EXISTS:
            k32.CloseHandle(handle)
            return False
        # Мьютекс наш: имя канала могло остаться от упавшего экземпляра.
        QLocalServer.removeServer(self._name)
        server = QLocalServer(self)
        server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        if not server.listen(self._name):
            self.error = t("app.pipe_failed", error=server.errorString())
            log.error(self.error)
            server.deleteLater()
            k32.CloseHandle(handle)
            return False
        server.newConnection.connect(self._on_connection)
        self._server = server
        self._mutex = handle
        self._k32 = k32
        if self._running_name is not None:
            self._running = k32.CreateMutexW(None, False, self._running_name)
            if not self._running:
                # Не мешает работе: установщик просто не предложит закрыть программу.
                log.warning("Не удалось создать мьютекс %s (код %d)", self._running_name,
                            ctypes.get_last_error())
        return True

    def close(self) -> None:
        for attr in ("_running", "_mutex"):
            handle = getattr(self, attr)
            if handle:
                self._k32.CloseHandle(handle)
                setattr(self, attr, None)

    def send_to_primary(self, reqs: list[AddRequest]) -> bool:
        # Вывести окно на передний план Windows разрешает только процессу, получившему ввод
        # последним, — то есть этой копии (её запустил пользователь). Передаём это право
        # основному экземпляру, иначе его окно лишь мигнёт на панели задач.
        _allow_set_foreground_window()
        # Одновременные клиенты (несколько файлов, открытых из Проводника) отправляют
        # по очереди: параллельные соединения к одному каналу Windows ненадёжны.
        k32 = _kernel32()
        lock = k32.CreateMutexW(None, False, "Local\\" + self._name + "-send")
        acquired = bool(lock) and k32.WaitForSingleObject(lock, _SEND_LOCK_MS) in (0, 0x80)
        try:
            return self._send_with_retries(reqs)
        finally:
            if acquired:
                k32.ReleaseMutex(lock)
            if lock:
                k32.CloseHandle(lock)

    def _send_with_retries(self, reqs: list[AddRequest]) -> bool:
        # Основной экземпляр уже владеет мьютексом, но канал мог ещё не открыться
        # или не успеть принять соединение, поэтому весь обмен повторяется до срока.
        deadline = time.monotonic() + _CONNECT_RETRY_SECONDS
        while True:
            if self._try_send(reqs):
                return True
            if time.monotonic() > deadline:
                return False
            time.sleep(0.05)

    def _try_send(self, reqs: list[AddRequest]) -> bool:
        sock = QLocalSocket()
        sock.connectToServer(self._name)
        if not sock.waitForConnected(_TIMEOUT_MS):
            return False
        payload = _encode(reqs)
        sock.write(len(payload).to_bytes(4, "big") + payload)
        # Ждём подтверждения основного экземпляра, что сообщение прочитано целиком.
        ok = (
            sock.waitForBytesWritten(_TIMEOUT_MS)
            and sock.waitForReadyRead(_TIMEOUT_MS)
            and bytes(sock.readAll()) == b""
        )
        sock.abort()
        return ok

    def _on_connection(self) -> None:
        assert self._server is not None
        while self._server.hasPendingConnections():
            conn = _Connection(self._server.nextPendingConnection(), self._deliver,
                               self._conns.discard)
            self._conns.add(conn)
            # Клиент, который ничего не шлёт и не закрывается, не должен висеть вечно.
            QTimer.singleShot(_CLIENT_LIFETIME_MS, self, lambda: self._expire(conn))

    def _expire(self, conn: _Connection) -> None:
        if conn in self._conns:
            conn.abort()

    def _deliver(self, data: bytes) -> None:
        try:
            reqs = _decode(data)
        except (ValueError, KeyError, TypeError):
            log.warning("Получено некорректное сообщение от другого экземпляра")
            return
        self.received.emit(reqs)
