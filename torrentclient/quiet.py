"""Тихий режим: тихо ли сейчас — по расписанию и последнему щелчку по черепахе. Без Qt;
время передаётся (`now`), поэтому всё проверяется тестами.

Расписание: для каждого отмеченного дня недели (`quiet_days`, бит 0 — понедельник) — интервал с
`quiet_from` этого дня до `quiet_to` (если «до» не позже «с» — следующего дня; «с» = «до» — 24
часа). Стыкующиеся интервалы сливаются: стык — не смена состояния. Щелчок действует до ближайшей
смены состояния по расписанию (`quiet_manual_until`; 0 — пока его не отменят).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, time, timedelta

from torrentclient.settings import Settings

ALL_DAYS = 0b1111111
WINDOW_DAYS = 8  # интервалы строятся на столько дней назад и вперёд — с запасом на неделю


def _clock(text: str) -> time:
    try:
        hh, mm = text.split(":")
        return time(int(hh), int(mm))
    except (ValueError, TypeError):
        return time(0, 0)


def _intervals(s: Settings, now: datetime) -> list[tuple[datetime, datetime]]:
    """Слитые интервалы расписания вокруг `now` (по возрастанию)."""
    start_t, end_t = _clock(s.quiet_from), _clock(s.quiet_to)
    raw = []
    base = datetime.combine(now.date(), time(0, 0))
    for offset in range(-WINDOW_DAYS, WINDOW_DAYS + 1):
        day = base + timedelta(days=offset)
        if not s.quiet_days & (1 << day.weekday()):
            continue
        start = datetime.combine(day.date(), start_t)
        end = datetime.combine(day.date(), end_t)
        if end <= start:
            end += timedelta(days=1)
        raw.append((start, end))
    merged: list[tuple[datetime, datetime]] = []
    for start, end in sorted(raw):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _always(s: Settings) -> bool:
    return s.quiet_days & ALL_DAYS == ALL_DAYS and _clock(s.quiet_from) == _clock(s.quiet_to)


def scheduled(s: Settings, now: datetime) -> bool:
    """Тихо ли по расписанию (без расписания — никогда)."""
    if not s.quiet_schedule or not s.quiet_days & ALL_DAYS:
        return False
    if _always(s):
        return True
    return any(start <= now < end for start, end in _intervals(s, now))


def next_change(s: Settings, now: datetime) -> datetime | None:
    """Ближайший момент после `now`, когда состояние по расписанию меняется; None — никогда."""
    if not s.quiet_schedule or not s.quiet_days & ALL_DAYS or _always(s):
        return None
    for start, end in _intervals(s, now):
        if start > now:
            return start
        if end > now:
            return end
    return None


def is_quiet(s: Settings, now: datetime) -> bool:
    if s.quiet_manual and (s.quiet_manual_until == 0 or now.timestamp() < s.quiet_manual_until):
        return s.quiet_manual == "on"
    return scheduled(s, now)


def toggle(s: Settings, now: datetime) -> Settings:
    """Щелчок по черепахе: обратное текущему состояние — до ближайшей смены по расписанию."""
    change = next_change(s, now)
    return replace(s, quiet_manual="off" if is_quiet(s, now) else "on",
                   quiet_manual_until=int(change.timestamp()) if change is not None else 0)
