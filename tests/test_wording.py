"""Тексты состояний торрентов (простые слова, без жаргона)."""
import types
from dataclasses import replace
from datetime import datetime

import pytest

from torrentclient import i18n
from torrentclient.engine import TorrentView
from torrentclient.i18n import forbidden, t
from torrentclient.ui.formatting import NBSP
from torrentclient.ui.wording import (
    action_labels,
    added_text,
    can_relocate,
    details_tabs,
    display_state,
    error_text,
    expert_texts,
    file_columns,
    file_priority_labels,
    files_summary,
    forbidden_words,
    menu_labels,
    peer_columns,
    people,
    priority_hints,
    priority_labels,
    ratio_text,
    remaining,
    selected_text,
    settings_texts,
    size_line,
    state_label,
    state_labels,
    status_line,
    subfolder_text,
    tracker_columns,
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
    assert state_labels() == {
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
    assert status_line(v, False) == "Продолжит после «Другой»"


def test_finished_torrent_waiting_in_queue_reads_as_finished():
    # Готовый торрент, которого очередь не пускает раздавать, — не «не начатый».
    done = make(state="queued", progress=1.0, waiting_for="Другой")
    assert status_line(done, False) == "Раздача начнётся, когда подойдёт очередь"
    assert status_line(replace(done, waiting_for=""), False) == (
        "Раздача начнётся, когда подойдёт очередь")
    assert display_state(done) == "seeding"
    assert state_label(display_state(done)) == "Готово"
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
    assert t("relocate.note") == (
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
    assert priority_labels() == {"high": "Высокий", "normal": "Обычный", "low": "Низкий"}
    assert priority_hints() == {
        "high": "Высокий — начнёт качаться сразу, остальные подождут",
        "normal": "Обычный — в порядке очереди",
        "low": "Низкий — начнёт, когда закончится другая загрузка",
    }
    assert file_priority_labels() == {7: "Высокий", 4: "Обычный", 1: "Низкий", 0: "Не скачивать"}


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
    out = list(state_labels().values()) + list(priority_labels().values())
    out += list(priority_hints().values()) + list(file_priority_labels().values())
    out.append(t("relocate.note"))
    out += list(action_labels().values()) + [t("relocate.button")]
    out += list(menu_labels().values()) + [t("relocate.choose"), t("button.cancel")]
    out.append(t("menu.open_folder_failed", path=PATH, error="[WinError 2]"))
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
    # Панель выбранного торрента, кроме нарочно «опытных» строк (expert_texts()).
    out += list(details_tabs().values()) + list(file_columns()) + [t("priority.mixed")]
    out += [t("details.location"), t("details.advanced"), t("details.copy"), t("details.peers")]
    out += list(tracker_columns()) + list(peer_columns())
    out += [added_text(1_796_634_300), added_text(0), ratio_text(0.123)]
    # Окно «Добавить торрент».
    out += [t(key) for key in ("add.title", "add.magnet_title", "add.save_to", "button.browse",
                               "add.subfolder_hint", "add.select_all", "add.clear_all",
                               "add.start", "add.first", "add.button", "button.cancel",
                               "add.no_files_yet")]
    out += [subfolder_text(""), subfolder_text("Сериал"),
            t("space.enough", free="Свободно на D: 1 ГБ"), t("space.short", size="3,2 ГБ"),
            files_summary(1, 1), selected_text(1, 2)]
    # Окно «Настройки», кроме «опытных» строк раздела «Для опытных».
    out += list(settings_texts())
    return out


def test_no_forbidden_words():
    for text in _texts():
        assert forbidden_words(text) == [], text


def test_forbidden_words_match_word_starts():
    assert forbidden() == ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")
    assert forbidden_words("Сиды: 3, пиры: 4") == ["сид", "пир"]
    assert forbidden_words("Узлы DHT") == ["dht"]
    assert forbidden_words("Хеш-сумма; Трекеры; рейтинг") == ["хеш", "рейтинг", "трекер"]
    assert forbidden_words("(пиров)") == ["пир"]
    # «Скопировать» — не «пир»: слово запрещено, а не сочетание букв внутри другого слова.
    assert forbidden_words("Скопировать magnet-ссылку") == []
    assert forbidden_words("Проверить файлы") == []


def test_card_action_labels():
    assert action_labels() == {"pause": "Пауза", "resume": "Продолжить", "folder": "Открыть папку",
                            "more": "Ещё"}
    assert t("relocate.button") == "Выбрать другую папку"
    assert remaining(623) == f"Осталось 10{NBSP}мин 23{NBSP}с"


def test_menu_labels():
    assert menu_labels() == {
        "move_top": "Скачивать первым",
        "priority": "Приоритет",
        "copy_magnet": "Скопировать magnet-ссылку",
        "recheck": "Проверить файлы",
        "remove": "Удалить…",
    }
    assert t("relocate.choose") == "Выбрать папку…"
    assert t("button.cancel") == "Отмена"


def test_details_labels():
    assert details_tabs() == {"files": "Файлы", "details": "Подробнее"}
    assert file_columns() == ("Имя", "Размер", "Готово", "Приоритет")
    assert t("priority.mixed") == "Разный"
    assert t("details.location") == "Где лежит"
    assert t("details.advanced") == "Для опытных"
    assert t("details.copy") == "Скопировать"
    assert tracker_columns() == ("Адрес", "Состояние")
    assert peer_columns() == ("Адрес", "Программа", "↓", "↑", "Есть у них")
    assert ratio_text(0.123) == "Отдано: 0,12× от скачанного"
    assert t("details.ratio_hint") == "Важно только на закрытых трекерах"


def test_added_text_local_time():
    stamp = datetime(2026, 12, 7, 14, 5).timestamp()
    assert added_text(int(stamp)) == "Добавлен: 07.12.2026 14:05"
    assert added_text(0) == "Добавлен: —"


def test_expert_texts_are_kept_apart():
    """«Трекеры» и «хеш» разрешены только в «Подробнее» (подсказка про отдачу и блок «Для
    опытных»), а «DHT» и «трекер» — в разделе настроек «Для опытных»: эти строки собраны в
    expert_texts() и на главный экран не попадают."""
    assert expert_texts() == tuple(t(key) for key in (
        "details.ratio_hint", "details.advanced_hint", "details.hash", "details.trackers",
        "settings.dht", "settings.dht_hint"))
    assert all(forbidden_words(text) for text in expert_texts())
    assert not set(expert_texts()) & set(settings_texts())
    assert t("details.advanced_hint") == "хеш, трекеры, люди"
    assert t("details.hash") == "Хеш" and t("details.trackers") == "Трекеры"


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

    from torrentclient.ui.qt_translations import install_qt_translations, remove_qt_translations

    translator = install_qt_translations(qapp)
    try:
        assert translator is not None
        assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Отмена"
        assert QCoreApplication.translate("QWidgetTextControl", "&Copy") == "&Копировать"
    finally:
        remove_qt_translations(qapp)

def test_texts_follow_current_language(monkeypatch):
    """Тексты берутся из словаря в момент вызова: смена языка меняет их без перезапуска."""
    fake = types.SimpleNamespace(TEXTS={"state.paused": "Pausiert", "add.subfolder": "Ordner"},
                                 PLURALS={}, plural_index=lambda n: 0, FORBIDDEN=("seed",))
    monkeypatch.setitem(i18n._loaded, "de", fake)
    try:
        i18n.set_language("de")
        assert state_label("paused") == "Pausiert"
        assert subfolder_text("") == "Ordner"
        assert state_label("error") == "Error"  # перевода нет — английский
        assert forbidden_words("Seeds: 3") == ["seed"]
    finally:
        i18n.set_language("ru")
    assert state_label("paused") == "На паузе"


def test_added_text_date_follows_language():
    from torrentclient import i18n
    stamp = int(datetime(2026, 12, 7, 14, 5).timestamp())
    try:
        i18n.set_language("de")
        assert "07.12.26 14:05" in added_text(stamp)
    finally:
        i18n.set_language("ru")


def test_status_line_seed_done():
    assert status_line(make(state="paused", seed_done=True), False) == "Раздача завершена"


def test_status_line_stream():
    assert status_line(make(state="downloading", stream="preparing", stream_ready=0.25),
                       False) == "Готовим к просмотру… 25 %"
    assert status_line(make(state="downloading", stream="ready", stream_ready=1.0),
                       False) == "Можно смотреть"
    assert status_line(make(state="seeding", progress=1.0, stream="ready"),
                       False) == status_line(make(state="seeding", progress=1.0), False)


def test_status_line_moving():
    assert status_line(make(state="seeding", progress=1.0, moving=True), False) == "Переносим файлы…"
