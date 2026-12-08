"""Простые слова для состояний торрентов и подписи окон (без жаргона).

Тексты — из словаря текущего языка (`torrentclient.i18n`) в момент вызова: здесь нет готовых
строк, которые застыли бы на языке, выбранном при импорте.
"""
from __future__ import annotations

import re
from functools import lru_cache

from PySide6.QtCore import QDateTime, QLocale

from torrentclient.engine import State, TorrentView
from torrentclient.i18n import current, forbidden, raw, t, tp
from torrentclient.ui.formatting import (
    format_eta,
    format_percent,
    format_ratio,
    format_size,
    format_size_pair,
)

STATES: tuple[State, ...] = ("metadata", "checking", "downloading", "seeding", "paused",
                             "queued", "error")
# Кнопки на карточке торрента.
ACTIONS = ("pause", "resume", "folder", "more")
# Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из ACTIONS.
MENU_ITEMS = ("move_top", "priority", "copy_magnet", "recheck", "remove")
PRIORITIES = ("high", "normal", "low")
# Приоритет файла (как в libtorrent) → ключ словаря.
_FILE_PRIORITY_KEY = {7: "priority.high", 4: "priority.normal", 1: "priority.low",
                      0: "priority.skip"}
# Фильтры слева (как в `torrent_list.FILTERS`) и порядок карточек (как в `Settings.sort_mode`).
FILTER_KEYS = ("all", "downloading", "seeding", "paused", "queued", "error")
SORT_KEYS = ("newest", "name", "size", "progress", "priority")
CONNECTION_KINDS = ("connecting", "online", "no_incoming", "offline")
THEME_KEYS = ("dark", "light", "system")
ACCENT_KEYS = ("teal", "blue", "purple", "orange", "pink")
ENCRYPTION_KEYS = ("prefer", "require")
_SETTINGS_SECTION_KEYS = ("general", "speed", "appearance", "expert", "categories")


def state_label(state: State) -> str:
    """Метка состояния на карточке: «Скачивается», «На паузе»…"""
    return t(f"state.{state}")


def state_labels() -> dict[State, str]:
    return {s: state_label(s) for s in STATES}


def action_label(key: str) -> str:
    return t(f"action.{key}")


def action_labels() -> dict[str, str]:
    return {k: action_label(k) for k in ACTIONS}


def menu_label(key: str) -> str:
    return t(f"menu.{key}")


def menu_labels() -> dict[str, str]:
    return {k: menu_label(k) for k in MENU_ITEMS}


def priority_label(priority: str) -> str:
    return t(f"priority.{priority}")


def priority_labels() -> dict[str, str]:
    return {p: priority_label(p) for p in PRIORITIES}


def priority_hint(priority: str) -> str:
    return t(f"priority.hint.{priority}")


def priority_hints() -> dict[str, str]:
    return {p: priority_hint(p) for p in PRIORITIES}


def file_priority_label(priority: int) -> str:
    return t(_FILE_PRIORITY_KEY[priority])


def file_priority_labels() -> dict[int, str]:
    return {p: file_priority_label(p) for p in _FILE_PRIORITY_KEY}


def filter_label(key: str) -> str:
    return t(f"filter.{key}")


def sort_labels() -> dict[str, str]:
    return {k: t(f"sort.{k}") for k in SORT_KEYS}


def connection_label(kind: str) -> str:
    return t(f"connection.{kind}")


# Панель выбранного торрента (под списком).
def details_tabs() -> dict[str, str]:
    return {"files": t("details.files"), "details": t("details.details")}


def file_columns() -> tuple[str, ...]:
    return tuple(t(f"details.column.{k}") for k in ("name", "size", "done", "priority"))


def tracker_columns() -> tuple[str, ...]:
    return t("details.column.address"), t("details.column.state")


def peer_columns() -> tuple[str, ...]:
    return (t("details.column.address"), t("details.column.client"), "↓", "↑",
            t("details.column.have"))


def expert_texts() -> tuple[str, ...]:
    """Строки «для опытных»: во вкладке «Подробнее» (подсказка про отдачу, блок «Для опытных»)
    и в разделе настроек «Для опытных». Проверка запрещённых слов главного экрана их не
    касается; на главный экран они не попадают."""
    return tuple(t(k) for k in ("details.ratio_hint", "details.advanced_hint", "details.hash",
                                "details.trackers", "settings.dht", "settings.dht_hint"))


# Окно «Настройки».
def settings_sections() -> tuple[str, ...]:
    return tuple(t(f"settings.section.{k}") for k in _SETTINGS_SECTION_KEYS)


def theme_labels() -> dict[str, str]:
    return {k: t(f"theme.{k}") for k in THEME_KEYS}


def accent_labels() -> dict[str, str]:
    return {k: t(f"accent.{k}") for k in ACCENT_KEYS}


def text_size_labels() -> tuple[str, str]:
    return t("text_size.normal"), t("text_size.large")


def encryption_labels() -> dict[str, str]:
    return {k: t(f"encryption.{k}") for k in ENCRYPTION_KEYS}


def settings_texts() -> tuple[str, ...]:
    """Все строки окна настроек, кроме `expert_texts()`: в них нет жаргона. Шаблоны («{app}»,
    «{error}») — как есть, без подстановки."""
    plain = ["settings.title", *(f"settings.section.{k}" for k in _SETTINGS_SECTION_KEYS),
             "settings.save", "button.cancel", "settings.dir", "button.browse",
             "settings.subfolder", "settings.subfolder_hint", "settings.tray",
             "settings.tray_hint", "settings.assoc", "settings.updates", "settings.updates_hint",
             "settings.limits", "settings.limit_down", "settings.limit_up", "settings.no_limit",
             "settings.queue", "settings.max_down", "settings.max_seed", "settings.max_total",
             "settings.queue_hint", "settings.language", "settings.language_system",
             *(f"theme.{k}" for k in THEME_KEYS), "settings.accent",
             *(f"accent.{k}" for k in ACCENT_KEYS), "settings.text_size", "text_size.normal",
             "text_size.large", "settings.appearance_hint", "settings.port",
             "settings.port_placeholder", "settings.port_hint", "settings.port_error",
             "settings.encryption", *(f"encryption.{k}" for k in ENCRYPTION_KEYS),
             "settings.encryption_hint", "settings.lsd", "settings.lsd_hint", "settings.upnp",
             "settings.upnp_hint", "assoc.done", "assoc.already", "assoc.failed",
             "assoc.settings_failed"]
    return tuple(raw(k) for k in plain)


def subfolder_text(folder: str) -> str:
    """«Сложить в отдельную папку «Ubuntu»»; без имени — просто «Сложить в отдельную папку»."""
    return t("add.subfolder_named", name=folder) if folder else t("add.subfolder")


def files_summary(total: int, count: int) -> str:
    """«5,7 ГБ (2 файла)»."""
    return tp("add.files_summary", count, size=format_size(total))


def selected_text(selected: int, total: int) -> str:
    """«Выбрано 5,7 ГБ из 5,7 ГБ»."""
    return t("add.selected", selected=format_size(selected), total=format_size(total))


def added_text(timestamp: int) -> str:
    """«Добавлен: 07.12.2026 14:05» (местное время); без даты — «Добавлен: —»."""
    if timestamp <= 0:
        return t("details.added_unknown")
    when = QDateTime.fromSecsSinceEpoch(timestamp)  # местное время
    date = QLocale(current()).toString(when, QLocale.FormatType.ShortFormat)
    return t("details.added", date=date)


def ratio_text(ratio: float) -> str:
    """«Отдано: 0,12× от скачанного»."""
    return t("details.ratio", ratio=format_ratio(ratio))


def free_space_text(drive: str, free: int) -> str:
    """«Свободно на D: 412 ГБ» (`drive` — «D:») или «Свободно на диске: 412 ГБ»."""
    if drive.endswith(":"):
        return t("space.free_drive", drive=drive, size=format_size(free))
    return t("space.free_place", place=drive, size=format_size(free))


# Языки, где слова не разделяются пробелами: запрещённое слово ищется в любом месте текста
# («正在做种» — это «做种» внутри строки; границы слова тут не найти).
SUBSTRING_LANGUAGES = frozenset({"zh", "ja"})


@lru_cache(maxsize=None)
def _forbidden_patterns(words: tuple[str, ...],
                        substring: bool = False) -> list[tuple[str, re.Pattern]]:
    if substring:
        return [(w, re.compile(re.escape(w))) for w in words]
    # Запрещено слово (с любым окончанием: «сиды», «пиров»), а не сочетание букв внутри другого
    # слова: в «Скопировать» нет слова «пир».
    return [(w, re.compile(rf"(?<![^\W\d_]){re.escape(w)}")) for w in words]


def fold(text: str) -> str:
    """Текст без учёта регистра для поиска запрещённых слов. `casefold` превращает турецкую
    «İ» в «i» с отдельной точкой сверху (U+0307) — точка убирается: «İzleyici» → «izleyici»."""
    return text.casefold().replace("\u0307", "")


def forbidden_words(text: str) -> list[str]:
    """Запрещённые слова текущего языка (`i18n.forbidden()`), с которых начинается
    какое-нибудь слово `text` (без учёта регистра); в китайском и японском — которые есть
    где угодно в `text`."""
    folded = fold(text)
    substring = current() in SUBSTRING_LANGUAGES
    return [w for w, rx in _forbidden_patterns(forbidden(), substring) if rx.search(folded)]


def error_text(v: TorrentView) -> str:
    if v.error_kind == "no_access":
        return t("error.no_access", path=v.save_path)
    if v.error_kind == "not_found":
        return t("error.not_found", path=v.save_path)
    if v.error_kind == "disk_full":
        return t("error.disk_full")
    return t("error.other", error=v.error)


def remaining(eta: int | None) -> str:
    """«Осталось 10 мин 23 с»."""
    return t("status.remaining", eta=format_eta(eta))


def can_relocate(v: TorrentView) -> bool:
    return v.error_kind in ("no_access", "not_found")


def display_state(v: TorrentView) -> State:
    """Состояние, каким его видит пользователь (метка, фильтр, двойной щелчок). Готовый
    торрент, которого очередь пока не пускает раздавать, — «Готово», а не «В очереди»."""
    if v.state == "queued" and v.progress >= 1:
        return "seeding"
    return v.state


SEED_LIMIT_KEYS = ("none", "ratio1", "24h", "7d")


def seed_limit_label(key: str | None) -> str:
    """«Раздавать до…»: None — «Как в настройках»."""
    return t("seed.default" if key is None else f"seed.{key}")


def status_line(v: TorrentView, stalled: bool) -> str:
    if v.moving:
        return t("status.moving")
    if v.state == "paused" and v.seed_done:
        return t("status.seed_done")
    if v.private_share and v.state == "seeding":
        return t("status.link_only")
    if v.stream and v.state == "downloading":
        if v.stream == "ready":
            return t("status.stream_ready")
        return t("status.stream_preparing", percent=format_percent(v.stream_ready))
    if v.state in ("metadata", "checking", "seeding", "paused"):
        return t(f"status.{v.state}")
    if v.state == "downloading":
        if v.seeds + v.peers == 0:
            return t("status.searching")
        if stalled:
            return t("status.stalled")
        return t("status.downloading")
    if v.state == "queued":
        if display_state(v) == "seeding":
            return t("status.queued_done")
        if v.waiting_for:
            return t("status.queued_after", name=v.waiting_for)
        return t("status.queued")
    return error_text(v)


def size_line(v: TorrentView) -> str:
    """«3,6 из 5,7 ГБ · 63 %»; готовый — «Готово · 358 МБ»."""
    if v.total_size <= 0:
        return t("size.unknown")
    if v.state == "seeding" or v.progress >= 1:
        return t("size.done", size=format_size(v.total_size))
    pair = format_size_pair(int(v.progress * v.total_size), v.total_size)
    return f"{pair} · {format_percent(v.progress)}"


def people(n: int) -> str:
    """«Подключено 5 человек»."""
    return tp("people.count", n)
