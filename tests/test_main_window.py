import os

import pytest
from PySide6.QtCore import QItemSelectionModel, QMimeData, QPointF, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import QDialog, QLabel

from torrentclient.args import AddRequest
from torrentclient.engine import TorrentRemoved
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui import main_window
from torrentclient.ui.add_dialog import AddTorrentDialog
from torrentclient.ui.main_window import MainWindow


@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def window(qtbot, engine, tmp_path):
    w = MainWindow(engine, Storage(tmp_path / "data"),
                   Settings(download_dir=str(tmp_path / "Загрузки")))
    qtbot.addWidget(w)
    # Faster ticks: a state change needs two polls (one posts the update, the next reads it).
    w.timer.setInterval(50)
    yield w
    # Before make_engine shuts the engine down: a later tick would poll a closed session.
    w.timer.stop()


def _tick(qtbot, window):
    with qtbot.waitSignal(window.timer.timeout, timeout=3000):
        pass


def _status_text(window) -> str:
    return " | ".join(label.text() for label in window.statusBar().findChildren(QLabel))


def _select_row(window, row: int) -> None:
    index = window.table.model().index(row, 0)
    window.table.selectionModel().setCurrentIndex(
        index, QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Rows)


def test_main_window_shows_torrent_and_status_bar(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    _tick(qtbot, window)

    assert window.model.rowCount() == 1
    assert window.table.model().rowCount() == 1
    text = _status_text(window)
    assert "↓" in text and "↑" in text
    assert "Входящих подключений нет" in text
    assert "DHT:" in text
    port = next(l for l in window.statusBar().findChildren(QLabel)
                if l.text() == "Входящих подключений нет")
    assert port.toolTip() == ("Скорость может быть ниже. Включите UPnP на роутере или пробросьте "
                              f"порт {engine.listen_port()} вручную.")


def test_status_bar_shows_open_port_and_limits(qtbot, engine, tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "has_incoming", lambda: True)
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(upload_limit_kib=1024))
    qtbot.addWidget(w)
    try:
        assert w.timer.interval() == 1000
        text = _status_text(w)
        assert "Порт открыт" in text
        assert "Входящих подключений нет" not in text
        assert "лимит: нет" in text
        assert "лимит: 1.0 МБ/с" in text
    finally:
        w.timer.stop()


def test_selection_pause_and_resume(qtbot, window, engine, payload, tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    _tick(qtbot, window)
    assert window.selected_tids() == []
    assert not window.act_pause.isEnabled()

    _select_row(window, 0)
    assert window.selected_tids() == [tid]
    assert window.act_pause.isEnabled() and window.act_resume.isEnabled()

    window.act_pause.trigger()
    qtbot.waitUntil(lambda: window.model.data(window.model.index(0, 3)) == "Пауза", timeout=5000)
    # Selection survives the per-second updates.
    assert window.selected_tids() == [tid]

    window.act_resume.trigger()
    qtbot.waitUntil(lambda: window.model.data(window.model.index(0, 3)) != "Пауза", timeout=5000)


def test_details_show_selected_torrent_and_files_toggle_wanted(qtbot, window, engine, payload,
                                                                tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)

    details = window.details
    assert details.hash_label.text() == tid
    assert details.path_label.text() == str(tmp_path / "dl")

    details.setCurrentWidget(details.files_tab)
    leaves = details.file_items()
    assert [item.text(0) for item in leaves] == ["серия 1.bin", "серия 2.bin"]
    assert all(item.checkState(0) == Qt.CheckState.Checked for item in leaves)

    leaves[1].setCheckState(0, Qt.CheckState.Unchecked)
    qtbot.waitUntil(lambda: [f.wanted for f in engine.files(tid)] == [True, False], timeout=3000)
    # The next refresh keeps the user's choice.
    _tick(qtbot, window)
    assert details.file_items()[1].checkState(0) == Qt.CheckState.Unchecked


def test_details_cleared_when_nothing_selected(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    assert window.details.hash_label.text() != ""
    window.table.clearSelection()
    _tick(qtbot, window)
    assert window.details.hash_label.text() == ""


def test_bring_to_front_with_no_requests(qtbot, window):
    window.showMinimized()
    window.activate_and_handle([])
    assert window.isVisible()
    assert not window.isMinimized()


# --- Task 9: adding, removing, context menu, drag-and-drop ---


class Recorder:
    def __init__(self, result=None):
        self.calls = []
        self.result = result

    def __call__(self, *args):
        self.calls.append(args)
        return self.result


@pytest.fixture
def messages(window, monkeypatch):
    """Replaces the modal message boxes with recorders."""
    info, warning = Recorder(), Recorder()
    monkeypatch.setattr(window, "_show_info", info)
    monkeypatch.setattr(window, "_show_warning", warning)
    return info, warning


@pytest.fixture
def dialogs(monkeypatch):
    """Replaces AddTorrentDialog.exec: records each dialog and answers per `dialogs.answer`.

    `answer(dlg)` may change the dialog's widgets and returns the dialog code.
    """
    class Dialogs(list):
        answer = staticmethod(lambda dlg: QDialog.DialogCode.Accepted)

    seen = Dialogs()

    def fake_exec(self):
        seen.append(self)
        return seen.answer(self)

    monkeypatch.setattr(AddTorrentDialog, "exec", fake_exec)
    return seen


def test_add_file_request_uses_dialog_and_remembers_folder(qtbot, window, engine, payload,
                                                           tmp_path, dialogs, messages):
    chosen = tmp_path / "выбранная"

    def answer(dlg):
        dlg.file_items()[1].setCheckState(0, Qt.CheckState.Unchecked)
        dlg.start_check.setChecked(False)
        dlg.dir_edit.setText(str(chosen))
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([AddRequest("file", payload.torrent)])

    assert len(dialogs) == 1
    assert dialogs[0].dir_edit.text() != ""
    [view] = engine.torrents()
    assert view.save_path == str(chosen)
    assert view.state == "paused"
    assert [f.wanted for f in engine.files(view.tid)] == [True, False]
    assert window.selected_tids() == [view.tid]
    assert window._settings.last_save_dir == str(chosen)
    assert Storage(tmp_path / "data").load_settings().last_save_dir == str(chosen)
    assert messages[0].calls == [] and messages[1].calls == []


def test_add_dialog_defaults_to_download_dir_then_last_dir(window, tmp_path, dialogs, messages):
    magnet = "magnet:?xt=urn:btih:" + "cd" * 20
    dialogs.answer = lambda dlg: QDialog.DialogCode.Rejected
    window.handle_requests([AddRequest("magnet", magnet)])
    assert dialogs[0].dir_edit.text() == str(tmp_path / "Загрузки")
    assert dialogs[0].files_tree is None

    window._settings.last_save_dir = str(tmp_path / "последняя")
    window.handle_requests([AddRequest("magnet", magnet)])
    assert len(dialogs) == 2  # a cancelled request can be repeated
    assert dialogs[1].dir_edit.text() == str(tmp_path / "последняя")


def test_requests_open_dialogs_one_after_another(window, engine, payload, dialogs, messages):
    magnet = "magnet:?xt=urn:btih:" + "ef" * 20
    window.handle_requests([AddRequest("file", payload.torrent), AddRequest("magnet", magnet)])
    assert [d.files_tree is None for d in dialogs] == [False, True]
    assert len(engine.torrents()) == 2


def test_already_added_shows_message_once_and_selects_row(window, engine, payload, tmp_path,
                                                          dialogs, messages):
    info, warning = messages
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    req = AddRequest("file", payload.torrent)
    window.handle_requests([req])
    assert info.calls == [("Этот торрент уже есть в списке",)]
    assert window.selected_tids() == [tid]

    # The same request again a moment later (a retried send): no dialog, no message.
    window.table.clearSelection()
    window.handle_requests([req])
    assert len(dialogs) == 1
    assert info.calls == [("Этот торрент уже есть в списке",)]
    assert window.selected_tids() == [tid]
    assert warning.calls == []


def test_duplicate_request_arriving_during_dialog_is_dropped(window, engine, payload, dialogs,
                                                             messages):
    req = AddRequest("file", payload.torrent)

    def answer(dlg):
        if len(dialogs) == 1:
            window.handle_requests([req])  # delivered again while the dialog is open
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([req])
    assert len(dialogs) == 1
    assert len(engine.torrents()) == 1
    assert messages[0].calls == [] and messages[1].calls == []


def test_invalid_torrent_file_shows_error(window, engine, tmp_path, dialogs, messages):
    bad = tmp_path / "плохой.torrent"
    bad.write_bytes(b"not a torrent")
    window.handle_requests([AddRequest("file", str(bad)),
                            AddRequest("file", str(tmp_path / "нет.torrent"))])
    assert dialogs == []
    texts = [c[0] for c in messages[1].calls]
    assert len(texts) == 2
    assert all(t.startswith("Не удалось открыть торрент: ") for t in texts)
    assert engine.torrents() == []


def test_invalid_magnet_shows_error(window, engine, dialogs, messages):
    window.handle_requests([AddRequest("magnet", "magnet:?xt=urn:btih:zzz")])
    [(text,)] = messages[1].calls
    assert text.startswith("Не удалось открыть торрент: ")
    assert engine.torrents() == []


def test_add_file_action_opens_torrent_picker(window, monkeypatch, payload):
    picker = Recorder(([payload.torrent], ""))
    monkeypatch.setattr(main_window.QFileDialog, "getOpenFileNames", picker)
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    assert window.act_add_file.isEnabled()
    window.act_add_file.trigger()
    assert "*.torrent" in picker.calls[0][3]
    assert handled.calls == [([AddRequest("file", payload.torrent)],)]


def test_add_magnet_action_prefills_magnet_from_clipboard(window, monkeypatch):
    magnet = "magnet:?xt=urn:btih:" + "12" * 20
    monkeypatch.setattr(window, "_clipboard_text", lambda: "  " + magnet + "\n")
    prompts = []

    def get_text(parent, title, label, echo, text):
        prompts.append(text)
        return text, True

    monkeypatch.setattr(main_window.QInputDialog, "getText", get_text)
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    window.act_add_magnet.trigger()
    assert prompts == [magnet]
    assert handled.calls == [([AddRequest("magnet", magnet)],)]

    # Anything else in the clipboard is not offered.
    monkeypatch.setattr(window, "_clipboard_text", lambda: "просто текст")
    window.act_add_magnet.trigger()
    assert prompts[-1] == ""


def test_remove_action_and_removed_event_go_to_remove_flow(qtbot, window, engine, payload,
                                                           tmp_path):
    class FlowRecorder:
        def __init__(self):
            self.started, self.events = [], []

        def start(self, tids):
            self.started.append(tids)
            engine.remove(tids)

        def on_event(self, ev):
            self.events.append(ev)

    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    assert not window.act_remove.isEnabled()
    _select_row(window, 0)
    flow = window.remove_flow = FlowRecorder()
    window.act_remove.trigger()
    assert flow.started == [[tid]]
    qtbot.waitUntil(lambda: TorrentRemoved(tid) in flow.events, timeout=5000)


def test_context_menu_items(qtbot, window, engine, payload, tmp_path, monkeypatch):
    menu = window.context_menu()
    texts = [a.text() for a in menu.actions() if not a.isSeparator()]
    assert texts == ["Продолжить", "Пауза", "Удалить…", "Проверить файлы", "Открыть папку"]
    assert not any(a.isEnabled() for a in menu.actions() if not a.isSeparator())

    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    assert all(a.isEnabled() for a in menu.actions() if not a.isSeparator())

    rechecked = Recorder()
    monkeypatch.setattr(engine, "recheck", rechecked)
    window.act_recheck.trigger()
    assert rechecked.calls == [([tid],)]

    opened = Recorder()
    monkeypatch.setattr(main_window.os, "startfile", opened)
    window.act_open_folder.trigger()
    assert opened.calls == [(str(tmp_path / "dl"),)]


def test_open_missing_folder_warns(qtbot, window, engine, payload, tmp_path, monkeypatch,
                                   messages):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)

    def missing(path):
        raise FileNotFoundError(2, "not found", path)

    monkeypatch.setattr(main_window.os, "startfile", missing)
    window.act_open_folder.trigger()
    [(text,)] = messages[1].calls
    assert str(tmp_path / "dl") in text


def _mime(*paths):
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(str(p)) for p in paths])
    return mime


def test_drop_torrent_files_into_window(qtbot, window, monkeypatch, payload, tmp_path):
    other = tmp_path / "readme.txt"
    other.write_text("x")
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)

    mime = _mime(payload.torrent, other)  # the events keep only a pointer: hold a reference
    pos, actions = QPointF(window.rect().center()), Qt.DropAction.CopyAction
    enter = QDragEnterEvent(pos, actions, mime, Qt.MouseButton.LeftButton,
                            Qt.KeyboardModifier.NoModifier)
    window.dragEnterEvent(enter)
    assert enter.isAccepted()
    drop = QDropEvent(pos, actions, mime, Qt.MouseButton.LeftButton,
                      Qt.KeyboardModifier.NoModifier)
    window.dropEvent(drop)
    # Handled after the drop returns: a modal dialog inside it would block Explorer.
    assert handled.calls == []
    qtbot.waitUntil(lambda: len(handled.calls) == 1, timeout=2000)
    [(reqs,)] = handled.calls
    assert [(r.kind, os.path.normcase(r.value)) for r in reqs] == [
        ("file", os.path.normcase(payload.torrent))]


def test_drag_without_torrent_is_ignored(window, tmp_path):
    other = tmp_path / "readme.txt"
    other.write_text("x")
    mime = _mime(other)  # the event keeps only a pointer: hold a reference
    enter = QDragEnterEvent(QPointF(window.rect().center()), Qt.DropAction.CopyAction, mime,
                            Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
    enter.ignore()
    window.dragEnterEvent(enter)
    assert not enter.isAccepted()
    assert window.acceptDrops()


# --- обновления ---

def test_help_menu_has_check_updates_and_about(window):
    menus = {a.text(): a.menu() for a in window.menuBar().actions()}
    assert "Справка" in menus
    actions = [a for a in menus["Справка"].actions() if not a.isSeparator()]
    assert [a.text() for a in actions] == ["Проверить обновления…", "О программе"]
    assert actions == [window.act_check_updates, window.act_about]


def test_check_updates_action_runs_controller_and_is_disabled_while_busy(window, monkeypatch):
    calls = []
    monkeypatch.setattr(window.updates, "check_now", lambda: calls.append(1))
    window.act_check_updates.trigger()
    assert calls == [1]
    assert window.act_check_updates.isEnabled()
    window.updates.busy_changed.emit(True)
    assert not window.act_check_updates.isEnabled()
    window.updates.busy_changed.emit(False)
    assert window.act_check_updates.isEnabled()


def test_about_shows_version_and_source(window, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    from torrentclient import __version__
    shown = []
    monkeypatch.setattr(QMessageBox, "about", staticmethod(lambda *a: shown.append(a)))
    window.act_about.trigger()
    [(parent, title, text)] = shown
    assert parent is window
    assert f"TorrentClient {__version__}" in text
    assert "Исходный код: https://github.com/Fazilbek-dev/TorrentClient" in text


def test_update_controller_uses_window_settings(window, engine, monkeypatch):
    from dataclasses import replace
    saved = []
    monkeypatch.setattr(window._storage, "save_settings", saved.append)
    monkeypatch.setattr(engine, "apply_settings", lambda s: None)
    assert window.updates._get_settings() is window._settings
    new = replace(window._settings, skipped_version="0.2.0")
    window.updates._save_settings(new)
    assert window._settings is new and saved == [new]
    # Автопроверка включена в __init__: часовой таймер идёт.
    assert window.updates._timer.isActive()
