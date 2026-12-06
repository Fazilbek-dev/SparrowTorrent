"""Human-readable formatting of sizes, speeds, ETAs and ratios (Russian UI)."""

_UNITS = ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ")


def format_size(n: int) -> str:
    if n < 1024:
        return f"{n} Б"
    value = float(n)
    unit = 0
    while value >= 1024 and unit < len(_UNITS) - 1:
        value /= 1024
        unit += 1
    return f"{value:.1f} {_UNITS[unit]}"


def format_speed(bps: int) -> str:
    if bps <= 0:
        return "—"
    return f"{format_size(bps)}/с"


def format_eta(seconds: int | None) -> str:
    if seconds is None:
        return "—"
    if seconds < 60:
        return "< 1 мин"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} мин"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours} ч {minutes} мин"
    days, hours = divmod(hours, 24)
    return f"{days} д {hours} ч"


def format_ratio(r: float) -> str:
    return f"{r:.2f}"


def plural(n: int, one: str, few: str, many: str) -> str:
    """Форма слова для числа n: 1 торрент, 2 торрента, 5 торрентов."""
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many
