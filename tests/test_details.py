"""Панель выбранного торрента: «Файлы» (галочки и приоритеты файлов) и «Подробнее» (где лежит,
когда добавлен, сколько отдано, блок «Для опытных»)."""
from dataclasses import replace
from datetime import datetime

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTreeWidgetItem

from conftest import make_payload, wait_until
from torrentclient.ui.details import DetailsPanel, priority_level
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
    assert panel.currentWidget() is panel.files_page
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


@pytest.mark.parametrize("raw, level", [(0, 0), (1, 1), (2, 1), (3, 1), (4, 4), (5, 7),
                                        (6, 7), (7, 7)])
def test_priority_level_maps_any_value_to_known_level(raw, level):
    assert priority_level(raw) == level


def test_unknown_engine_priorities_shown_as_nearest_level(panel, engine, tid, monkeypatch):
    # Файл продолжения от другой программы может хранить 2 или 6 — показать, не упасть.
    real = engine.files
    monkeypatch.setattr(engine, "files", lambda t: [
        replace(f, priority=p) for f, p in zip(real(t), (2, 6))])
    _show(panel, engine, tid)
    leaves = panel.file_items()
    assert [item.text(3) for item in leaves] == ["Низкий", "Высокий"]
    assert all(item.checkState(0) == Qt.CheckState.Checked for item in leaves)
    assert _folder(panel).text(3) == "Разный"
    assert [a.isChecked() for a in panel.priority_menu(leaves[0]).actions()] == [
        False, False, True, False]
    # Пока пользователь ничего не менял, в движок уходят исходные значения.
    assert panel.files_tab.priorities() == [2, 6]


def test_unchanged_files_skip_per_file_refresh(panel, engine, tid, monkeypatch):
    files = engine.files(tid)
    monkeypatch.setattr(engine, "files", lambda t: list(files))
    tree = panel.files_tab
    shown = []
    real_show = tree._show_file
    monkeypatch.setattr(tree, "_show_file", lambda i: (shown.append(i), real_show(i)))
    _show(panel, engine, tid)
    assert shown == [0, 1]
    shown.clear()
    panel.refresh()
    assert shown == []
    files[1] = replace(files[1], progress=0.5)
    panel.refresh()
    assert shown == [0, 1]
    assert panel.file_items()[1].text(2) == f"50{NBSP}%"
    shown.clear()
    files[0] = replace(files[0], priority=7)
    panel.refresh()
    assert shown == [0, 1] and panel.file_items()[0].text(3) == "Высокий"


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



# --- программы в торренте: значки и «запертые» (маскирующиеся) файлы ---

def _program_tree(qtbot):
    from torrentclient.engine import FileView
    from torrentclient.ui.details import FileTree
    tree = FileTree()
    qtbot.addWidget(tree)
    tree.set_files([FileView(0, "d/a.mkv", 10, 0.0, 0),
                    FileView(1, "d/фильм.mp4.exe", 10, 0.0, 0),
                    FileView(2, "d/setup.exe", 10, 0.0, 0)])
    tree.set_marks([1, 2], [1])
    return tree, tree.topLevelItem(0)


def test_folder_check_skips_locked(qtbot):
    tree, folder = _program_tree(qtbot)
    assert tree.locked() == {1}
    folder.setCheckState(0, Qt.CheckState.Checked)
    assert tree.priorities() == [4, 0, 4]
    assert folder.checkState(0) == Qt.CheckState.PartiallyChecked
    folder.setCheckState(0, Qt.CheckState.Unchecked)
    assert tree.priorities() == [0, 0, 0]


def test_folder_priority_menu_skips_locked(qtbot):
    tree, folder = _program_tree(qtbot)
    tree.set_folder_priority(folder, 7)
    assert tree.priorities() == [7, 0, 7]
    tree.set_folder_priority(folder, 0)
    assert tree.priorities() == [0, 0, 0]


def test_locked_file_can_be_ticked_by_hand(qtbot):
    tree, folder = _program_tree(qtbot)
    tree.file_items()[1].setCheckState(0, Qt.CheckState.Checked)
    assert tree.priorities() == [0, 4, 0]
    tree.set_file_priority(1, 7)
    assert tree.priorities() == [0, 7, 0]


def test_folder_check_all_files_when_nothing_locked(qtbot):
    from torrentclient.engine import FileView
    from torrentclient.ui.details import FileTree
    tree = FileTree()
    qtbot.addWidget(tree)
    tree.set_files([FileView(0, "d/a.mkv", 10, 0.0, 0), FileView(1, "d/b.mkv", 10, 0.0, 0)])
    folder = tree.topLevelItem(0)
    folder.setCheckState(0, Qt.CheckState.Checked)
    assert tree.priorities() == [4, 4]
    assert folder.checkState(0) == Qt.CheckState.Checked
    tree.file_items()[0].setCheckState(0, Qt.CheckState.Unchecked)
    assert folder.checkState(0) == Qt.CheckState.PartiallyChecked


def test_marks_set_tooltip_and_icon(qtbot):
    tree, _folder_item = _program_tree(qtbot)
    plain, fake, program = tree.file_items()
    assert plain.icon(0).isNull() and not plain.toolTip(0)
    assert not program.icon(0).isNull() and program.toolTip(0)
    assert not fake.icon(0).isNull() and fake.toolTip(0) != program.toolTip(0)


def test_marks_cleared_with_files(qtbot):
    tree, _folder_item = _program_tree(qtbot)
    tree.clear_files()
    assert tree.locked() == set()


def test_files_tab_bar_for_skipped(qtbot, panel, engine, tmp_path, monkeypatch):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    exe = next(f.index for f in engine.files(tid) if f.path.endswith("codec.exe"))
    prios = [0 if i == exe else 4 for i in range(2)]
    engine.set_file_priorities(tid, prios)
    engine._meta[tid] = {"skipped_programs": [exe]}
    _show(panel, engine, tid)
    bar = panel.programs_bar
    assert not bar.isHidden() and not bar.download_button.isHidden()
    assert "codec.exe" in bar.programs_label.text()
    calls = []
    monkeypatch.setattr(engine, "download_programs", calls.append)
    bar.download_button.click()
    assert calls == [tid]


def test_files_tab_no_bar_for_manual_untick(qtbot, panel, engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    exe = next(f.index for f in engine.files(tid) if f.path.endswith("codec.exe"))
    engine.set_file_priorities(tid, [0 if i == exe else 4 for i in range(2)])
    _show(panel, engine, tid)
    assert panel.programs_bar.isHidden()
    # Значок программы есть и без полосы.
    assert not panel.files_tab.file_items()[exe].icon(0).isNull()


def test_files_tab_disguised_bar_without_button(qtbot, panel, engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mp4.exe", "a.mkv"))
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    fake = next(f.index for f in engine.files(tid) if f.path.endswith(".exe"))
    engine.set_file_priorities(tid, [0 if i == fake else 4 for i in range(2)])
    engine._meta[tid] = {"skipped_programs": [fake]}
    _show(panel, engine, tid)
    bar = panel.programs_bar
    assert not bar.isHidden() and bar.download_button.isHidden()
    assert bar.property("role") == "notice-bad"
    assert panel.files_tab.locked() == {fake}


def test_files_tab_video_menu_starts_stream(qtbot, panel, engine, tmp_path):
    payload = make_payload(tmp_path / "v", file_names=("film.mkv", "notes.txt"))
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    video = next(f.index for f in engine.files(tid) if f.path.endswith("film.mkv"))
    _show(panel, engine, tid)
    item = panel.files_tab.file_items()[video]
    menu = panel.file_menu(item)
    assert [a.text() for a in menu.actions()] == ["Смотреть, пока качается"]
    menu.actions()[0].trigger()
    assert engine.stream_file(tid) == video
    other = panel.files_tab.file_items()[1 - video]
    assert panel.file_menu(other) is None
