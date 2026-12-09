from pathlib import Path

import pytest
from PySide6.QtCore import Qt

from torrentclient import disk
from torrentclient.args import AddRequest
from torrentclient.engine import TorrentMeta, read_torrent
from torrentclient.i18n import t
from torrentclient.ui.add_dialog import AddChoice, AddTorrentDialog, magnet_name
from torrentclient.ui.details import FileTree
from torrentclient.ui.formatting import NBSP, format_size
from torrentclient.ui.wording import forbidden_words

KB = 1024
META = TorrentMeta("Сериал S01", [("Сериал S01/серия 1.bin", 300 * KB),
                                  ("Сериал S01/серия 2.bin", 200 * KB)])
MAGNET = "magnet:?xt=urn:btih:" + "ab" * 20


class _Usage:
    def __init__(self, free):
        self.total, self.used, self.free = 2 * free, free, free


@pytest.fixture
def free(monkeypatch):
    """Свободное место на любом диске — `free.value` байт (по умолчанию много)."""
    class Free:
        value = 412 * 1024 ** 3

    monkeypatch.setattr(disk.shutil, "disk_usage", lambda p: _Usage(Free.value))
    return Free


def _settle(qtbot, dlg):
    """Ждёт отложенную проверку места после правки папки."""
    qtbot.waitUntil(lambda: not dlg.space_timer.isActive(), timeout=2000)


def _file_dialog(qtbot, tmp_path, meta=META, subfolder=True):
    dlg = AddTorrentDialog(AddRequest("file", str(tmp_path / "x.torrent")), str(tmp_path), meta,
                           subfolder)
    qtbot.addWidget(dlg)
    return dlg


def _magnet_dialog(qtbot, tmp_path, subfolder=True):
    dlg = AddTorrentDialog(AddRequest("magnet", MAGNET), str(tmp_path), None, subfolder)
    qtbot.addWidget(dlg)
    return dlg


def test_read_torrent_lists_real_files_in_wanted_order(payload):
    files = read_torrent(payload.torrent).files
    assert [(Path(p).parts, size) for p, size in files] == [
        (("Сериал S01", "серия 1.bin"), 300 * 1024),
        (("Сериал S01", "серия 2.bin"), 200 * 1024),
    ]


def test_read_torrent_invalid_raises_runtime_error(tmp_path):
    bad = tmp_path / "bad.torrent"
    bad.write_bytes(b"not a torrent")
    with pytest.raises(RuntimeError):
        read_torrent(str(bad))


def test_dialog_shows_torrent_name_size_and_subfolder_label(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path)
    assert dlg.windowTitle() == t("add.title") == "Добавить торрент"
    assert dlg.name_label.text() == "Сериал S01"
    assert dlg.size_label.text() == f"500{NBSP}КБ (2 файла)"
    assert dlg.subfolder_check.text() == "Сложить в отдельную папку «Сериал S01»"
    assert dlg.subfolder_check.isChecked()
    assert dlg.subfolder_hint.text() == t("add.subfolder_hint") == (
        "Если выключить, файлы окажутся прямо в выбранной папке")
    assert isinstance(dlg.files_tree, FileTree)
    # Корневая папка торрента — в подписи галочки, в списке только её содержимое.
    assert [i.text(0) for i in dlg.file_items()] == ["серия 1.bin", "серия 2.bin"]
    assert dlg.files_tree.topLevelItemCount() == 2
    assert dlg.start_check.text() == t("add.start") == "Начать сразу"
    assert dlg.first_check.text() == t("add.first") == "Скачивать первым"
    assert dlg.start_check.isChecked()
    assert not dlg.first_check.isChecked()
    assert dlg.browse_button.text() == t("button.browse") == "Обзор…"
    assert dlg.save_label.text() == t("add.save_to") == "Сохранить в"
    assert dlg.add_button.text() == "Добавить" and dlg.cancel_button.text() == "Отмена"


def test_subfolder_label_for_single_file_drops_extension(qtbot, tmp_path, free):
    meta = TorrentMeta("Movie.2001.mkv", [("Movie.2001.mkv", 10 * KB)])
    dlg = _file_dialog(qtbot, tmp_path, meta, subfolder=False)
    assert dlg.subfolder_check.text() == "Сложить в отдельную папку «Movie.2001»"
    assert not dlg.subfolder_check.isChecked()
    assert dlg.size_label.text() == f"10,0{NBSP}КБ (1 файл)"
    assert [i.text(0) for i in dlg.file_items()] == ["Movie.2001.mkv"]


def test_choice_with_file_priorities(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path)
    assert dlg.choice() == AddChoice(str(tmp_path), True, True, False, [4, 4])
    dlg.set_file_priority(0, 7)
    dlg.set_file_priority(1, 0)
    dlg.subfolder_check.setChecked(False)
    dlg.first_check.setChecked(True)
    dlg.start_check.setChecked(False)
    assert dlg.choice() == AddChoice(str(tmp_path), False, False, True, [7, 0])
    assert dlg.file_items()[1].checkState(0) == Qt.CheckState.Unchecked


def test_selected_total_and_select_buttons(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path)
    total = format_size(500 * KB)
    assert dlg.selected_label.text() == f"Выбрано {total} из {total}"

    dlg.file_items()[0].setCheckState(0, Qt.CheckState.Unchecked)
    assert dlg.choice().file_priorities == [0, 4]
    assert dlg.selected_label.text() == f"Выбрано {format_size(200 * KB)} из {total}"

    dlg.clear_all_button.click()
    assert dlg.clear_all_button.text() == t("add.clear_all") == "Снять все"
    assert dlg.choice().file_priorities == [0, 0]
    assert dlg.selected_label.text() == f"Выбрано 0{NBSP}Б из {total}"
    assert not dlg.add_button.isEnabled()

    dlg.set_file_priority(1, 7)
    dlg.select_all_button.click()
    assert dlg.select_all_button.text() == t("add.select_all") == "Выбрать все"
    # «Выбрать все» не сбрасывает уже выбранный приоритет.
    assert dlg.choice().file_priorities == [4, 7]
    assert dlg.add_button.isEnabled()


def test_space_hint_follows_folder_and_selection(qtbot, tmp_path, free):
    free.value = 400 * KB
    dlg = _file_dialog(qtbot, tmp_path)
    assert dlg.space_label.text() == f"Не хватит места: нужно ещё 100{NBSP}КБ"
    assert dlg.space_label.property("role") == "hint-bad"
    assert dlg.add_button.isEnabled()  # «не хватит» не запрещает добавление

    dlg.file_items()[1].setCheckState(0, Qt.CheckState.Unchecked)
    label = disk.drive_label(str(tmp_path))
    assert dlg.space_label.text() == f"Свободно на {label} 400{NBSP}КБ — хватит"
    assert dlg.space_label.property("role") == "hint-good"

    dlg.file_items()[1].setCheckState(0, Qt.CheckState.Checked)
    free.value = 1024 ** 3
    dlg.dir_edit.setText(str(tmp_path / "другая"))
    _settle(qtbot, dlg)
    assert dlg.space_label.text().endswith("— хватит")

    dlg.dir_edit.setText("относительная")
    _settle(qtbot, dlg)
    assert dlg.space_label.text() == ""
    assert dlg.space_label.isHidden()


def test_folder_typing_checks_free_space_once_after_pause(qtbot, tmp_path, monkeypatch):
    calls = []

    def fake_free(path):
        calls.append(path)
        return 412 * 1024 ** 3

    monkeypatch.setattr(disk, "free_space", fake_free)
    dlg = _file_dialog(qtbot, tmp_path)
    assert calls == [str(tmp_path)]
    calls.clear()

    # Латиница: QTest.keyClicks в PySide падает на кириллице.
    folder = tmp_path / "new folder"
    dlg.dir_edit.clear()
    qtbot.keyClicks(dlg.dir_edit, str(folder))
    assert calls == []  # пока печатают, диск не трогается
    assert dlg.space_timer.interval() == 300
    _settle(qtbot, dlg)
    assert calls == [str(folder)]

    # Галочки пересчитывают подсказку сразу, по уже известному месту.
    dlg.file_items()[0].setCheckState(0, Qt.CheckState.Unchecked)
    assert calls == [str(folder)]
    assert dlg.space_label.text().endswith("— хватит")
    qtbot.wait(400)
    assert calls == [str(folder)]


def test_add_needs_absolute_folder_and_a_file(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path)
    assert dlg.add_button.isEnabled()
    dlg.dir_edit.setText("")
    assert not dlg.add_button.isEnabled()
    dlg.dir_edit.setText("relative\\dir")
    assert not dlg.add_button.isEnabled()
    dlg.dir_edit.setText(str(tmp_path))
    assert dlg.add_button.isEnabled()
    for item in dlg.file_items():
        item.setCheckState(0, Qt.CheckState.Unchecked)
    assert not dlg.add_button.isEnabled()


def test_magnet_dialog_has_no_file_list(qtbot, tmp_path, free):
    dlg = _magnet_dialog(qtbot, tmp_path, subfolder=False)
    assert dlg.files_tree is None
    assert dlg.file_items() == []
    assert dlg.placeholder.text() == t("add.no_files_yet") == (
        "Список файлов появится, когда программа получит сведения о торренте")
    assert dlg.subfolder_check.text() == "Сложить в отдельную папку"
    assert not dlg.subfolder_check.isChecked()
    assert dlg.selected_label is None
    # Размер неизвестен: место только показывается, без «хватит».
    label = disk.drive_label(str(tmp_path))
    assert dlg.space_label.text() == f"Свободно на {label} 412{NBSP}ГБ"
    assert dlg.add_button.isEnabled()
    dlg.start_check.setChecked(False)
    assert dlg.choice() == AddChoice(str(tmp_path), False, False, False, None,
                                     category="auto")  # magnet: определится по сведениям


def test_magnet_name_from_link(qtbot, tmp_path, free):
    dlg = AddTorrentDialog(AddRequest("magnet", MAGNET + "&dn=Ubuntu%2024.04"), str(tmp_path),
                           None, True)
    qtbot.addWidget(dlg)
    assert dlg.name_label.text() == "Ubuntu 24.04"
    assert magnet_name(MAGNET + "&dn=Blender+4.2+%2B+%D0%BF%D0%BB%D0%B0%D0%B3%D0%B8%D0%BD") == (
        "Blender 4.2 + плагин")
    assert magnet_name(MAGNET) == ""
    # Управляющие символы из ссылки не показываются.
    assert magnet_name(MAGNET + "&dn=%07Bad%0Aname%09%E2%80%8E") == "Badname"


def test_dialog_texts_have_no_forbidden_words(qtbot, tmp_path, free):
    texts = []
    for dlg in (_file_dialog(qtbot, tmp_path), _magnet_dialog(qtbot, tmp_path)):
        for w in dlg.findChildren(object):
            for attr in ("text", "toolTip"):
                value = getattr(w, attr, None)
                if callable(value):
                    try:
                        texts.append(str(value()))
                    except TypeError:
                        pass
    assert texts and not forbidden_words(" ".join(texts))


# --- программы в торренте ---

PROGRAMS = TorrentMeta("Фильм", [("Фильм/фильм.mkv", 300 * KB), ("Фильм/codec.exe", 200 * KB)])
DISGUISED = TorrentMeta("Фильм", [("Фильм/фильм.mp4.exe", 300 * KB), ("Фильм/a.exe", 200 * KB)])
ONLY_PROGRAM = TorrentMeta("setup.exe", [("setup.exe", 100 * KB)])


def test_programs_unchecked_on_open(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path, PROGRAMS)
    choice = dlg.choice()
    assert choice.file_priorities == [4, 0]
    assert choice.skipped_programs == [1]
    assert not dlg.programs_bar.isHidden()
    assert "codec.exe" in dlg.programs_bar.programs_label.text()


def test_download_them_button(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path, PROGRAMS)
    dlg.programs_bar.download_button.click()
    assert dlg.choice().file_priorities == [4, 4]
    assert dlg.choice().skipped_programs == []
    assert dlg.programs_bar.download_button.isHidden()
    assert not dlg.programs_bar.isHidden()  # «Программы будут скачаны»


def test_disguised_needs_manual_tick(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path, DISGUISED)
    assert dlg.programs_bar.property("role") == "notice-bad"
    dlg.programs_bar.download_button.click()
    assert dlg.choice().file_priorities == [0, 4]
    dlg.select_all_button.click()
    assert dlg.choice().file_priorities == [0, 4]
    dlg.file_items()[0].setCheckState(0, Qt.CheckState.Checked)
    assert dlg.choice().file_priorities == [4, 4]


def test_all_programs_disables_add_until_button(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path, ONLY_PROGRAM)
    assert not dlg.add_button.isEnabled()
    dlg.programs_bar.download_button.click()
    assert dlg.add_button.isEnabled()


def test_no_programs_no_bar(qtbot, tmp_path, free):
    dlg = _file_dialog(qtbot, tmp_path)
    assert dlg.programs_bar.isHidden()
    assert dlg.choice().skipped_programs == []


def test_magnet_choice_has_no_skipped_programs(qtbot, tmp_path, free):
    dlg = _magnet_dialog(qtbot, tmp_path)
    assert dlg.choice().skipped_programs == []


# --- категории (0.6.1) ---

from torrentclient.categories import Category  # noqa: E402

CATS = [Category("video", "Фильмы", "C:\Фильмы", "video"),
        Category("other", "Разное", "C:\Разное", "other")]
FILM = TorrentMeta("Фильм", [("Фильм/film.mkv", 900 * KB), ("Фильм/cover.jpg", 10 * KB)])


def _cat_dialog(qtbot, tmp_path, meta=FILM, kind="file"):
    req = AddRequest(kind, str(tmp_path / "x.torrent") if kind == "file" else MAGNET)
    dlg = AddTorrentDialog(req, str(tmp_path), meta if kind == "file" else None, True,
                           categories=CATS)
    qtbot.addWidget(dlg)
    return dlg


def test_category_suggested_and_folder_follows(qtbot, tmp_path, free):
    dlg = _cat_dialog(qtbot, tmp_path)
    assert dlg.category_combo.currentData() == "video"
    assert dlg.dir_edit.text() == "C:\Фильмы"
    dlg.category_combo.setCurrentIndex(dlg.category_combo.findData("other"))
    assert dlg.dir_edit.text() == "C:\Разное"
    choice = dlg.choice()
    assert (choice.category, choice.target_dir) == ("other", None)


def test_manual_folder_wins(qtbot, tmp_path, free):
    dlg = _cat_dialog(qtbot, tmp_path)
    dlg.dir_edit.setText("D:\мои")
    dlg.dir_edit.textEdited.emit("D:\мои")
    dlg.category_combo.setCurrentIndex(dlg.category_combo.findData("other"))
    assert dlg.dir_edit.text() == "D:\мои"
    assert dlg.choice().target_dir == "D:\мои"


def test_no_category_keeps_default_folder(qtbot, tmp_path, free):
    dlg = _cat_dialog(qtbot, tmp_path)
    dlg.category_combo.setCurrentIndex(dlg.category_combo.findData(None))
    assert dlg.dir_edit.text() == str(tmp_path)
    assert dlg.choice().category is None


def test_magnet_defaults_to_auto(qtbot, tmp_path, free):
    dlg = _cat_dialog(qtbot, tmp_path, kind="magnet")
    assert dlg.category_combo.currentData() == "auto"
    assert dlg.choice().category == "auto" and dlg.choice().target_dir is None



def test_source_can_be_given_for_links(qtbot, tmp_path, free):
    """Окно для скачанного по ссылке: имя торрента и сайт, а не временный файл (0.6.3)."""
    dlg = AddTorrentDialog(AddRequest("file", str(tmp_path / "3f9a0c.torrent")), str(tmp_path),
                           META, True, source="Сериал S01", source_tip="https://example.com/…")
    qtbot.addWidget(dlg)
    assert dlg.source_label.text() == "Сериал S01"
    assert dlg.source_label.toolTip() == "https://example.com/…"
