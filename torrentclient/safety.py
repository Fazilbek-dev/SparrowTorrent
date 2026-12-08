"""Программы в торрентах и пометка «из интернета» (Mark of the Web). Без Qt и libtorrent.

Программа — файл, который Windows запустит двойным щелчком: определяется только по имени,
потому что решать надо до скачивания. Маскирующаяся программа выдаёт себя за безобидный файл
(«фильм.mp4.exe», знаки направления текста в имени, пробелы перед расширением): её одним
нажатием не вернуть.
"""

from __future__ import annotations

import logging
import os
import re

log = logging.getLogger(__name__)

PROGRAM_EXTENSIONS = frozenset({
    "exe", "com", "scr", "pif", "cpl", "msi", "msp", "bat", "cmd", "ps1", "vbs", "vbe", "js",
    "jse", "wsf", "wsh", "hta", "lnk", "reg", "jar",
})

# Расширения «содержимого»: видео, аудио, картинки, документы, архивы, субтитры. Программа,
# чьё имя без программного расширения кончается одним из них, маскируется.
CONTENT_EXTENSIONS = frozenset({
    "mp4", "mkv", "avi", "mov", "wmv", "m4v", "webm", "mpg", "mpeg", "ts", "vob", "flv", "3gp",
    "mp3", "flac", "wav", "aac", "ogg", "m4a", "opus", "wma",
    "jpg", "jpeg", "png", "gif", "bmp", "webp", "tif", "tiff", "heic",
    "pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "odt", "txt", "rtf", "epub", "djvu",
    "fb2",
    "zip", "rar", "7z", "iso", "srt", "ass",
})

# Знаки направления текста: «скрытый разворот» показывает «фильм‮4pm.exe» как «фильмexe.mp4».
BIDI_CONTROLS = frozenset("‪‫‬‭‮⁦⁧⁨⁩‎‏")

ZONE_IDENTIFIER = "[ZoneTransfer]\r\nZoneId=3\r\n"

# Пробелы любого вида (в том числе неразрывные и широкие), три и больше перед расширением.
_SPACES_BEFORE_EXT = re.compile(r"\s{3,}$")
_TRAILING_FILLER = re.compile(r"[\s._]+$")


def _base_name(path: str) -> str:
    """Имя файла, как его создаст Windows: последний компонент пути без конечных точек и
    пробелов (`setup.exe.` и `setup.exe ` — это `setup.exe`)."""
    name = re.split(r"[\\/]", path)[-1]
    return name.rstrip(". ")


def _split(name: str) -> tuple[str, str]:
    """(имя без расширения, расширение в нижнем регистре); без точки — расширения нет.
    `.exe` — пустое имя и расширение `exe`: Windows запускает и такой файл."""
    stem, dot, ext = name.rpartition(".")
    if not dot:
        return name, ""
    return stem, ext.lower()


def is_program(path: str) -> bool:
    return _split(_base_name(path))[1] in PROGRAM_EXTENSIONS


def is_disguised(path: str) -> bool:
    """Программа, которая выдаёт себя за другой файл. Не программа — всегда False."""
    name = _base_name(path)
    stem, ext = _split(name)
    if ext not in PROGRAM_EXTENSIONS:
        return False
    if any(ch in BIDI_CONTROLS for ch in name):
        return True
    if _SPACES_BEFORE_EXT.search(stem):
        return True
    inner = _split(_TRAILING_FILLER.sub("", stem))[1]
    return inner in CONTENT_EXTENSIONS


def classify(paths: list[str]) -> tuple[list[int], list[int]]:
    """Номера программ и номера маскирующихся (они же среди программ)."""
    programs = [i for i, p in enumerate(paths) if is_program(p)]
    return programs, [i for i in programs if is_disguised(paths[i])]


def mark_from_internet(path: str) -> bool:
    """Пометка «из интернета» (зона 3), как у браузера: поток `Zone.Identifier` у файла.
    True — записана. Файла нет, диск без потоков (FAT32), нет прав — запись в журнал, False."""
    if not os.path.isfile(path):
        log.info("Пометка «из интернета» не записана: файла нет (%s)", path)
        return False
    try:
        with open(path + ":Zone.Identifier", "wb") as f:
            f.write(ZONE_IDENTIFIER.encode("ascii"))
    except OSError as e:
        log.warning("Пометка «из интернета» не записана для %s: %s", path, e)
        return False
    return True
