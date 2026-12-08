"""Запуск: папка данных (перенос в основной копии) и ассоциации — без окон."""

import logging
import sys
import winreg

import pytest

from torrentclient import __main__ as main_mod
from torrentclient import storage as storage_mod
from torrentclient import winshell
from torrentclient.__main__ import (
    open_primary_storage,
    read_settings,
    repair_file_associations,
    report_data_migration,
)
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


# --- Ассоциации после переименования exe: чинит основная копия собранной программы ---

TEST_ROOT = r"Software\TorrentClientTest"
TEST_CLASSES = TEST_ROOT + r"\Classes"
OLD_CMD = r'"C:\Apps\TorrentClient\TorrentClient.exe" "%1"'


@pytest.fixture
def classes():
    from test_winshell import _delete_tree
    _delete_tree(winreg.HKEY_CURRENT_USER, TEST_ROOT)
    try:
        yield TEST_CLASSES
    finally:
        _delete_tree(winreg.HKEY_CURRENT_USER, TEST_ROOT)


def test_frozen_primary_repairs_old_association(classes, tmp_path, monkeypatch):
    exe = tmp_path / "SparrowTorrent.exe"
    exe.write_bytes(b"")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    winshell.register_associations(OLD_CMD, classes)
    repair_file_associations(classes)
    assert winshell.registered_command(classes) == f'"{exe}" "%1"'


def test_source_run_leaves_associations_alone(classes, monkeypatch):
    monkeypatch.delattr(sys, "frozen", raising=False)
    winshell.register_associations(OLD_CMD, classes)
    repair_file_associations(classes)
    assert winshell.registered_command(classes) == OLD_CMD


def test_repair_error_is_logged_not_raised(monkeypatch, caplog):
    def broken(command, classes_key):
        raise PermissionError(5, "denied")

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(main_mod, "repair_associations", broken)
    with caplog.at_level(logging.WARNING, logger="torrentclient"):
        repair_file_associations(TEST_CLASSES)
    assert any("denied" in r.getMessage() for r in caplog.records)


def test_both_folders_warning_reaches_log(tmp_path, monkeypatch, caplog):
    """Есть и новая, и прежняя папка: берётся новая, а в журнал (он настраивается после выбора
    папки) — предупреждение с путём прежней."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    old = _old_data(tmp_path)
    (tmp_path / "SparrowTorrent").mkdir()
    storage = open_primary_storage()
    caplog.clear()  # записанное до журнала в него не попадает — важна только запись отчёта
    with caplog.at_level(logging.WARNING, logger="torrentclient"):
        report_data_migration()
    assert storage.root == tmp_path / "SparrowTorrent"
    assert old.is_dir()
    assert any(str(old) in r.getMessage() for r in caplog.records)


def test_successful_migration_is_logged(tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    _old_data(tmp_path)
    open_primary_storage()
    caplog.clear()
    with caplog.at_level(logging.INFO, logger="torrentclient"):
        report_data_migration()
    assert any("SparrowTorrent" in r.getMessage() for r in caplog.records)
