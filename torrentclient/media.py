"""«Смотреть, пока качается»: какие файлы — видео и какие части файла нужны первыми. Без Qt и
libtorrent."""

from __future__ import annotations

import re

VIDEO_EXTENSIONS = frozenset({"mp4", "mkv", "avi", "mov", "wmv", "m4v", "webm", "mpg", "mpeg",
                              "ts", "flv", "3gp"})
HEAD_BYTES = 10 * 1024 * 1024  # начало, без которого проигрыватель не начнёт
TAIL_BYTES = 2 * 1024 * 1024  # конец: у MP4 там часто оглавление


def is_video(path: str) -> bool:
    name = re.split(r"[\/]", path)[-1]
    stem, dot, ext = name.rpartition(".")
    return bool(dot and stem) and ext.lower() in VIDEO_EXTENSIONS


def largest_video(files) -> int | None:
    """Номер (FileView.index) самого большого видеофайла; нет видео — None."""
    videos = [f for f in files if is_video(f.path)]
    return max(videos, key=lambda f: f.size).index if videos else None


def piece_span(offset: int, size: int, piece_length: int, head: int, tail: int,
               ) -> tuple[list[int], list[int]]:
    """Номера частей торрента, в которых лежат первые `head` и последние `tail` байт файла
    (файл начинается со смещения `offset` и длиной `size`)."""
    def pieces(start: int, length: int) -> list[int]:
        if length <= 0:
            return []
        return list(range(start // piece_length, (start + length - 1) // piece_length + 1))

    h = min(head, size)
    t = min(tail, size)
    return pieces(offset, h), pieces(offset + size - t, t)
