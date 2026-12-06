"""Один экземпляр: вторая копия передаёт запросы первой через локальный именованный канал."""

from __future__ import annotations

import getpass
import json
import logging

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from torrentclient.args import AddRequest

log = logging.getLogger(__name__)

_TIMEOUT_MS = 2000
_MAX_MESSAGE = 1 << 20
_CLIENT_LIFETIME_MS = 5000


def server_name() -> str:
    return "TorrentClient-" + getpass.getuser()


def _encode(reqs: list[AddRequest]) -> bytes:
    return json.dumps([{"kind": r.kind, "value": r.value} for r in reqs]).encode("utf-8")


def _decode(data: bytes) -> list[AddRequest]:
    items = json.loads(data.decode("utf-8"))
    if not isinstance(items, list):
        raise ValueError("ожидался список")
    reqs = []
    for item in items:
        kind, value = item["kind"], item["value"]
        if kind not in ("file", "magnet") or not isinstance(value, str):
            raise ValueError("неверный запрос")
        reqs.append(AddRequest(kind, value))
    return reqs


class _Connection:
    """Читает одно входящее сообщение от клиента."""

    def __init__(self, sock: QLocalSocket, on_done) -> None:
        self._sock = sock
        self._on_done = on_done
        self._buf = bytearray()
        sock.readyRead.connect(self._collect)
        sock.disconnected.connect(self._finish)

    def _collect(self) -> None:
        self._buf += bytes(self._sock.readAll())
        if len(self._buf) > _MAX_MESSAGE:
            self._sock.abort()

    def _finish(self) -> None:
        self._collect()
        data = bytes(self._buf)
        self._buf.clear()
        self._sock.deleteLater()
        self._on_done(self, data if len(data) <= _MAX_MESSAGE else b"")

    def abort(self) -> None:
        self._sock.abort()


class SingleInstance(QObject):
    received = Signal(list)

    def __init__(self, name: str) -> None:
        super().__init__()
        self._name = name
        self._server: QLocalServer | None = None
        self._conns: set[_Connection] = set()

    def try_become_primary(self) -> bool:
        # На Windows listen() не всегда отказывает, если имя уже занято живым
        # сервером, поэтому сначала проверяем, отвечает ли кто-нибудь.
        if self._primary_is_alive():
            return False
        # Никто не отвечает: имя могло остаться от упавшего экземпляра.
        QLocalServer.removeServer(self._name)
        server = QLocalServer(self)
        server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        if not server.listen(self._name):
            log.error("Не удалось открыть канал %s: %s", self._name, server.errorString())
            server.deleteLater()
            return False
        server.newConnection.connect(self._on_connection)
        self._server = server
        return True

    def _primary_is_alive(self) -> bool:
        sock = QLocalSocket()
        sock.connectToServer(self._name)
        alive = sock.waitForConnected(_TIMEOUT_MS)
        sock.abort()
        return alive

    def send_to_primary(self, reqs: list[AddRequest]) -> bool:
        sock = QLocalSocket()
        sock.connectToServer(self._name)
        if not sock.waitForConnected(_TIMEOUT_MS):
            return False
        sock.write(_encode(reqs))
        ok = sock.waitForBytesWritten(_TIMEOUT_MS)
        sock.disconnectFromServer()
        if sock.state() != QLocalSocket.LocalSocketState.UnconnectedState:
            sock.waitForDisconnected(_TIMEOUT_MS)
        return ok

    def _on_connection(self) -> None:
        assert self._server is not None
        while self._server.hasPendingConnections():
            conn = _Connection(self._server.nextPendingConnection(), self._connection_done)
            self._conns.add(conn)
            # Клиент, который ничего не шлёт и не закрывается, не должен висеть вечно.
            QTimer.singleShot(_CLIENT_LIFETIME_MS, self, lambda: self._expire(conn))

    def _expire(self, conn: _Connection) -> None:
        if conn in self._conns:
            conn.abort()

    def _connection_done(self, conn: _Connection, data: bytes) -> None:
        self._conns.discard(conn)
        if data:
            self._deliver(data)

    def _deliver(self, data: bytes) -> None:
        try:
            reqs = _decode(data)
        except (ValueError, KeyError, TypeError):
            log.warning("Получено некорректное сообщение от другого экземпляра")
            return
        if reqs:
            self.received.emit(reqs)
