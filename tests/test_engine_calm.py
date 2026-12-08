"""Спокойная работа в движке: тихие ограничения, «Раздавать до…», просмотр во время загрузки."""

from torrentclient.engine import _settings_pack
from torrentclient.settings import Settings

KIB = 1024


# --- тихий режим ---

def test_quiet_limits_replace_normal_ones():
    s = Settings(listen_port=50000, download_limit_kib=500, upload_limit_kib=100,
                 quiet_down_kib=1024, quiet_up_kib=205)
    p = _settings_pack(s, quiet=True)
    assert (p["download_rate_limit"], p["upload_rate_limit"]) == (1024 * KIB, 205 * KIB)
    p = _settings_pack(s)
    assert (p["download_rate_limit"], p["upload_rate_limit"]) == (500 * KIB, 100 * KIB)


def test_quiet_zero_means_no_limit():
    s = Settings(listen_port=50000, download_limit_kib=500, quiet_down_kib=0)
    assert _settings_pack(s, quiet=True)["download_rate_limit"] == 0


def test_engine_set_quiet(make_engine):
    e = make_engine("data", Settings(quiet_down_kib=1024, quiet_up_kib=205,
                                     download_limit_kib=300))
    assert e.quiet is False
    e.set_quiet(True)
    assert e.quiet is True
    assert e._ses.get_settings()["download_rate_limit"] == 1024 * KIB
    e.apply_settings(Settings(listen_port=e._settings.listen_port, quiet_down_kib=2048))
    assert e._ses.get_settings()["download_rate_limit"] == 2048 * KIB
    e.set_quiet(False)
    assert e._ses.get_settings()["download_rate_limit"] == 0


# --- «Раздавать до…» ---

import os  # noqa: E402
import time  # noqa: E402

import pytest  # noqa: E402
from conftest import make_payload, wait_until  # noqa: E402

from torrentclient.engine import TorrentRemoved, seed_limit_reached  # noqa: E402

DAY = 86400


@pytest.mark.parametrize("limit,up,wanted,secs,expected", [
    ("none", 10**9, 1, 10**9, False),
    ("ratio1", 99, 100, 0, False), ("ratio1", 100, 100, 0, True), ("ratio1", 5, 0, 0, False),
    ("24h", 0, 100, DAY - 1, False), ("24h", 0, 100, DAY, True),
    ("7d", 0, 100, 7 * DAY - 1, False), ("7d", 0, 100, 7 * DAY, True),
])
def test_seed_limit_reached(limit, up, wanted, secs, expected):
    assert seed_limit_reached(limit, up, wanted, secs) is expected


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _seed_and_leech(make_engine, tmp_path, seed_settings):
    payload = make_payload(tmp_path / "p", v1_only=True)
    seed = make_engine("seed", seed_settings)
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(seed, tid).state == "seeding", seed)
    leech = make_engine("leech")
    leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    return seed, leech, tid, payload


def test_found_on_disk_is_not_stopped(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", v1_only=True)
    seed = make_engine("seed", Settings(seed_limit="ratio1"))
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(seed, tid).state == "seeding", seed)
    deadline = time.monotonic() + 2
    wait_until(lambda: time.monotonic() > deadline, seed)
    assert _view(seed, tid).state == "seeding" and not _view(seed, tid).seed_done


def test_ratio_reached_pauses_and_marks_done(make_engine, tmp_path):
    seed, leech, tid, _ = _seed_and_leech(make_engine, tmp_path, Settings(seed_limit="ratio1"))
    wait_until(lambda: _view(seed, tid).state == "paused", seed, leech)
    assert _view(seed, tid).seed_done
    seed.pause_all()
    seed.resume_all()
    deadline = time.monotonic() + 1
    wait_until(lambda: time.monotonic() > deadline, seed)
    assert _view(seed, tid).state == "paused"  # «Продолжить все» не снимает ограничение
    seed.resume([tid])
    assert seed.seed_limit(tid) == "none"
    wait_until(lambda: _view(seed, tid).state == "seeding", seed)
    assert not _view(seed, tid).seed_done


def test_ratio_reached_removes_but_keeps_files(make_engine, tmp_path):
    s = Settings(seed_limit="ratio1", seed_after="remove")
    seed, leech, tid, payload = _seed_and_leech(make_engine, tmp_path, s)
    events = []
    wait_until(lambda: any(isinstance(ev, TorrentRemoved) and ev.tid == tid for ev in events),
               seed, leech, events=events)
    assert all(v.tid != tid for v in seed.torrents())
    assert any(os.scandir(payload.parent / "Сериал S01"))


def test_own_limit_beats_settings(make_engine, tmp_path):
    seed, leech, tid, _ = _seed_and_leech(make_engine, tmp_path, Settings(seed_limit="none"))
    seed.set_seed_limit([tid], "ratio1")
    assert seed.seed_limit(tid) == "ratio1"
    wait_until(lambda: _view(seed, tid).state == "paused", seed, leech)
    seed.set_seed_limit([tid], None)
    assert seed.seed_limit(tid) is None


def test_downloading_torrent_is_not_touched(make_engine, tmp_path):
    seed, leech, tid, _ = _seed_and_leech(make_engine, tmp_path, Settings())
    leech.set_seed_limit([tid], "24h")
    leech._seed_stats[tid] = (0, 1, 10 * DAY, time.monotonic())  # будто давно «раздаётся»
    leech.poll()
    assert _view(leech, tid).state != "paused" or not _view(leech, tid).seed_done
