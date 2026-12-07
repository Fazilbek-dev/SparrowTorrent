"""Свободное место на диске папки загрузки."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

_DRIVE = re.compile(r"^[A-Za-z]:$")


def free_space(path: str) -> int | None:
    """Свободно байт на диске папки `path`. Папки может ещё не быть — тогда берётся ближайшая
    существующая выше по пути. None — путь относительный или диск недоступен."""
    if not path:
        return None
    p = Path(path)
    if not p.is_absolute():
        return None
    for folder in (p, *p.parents):
        try:
            if folder.is_dir():
                return shutil.disk_usage(folder).free
        except OSError:
            return None
    return None


def drive_label(path: str) -> str:
    """«D:» для пути на диске с буквой, иначе «диске» («Свободно на диске: …»)."""
    drive = Path(path).drive
    return drive.upper() if _DRIVE.match(drive) else "диске"
