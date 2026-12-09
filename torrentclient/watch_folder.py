"""Папка-наблюдатель (0.6.1): новые .torrent в выбранной папке добавляются сами. Без Qt.

Добавленный (или уже бывший в списке) файл переименовывается в `.torrent.added`, нечитаемый как
торрент — в `.torrent.bad`: второй раз ни тот, ни другой не перебираются. Занятый файл (его ещё
дописывают) остаётся и пробуется при следующем опросе.
"""

from __future__ import annotations

import os
from pathlib import Path

SUFFIX = ".torrent"


def new_torrents(folder: str) -> list[str]:
    """Файлы `*.torrent` прямо в папке (без подпапок), по имени. Нет папки — пусто."""
    try:
        entries = list(os.scandir(folder))
    except OSError:
        return []
    return sorted(e.path for e in entries
                  if e.is_file() and e.name.lower().endswith(SUFFIX))


def mark(path: str, suffix: str) -> None:
    """`<имя>.torrent` → `<имя>.torrent<suffix>`; такое имя уже занято — с номером. Занятый
    другим процессом файл — PermissionError наружу (попробовать позже)."""
    target = Path(path + suffix)
    n = 1
    while target.exists():
        n += 1
        target = Path(f"{path}{suffix}.{n}")
    os.rename(path, target)


def snapshot(paths: list[str]) -> dict[str, tuple[int, int]]:
    """Размер и время изменения файлов (0.6.4); исчезнувшие — не попадают."""
    out = {}
    for path in paths:
        try:
            st = os.stat(path)
        except OSError:
            continue
        out[path] = (st.st_size, st.st_mtime_ns)
    return out


def settled(paths: list[str], before: dict[str, tuple[int, int]]) -> list[str]:
    """Файлы, которые с прошлого опроса не менялись: их уже докопировали."""
    now = snapshot(paths)
    return [p for p in paths if p in now and before.get(p) == now[p]]
