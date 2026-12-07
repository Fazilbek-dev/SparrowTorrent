"""Тексты состояний торрентов (простые слова, без жаргона)."""
from dataclasses import replace
from datetime import datetime

import pytest

from torrentclient.engine import TorrentView
from torrentclient.ui.formatting import NBSP
from torrentclient.ui.wording import (
    ACTION_LABEL,
    ADD_BROWSE,
    ADD_BUTTON,
    ADD_CANCEL,
    ADD_CLEAR_ALL,
    ADD_FIRST,
    ADD_MAGNET_TITLE,
    ADD_NO_FILES_YET,
    ADD_SAVE_TO,
    ADD_SELECT_ALL,
    ADD_START,
    ADD_SUBFOLDER_HINT,
    ADD_TITLE,
    ADVANCED_HINT,
    ADVANCED_TITLE,
    COPY_BUTTON,
    DETAILS_TAB,
    EXPERT_TEXTS,
    FILE_COLUMNS,
    FILE_PRIORITY_LABEL,
    FILE_PRIORITY_MIXED,
    FORBIDDEN,
    HASH_TITLE,
    LOCATION_TITLE,
    MENU_LABEL,
    OPEN_FOLDER_FAILED,
    PEERS_TITLE,
    PEER_COLUMNS,
    PRIORITY_HINT,
    PRIORITY_LABEL,
    RATIO_HINT,
    RELOCATE_BUTTON,
    RELOCATE_CANCEL,
    RELOCATE_CHOOSE,
    RELOCATE_NOTE,
    SETTINGS_DHT,
    SETTINGS_DHT_HINT,
    SETTINGS_TEXTS,
    SPACE_ENOUGH,
    SPACE_SHORT,
    STATE_LABEL,
    TRACKERS_TITLE,
    TRACKER_COLUMNS,
    added_text,
    can_relocate,
    display_state,
    error_text,
    files_summary,
    forbidden_words,
    people,
    ratio_text,
    remaining,
    selected_text,
    size_line,
    status_line,
    subfolder_text,
)

PATH = r"D:\Downloads"
STATES = ["metadata", "checking", "downloading", "seeding", "paused", "queued", "error"]


def make(**kw) -> TorrentView:
    base = dict(
        tid="t1", name="Фильм", total_size=6_120_328_396, progress=0.632,
        state="downloading", down_rate=1000, up_rate=0, seeds=3, peers=4,
        seeds_total=10, peers_total=20, eta=60, ratio=0.0, added=0,
        save_path=PATH, error="", error_kind="", priority="normal",
        waiting_for="",
    )
    base.update(kw)
    return TorrentView(**base)


def test_state_labels():
    assert STATE_LABEL == {
        "metadata": "Сведения", "checking": "Проверка", "downloading": "Скачивается",
        "seeding": "Готово", "paused": "На паузе", "queued": "В очереди", "error": "Ошибка",
    }


def test_status_line_simple_states():
    assert status_line(make(state="metadata"), False) == "Получаем сведения о торренте…"
    assert status_line(make(state="checking"), False) == "Проверяем скачанные файлы…"
    assert status_line(make(state="seeding"), False) == "Раздаётся другим"
    assert status_line(make(state="paused"), False) == "Остановлено вручную"


def test_status_line_downloading_branches():
    assert status_line(make(), False) == "Скачивается"
    assert status_line(make(), True) == "Ждём участников…"
    assert status_line(make(seeds=0, peers=0), False) == "Ищем, у кого скачать…"
    assert status_line(make(seeds=0, peers=0), True) == "Ищем, у кого скачать…"


def test_status_line_queued():
    assert status_line(make(state="queued"), False) == "Начнётся, когда закончатся другие"
    v = make(state="queued", waiting_for="Другой")
    assert status_line(v, False) == "Продолжит после „Другой“"


def test_finished_torrent_waiting_in_queue_reads_as_finished():
    # Готовый торрент, которого очередь не пускает раздавать, — не «не начатый».
    done = make(state="queued", progress=1.0, waiting_for="Другой")
    assert status_line(done, False) == "Раздача начнётся, когда освободится место"
    assert status_line(replace(done, waiting_for=""), False) == (
        "Раздача начнётся, когда освободится место")
    assert display_state(done) == "seeding"
    assert STATE_LABEL[display_state(done)] == "Готово"
    assert display_state(make(state="queued", progress=0.5)) == "queued"
    for state in STATES:
        if state != "queued":
            assert display_state(make(state=state, progress=1.0)) == state


def test_status_line_error_uses_error_text():
    v = make(state="error", error_kind="disk_full")
    assert status_line(v, False) == "На диске закончилось место"


def test_error_text():
    assert error_text(make(error_kind="no_access")) == f"Нет доступа к папке {PATH}"
    assert error_text(make(error_kind="not_found")) == f"Папка не найдена: {PATH}"
    assert error_text(make(error_kind="disk_full")) == "На диске закончилось место"
    assert error_text(make(error_kind="other", error="boom")) == "Ошибка: boom"
    assert error_text(make(error_kind="", error="boom")) == "Ошибка: boom"


def test_can_relocate():
    assert can_relocate(make(error_kind="no_access"))
    assert can_relocate(make(error_kind="not_found"))
    assert not can_relocate(make(error_kind="disk_full"))
    assert not can_relocate(make(error_kind="other"))
    assert not can_relocate(make(error_kind=""))


def test_relocate_note():
    assert RELOCATE_NOTE == (
        "Скачанное в старой папке недоступно. Выберите новую папку: если вы перенесли туда "
        "файлы, они найдутся, иначе скачивание начнётся заново."
    )


def test_size_line_in_progress():
    v = make(total_size=6_120_328_396, progress=3_865_470_566 / 6_120_328_396)
    assert size_line(v) == f"3,6 из 5,7{NBSP}ГБ · 63{NBSP}%"


def test_size_line_large_values_integer():
    v = make(total_size=200 * 1024**2, progress=0.5)
    assert size_line(v) == f"100 из 200{NBSP}МБ · 50{NBSP}%"


def test_size_line_done():
    v = make(state="seeding", total_size=358 * 1024**2, progress=1.0)
    assert size_line(v) == f"Готово · 358{NBSP}МБ"
    assert size_line(make(state="paused", total_size=358 * 1024**2, progress=1.0)) == (
        f"Готово · 358{NBSP}МБ"
    )


def test_size_line_unknown():
    v = make(state="metadata", total_size=0, progress=0.0)
    assert size_line(v) == "Размер пока неизвестен"


@pytest.mark.parametrize("state", ["paused", "queued", "error", "downloading", "checking"])
def test_size_line_unknown_any_state(state):
    assert size_line(make(state=state, total_size=0, progress=0.0)) == "Размер пока неизвестен"


def test_priority_tables():
    assert PRIORITY_LABEL == {"high": "Высокий", "normal": "Обычный", "low": "Низкий"}
    assert PRIORITY_HINT == {
        "high": "Высокий — начнёт качаться сразу, остальные подождут",
        "normal": "Обычный — в порядке очереди",
        "low": "Низкий — начнёт, когда освободится место",
    }
    assert FILE_PRIORITY_LABEL == {7: "Высокий", 4: "Обычный", 1: "Низкий", 0: "Не скачивать"}


@pytest.mark.parametrize(
    "n, text",
    [
        (1, "Подключён 1 человек"), (2, "Подключено 2 человека"),
        (5, "Подключено 5 человек"), (11, "Подключено 11 человек"),
        (15, "Подключено 15 человек"), (21, "Подключён 21 человек"),
        (22, "Подключено 22 человека"), (0, "Подключено 0 человек"),
    ],
)
def test_people(n, text):
    assert people(n) == text


def _texts():
    out = list(STATE_LABEL.values()) + list(PRIORITY_LABEL.values())
    out += list(PRIORITY_HINT.values()) + list(FILE_PRIORITY_LABEL.values())
    out.append(RELOCATE_NOTE)
    out += list(ACTION_LABEL.values()) + [RELOCATE_BUTTON]
    out += list(MENU_LABEL.values()) + [RELOCATE_CHOOSE, RELOCATE_CANCEL]
    out.append(OPEN_FOLDER_FAILED.format(path=PATH, error="[WinError 2]"))
    out += [remaining(eta) for eta in (None, 8, 623, 9665, 300_000)]
    for state in STATES:
        for kind in ("", "no_access", "not_found", "disk_full", "other"):
            for stalled in (False, True):
                for seeds in (0, 3):
                    for waiting in ("", "Имя"):
                        for progress in (0.632, 1.0):
                            v = make(state=state, error_kind=kind, seeds=seeds, peers=seeds,
                                     waiting_for=waiting, error="x", progress=progress)
                            out.append(status_line(v, stalled))
        for progress, total in ((0.0, 0), (0.5, 1000), (1.0, 5000)):
            out.append(size_line(make(state=state, progress=progress, total_size=total)))
    out += [people(n) for n in (0, 1, 2, 5, 21)]
    # Панель выбранного торрента, кроме нарочно «опытных» строк (EXPERT_TEXTS).
    out += list(DETAILS_TAB.values()) + list(FILE_COLUMNS) + [FILE_PRIORITY_MIXED]
    out += [LOCATION_TITLE, ADVANCED_TITLE, COPY_BUTTON, PEERS_TITLE]
    out += list(TRACKER_COLUMNS) + list(PEER_COLUMNS)
    out += [added_text(1_796_634_300), added_text(0), ratio_text(0.123)]
    # Окно «Добавить торрент».
    out += [ADD_TITLE, ADD_MAGNET_TITLE, ADD_SAVE_TO, ADD_BROWSE, ADD_SUBFOLDER_HINT,
            ADD_SELECT_ALL, ADD_CLEAR_ALL, ADD_START, ADD_FIRST, ADD_BUTTON, ADD_CANCEL,
            ADD_NO_FILES_YET, subfolder_text(""), subfolder_text("Сериал"),
            SPACE_ENOUGH.format(free="Свободно на D: 1 ГБ"), SPACE_SHORT.format(size="3,2 ГБ"),
            files_summary(1, 1), selected_text(1, 2)]
    # Окно «Настройки», кроме «опытных» строк раздела «Для опытных».
    out += list(SETTINGS_TEXTS)
    return out


def test_no_forbidden_words():
    for text in _texts():
        assert forbidden_words(text) == [], text


def test_forbidden_words_match_word_starts():
    assert FORBIDDEN == ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")
    assert forbidden_words("Сиды: 3, пиры: 4") == ["сид", "пир"]
    assert forbidden_words("Узлы DHT") == ["dht"]
    assert forbidden_words("Хеш-сумма; Трекеры; рейтинг") == ["хеш", "рейтинг", "трекер"]
    assert forbidden_words("(пиров)") == ["пир"]
    # «Скопировать» — не «пир»: слово запрещено, а не сочетание букв внутри другого слова.
    assert forbidden_words("Скопировать magnet-ссылку") == []
    assert forbidden_words("Проверить файлы") == []


def test_card_action_labels():
    assert ACTION_LABEL == {"pause": "Пауза", "resume": "Продолжить", "folder": "Открыть папку",
                            "more": "Ещё"}
    assert RELOCATE_BUTTON == "Выбрать другую папку"
    assert remaining(623) == f"Осталось 10{NBSP}мин 23{NBSP}с"


def test_menu_labels():
    assert MENU_LABEL == {
        "move_top": "Скачивать первым",
        "priority": "Приоритет",
        "copy_magnet": "Скопировать magnet-ссылку",
        "recheck": "Проверить файлы",
        "remove": "Удалить…",
    }
    assert RELOCATE_CHOOSE == "Выбрать папку…"
    assert RELOCATE_CANCEL == "Отмена"


def test_details_labels():
    assert DETAILS_TAB == {"files": "Файлы", "details": "Подробнее"}
    assert FILE_COLUMNS == ("Имя", "Размер", "Готово", "Приоритет")
    assert FILE_PRIORITY_MIXED == "Разный"
    assert LOCATION_TITLE == "Где лежит"
    assert ADVANCED_TITLE == "Для опытных"
    assert COPY_BUTTON == "Скопировать"
    assert TRACKER_COLUMNS == ("Адрес", "Состояние")
    assert PEER_COLUMNS == ("Адрес", "Программа", "↓", "↑", "Есть у них")
    assert ratio_text(0.123) == "Отдано: 0,12× от скачанного"
    assert RATIO_HINT == "Важно только на закрытых трекерах"


def test_added_text_local_time():
    stamp = datetime(2026, 12, 7, 14, 5).timestamp()
    assert added_text(int(stamp)) == "Добавлен: 07.12.2026 14:05"
    assert added_text(0) == "Добавлен: —"


def test_expert_texts_are_kept_apart():
    """«Трекеры» и «хеш» разрешены только в «Подробнее» (подсказка про отдачу и блок «Для
    опытных»), а «DHT» и «трекер» — в разделе настроек «Для опытных»: эти строки собраны в
    EXPERT_TEXTS и на главный экран не попадают."""
    assert EXPERT_TEXTS == (RATIO_HINT, ADVANCED_HINT, HASH_TITLE, TRACKERS_TITLE,
                            SETTINGS_DHT, SETTINGS_DHT_HINT)
    assert all(forbidden_words(t) for t in EXPERT_TEXTS)
    assert not set(EXPERT_TEXTS) & set(SETTINGS_TEXTS)
    assert ADVANCED_HINT == "хеш, трекеры, люди"
    assert HASH_TITLE == "Хеш" and TRACKERS_TITLE == "Трекеры"


def test_add_dialog_texts():
    assert subfolder_text("Ubuntu") == "Сложить в отдельную папку «Ubuntu»"
    assert subfolder_text("") == "Сложить в отдельную папку"
    assert files_summary(int(5.7 * 1024 ** 3), 2) == f"5,7{NBSP}ГБ (2 файла)"
    assert files_summary(10, 5) == f"10{NBSP}Б (5 файлов)"
    assert files_summary(10, 21) == f"10{NBSP}Б (21 файл)"
    size = int(5.7 * 1024 ** 3)
    assert selected_text(size, size) == f"Выбрано 5,7{NBSP}ГБ из 5,7{NBSP}ГБ"


def test_qt_standard_texts_are_russian(qapp):
    # Стандартные кнопки и меню полей ввода Qt — по-русски (переводы Qt из PySide6).
    from PySide6.QtCore import QCoreApplication

    from torrentclient.__main__ import install_qt_translations

    translator = install_qt_translations(qapp)
    try:
        assert translator is not None
        assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Отмена"
        assert QCoreApplication.translate("QWidgetTextControl", "&Copy") == "&Копировать"
    finally:
        if translator is not None:
            qapp.removeTranslator(translator)
