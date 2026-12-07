"""Панель выбранного торрента: «Файлы» (галочки и приоритеты файлов) и «Подробнее» (где лежит,
когда добавлен, сколько отдано, блок «Для опытных»)."""
from datetime import datetime

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTreeWidgetItem

from conftest import make_payload, wait_until
from torrentclient.ui.details import DetailsPanel
from torrentclient.ui.formatting import NBSP

TRACKER = "http://127.0.0.1:1/announce"


@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def opened():
    return []


@pytest.fixture
def panel(qtbot, engine, opened):
    p = DetailsPanel(engine, open_folder=opened.append)
    qtbot.addWidget(p)
    return p


def _add(engine, torrent: str, folder) -> str:
    tid = engine.add_torrent_file(torrent, str(folder), start=False)
    wait_until(lambda: any(v.tid == tid for v in engine.torrents()), engine)
    return tid


def _view(engine, tid):
    return next(v for v in engine.torrents() if v.tid == tid)


@pytest.fixture
def tid(engine, payload, tmp_path):
    return _add(engine, payload.torrent, tmp_path / "dl")


def _show(panel, engine, tid, tab=None):
    if tab is not None:
        panel.setCurrentWidget(tab)
    panel.set_torrent(_view(engine, tid))


def _prios(engine, tid) -> list[int]:
    return [f.priority for f in engine.files(tid)]


def _wait_prios(qtbot, engine, tid, expected: list[int]) -> None:
    qtbot.waitUntil(lambda: _prios(engine, tid) == expected, timeout=3000)


def _folder(panel) -> QTreeWidgetItem:
    return panel.files_tab.topLevelItem(0)


# --- «Файлы» ---

def test_tabs_files_first_then_details(panel):
    assert [panel.tabText(i) for i in range(panel.count())] == ["Файлы", "Подробнее"]
    assert panel.currentWidget() is panel.files_tab
    assert [panel.files_tab.headerItem().text(c) for c in range(4)] == [
        "Имя", "Размер", "Готово", "Приоритет"]


def test_files_tree_shows_files_with_checks_progress_and_priority(panel, engine, tid):
    _show(panel, engine, tid)
    leaves = panel.file_items()
    assert [item.text(0) for item in leaves] == ["серия 1.bin", "серия 2.bin"]
    assert all(item.checkState(0) == Qt.CheckState.Checked for item in leaves)
    assert [item.text(1) for item in leaves] == [f"300{NBSP}КБ", f"200{NBSP}КБ"]
    assert [item.text(2) for item in leaves] == [f"0{NBSP}%", f"0{NBSP}%"]
    assert [item.text(3) for item in leaves] == ["Обычный", "Обычный"]
    assert _folder(panel).text(0) == "Сериал S01"
    assert _folder(panel).text(3) == "Обычный"


def test_set_file_priority_sends_to_engine(qtbot, panel, engine, tid):
    _show(panel, engine, tid)
    panel.set_file_priority(0, 7)
    _wait_prios(qtbot, engine, tid, [7, 4])
    assert panel.file_items()[0].text(3) == "Высокий"
    # Следующее обновление выбор не сбрасывает.
    panel.refresh()
    assert panel.file_items()[0].text(3) == "Высокий"


def test_uncheck_gives_skip_and_recheck_gives_normal(qtbot, panel, engine, tid):
    _show(panel, engine, tid)
    panel.set_file_priority(1, 7)
    _wait_prios(qtbot, engine, tid, [4, 7])

    item = panel.file_items()[1]
    item.setCheckState(0, Qt.CheckState.Unchecked)
    _wait_prios(qtbot, engine, tid, [4, 0])
    assert item.text(3) == "Не скачивать"
    panel.refresh()
    assert panel.file_items()[1].checkState(0) == Qt.CheckState.Unchecked

    item.setCheckState(0, Qt.CheckState.Checked)
    _wait_prios(qtbot, engine, tid, [4, 4])
    assert item.text(3) == "Обычный"


def test_skip_priority_unchecks_file(qtbot, panel, engine, tid):
    _show(panel, engine, tid)
    panel.set_file_priority(0, 0)
    _wait_prios(qtbot, engine, tid, [0, 4])
    assert panel.file_items()[0].checkState(0) == Qt.CheckState.Unchecked
    assert _folder(panel).checkState(0) == Qt.CheckState.PartiallyChecked


def test_folder_priority_applies_to_all_files(qtbot, panel, engine, tid):
    _show(panel, engine, tid)
    folder = _folder(panel)
    panel.set_folder_priority(folder, 1)
    _wait_prios(qtbot, engine, tid, [1, 1])
    assert folder.text(3) == "Низкий"

    panel.set_file_priority(0, 7)
    _wait_prios(qtbot, engine, tid, [7, 1])
    assert folder.text(3) == "Разный"

    # Галочка у папки снимает все файлы одной пачкой.
    sent = []
    real = engine.set_file_priorities
    engine.set_file_priorities = lambda t, p: (sent.append(list(p)), real(t, p))
    folder.setCheckState(0, Qt.CheckState.Unchecked)
    _wait_prios(qtbot, engine, tid, [0, 0])
    assert sent == [[0, 0]]
    assert folder.text(3) == "Не скачивать"


def test_priority_menu_lists_four_choices_and_applies(qtbot, panel, engine, tid):
    _show(panel, engine, tid)
    item = panel.file_items()[0]
    menu = panel.priority_menu(item)
    actions = menu.actions()
    assert [a.text() for a in actions] == ["Высокий", "Обычный", "Низкий", "Не скачивать"]
    assert [a.isChecked() for a in actions] == [False, True, False, False]
    actions[3].trigger()
    _wait_prios(qtbot, engine, tid, [0, 4])
    assert item.checkState(0) == Qt.CheckState.Unchecked

    # У папки с разными приоритетами отмеченного пункта нет; выбор — всем файлам.
    menu = panel.priority_menu(_folder(panel))
    assert not any(a.isChecked() for a in menu.actions())
    menu.actions()[0].trigger()
    _wait_prios(qtbot, engine, tid, [7, 7])


def test_other_torrent_rebuilds_tree(panel, engine, tid, tmp_path):
    other = make_payload(tmp_path / "b", "Второй")
    other_tid = _add(engine, other.torrent, tmp_path / "dl2")
    _show(panel, engine, tid)
    _show(panel, engine, other_tid)
    assert _folder(panel).text(0) == "Второй"
    panel.set_torrent(None)
    assert panel.file_items() == [] and panel.files_tab.topLevelItemCount() == 0


# --- «Подробнее» ---

def test_details_tab_texts(panel, engine, tid, tmp_path):
    _show(panel, engine, tid, panel.details_tab)
    view = _view(engine, tid)
    assert panel.location_title.text() == "Где лежит"
    assert panel.path_label.full_text() == engine.content_path(tid)
    assert panel.path_label.full_text() == str(tmp_path / "dl" / "Сериал S01")
    stamp = datetime.fromtimestamp(view.added).strftime("%d.%m.%Y %H:%M")
    assert panel.added_line.text() == f"Добавлен: {stamp}"
    assert panel.ratio_line.text() == "Отдано: 0,00× от скачанного"
    assert panel.ratio_hint.text() == "Важно только на закрытых трекерах"
    assert panel.people_line.text() == "Подключено 0 человек"
    assert panel.open_folder_button.text() == "Открыть папку"


def test_open_folder_button_uses_callback(qtbot, panel, engine, tid, opened):
    _show(panel, engine, tid, panel.details_tab)
    qtbot.mouseClick(panel.open_folder_button, Qt.MouseButton.LeftButton)
    assert opened == [tid]


def test_advanced_block_collapsed_by_default(panel, engine, tid):
    _show(panel, engine, tid, panel.details_tab)
    assert panel.advanced_button.text() == "Для опытных"
    assert not panel.advanced_button.isChecked()
    assert not panel.advanced_box.isVisibleTo(panel)


def test_advanced_block_shows_hash_trackers_and_people(qtbot, panel, engine, tmp_path,
                                                       monkeypatch):
    payload = make_payload(tmp_path / "t", trackers=(TRACKER,))
    tid = _add(engine, payload.torrent, tmp_path / "dl")
    _show(panel, engine, tid, panel.details_tab)
    panel.advanced_button.click()
    assert panel.advanced_box.isVisibleTo(panel)
    assert panel.hash_label.text() == tid
    trackers, people = panel.trackers_table, panel.peers_table
    assert [trackers.horizontalHeaderItem(c).text() for c in range(2)] == ["Адрес", "Состояние"]
    assert [people.horizontalHeaderItem(c).text() for c in range(5)] == [
        "Адрес", "Программа", "↓", "↑", "Есть у них"]
    assert trackers.rowCount() == 1 and trackers.item(0, 0).text() == TRACKER

    copied = []
    monkeypatch.setattr(panel, "set_clipboard_text", copied.append)
    assert panel.copy_hash_button.text() == "Скопировать"
    qtbot.mouseClick(panel.copy_hash_button, Qt.MouseButton.LeftButton)
    assert copied == [tid]


def test_only_visible_tab_and_open_block_are_refreshed(panel, engine, tid, monkeypatch):
    calls = []
    for name in ("files", "trackers", "peers", "content_path"):
        real = getattr(engine, name)
        monkeypatch.setattr(engine, name,
                            lambda t, real=real, name=name: (calls.append(name), real(t))[1])
    _show(panel, engine, tid)
    assert set(calls) == {"files"}

    calls.clear()
    _show(panel, engine, tid, panel.details_tab)
    assert "files" not in calls and "trackers" not in calls and "peers" not in calls

    calls.clear()
    panel.advanced_button.click()
    panel.refresh()
    assert "trackers" in calls and "peers" in calls and "files" not in calls


def test_nothing_selected_clears_details(panel, engine, tid):
    _show(panel, engine, tid, panel.details_tab)
    panel.advanced_button.click()
    assert panel.hash_label.text() == tid
    panel.set_torrent(None)
    assert panel.path_label.full_text() == ""
    assert panel.hash_label.text() == ""
    assert not panel.open_folder_button.isEnabled()

