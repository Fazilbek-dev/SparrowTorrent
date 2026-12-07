"""Свободное место на диске папки загрузки."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from torrentclient.i18n import t
from torrentclient.ui.formatting import format_size
from torrentclient.ui.wording import free_space_text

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
    return drive.upper() if _DRIVE.match(drive) else t("space.disk")


def space_hint(path: str, needed: int) -> tuple[str, bool]:
    """Подсказка под полем «Сохранить в»: («Свободно на D: 412 ГБ — хватит», True) или
    («Не хватит места: нужно ещё 3,2 ГБ», False). Место неизвестно — ("", True)."""
    return hint_for_free(free_space(path), path, needed)


def hint_for_free(free: int | None, path: str, needed: int) -> tuple[str, bool]:
    """То же, что `space_hint`, по уже известному свободному месту `free` на диске `path`
    (без обращения к диску)."""
    if free is None:
        return "", True
    if needed <= free:
        return t("space.enough", free=free_space_text(drive_label(path), free)), True
    return t("space.short", size=format_size(needed - free)), False
