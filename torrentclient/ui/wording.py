"""Простые слова для состояний торрентов (русский интерфейс, без жаргона)."""
from __future__ import annotations

from torrentclient.engine import State, TorrentView
from torrentclient.ui.formatting import (
    _UNITS,
    NBSP,
    _number,
    format_percent,
    format_size,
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

RELOCATE_NOTE = (
    "Скачанное в старой папке недоступно. Выберите новую папку: если вы перенесли туда "
    "файлы, они найдутся, иначе скачивание начнётся заново."
)

PRIORITY_LABEL = {"high": "Высокий", "normal": "Обычный", "low": "Низкий"}
PRIORITY_HINT = {
    "high": "Высокий — начнёт качаться сразу, остальные подождут",
    "normal": "Обычный — в порядке очереди",
    "low": "Низкий — начнёт, когда освободится место",
}
FILE_PRIORITY_LABEL = {7: "Высокий", 4: "Обычный", 1: "Низкий", 0: "Не скачивать"}

# Слова, которых не должно быть на главном экране.
FORBIDDEN = ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")


def error_text(v: TorrentView) -> str:
    if v.error_kind == "no_access":
        return f"Нет доступа к папке {v.save_path}"
    if v.error_kind == "not_found":
        return f"Папка не найдена: {v.save_path}"
    if v.error_kind == "disk_full":
        return "На диске закончилось место"
    return f"Ошибка: {v.error}"


def can_relocate(v: TorrentView) -> bool:
    return v.error_kind in ("no_access", "not_found")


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
        if v.waiting_for:
            return f"Продолжит после „{v.waiting_for}“"
        return "Начнётся, когда закончатся другие"
    return error_text(v)


def size_line(v: TorrentView) -> str:
    """«3,6 из 5,7 ГБ · 63 %»; готовый — «Готово · 358 МБ»."""
    if v.state == "metadata" and v.total_size == 0:
        return "Размер пока неизвестен"
    if v.state == "seeding" or v.progress >= 1:
        return f"Готово · {format_size(v.total_size)}"
    # Сколько скачано — в той же единице, что и общий размер.
    unit = format_size(v.total_size).rsplit(NBSP, 1)[1]
    index = _UNITS.index(unit)
    done = v.progress * v.total_size
    done_text = str(int(done)) if index == 0 else _number(done / 1024**index)
    total_text = format_size(v.total_size)
    return f"{done_text} из {total_text} · {format_percent(v.progress)}"


def people(n: int) -> str:
    verb = "Подключён" if plural(n, "1", "2", "5") == "1" else "Подключено"
    return f"{verb} {n} {plural(n, 'человек', 'человека', 'человек')}"
