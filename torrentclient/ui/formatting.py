"""Human-readable formatting of sizes, speeds, ETAs and ratios (Russian UI)."""

_UNITS = ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ")
NBSP = " "


def _number(value: float) -> str:
    """Меньше 100 — один знак после запятой, от 100 — целое; запятая как разделитель."""
    if round(value, 1) < 100:
        return f"{value:.1f}".replace(".", ",")
    return f"{value:.0f}"


def format_size(n: int) -> str:
    if n < 1024:
        return f"{n}{NBSP}Б"
    value = float(n)
    unit = 0
    while round(value) >= 1024 and unit < len(_UNITS) - 1:
        value /= 1024
        unit += 1
    return f"{_number(value)}{NBSP}{_UNITS[unit]}"


def format_size_pair(done: int, total: int) -> str:
    """«3,6 из 5,7 ГБ»: скачанное — в той же единице, что и общий размер; ничего не скачано —
    «0 из 1,4 ГБ», как в макете."""
    total_text = format_size(total)
    unit = total_text.rsplit(NBSP, 1)[1]
    index = _UNITS.index(unit)
    done_text = str(int(done)) if index == 0 or done <= 0 else _number(done / 1024**index)
    return f"{done_text} из {total_text}"


def format_speed(bps: int) -> str:
    if bps <= 0:
        return ""
    return f"{format_size(bps)}/с"


def format_rate(bps: int) -> str:
    """Скорость для сводок (боковая панель, строка состояния, трей): при нуле — «0 Б/с»."""
    return format_speed(bps) or f"0{NBSP}Б/с"


def format_bits(bps: int) -> str:
    """Скорость в мегабитах, как её называет провайдер: «≈ 32 Мбит/с»."""
    if bps <= 0:
        return ""
    mbit = bps * 8 / 1_000_000
    text = f"{mbit:.1f}".replace(".", ",") if round(mbit, 1) < 10 else f"{mbit:.0f}"
    return f"≈{NBSP}{text}{NBSP}Мбит/с"


def format_eta(seconds: int | None) -> str:
    if seconds is None:
        return "—"
    seconds = max(seconds, 0)
    if seconds < 60:
        return f"{seconds}{NBSP}с"
    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}{NBSP}мин {sec:02d}{NBSP}с"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}{NBSP}ч {minutes:02d}{NBSP}мин {sec:02d}{NBSP}с"
    days, hours = divmod(hours, 24)
    return f"{days}{NBSP}дн {hours}{NBSP}ч"


def format_ratio(r: float) -> str:
    return f"{r:.2f}".replace(".", ",") + "×"


def format_percent(progress: float) -> str:
    return f"{int(round(progress * 100, 6))}{NBSP}%"


def plural(n: int, one: str, few: str, many: str) -> str:
    """Форма слова для числа n: 1 торрент, 2 торрента, 5 торрентов."""
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many
