import pytest
from PySide6.QtCore import QItemSelectionModel, Qt
from PySide6.QtWidgets import QLabel

from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui.main_window import MainWindow


@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def window(qtbot, engine, tmp_path):
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings())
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
