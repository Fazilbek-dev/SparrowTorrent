"""Расписание тихого режима и ручной щелчок (без Qt, время подставляется)."""

from dataclasses import replace
from datetime import datetime

from torrentclient.quiet import is_quiet, next_change, scheduled, toggle
from torrentclient.settings import Settings

WEEKDAYS = 0b0011111
ALL_DAYS = 0b1111111
# 2026-12-07 — понедельник.
MON, TUE, WED, FRI, SAT, SUN = 7, 8, 9, 11, 12, 13


def at(day: int, hh: int, mm: int = 0) -> datetime:
    return datetime(2026, 12, day, hh, mm)


def sched(frm="09:00", to="18:00", days=WEEKDAYS, **kw) -> Settings:
    return Settings(quiet_schedule=True, quiet_from=frm, quiet_to=to, quiet_days=days, **kw)


def test_weekday_daytime():
    s = sched()
    assert scheduled(s, at(MON, 10)) and not scheduled(s, at(MON, 8, 59))
    assert not scheduled(s, at(MON, 18)) and not scheduled(s, at(SAT, 10))


def test_no_schedule_is_never_quiet():
    assert not scheduled(Settings(), at(MON, 10))
    assert next_change(Settings(), at(MON, 10)) is None


def test_overnight_belongs_to_start_day():
    s = sched("23:00", "07:00", days=1 << 4)  # только пятница
    assert scheduled(s, at(SAT, 3))
    assert not scheduled(s, at(SAT, 23, 30)) and not scheduled(s, at(SUN, 3))
    assert not scheduled(s, at(FRI, 22))


def test_same_time_means_24h_and_joins():
    s = sched("09:00", "09:00")
    assert not scheduled(s, at(MON, 8))
    assert scheduled(s, at(TUE, 8)) and scheduled(s, at(SAT, 8))
    assert not scheduled(s, at(SAT, 9))
    assert next_change(s, at(WED, 12)) == at(SAT, 9)


def test_next_change():
    s = sched()
    assert next_change(s, at(MON, 10)) == at(MON, 18)
    assert next_change(s, at(FRI, 20)) == datetime(2026, 12, 14, 9)
    assert next_change(sched("09:00", "09:00", days=ALL_DAYS), at(WED, 12)) is None


def test_week_wraps_sunday_to_monday():
    s = sched("22:00", "02:00", days=1 << 6)  # воскресенье
    assert scheduled(s, datetime(2026, 12, 14, 1))  # ночь с Вс на Пн
    assert next_change(s, at(SAT, 12)) == at(SUN, 22)


def test_toggle_off_inside_interval_lasts_until_end():
    s = sched()
    s = toggle(s, at(MON, 10))
    assert s.quiet_manual == "off"
    assert s.quiet_manual_until == int(at(MON, 18).timestamp())
    assert not is_quiet(s, at(MON, 12))
    assert not is_quiet(s, at(MON, 19))
    assert is_quiet(s, at(TUE, 10))


def test_toggle_on_outside_interval_then_schedule_continues():
    s = toggle(sched(), at(MON, 7))
    assert is_quiet(s, at(MON, 8)) and is_quiet(s, at(MON, 12))
    assert not is_quiet(s, at(MON, 19))


def test_toggle_without_schedule_is_permanent():
    s = toggle(Settings(), at(MON, 10))
    assert (s.quiet_manual, s.quiet_manual_until) == ("on", 0)
    assert is_quiet(s, at(SAT, 3))
    s = toggle(s, at(SAT, 3))
    assert s.quiet_manual == "off" and not is_quiet(s, at(SAT, 4))


def test_expired_manual_is_ignored():
    s = replace(sched(), quiet_manual="off", quiet_manual_until=int(at(MON, 9).timestamp()))
    assert is_quiet(s, at(MON, 10))
