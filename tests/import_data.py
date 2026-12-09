"""Данные qBittorrent / uTorrent для тестов переноса (0.6.2), во временных папках.

qBittorrent: данные возобновления делает сам libtorrent (как у qBittorrent), поверх — ключи
`qBt-*`. uTorrent: `resume.dat` — bencode-словарь по именам .torrent-файлов.
"""

from __future__ import annotations

import shutil
import time
from pathlib import Path

import libtorrent as lt

from tests.conftest import LOCAL, Payload
from torrentclient.importers import Places


def places(root: Path) -> Places:
    """Пустые папки программ внутри `root` (сами папки программ не создаются)."""
    return Places(qbt_data=str(root / "Local" / "qBittorrent"),
                  qbt_config=str(root / "Roaming" / "qBittorrent"),
                  utorrent=str(root / "Roaming" / "uTorrent"),
                  bittorrent=str(root / "Roaming" / "BitTorrent"))


def resume_of(payload: Payload, save_path: str) -> dict:
    """Данные возобновления libtorrent для торрента в `save_path` после проверки файлов."""
    ses = lt.session(dict(LOCAL))
    try:
        atp = lt.load_torrent_buffer(Path(payload.torrent).read_bytes())
        atp.save_path = save_path
        h = ses.add_torrent(atp)
        deadline = time.monotonic() + 30
        while True:
            st = h.status()
            if st.state not in (lt.torrent_status.checking_files,
                                lt.torrent_status.checking_resume_data):
                break
            if time.monotonic() > deadline:
                raise AssertionError("проверка не закончилась")
            time.sleep(0.02)
        h.save_resume_data(lt.torrent_handle.save_info_dict)
        deadline = time.monotonic() + 30
        while True:
            for a in ses.pop_alerts():
                if isinstance(a, lt.save_resume_data_alert):
                    return lt.write_resume_data(a.params)
            if time.monotonic() > deadline:
                raise AssertionError("нет данных возобновления")
            time.sleep(0.02)
    finally:
        del ses


def info_hash(payload: Payload) -> str:
    ti = lt.load_torrent_buffer(Path(payload.torrent).read_bytes()).ti
    return str(ti.info_hashes().v1)


def write_qbt(pl: Places, payload: Payload, resume: dict, *, torrent_file: bool = True,
              keep_info: bool = False, **qbt) -> Path:
    """`BT_backup/<hash>.fastresume` (+ `<hash>.torrent`). `qbt` — ключи `qBt-…` без префикса."""
    backup = Path(pl.qbt_data) / "BT_backup"
    backup.mkdir(parents=True, exist_ok=True)
    data = dict(resume)
    if not keep_info:
        data.pop(b"info", None)
    for k, v in qbt.items():
        data[f"qBt-{k}".encode()] = v.encode() if isinstance(v, str) else v
    ih = info_hash(payload)
    (backup / f"{ih}.fastresume").write_bytes(lt.bencode(data))
    if torrent_file:
        shutil.copyfile(payload.torrent, backup / f"{ih}.torrent")
    return backup / f"{ih}.fastresume"


def _encoded(value):
    """Строки — в байты, и внутри списков (`targets`)."""
    if isinstance(value, str):
        return value.encode()
    if isinstance(value, list):
        return [_encoded(v) for v in value]
    return value


def write_ut(folder: str, entries: dict[str, dict], torrents: dict[str, str]) -> None:
    """`resume.dat` в `folder` (+ служебные ключи) и .torrent-файлы рядом (имя → путь)."""
    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    data = {b".fileguard": b"0123456789ABCDEF", b"rec": {b"x": 1}}
    for name, values in entries.items():
        data[name.encode()] = {k.encode(): _encoded(v) for k, v in values.items()}
    (root / "resume.dat").write_bytes(lt.bencode(data))
    for name, src in torrents.items():
        shutil.copyfile(src, root / name)


def tree(root: Path) -> dict[str, bytes]:
    """Все файлы под `root` с содержимым — сравнить «до» и «после»."""
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file()}
