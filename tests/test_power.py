"""Запрет сна и выключение компьютера (вызовы Windows подменяются)."""

import subprocess

import pytest

from torrentclient import power
from torrentclient.engine import TorrentView
from torrentclient.settings import Settings


def _v(tid, state, progress=0.5):
    return TorrentView(tid=tid, name=tid, total_size=1, progress=progress, state=state,
                       down_rate=0, up_rate=0, seeds=0, peers=0, seeds_total=0, peers_total=0,
                       eta=None, ratio=0.0, added=0, save_path="C:/dl", error="")


@pytest.fixture
def calls(monkeypatch):
    got = []
    monkeypatch.setattr(power, "_set_state", lambda flags: got.append(flags) or 1)
    monkeypatch.setattr(power, "_awake", None)
    return got


def test_keep_awake_flags_and_no_repeat(calls):
    power.set_keep_awake(True)
    power.set_keep_awake(True)
    power.set_keep_awake(False)
    assert calls == [0x80000001, 0x80000000]


def test_shutdown_command():
    got = []
    power.shutdown_now(run=lambda *a, **k: got.append((a, k)))
    (args, kwargs), = got
    assert args[0] == ["shutdown", "/s", "/t", "0"]
    assert kwargs.get("creationflags", 0) & subprocess.CREATE_NO_WINDOW


def test_busy():
    assert power.busy([_v("a", "downloading")])
    assert power.busy([_v("a", "metadata")]) and power.busy([_v("a", "checking")])
    assert not power.busy([_v("a", "seeding", 1.0), _v("b", "paused"), _v("c", "queued")])


def test_unfinished():
    assert not power.unfinished([_v("a", "seeding", 1.0)], set(), set())
    assert not power.unfinished([_v("a", "paused")], set(), set())  # пауза человеком
    assert power.unfinished([_v("a", "paused")], {"a"}, set())  # пауза из-за VPN
    assert power.unfinished([_v("a", "paused")], set(), {"a"})  # только программы
    assert not power.unfinished([_v("a", "error")], set(), set())
    assert power.unfinished([_v("a", "queued")], set(), set())
    assert not power.unfinished([_v("a", "queued", 1.0)], set(), set())
    assert power.unfinished([_v("a", "downloading")], set(), set())


def test_keep_awake_setting_default():
    assert Settings().keep_awake is True


def test_moving_counts_as_busy_and_unfinished():
    from dataclasses import replace
    moving = replace(_v("a", "seeding", 1.0), moving=True)
    assert power.busy([moving])
    assert power.unfinished([moving], set(), set())
