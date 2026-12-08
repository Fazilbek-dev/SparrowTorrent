"""Маленький SOCKS5-прокси для тестов (127.0.0.1): CONNECT с пересылкой данных, UDP ASSOCIATE —
успех, если `udp=True`, иначе отказ «команда не поддерживается»; вход по логину, если задан.

Только для тестов: не настоящий прокси, UDP-пакеты не пересылает (проверке и libtorrent хватает
ответа на запрос канала)."""

from __future__ import annotations

import socket
import struct
import threading


class Socks5Server:
    def __init__(self, udp: bool, user: str | None = None, password: str | None = None) -> None:
        self.udp = udp
        self.user = user
        self.password = password
        self.log: list[tuple] = []
        self._sock = socket.socket()
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(16)
        self.port = self._sock.getsockname()[1]
        self._closed = False
        threading.Thread(target=self._loop, daemon=True, name="socks5-test").start()

    def __enter__(self) -> Socks5Server:
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def close(self) -> None:
        self._closed = True
        try:
            self._sock.close()
        except OSError:
            pass

    def _loop(self) -> None:
        while not self._closed:
            try:
                conn, _ = self._sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()

    @staticmethod
    def _recv(conn: socket.socket, n: int) -> bytes:
        data = b""
        while len(data) < n:
            chunk = conn.recv(n - len(data))
            if not chunk:
                raise ConnectionError("closed")
            data += chunk
        return data

    def _handle(self, conn: socket.socket) -> None:
        try:
            ver, n = self._recv(conn, 2)
            methods = self._recv(conn, n)
            if self.user is not None:
                if 2 not in methods:
                    conn.sendall(b"\x05\xff")
                    return
                conn.sendall(b"\x05\x02")
                self._recv(conn, 1)
                user = self._recv(conn, self._recv(conn, 1)[0]).decode()
                password = self._recv(conn, self._recv(conn, 1)[0]).decode()
                ok = user == self.user and password == self.password
                self.log.append(("auth", ok))
                conn.sendall(b"\x01\x00" if ok else b"\x01\x01")
                if not ok:
                    return
            else:
                conn.sendall(b"\x05\x00")
            ver, cmd, _, atyp = self._recv(conn, 4)
            if atyp == 1:
                host = socket.inet_ntoa(self._recv(conn, 4))
            elif atyp == 3:
                host = self._recv(conn, self._recv(conn, 1)[0]).decode()
            else:
                host = socket.inet_ntop(socket.AF_INET6, self._recv(conn, 16))
            port = struct.unpack(">H", self._recv(conn, 2))[0]
            self.log.append(("cmd", cmd, host, port))
            if cmd == 1:
                remote = socket.create_connection((host, port), timeout=5)
                conn.sendall(b"\x05\x00\x00\x01" + socket.inet_aton("127.0.0.1") + b"\0\0")
                self._pipe(conn, remote)
                return
            if cmd == 3 and self.udp:
                relay = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                relay.bind(("127.0.0.1", 0))
                conn.sendall(b"\x05\x00\x00\x01" + socket.inet_aton("127.0.0.1")
                             + struct.pack(">H", relay.getsockname()[1]))
                try:
                    conn.recv(1)  # канал живёт, пока открыто управляющее соединение
                finally:
                    relay.close()
                return
            conn.sendall(b"\x05\x07\x00\x01" + b"\0" * 6)
        except (OSError, ConnectionError, ValueError):
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    @staticmethod
    def _pipe(a: socket.socket, b: socket.socket) -> None:
        def one_way(src, dst):
            try:
                while True:
                    data = src.recv(65536)
                    if not data:
                        break
                    dst.sendall(data)
            except OSError:
                pass
            finally:
                for s in (src, dst):
                    try:
                        s.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass

        t = threading.Thread(target=one_way, args=(b, a), daemon=True)
        t.start()
        one_way(a, b)
        t.join(5)
        b.close()
