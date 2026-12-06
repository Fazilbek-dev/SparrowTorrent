import os
import time
from dataclasses import dataclass
from pathlib import Path

import libtorrent as lt
import pytest

# Переопределения настроек сессии для тестов: только 127.0.0.1, без DHT/LSD/UPnP/NAT-PMP.
LOCAL = {
    "listen_interfaces": "127.0.0.1:0",
    "enable_dht": False,
    "enable_lsd": False,
    "enable_upnp": False,
    "enable_natpmp": False,
    "allow_multiple_connections_per_ip": True,
}


@dataclass
class Payload:
    torrent: str
    parent: Path
    file1_bytes: bytes


@pytest.fixture
def payload(tmp_path) -> Payload:
    parent = tmp_path / "src"
    folder = parent / "Сериал S01"
    folder.mkdir(parents=True)
    file1 = os.urandom(300 * 1024)
    (folder / "серия 1.bin").write_bytes(file1)
    (folder / "серия 2.bin").write_bytes(os.urandom(200 * 1024))
    ct = lt.create_torrent(lt.list_files(str(folder)))
    lt.set_piece_hashes(ct, str(parent))
    torrent = tmp_path / "Сериал S01.torrent"
    torrent.write_bytes(lt.bencode(ct.generate()))
    return Payload(str(torrent), parent, file1)


def wait_until(pred, *engines, timeout=30, events=None):
    """Вызывает poll() у каждого движка, пока pred() не станет истиной. Возвращает все события.

    События копятся в `events` (если передан), так что pred может их проверять.
    """
    events = [] if events is None else events
    deadline = time.monotonic() + timeout
    while True:
        for e in engines:
            events += e.poll()
        if pred():
            return events
        if time.monotonic() > deadline:
            raise AssertionError(f"условие не выполнено за {timeout} с; события: {events}")
        time.sleep(0.05)
