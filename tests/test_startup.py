"""Запуск: папка данных (перенос в основной копии) и ассоциации — без окон."""

import logging

from torrentclient import storage as storage_mod
from torrentclient.__main__ import open_primary_storage, read_settings, report_data_migration
from torrentclient.storage import Storage


def _old_data(appdata):
    old = appdata / "TorrentClient"
    st = Storage(old)
    st.save_resume("ab" * 20, b"resume")
    (old / "settings.json").write_text('{"theme": "dark"}', encoding="utf-8")
    return old


def test_second_copy_reads_old_folder_and_moves_nothing(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    old = _old_data(tmp_path)
    assert read_settings().theme == "dark"
    assert old.is_dir() and not (tmp_path / "SparrowTorrent").exists()


def test_primary_moves_old_folder(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    old = _old_data(tmp_path)
    storage = open_primary_storage()
    assert storage.root == tmp_path / "SparrowTorrent"
    assert not old.exists()
    assert storage.load_all_resume() == [("ab" * 20, b"resume")]
    assert storage.load_settings().theme == "dark"


def test_primary_stays_in_locked_old_folder_and_logs_why(tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    old = _old_data(tmp_path)

    def locked(src, dst):
        raise PermissionError(32, "busy", str(src))

    monkeypatch.setattr(storage_mod.os, "rename", locked)
    with caplog.at_level(logging.WARNING, logger="torrentclient"):
        storage = open_primary_storage()
        report_data_migration()
    assert storage.root == old
    assert storage.load_all_resume() == [("ab" * 20, b"resume")]
    assert any("busy" in r.getMessage() for r in caplog.records)
