"""Человекочитаемые размеры, скорости, время и доли: разделитель, единицы и шаблоны берутся из
`i18n.numbers()` текущего языка (читаются при каждом вызове — язык меняется на лету)."""
from __future__ import annotations

from torrentclient.i18n import numbers, t

NBSP = " "


def _number(value: float) -> str:
    """Меньше 100 — один знак после запятой, от 100 — целое; разделитель — из языка."""
    if round(value, 1) < 100:
        return f"{value:.1f}".replace(".", numbers()["decimal"])
    return f"{value:.0f}"


def format_size(n: int) -> str:
    units = numbers()["units"]
    if n < 1024:
        return f"{n}{NBSP}{units[0]}"
    value = float(n)
    unit = 0
    while round(value) >= 1024 and unit < len(units) - 1:
        value /= 1024
        unit += 1
    return f"{_number(value)}{NBSP}{units[unit]}"


def format_size_pair(done: int, total: int) -> str:
    """«3,6 из 5,7 ГБ»: скачанное — в той же единице, что и общий размер; ничего не скачано —
    «0 из 1,4 ГБ», как в макете."""
    total_text = format_size(total)
    unit = total_text.rsplit(NBSP, 1)[1]
    index = numbers()["units"].index(unit)
    done_text = str(int(done)) if index == 0 or done <= 0 else _number(done / 1024**index)
    return t("size.of", done=done_text, total=total_text)


def format_speed(bps: int) -> str:
    if bps <= 0:
        return ""
    return numbers()["speed"].format(size=format_size(bps))


def format_rate(bps: int) -> str:
    """Скорость для сводок (боковая панель, строка состояния, трей): при нуле — «0 Б/с»."""
    return format_speed(bps) or numbers()["speed"].format(size=format_size(0))


def format_bits(bps: int) -> str:
    """Скорость в мегабитах, как её называет провайдер: «≈ 32 Мбит/с»."""
    if bps <= 0:
        return ""
    mbit = bps * 8 / 1_000_000
    text = f"{mbit:.1f}".replace(".", numbers()["decimal"]) if round(mbit, 1) < 10 else f"{mbit:.0f}"
    return numbers()["bits"].format(n=text)


def format_eta(seconds: int | None) -> str:
    if seconds is None:
        return "—"
    eta = numbers()["eta"]
    seconds = max(int(seconds), 0)
    if seconds < 60:
        return eta["s"].format(s=seconds)
    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return eta["ms"].format(m=minutes, s=sec)
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return eta["hms"].format(h=hours, m=minutes, s=sec)
    days, hours = divmod(hours, 24)
    return eta["dh"].format(d=days, h=hours)


def format_ratio(r: float) -> str:
    return f"{r:.2f}".replace(".", numbers()["decimal"]) + "×"


def format_percent(progress: float) -> str:
    return numbers()["percent"].format(n=int(round(progress * 100, 6)))
