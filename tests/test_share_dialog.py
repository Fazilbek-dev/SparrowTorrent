"""Окно «Поделиться»: создание в фоне, ссылка, состояние доступа, режим прокси."""

import os
import threading
from pathlib import Path

from PySide6.QtGui import QGuiApplication

from torrentclient.ui import share_dialog
from torrentclient.ui.share_dialog import ShareDialog


def _folder(tmp_path) -> Path:
    folder = tmp_path / "Семья 2026"
    folder.mkdir()
    (folder / "фото.jpg").write_bytes(os.urandom(100 * 1024))
    return folder


def _dialog(qtbot, engine, tmp_path, addresses=("192.168.1.5",), hide_mode="off"):
    folder = _folder(tmp_path)
    d = ShareDialog(engine, None, addresses=lambda: list(addresses), hide_mode=hide_mode,
                    pick_folder=lambda parent: str(folder), pick_file=lambda parent: "")
    qtbot.addWidget(d)
    return d, folder


def test_create_and_copy_link(qtbot, make_engine, tmp_path):
    engine = make_engine()
    engine.external_address = "203.0.113.7"
    engine.port_mapped = True
    d, folder = _dialog(qtbot, engine, tmp_path, addresses=("203.0.113.7", "192.168.1.5"))
    d.folder_button.click()
    assert folder.name in d.path_label.text()
    d.create_button.click()
    qtbot.waitUntil(lambda: d.tid is not None, timeout=10000)
    link = d.link_edit.text()
    assert "x.sparrow=private" in link and "x.pe=203.0.113.7:" in link
    d.copy_button.click()
    assert QGuiApplication.clipboard().text() == link
    assert "203.0.113.7" in d.status_label.text()
    assert engine.is_own_share(d.tid)


def test_unknown_external_address_hint(qtbot, make_engine, tmp_path):
    engine = make_engine()
    d, _ = _dialog(qtbot, engine, tmp_path)
    d.folder_button.click()
    d.create_button.click()
    qtbot.waitUntil(lambda: d.tid is not None, timeout=10000)
    assert "домашней сети" in d.status_label.text()
    assert d.copy_button.isEnabled()


def test_cancel_adds_nothing(qtbot, make_engine, tmp_path, monkeypatch):
    engine = make_engine()
    started = threading.Event()

    def slow(path, progress=None, cancelled=None):
        started.set()
        while not cancelled():
            threading.Event().wait(0.01)
        raise share_dialog.ShareCancelled()

    monkeypatch.setattr(share_dialog, "make_share_torrent", slow)
    d, _ = _dialog(qtbot, engine, tmp_path)
    d.folder_button.click()
    d.create_button.click()
    assert started.wait(5)
    d.cancel_button.click()
    qtbot.waitUntil(lambda: d.create_button.isEnabled(), timeout=5000)
    assert engine.torrents() == [] and d.tid is None


def test_proxy_mode_cannot_share(qtbot, make_engine, tmp_path):
    engine = make_engine()
    d, _ = _dialog(qtbot, engine, tmp_path, hide_mode="proxy")
    d.folder_button.click()
    assert not d.create_button.isEnabled()
    assert "прокси" in d.status_label.text().lower()
