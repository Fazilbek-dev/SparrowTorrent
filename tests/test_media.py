"""Видеофайлы и части файла для «Смотреть, пока качается» (без libtorrent)."""

import pytest

from torrentclient.engine import FileView
from torrentclient.media import is_video, largest_video, piece_span


@pytest.mark.parametrize("name,video", [("a.mkv", True), ("b/A.MKV", True), ("c.mp4", True),
                                        ("d.webm", True), ("e.exe", False), ("f.mp3", False),
                                        ("mkv", False)])
def test_is_video(name, video):
    assert is_video(name) is video


def test_largest_video():
    files = [FileView(0, "a.mkv", 100, 0, 4), FileView(1, "b.mp4", 300, 0, 4),
             FileView(2, "c.iso", 900, 0, 4)]
    assert largest_video(files) == 1
    assert largest_video([FileView(0, "a.txt", 5, 0, 4)]) is None


def test_piece_span_simple():
    # Файл с 0, 100 байт, части по 16: начало 32 байта → части 0–1, конец 16 (84–99) → 5–6.
    head, tail = piece_span(offset=0, size=100, piece_length=16, head=32, tail=16)
    assert head == [0, 1] and tail == [5, 6]


def test_piece_span_small_file_overlaps():
    head, tail = piece_span(offset=40, size=10, piece_length=16, head=32, tail=16)
    assert head == [2, 3] and tail == [2, 3]


def test_piece_span_offset():
    head, tail = piece_span(offset=1000, size=5000, piece_length=1024, head=2048, tail=1024)
    assert head == [0, 1, 2] and tail == [4, 5]
