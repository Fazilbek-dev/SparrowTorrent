"""Правило «программа / маскируется» и пометка «из интернета» (Mark of the Web)."""

import logging
from pathlib import Path

import pytest

from torrentclient.safety import classify, is_disguised, is_program, mark_from_internet


@pytest.mark.parametrize("name", ["setup.exe", "SETUP.EXE", "a/b/run.bat", "a\\b\\x.lnk",
                                  "setup.exe.", "setup.exe ", "tool.JaR", "script.ps1"])
def test_programs(name):
    assert is_program(name)


@pytest.mark.parametrize("name", ["film.mp4", "readme.txt", "game.zip", "exe", "file.exe.mp4",
                                  "", "folder.exe/film.mkv"])
def test_not_programs(name):
    assert not is_program(name)


@pytest.mark.parametrize("name", ["фильм.mp4.exe", "отчёт.PDF.scr", "фото.jpg      .lnk",
                                  "film.mkv_.exe", "фильм‮4pm.exe", "clip   .exe",
                                  "a/b/фильм.MP4.Exe", "x⁦y.bat"])
def test_disguised(name):
    assert is_disguised(name)


@pytest.mark.parametrize("name", ["setup.exe", "my.app.exe", "film.mp4", "v1.2.exe",
                                  "фильм‮4pm.mkv", "two  spaces.exe"])
def test_not_disguised(name):
    assert not is_disguised(name)


def test_classify():
    assert classify(["a/film.mkv", "a/codec.exe", "a/film.mp4.exe"]) == ([1, 2], [2])


def test_mark_from_internet_writes_stream(tmp_path):
    f = tmp_path / "a.exe"
    f.write_bytes(b"x")
    assert mark_from_internet(str(f))
    assert Path(str(f) + ":Zone.Identifier").read_bytes() == b"[ZoneTransfer]\r\nZoneId=3\r\n"
    assert f.read_bytes() == b"x"


def test_mark_twice_is_harmless(tmp_path):
    f = tmp_path / "a.mkv"
    f.write_bytes(b"x")
    assert mark_from_internet(str(f)) and mark_from_internet(str(f))
    assert Path(str(f) + ":Zone.Identifier").read_bytes() == b"[ZoneTransfer]\r\nZoneId=3\r\n"


def test_mark_missing_file_is_logged_not_created(tmp_path, caplog):
    missing = tmp_path / "missing.exe"
    with caplog.at_level(logging.INFO, logger="torrentclient"):
        assert not mark_from_internet(str(missing))
    assert not missing.exists()
    assert caplog.records


def test_mark_write_error_is_logged(tmp_path, monkeypatch, caplog):
    f = tmp_path / "a.exe"
    f.write_bytes(b"x")

    def refuse(*args, **kwargs):
        raise OSError(1, "no streams on this drive")

    monkeypatch.setattr("builtins.open", refuse)
    with caplog.at_level(logging.INFO, logger="torrentclient"):
        assert not mark_from_internet(str(f))
    assert any("no streams" in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize("name", [".exe", ".LNK", "a/.bat"])
def test_bare_extension_is_program(name):
    # Windows запускает и файл, у которого есть только расширение.
    assert is_program(name)


@pytest.mark.parametrize("name", ["film.mp4   .exe", "film.mp4　.exe",
                                  "film.mkv .exe", "clip   .scr"])
def test_disguise_with_non_ascii_spaces(name):
    assert is_disguised(name)
