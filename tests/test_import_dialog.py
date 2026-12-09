"""Окно «Перенести из другой программы» (0.6.2). Без показа окон."""

from PySide6.QtCore import Qt

from torrentclient.importers import Found, ImportEntry
from torrentclient.ui.formatting import format_size
from torrentclient.ui.import_dialog import ImportDialog

SIZE = 5 * 1024 ** 3


def _e(tid, name, program="qbittorrent", **kw):
    values = dict(program=program, tid=tid, name=name, size=SIZE, save_path="D:\\Загрузки",
                  state="seeding")
    values.update(kw)
    return ImportEntry(**values)


def _found():
    return [Found("qbittorrent", [
        _e("a" * 40, "Ubuntu"),
        _e("b" * 40, "Сериал", state="paused"),
        _e("c" * 40, "Фильм"),
        _e("d" * 40, "Старый архив", files_missing=True),
        _e("", "x.fastresume", broken=True, size=0, save_path=""),
    ])]


def _dialog(qtbot, found=None, present=frozenset({"c" * 40}), running=lambda p: False,
            refresh=None):
    found = _found() if found is None else found
    dlg = ImportDialog(found, set(present), running,
                       refresh or (lambda receiver, done: done(found)), None)
    qtbot.addWidget(dlg)
    return dlg


def _checked(item):
    return item.checkState(0) == Qt.CheckState.Checked


def _enabled(item):
    return bool(item.flags() & Qt.ItemFlag.ItemIsEnabled)


def test_rows_and_default_checks(qtbot):
    dlg = _dialog(qtbot)
    ubuntu = dlg.items[("qbittorrent", "a" * 40)]
    assert (ubuntu.text(0), ubuntu.text(1), ubuntu.text(2), ubuntu.text(3)) == (
        "Ubuntu", format_size(SIZE), "D:\\Загрузки", "раздаётся")
    assert _checked(ubuntu) and _enabled(ubuntu)
    assert dlg.items[("qbittorrent", "b" * 40)].text(3) == "на паузе"
    present = dlg.items[("qbittorrent", "c" * 40)]
    assert not _checked(present) and not _enabled(present)
    assert present.text(3) == "уже в Sparrow Torrent"
    missing = dlg.items[("qbittorrent", "d" * 40)]
    assert not _checked(missing) and _enabled(missing)
    assert missing.text(3) == "файлы не найдены"
    broken = dlg.items[("qbittorrent", "x.fastresume")]
    assert not _checked(broken) and not _enabled(broken)
    assert broken.text(3) == "не читается"
    assert dlg.import_button.text() == "Перенести (2)"
    assert dlg.import_button.isEnabled()
    assert [e.name for e in dlg.chosen()] == ["Ubuntu", "Сериал"]


def test_checking_missing_files_counts(qtbot):
    dlg = _dialog(qtbot)
    dlg.items[("qbittorrent", "d" * 40)].setCheckState(0, Qt.CheckState.Checked)
    assert dlg.import_button.text() == "Перенести (3)"
    assert [e.name for e in dlg.chosen()] == ["Ubuntu", "Сериал", "Старый архив"]
    for key in ("a" * 40, "b" * 40, "d" * 40):
        dlg.items[("qbittorrent", key)].setCheckState(0, Qt.CheckState.Unchecked)
    assert dlg.import_button.text() == "Перенести (0)"
    assert not dlg.import_button.isEnabled()


def test_running_program_blocks_until_checked_again(qtbot):
    state = {"running": True}
    dlg = _dialog(qtbot, running=lambda p: state["running"])
    assert dlg.notice("qbittorrent") == "Закройте qBittorrent, чтобы перенести торренты"
    assert not _enabled(dlg.items[("qbittorrent", "a" * 40)])
    assert dlg.chosen() == []
    assert not dlg.import_button.isEnabled()
    state["running"] = False
    dlg.recheck_button.click()
    assert dlg.notice("qbittorrent") == ""
    assert _enabled(dlg.items[("qbittorrent", "a" * 40)])
    assert dlg.import_button.text() == "Перенести (2)"


def test_recheck_reads_again_in_background(qtbot):
    calls = []

    def refresh(receiver, done):
        calls.append((receiver, done))

    dlg = _dialog(qtbot, refresh=refresh)
    dlg.recheck_button.click()
    [(receiver, done)] = calls
    assert receiver is dlg
    assert not dlg.recheck_button.isEnabled()  # ждёт ответа
    done([Found("utorrent", [_e("e" * 40, "Новый", program="utorrent")])])
    assert dlg.recheck_button.isEnabled()
    assert list(dlg.items) == [("utorrent", "e" * 40)]
    assert dlg.import_button.text() == "Перенести (1)"


def test_answer_after_dialog_is_gone_is_ignored(qtbot):
    """Окно закрыли, пока шёл поиск: ответ не трогает удалённые виджеты."""
    import threading
    from PySide6.QtWidgets import QApplication
    from torrentclient.ui.background import run_in_background
    gate = threading.Event()
    answered = []

    def slow():
        gate.wait(5)
        return []

    def refresh(receiver, done):
        run_in_background(slow, receiver, lambda found: (answered.append(1), done(found)))

    dlg = ImportDialog(_found(), set(), lambda p: False, refresh, None)
    dlg.recheck_button.click()
    dlg.deleteLater()
    QApplication.sendPostedEvents(None, 0)  # DeferredDelete
    qtbot.wait(50)
    gate.set()
    qtbot.wait(300)
    assert answered == []


def test_sqlite_notice(qtbot):
    dlg = _dialog(qtbot, found=[Found("qbittorrent", [], "sqlite")])
    assert dlg.notice("qbittorrent") == (
        "Эта версия qBittorrent хранит торренты в базе — Sparrow Torrent её пока не читает")
    assert not dlg.import_button.isEnabled()


def test_nothing_found(qtbot):
    dlg = _dialog(qtbot, found=[])
    assert dlg.empty_label.text() == "Не нашёл qBittorrent, uTorrent или BitTorrent на этом компьютере"
    assert not dlg.empty_label.isHidden()
    assert not dlg.import_button.isEnabled()


def test_several_programs(qtbot):
    found = _found() + [Found("utorrent", [_e("e" * 40, "Музыка", program="utorrent")])]
    dlg = _dialog(qtbot, found=found)
    assert dlg.import_button.text() == "Перенести (3)"
    assert [e.program for e in dlg.chosen()] == ["qbittorrent", "qbittorrent", "utorrent"]


def test_recheck_keeps_person_ticks_and_locks_list(qtbot):
    pending = []
    dlg = _dialog(qtbot, refresh=lambda receiver, done: pending.append(done))
    dlg.items[("qbittorrent", "d" * 40)].setCheckState(0, Qt.CheckState.Checked)  # «не найдены»
    dlg.items[("qbittorrent", "a" * 40)].setCheckState(0, Qt.CheckState.Unchecked)
    dlg.recheck_button.click()
    assert not dlg.tree.isEnabled() and not dlg.import_button.isEnabled()
    pending[0](_found())
    assert dlg.tree.isEnabled()
    assert _checked(dlg.items[("qbittorrent", "d" * 40)])
    assert not _checked(dlg.items[("qbittorrent", "a" * 40)])
    assert _checked(dlg.items[("qbittorrent", "b" * 40)])
    assert [e.name for e in dlg.chosen()] == ["Сериал", "Старый архив"]



def test_recheck_restores_only_changed_ticks(qtbot):
    """Строка «файлы не найдены», которую не трогали, после «Проверить снова» нашлась — она
    отмечена, как обычная (итоговая проверка 0.6.4)."""
    pending = []
    dlg = _dialog(qtbot, refresh=lambda receiver, done: pending.append(done))
    dlg.recheck_button.click()
    found = _found()
    found[0].entries[3].files_missing = False  # диск подключили
    pending[0](found)
    assert _checked(dlg.items[("qbittorrent", "d" * 40)])
