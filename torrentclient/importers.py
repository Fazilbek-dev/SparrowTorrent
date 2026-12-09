"""Торренты других программ: qBittorrent, uTorrent и BitTorrent (0.6.2). Без Qt и libtorrent.

Данные этих программ только читаются: здесь нет ни одной записи, переименования или удаления в
их папках. Сведения о .torrent (info-hash, имя, файлы) даёт движок — функцией `describe`, чтобы
libtorrent оставался только в `engine.py`.

- qBittorrent (обычная установка): `%LOCALAPPDATA%\\qBittorrent\\BT_backup\\<hash>.fastresume`
  (данные возобновления libtorrent плюс ключи `qBt-*`) и `<hash>.torrent`; категории —
  `%APPDATA%\\qBittorrent\\categories.json`. Хранение в SQLite не поддерживается.
- uTorrent и BitTorrent: `%APPDATA%\\uTorrent\\resume.dat` (bencode-словарь по именам .torrent
  рядом с ним).
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

PROGRAM_NAMES = {"qbittorrent": "qBittorrent", "utorrent": "uTorrent",
                 "bittorrent": "BitTorrent"}
_EXE = {"qbittorrent": "qbittorrent.exe", "utorrent": "utorrent.exe",
        "bittorrent": "bittorrent.exe"}

State = Literal["seeding", "paused", "downloading"]
Describe = Callable[[bytes], tuple[str, object]]  # (tid, TorrentMeta с .name и .files)


@dataclass(frozen=True)
class Places:
    qbt_data: str
    qbt_config: str
    utorrent: str
    bittorrent: str

    @staticmethod
    def default() -> Places:
        local = os.environ.get("LOCALAPPDATA", "")
        roaming = os.environ.get("APPDATA", "")
        return Places(os.path.join(local, "qBittorrent"), os.path.join(roaming, "qBittorrent"),
                      os.path.join(roaming, "uTorrent"), os.path.join(roaming, "BitTorrent"))


@dataclass
class ImportEntry:
    program: str
    tid: str
    name: str
    size: int
    save_path: str
    state: State
    category: str | None = None
    category_path: str = ""
    torrent: bytes | None = None
    resume: bytes | None = None
    magnet: str | None = None
    file_priorities: list[int] | None = None
    root_name: str | None = None
    target_dir: str | None = None
    files_missing: bool = False
    broken: bool = False


@dataclass
class Found:
    program: str
    entries: list[ImportEntry]
    unsupported: str | None = None


# --- bencode ---

def _bdecode(data: bytes):
    value, end = _decode_at(data, 0)
    if end != len(data):
        raise ValueError("trailing data")
    return value


def _decode_at(data: bytes, i: int):
    c = data[i:i + 1]
    if c == b"i":
        end = data.index(b"e", i)
        return int(data[i + 1:end]), end + 1
    if c == b"l":
        i += 1
        out = []
        while data[i:i + 1] != b"e":
            if i >= len(data):
                raise ValueError("unterminated list")
            v, i = _decode_at(data, i)
            out.append(v)
        return out, i + 1
    if c == b"d":
        i += 1
        out = {}
        while data[i:i + 1] != b"e":
            if i >= len(data):
                raise ValueError("unterminated dict")
            k, i = _decode_at(data, i)
            if not isinstance(k, bytes):
                raise ValueError("bad key")
            out[k], i = _decode_at(data, i)
        return out, i + 1
    if c.isdigit():
        colon = data.index(b":", i)
        n = int(data[i:colon])
        start = colon + 1
        if n < 0 or start + n > len(data):
            raise ValueError("bad string")
        return data[start:start + n], start + n
    raise ValueError(f"bad bencode at {i}")


def _bencode(value) -> bytes:
    if isinstance(value, int):
        return b"i%de" % value
    if isinstance(value, bytes):
        return b"%d:%s" % (len(value), value)
    if isinstance(value, str):
        return _bencode(value.encode("utf-8"))
    if isinstance(value, list):
        return b"l" + b"".join(_bencode(v) for v in value) + b"e"
    if isinstance(value, dict):
        return b"d" + b"".join(_bencode(k) + _bencode(value[k]) for k in sorted(value)) + b"e"
    raise TypeError(type(value))


def _text(value) -> str:
    """Строка из данных программы: UTF-8, иначе кодовая страница Windows."""
    if isinstance(value, str):
        return value
    if not isinstance(value, bytes):
        return ""
    try:
        return value.decode("utf-8")
    except UnicodeDecodeError:
        return value.decode("mbcs" if os.name == "nt" else "latin-1", errors="replace")


def _quote(text: str) -> str:
    """Процентная запись для `dn=` magnet-ссылки."""
    safe = b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._~"
    return "".join(chr(b) if b in safe else f"%{b:02X}" for b in text.encode("utf-8"))


def _int(d: dict, key: bytes) -> int:
    v = d.get(key, 0)
    return v if isinstance(v, int) else 0


# --- общее ---

def _files_present(save_path: str, files: list[tuple[str, int]], root_name: str | None,
                   torrent_name: str) -> bool:
    """Есть ли на месте хотя бы один файл торрента."""
    for path, _ in files:
        rel = path
        if root_name:
            parts = Path(path).parts
            if len(parts) > 1 and parts[0] == torrent_name:
                rel = str(Path(root_name, *parts[1:]))
            elif len(parts) == 1:
                rel = root_name
        if os.path.isfile(os.path.join(save_path, rel)):
            return True
    return False


def _broken(program: str, name: str) -> ImportEntry:
    return ImportEntry(program, "", name, 0, "", "paused", broken=True)


# --- qBittorrent ---

def _qbt_sqlite(config: str) -> bool:
    try:
        text = Path(config, "qBittorrent.ini").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    for line in text.splitlines():
        key, _, value = line.partition("=")
        if key.strip().replace("/", "\\").lower().endswith("resumedatastoragetype"):
            return value.strip().lower() == "sqlite"
    return False


def _qbt_categories(config: str) -> dict[str, str]:
    try:
        raw = json.loads(Path(config, "categories.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {}
    if isinstance(raw, dict):
        for name, value in raw.items():
            if isinstance(value, dict):
                value = value.get("save_path", "")
            out[str(name)] = os.path.normpath(value) if isinstance(value, str) and value else ""
    return out


def _qbt_state(r: dict, finished: bool) -> State:
    paused = _int(r, b"paused") and not _int(r, b"auto_managed")
    if paused or _int(r, b"qBt-stopped") or _int(r, b"qBt-paused"):
        return "paused"
    return "seeding" if finished else "downloading"


def _qbt_finished(r: dict, num_pieces: int | None) -> bool:
    if _int(r, b"qBt-seedStatus"):
        return True
    pieces = r.get(b"pieces")
    if not isinstance(pieces, bytes) or not pieces:
        return False
    if num_pieces is not None and len(pieces) < num_pieces:
        return False
    return all(b & 1 for b in pieces)


def _hex_hash(r: dict) -> str | None:
    v1 = r.get(b"info-hash")
    if isinstance(v1, bytes) and len(v1) == 20 and any(v1):
        return v1.hex()
    v2 = r.get(b"info-hash2")
    if isinstance(v2, bytes) and len(v2) == 32 and any(v2):
        return v2.hex()[:40]
    return None


def _qbt_entry(fast: Path, describe: Describe, categories: dict[str, str]) -> ImportEntry:
    r = _bdecode(fast.read_bytes())
    if not isinstance(r, dict) or not isinstance(r.get(b"save_path"), bytes):
        raise ValueError("not a resume file")
    resume = fast.read_bytes()
    torrent_path = fast.with_suffix(".torrent")
    torrent = torrent_path.read_bytes() if torrent_path.is_file() else None
    info = r.get(b"info")
    meta = None
    if torrent is not None:
        tid, meta = describe(torrent)
    elif isinstance(info, dict):
        tid, meta = describe(b"d4:info" + _bencode(info) + b"e")
    else:
        tid = _hex_hash(r)
        if tid is None:
            raise ValueError("no info-hash")
    save_path = os.path.normpath(_text(r[b"save_path"]))
    name = _text(r.get(b"qBt-name", b"")) or (meta.name if meta is not None else "") \
        or _text(r.get(b"name", b"")) or tid
    category = _text(r.get(b"qBt-category", b"")) or None
    finished = meta is not None and _qbt_finished(r, None)
    state = _qbt_state(r, finished)
    target = None
    final = _text(r.get(b"qBt-savePath", b""))
    if not finished and final and os.path.normcase(os.path.normpath(final)) \
            != os.path.normcase(save_path):
        target = os.path.normpath(final)
    pieces = r.get(b"pieces")
    downloaded = (_int(r, b"total_downloaded") > 0 or finished
                  or (isinstance(pieces, bytes) and any(b & 1 for b in pieces)))
    entry = ImportEntry("qbittorrent", tid, name, 0, save_path, state, category,
                        categories.get(category, "") if category else "", torrent, resume,
                        target_dir=target)
    if meta is None:
        entry.magnet = f"magnet:?xt=urn:btih:{tid}"
        if name != tid:
            entry.magnet += "&dn=" + _quote(name)
        return entry
    entry.size = sum(size for _, size in meta.files)
    mapped = r.get(b"mapped_files")
    files = meta.files
    if isinstance(mapped, list) and len(mapped) == len(files):
        files = [(_text(m) or p, s) for m, (p, s) in zip(mapped, files)]
    entry.files_missing = downloaded and not _files_present(save_path, files, None, meta.name)
    return entry


def _qbittorrent(places: Places, describe: Describe) -> Found | None:
    backup = Path(places.qbt_data, "BT_backup")
    if not backup.is_dir() and not Path(places.qbt_config).is_dir():
        return None
    if _qbt_sqlite(places.qbt_config):
        return Found("qbittorrent", [], "sqlite")
    categories = _qbt_categories(places.qbt_config)
    entries = []
    for fast in sorted(backup.glob("*.fastresume")) if backup.is_dir() else []:
        try:
            entries.append(_qbt_entry(fast, describe, categories))
        except (OSError, ValueError, RuntimeError, IndexError, KeyError):
            entries.append(_broken("qbittorrent", fast.name))
    return Found("qbittorrent", entries)


# --- uTorrent / BitTorrent ---

def _ut_entry(program: str, folder: Path, key: bytes, r: dict,
              describe: Describe) -> ImportEntry:
    caption = _text(r.get(b"caption", b"")) or _text(key)
    if not isinstance(r, dict):
        raise ValueError("bad record")
    path = Path(_text(key))
    torrent_path = path if path.is_absolute() else folder / path
    torrent = torrent_path.read_bytes()
    tid, meta = describe(torrent)
    full = os.path.normpath(_text(r.get(b"path", b"")))
    if not full or full == ".":
        raise ValueError("no path")
    save_path = os.path.dirname(full)
    last = os.path.basename(full)
    root_name = last if last != meta.name else None
    completed = _int(r, b"completed_on") > 0
    started = _int(r, b"started")
    state: State = "paused" if started != 1 else ("seeding" if completed else "downloading")
    prio = r.get(b"prio")
    priorities = None
    if isinstance(prio, bytes) and len(prio) == len(meta.files):
        values = [0 if b in (0, 128) else 4 for b in prio]
        priorities = values if 0 in values else None
    label = r.get(b"label")
    labels = r.get(b"labels")
    category = _text(label) if isinstance(label, bytes) and label else None
    if category is None and isinstance(labels, list) and labels:
        category = _text(labels[0]) or None
    downloaded = _int(r, b"downloaded") > 0 or completed
    entry = ImportEntry(program, tid, caption, sum(s for _, s in meta.files), save_path, state,
                        category, "", torrent, None, file_priorities=priorities,
                        root_name=root_name)
    entry.files_missing = downloaded and not _files_present(save_path, meta.files, root_name,
                                                            meta.name)
    return entry


def _utorrent(program: str, folder: str, describe: Describe) -> Found | None:
    resume = Path(folder, "resume.dat")
    if not resume.is_file():
        return None
    try:
        data = _bdecode(resume.read_bytes())
    except (OSError, ValueError, IndexError):
        return Found(program, [_broken(program, "resume.dat")])
    if not isinstance(data, dict):
        return Found(program, [_broken(program, "resume.dat")])
    entries = []
    for key in sorted(data):
        r = data[key]
        if key.startswith(b".") or key == b"rec" or not isinstance(r, dict):
            continue
        try:
            entries.append(_ut_entry(program, Path(folder), key, r, describe))
        except (OSError, ValueError, RuntimeError, IndexError, KeyError):
            name = _text(r.get(b"caption", b"")) or _text(key)
            entries.append(_broken(program, name))
    return Found(program, entries)


def find(places: Places, describe: Describe) -> list[Found]:
    """Найденные программы (их папки есть) и их торренты: qBittorrent, uTorrent, BitTorrent."""
    found = [_qbittorrent(places, describe),
             _utorrent("utorrent", places.utorrent, describe),
             _utorrent("bittorrent", places.bittorrent, describe)]
    return [f for f in found if f is not None]


# --- запущена ли программа ---

class _ProcessEntry(ctypes.Structure):
    _fields_ = [("dwSize", ctypes.wintypes.DWORD), ("cntUsage", ctypes.wintypes.DWORD),
                ("th32ProcessID", ctypes.wintypes.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t),
                ("th32ModuleID", ctypes.wintypes.DWORD), ("cntThreads", ctypes.wintypes.DWORD),
                ("th32ParentProcessID", ctypes.wintypes.DWORD),
                ("pcPriClassBase", ctypes.c_long), ("dwFlags", ctypes.wintypes.DWORD),
                ("szExeFile", ctypes.c_wchar * 260)]


def process_names() -> set[str]:
    """Имена запущенных программ (`qbittorrent.exe`, …) в нижнем регистре."""
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateToolhelp32Snapshot.restype = ctypes.wintypes.HANDLE
    k32.CreateToolhelp32Snapshot.argtypes = [ctypes.wintypes.DWORD, ctypes.wintypes.DWORD]
    k32.Process32FirstW.argtypes = [ctypes.wintypes.HANDLE, ctypes.POINTER(_ProcessEntry)]
    k32.Process32NextW.argtypes = [ctypes.wintypes.HANDLE, ctypes.POINTER(_ProcessEntry)]
    k32.CloseHandle.argtypes = [ctypes.wintypes.HANDLE]
    snap = k32.CreateToolhelp32Snapshot(0x2, 0)  # TH32CS_SNAPPROCESS
    if not snap or snap == ctypes.wintypes.HANDLE(-1).value:
        return set()
    names = set()
    try:
        entry = _ProcessEntry()
        entry.dwSize = ctypes.sizeof(_ProcessEntry)
        ok = k32.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            names.add(entry.szExeFile.lower())
            ok = k32.Process32NextW(snap, ctypes.byref(entry))
    finally:
        k32.CloseHandle(snap)
    return names


def running(program: str, names: Callable[[], set[str]] = process_names) -> bool:
    return _EXE[program] in names()
