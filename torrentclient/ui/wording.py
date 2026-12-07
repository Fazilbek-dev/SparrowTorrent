"""Простые слова для состояний торрентов (русский интерфейс, без жаргона)."""
from __future__ import annotations

import re
from datetime import datetime

from torrentclient.engine import State, TorrentView
from torrentclient.ui.formatting import (
    NBSP,
    format_eta,
    format_percent,
    format_ratio,
    format_size,
    format_size_pair,
    plural,
)

STATE_LABEL: dict[State, str] = {
    "metadata": "Сведения",
    "checking": "Проверка",
    "downloading": "Скачивается",
    "seeding": "Готово",
    "paused": "На паузе",
    "queued": "В очереди",
    "error": "Ошибка",
}

# Готовый торрент ждёт в очереди, пока освободится место для раздачи.
QUEUED_DONE = "Раздача начнётся, когда освободится место"

RELOCATE_NOTE = (
    "Скачанное в старой папке недоступно. Выберите новую папку: если вы перенесли туда "
    "файлы, они найдутся, иначе скачивание начнётся заново."
)

# Кнопки на карточке торрента.
ACTION_LABEL = {
    "pause": "Пауза",
    "resume": "Продолжить",
    "folder": "Открыть папку",
    "more": "Ещё",
}
RELOCATE_BUTTON = "Выбрать другую папку"
# Кнопки пояснения перед выбором новой папки.
RELOCATE_CHOOSE = "Выбрать папку…"
RELOCATE_CANCEL = "Отмена"

# Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из ACTION_LABEL.
MENU_LABEL = {
    "move_top": "Скачивать первым",
    "priority": "Приоритет",
    "copy_magnet": "Скопировать magnet-ссылку",
    "recheck": "Проверить файлы",
    "remove": "Удалить…",
}
OPEN_FOLDER_FAILED = "Не удалось открыть папку {path}: {error}"

PRIORITY_LABEL = {"high": "Высокий", "normal": "Обычный", "low": "Низкий"}
PRIORITY_HINT = {
    "high": "Высокий — начнёт качаться сразу, остальные подождут",
    "normal": "Обычный — в порядке очереди",
    "low": "Низкий — начнёт, когда освободится место",
}
FILE_PRIORITY_LABEL = {7: "Высокий", 4: "Обычный", 1: "Низкий", 0: "Не скачивать"}

# Фильтры слева (ключи — как в `torrent_list.FILTERS`).
FILTER_LABEL = {
    "all": "Все",
    "downloading": "Качаются",
    "seeding": "Раздаются",
    "paused": "На паузе",
    "queued": "В очереди",
    "error": "С ошибкой",
}
SIDEBAR_TITLE = "Торренты"
SPEED_NOW = "Скорость сейчас"
SPEED_IN = "вход"
SPEED_OUT = "выход"

# Порядок карточек (ключи — как в `Settings.sort_mode`).
SORT_LABEL = {
    "newest": "Сначала новые",
    "name": "По названию",
    "size": "По размеру",
    "progress": "По готовности",
    "priority": "По приоритету",
}

# Пустой список.
EMPTY_TITLE = "Здесь появятся ваши загрузки"
EMPTY_HINT = "или перетащите .torrent-файл в окно"
NOTHING_FOUND = "Ничего не найдено"

# Строка состояния: связь с сетью.
CONNECTION_LABEL = {
    "connecting": "Подключаемся…",
    "online": "Подключено к сети",
    "no_incoming": "Нет входящих подключений — скачивание может быть медленнее",
    "offline": "Нет сети",
}
NO_INCOMING_TIP = ("Скорость может быть ниже. Включите UPnP на роутере или пробросьте "
                   "порт {port} вручную.")
OFFLINE_TIP = "Не удаётся связаться ни с кем. Проверьте подключение к интернету."
LIMIT_TIP = "Нажмите, чтобы изменить лимит"


# Панель выбранного торрента (под списком). Её строки, кроме EXPERT_TEXTS ниже, — как на
# главном экране, без жаргона.
DETAILS_TAB = {"files": "Файлы", "details": "Подробнее"}
FILE_COLUMNS = ("Имя", "Размер", "Готово", "Приоритет")
# Приоритет папки, у файлов которой приоритеты разные.
FILE_PRIORITY_MIXED = "Разный"
LOCATION_TITLE = "Где лежит"
ADVANCED_TITLE = "Для опытных"
COPY_BUTTON = "Скопировать"
PEERS_TITLE = "Участники"
TRACKER_COLUMNS = ("Адрес", "Состояние")
PEER_COLUMNS = ("Адрес", "Программа", "↓", "↑", "Есть у них")

# Строки «для опытных»: по спецификации («Панель выбранного торрента») во вкладке «Подробнее»
# можно назвать трекеры и хеш — в подсказке про отдачу и в свёрнутом блоке «Для опытных».
# Проверка FORBIDDEN (главный экран: карточки, фильтры, строка состояния, меню торрента) их не
# касается; на главный экран они не попадают.
RATIO_HINT = "Важно только на закрытых трекерах"
ADVANCED_HINT = "хеш, трекеры, люди"
HASH_TITLE = "Хеш"
TRACKERS_TITLE = "Трекеры"
# Раздел настроек «Для опытных» по спецификации называет DHT и трекер (пояснение в одну строку).
SETTINGS_DHT = "DHT"
SETTINGS_DHT_HINT = "Поиск участников без трекера"
EXPERT_TEXTS = (RATIO_HINT, ADVANCED_HINT, HASH_TITLE, TRACKERS_TITLE,
                SETTINGS_DHT, SETTINGS_DHT_HINT)


# Окно «Добавить торрент».
ADD_TITLE = "Добавить торрент"
ADD_MAGNET_TITLE = "Magnet-ссылка"  # вместо названия, если в ссылке его нет
ADD_SAVE_TO = "Сохранить в"
ADD_BROWSE = "Обзор…"
ADD_SUBFOLDER = "Сложить в отдельную папку"
ADD_SUBFOLDER_HINT = "Если выключить, файлы окажутся прямо в выбранной папке"
ADD_SELECT_ALL = "Выбрать все"
ADD_CLEAR_ALL = "Снять все"
ADD_START = "Начать сразу"
ADD_FIRST = "Скачивать первым"
ADD_BUTTON = "Добавить"
ADD_CANCEL = "Отмена"
ADD_NO_FILES_YET = "Список файлов появится, когда программа получит сведения о торренте"
# Подсказка о месте на диске под полем «Сохранить в».
SPACE_ENOUGH = "{free} — хватит"
SPACE_SHORT = "Не хватит места: нужно ещё {size}"


# Окно «Настройки». «DHT» и его пояснение — в EXPERT_TEXTS выше.
SETTINGS_TITLE = "Настройки"
SETTINGS_SECTIONS = ("Основные", "Скорость", "Внешний вид", "Для опытных")
SETTINGS_SAVE = "Сохранить"
SETTINGS_CANCEL = "Отмена"
# «Основные».
SETTINGS_DIR = "Папка загрузки"
SETTINGS_BROWSE = "Обзор…"
SETTINGS_SUBFOLDER = "Складывать каждый торрент в отдельную папку"
SETTINGS_SUBFOLDER_HINT = "Можно поменять для каждого торрента при добавлении"
SETTINGS_TRAY = "Крестик сворачивает в трей"
SETTINGS_TRAY_HINT = "Закачки продолжатся; выйти можно из меню значка у часов"
SETTINGS_ASSOC = "Открывать .torrent и magnet этой программой"
SETTINGS_UPDATES = "Проверять обновления автоматически"
SETTINGS_UPDATES_HINT = "Раз в день; обновление ставится только после вашего согласия"
# «Скорость».
SETTINGS_LIMITS = "Ограничение скорости"
SETTINGS_LIMIT_DOWN = "Ограничить скачивание до"
SETTINGS_LIMIT_UP = "Ограничить отдачу до"
SETTINGS_NO_LIMIT = "без ограничения"
SETTINGS_QUEUE = "Сколько торрентов работает одновременно"
SETTINGS_MAX_DOWN = "Одновременно качать"
SETTINGS_MAX_SEED = "Одновременно раздавать"
SETTINGS_MAX_TOTAL = "Всего активных"
SETTINGS_QUEUE_HINT = "Остальные ждут «В очереди» и начнут сами, когда освободится место"
# «Внешний вид».
THEME_LABEL = {"dark": "Тёмная", "light": "Светлая", "system": "Как в Windows"}
SETTINGS_ACCENT = "Цвет акцента"
ACCENT_LABEL = {"teal": "Бирюзовый", "blue": "Синий", "purple": "Фиолетовый",
                "orange": "Оранжевый", "pink": "Розовый"}
SETTINGS_TEXT_SIZE = "Размер текста"
TEXT_SIZE_LABEL = ("Обычный", "Крупный")
SETTINGS_APPEARANCE_HINT = "Изменения видны сразу; «Отмена» вернёт прежний вид"
# «Для опытных».
SETTINGS_PORT = "Порт"
SETTINGS_PORT_PLACEHOLDER = "выберется автоматически"
SETTINGS_PORT_HINT = "0 — выбрать автоматически"
SETTINGS_PORT_ERROR = "Порт: 0 или число от {low} до {high}"
SETTINGS_ENCRYPTION = "Шифрование"
SETTINGS_ENCRYPTION_CHOICES = {"prefer": "Предпочитать", "require": "Требовать"}
SETTINGS_ENCRYPTION_HINT = "«Требовать» — только с шифрованием, но участников меньше"
SETTINGS_LSD = "LSD"
SETTINGS_LSD_HINT = "Поиск участников в домашней сети"
SETTINGS_UPNP = "UPnP и NAT-PMP"
SETTINGS_UPNP_HINT = "Автоматически открыть порт на роутере"
# Сообщения кнопки ассоциаций.
ASSOC_DONE = ("Готово. Если .torrent-файлы открываются другой программой, Windows попросит "
              "выбрать приложение — выберите «{app}».")
ASSOC_ALREADY = ("Готово. Файлы .torrent открываются программой «{app}». При первом клике по "
                 "magnet-ссылке браузер спросит разрешение — это нормально.")
ASSOC_FAILED = "Не удалось зарегистрировать программу: {error}"
ASSOC_SETTINGS_FAILED = "Не удалось открыть настройки Windows: {error}"

# Все строки окна настроек, кроме EXPERT_TEXTS: в них нет жаргона.
SETTINGS_TEXTS = (
    SETTINGS_TITLE, *SETTINGS_SECTIONS, SETTINGS_SAVE, SETTINGS_CANCEL,
    SETTINGS_DIR, SETTINGS_BROWSE, SETTINGS_SUBFOLDER, SETTINGS_SUBFOLDER_HINT, SETTINGS_TRAY,
    SETTINGS_TRAY_HINT, SETTINGS_ASSOC, SETTINGS_UPDATES, SETTINGS_UPDATES_HINT,
    SETTINGS_LIMITS, SETTINGS_LIMIT_DOWN, SETTINGS_LIMIT_UP, SETTINGS_NO_LIMIT, SETTINGS_QUEUE,
    SETTINGS_MAX_DOWN, SETTINGS_MAX_SEED, SETTINGS_MAX_TOTAL, SETTINGS_QUEUE_HINT,
    *THEME_LABEL.values(), SETTINGS_ACCENT, *ACCENT_LABEL.values(),
    SETTINGS_TEXT_SIZE, *TEXT_SIZE_LABEL, SETTINGS_APPEARANCE_HINT,
    SETTINGS_PORT, SETTINGS_PORT_PLACEHOLDER, SETTINGS_PORT_HINT, SETTINGS_PORT_ERROR,
    SETTINGS_ENCRYPTION, *SETTINGS_ENCRYPTION_CHOICES.values(), SETTINGS_ENCRYPTION_HINT,
    SETTINGS_LSD, SETTINGS_LSD_HINT, SETTINGS_UPNP, SETTINGS_UPNP_HINT,
    ASSOC_DONE, ASSOC_ALREADY, ASSOC_FAILED, ASSOC_SETTINGS_FAILED,
)


def subfolder_text(folder: str) -> str:
    """«Сложить в отдельную папку «Ubuntu»»; без имени — просто «Сложить в отдельную папку»."""
    return f"{ADD_SUBFOLDER} «{folder}»" if folder else ADD_SUBFOLDER


def files_summary(total: int, count: int) -> str:
    """«5,7 ГБ (2 файла)»."""
    return f"{format_size(total)} ({count} {plural(count, 'файл', 'файла', 'файлов')})"


def selected_text(selected: int, total: int) -> str:
    """«Выбрано 5,7 ГБ из 5,7 ГБ»."""
    return f"Выбрано {format_size(selected)} из {format_size(total)}"


def added_text(timestamp: int) -> str:
    """«Добавлен: 07.12.2026 14:05» (местное время); без даты — «Добавлен: —»."""
    if timestamp <= 0:
        return "Добавлен: —"
    return f"Добавлен: {datetime.fromtimestamp(timestamp):%d.%m.%Y %H:%M}"


def ratio_text(ratio: float) -> str:
    """«Отдано: 0,12× от скачанного»."""
    return f"Отдано: {format_ratio(ratio)} от скачанного"


def free_space_text(drive: str, free: int) -> str:
    """«Свободно на D: 412 ГБ» (`drive` — «D:») или «Свободно на диске: 412 ГБ»."""
    sep = " " if drive.endswith(":") else ": "
    return f"Свободно на {drive}{sep}{format_size(free)}"


# Слова, которых не должно быть на главном экране.
FORBIDDEN = ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")
# Запрещено слово (с любым окончанием: «сиды», «пиров»), а не сочетание букв внутри другого
# слова: в «Скопировать» нет слова «пир».
_FORBIDDEN_RE = [(w, re.compile(rf"(?<![^\W\d_]){w}")) for w in FORBIDDEN]


def forbidden_words(text: str) -> list[str]:
    """Запрещённые слова, с которых начинается какое-нибудь слово `text` (без учёта регистра)."""
    folded = text.casefold()
    return [w for w, rx in _FORBIDDEN_RE if rx.search(folded)]


def error_text(v: TorrentView) -> str:
    if v.error_kind == "no_access":
        return f"Нет доступа к папке {v.save_path}"
    if v.error_kind == "not_found":
        return f"Папка не найдена: {v.save_path}"
    if v.error_kind == "disk_full":
        return "На диске закончилось место"
    return f"Ошибка: {v.error}"


def remaining(eta: int | None) -> str:
    """«Осталось 10 мин 23 с»."""
    return f"Осталось {format_eta(eta)}"


def can_relocate(v: TorrentView) -> bool:
    return v.error_kind in ("no_access", "not_found")


def display_state(v: TorrentView) -> State:
    """Состояние, каким его видит пользователь (метка, фильтр, двойной щелчок). Готовый
    торрент, которого очередь пока не пускает раздавать, — «Готово», а не «В очереди»."""
    if v.state == "queued" and v.progress >= 1:
        return "seeding"
    return v.state


def status_line(v: TorrentView, stalled: bool) -> str:
    if v.state == "metadata":
        return "Получаем сведения о торренте…"
    if v.state == "checking":
        return "Проверяем скачанные файлы…"
    if v.state == "downloading":
        if v.seeds + v.peers == 0:
            return "Ищем, у кого скачать…"
        if stalled:
            return "Ждём участников…"
        return "Скачивается"
    if v.state == "seeding":
        return "Раздаётся другим"
    if v.state == "paused":
        return "Остановлено вручную"
    if v.state == "queued":
        if display_state(v) == "seeding":
            return QUEUED_DONE
        if v.waiting_for:
            return f"Продолжит после „{v.waiting_for}“"
        return "Начнётся, когда закончатся другие"
    return error_text(v)


def size_line(v: TorrentView) -> str:
    """«3,6 из 5,7 ГБ · 63 %»; готовый — «Готово · 358 МБ»."""
    if v.total_size <= 0:
        return "Размер пока неизвестен"
    if v.state == "seeding" or v.progress >= 1:
        return f"Готово · {format_size(v.total_size)}"
    pair = format_size_pair(int(v.progress * v.total_size), v.total_size)
    return f"{pair} · {format_percent(v.progress)}"


def people(n: int) -> str:
    verb = "Подключён" if plural(n, "1", "2", "5") == "1" else "Подключено"
    return f"{verb} {n} {plural(n, 'человек', 'человека', 'человек')}"
