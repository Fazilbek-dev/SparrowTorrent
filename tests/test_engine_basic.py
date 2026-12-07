from pathlib import Path
from types import SimpleNamespace

import libtorrent as lt
import pytest
from conftest import wait_until

from torrentclient.engine import (
    AlreadyAddedError,
    TorrentFinished,
    _settings_pack,
    _state,
)
from torrentclient.settings import Settings
from torrentclient.storage import Storage


def test_transfer_between_two_engines(make_engine, tmp_path, payload):
    seed, leech = make_engine("s"), make_engine("l")
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    assert leech.add_torrent_file(payload.torrent, str(tmp_path / "dl")) == tid
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    # TorrentFinished выдаётся после сброса буфера записи: после него файл на диске целый.
    done = TorrentFinished(tid, "Сериал S01")
    events = []
    wait_until(lambda: done in events and leech.torrents()[0].state == "seeding", leech, seed,
               events=events)
    assert [ev for ev in events if isinstance(ev, TorrentFinished)] == [done]  # от раздающего — нет
    assert (tmp_path / "dl" / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_duplicate_file_and_magnet_raise(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(tmp_path))
    with pytest.raises(AlreadyAddedError) as ei:
        e.add_magnet(f"magnet:?xt=urn:btih:{tid}", str(tmp_path))
    assert ei.value.tid == tid and len(e.torrents()) == 1
    with pytest.raises(AlreadyAddedError):
        e.add_torrent_file(payload.torrent, str(tmp_path))
    assert len(e.torrents()) == 1


def test_magnet_starts_in_metadata_state(make_engine, tmp_path):
    e = make_engine()
    e.add_magnet("magnet:?xt=urn:btih:" + "c" * 40 + "&dn=x", str(tmp_path))
    e.poll()
    assert e.torrents()[0].state == "metadata"


def test_add_unchecked_file_not_downloaded(make_engine, tmp_path, payload):
    seed, leech = make_engine("s"), make_engine("l")
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"), file_priorities=[4, 0])
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: TorrentFinished(tid, "Сериал S01") in events
               and leech.torrents()[0].state == "seeding", leech, seed, events=events)
    second = tmp_path / "dl" / "Сериал S01" / "серия 2.bin"
    assert not second.exists() or second.stat().st_size == 0
    assert (tmp_path / "dl" / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_complete_torrent_gives_no_finished_event(make_engine, payload):
    e = make_engine()
    e.add_torrent_file(payload.torrent, str(payload.parent))
    events = wait_until(lambda: e.torrents()[0].state == "seeding", e)
    assert not [ev for ev in events if isinstance(ev, TorrentFinished)]
    view = e.torrents()[0]
    assert view.progress == 1.0 and view.eta is None and view.total_size == 500 * 1024


def test_torrent_file_copy_saved(make_engine, tmp_path, payload):
    e = make_engine("data")
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    saved = tmp_path / "data" / "torrents" / f"{tid}.torrent"
    assert saved.read_bytes() == Path(payload.torrent).read_bytes()


def test_add_without_start_is_paused(make_engine, tmp_path, payload):
    e = make_engine()
    e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    e.poll()
    assert e.torrents()[0].state == "paused"


def test_random_port_chosen_and_saved(make_engine, tmp_path):
    s = Settings(listen_port=80)  # вне 1024–65535 — считается как 0
    make_engine("data", s)
    assert 49152 <= s.listen_port <= 65000
    assert Storage(tmp_path / "data").load_settings().listen_port == s.listen_port


def test_settings_pack_values():
    p = _settings_pack(Settings(listen_port=50000, download_limit_kib=100, upload_limit_kib=-5,
                                encryption="require", enable_lsd=True, max_active_seeds=0))
    assert p["listen_interfaces"] == "0.0.0.0:50000,[::]:50000"
    assert p["dht_bootstrap_nodes"] == "dht.libtorrent.org:25401,dht.transmissionbt.com:6881"
    assert p["out_enc_policy"] == p["in_enc_policy"] == int(lt.enc_policy.forced)
    assert p["allowed_enc_level"] == int(lt.enc_level.both)
    assert p["download_rate_limit"] == 100 * 1024 and p["upload_rate_limit"] == 0
    assert p["enable_dht"] and p["enable_lsd"] and p["enable_upnp"] and p["enable_natpmp"]
    assert (p["active_downloads"], p["active_seeds"], p["active_limit"]) == (3, 1, 5)
    assert p["connections_limit"] == 500 and p["unchoke_slots_limit"] == 20
    assert p["alert_mask"] & int(lt.alert_category.peer)
    assert p["alert_queue_size"] == 10000
    assert _settings_pack(Settings(listen_port=50000))["out_enc_policy"] == int(lt.enc_policy.enabled)


# Значения qBittorrent по умолчанию (src/base/bittorrent/sessionimpl.cpp, loadLTSettings).
QBT_SPEED_SETTINGS = {
    "announce_to_all_tiers": True,
    "announce_to_all_trackers": False,
    "file_pool_size": 100,
    "checking_mem_usage": 32 * 64,  # 32 МиБ блоками по 16 КиБ
    "active_tracker_limit": -1,
    "active_dht_limit": -1,
    "active_lsd_limit": -1,
    "stop_tracker_timeout": 2,
    "send_buffer_watermark": 4096 * 1024,
    "send_buffer_low_watermark": 128 * 1024,
    "send_buffer_watermark_factor": 100,
    "rate_limit_ip_overhead": False,
}


def test_session_uses_qbittorrent_speed_settings(make_engine):
    e = make_engine()
    applied = e._ses.get_settings()
    assert {k: applied[k] for k in QBT_SPEED_SETTINGS} == QBT_SPEED_SETTINGS
    # Не ниже qBittorrent и там, где libtorrent 2.1.3 по умолчанию совпадает с ним.
    assert applied["max_out_request_queue"] >= 1500
    assert applied["max_queued_disk_bytes"] >= 100 * 1024 * 1024
    assert applied["connection_speed"] >= 30
    assert applied["aio_threads"] >= 10
    assert applied["connections_limit"] >= 500 and applied["unchoke_slots_limit"] >= 20


def _st(**kw):
    base = dict(has_metadata=True, flags=int(lt.torrent_flags.auto_managed),
                state=lt.torrent_status.downloading, errc=lt.error_code())
    return SimpleNamespace(**(base | kw))


def test_state_mapping():
    paused, am = int(lt.torrent_flags.paused), int(lt.torrent_flags.auto_managed)
    err = lt.error_code(5, lt.system_category())
    assert _state(_st(has_metadata=False)) == "metadata"
    assert _state(_st(flags=paused)) == "paused"
    assert _state(_st(flags=paused | am)) == "queued"
    assert _state(_st(state=lt.torrent_status.checking_files)) == "checking"
    assert _state(_st(state=lt.torrent_status.checking_resume_data)) == "checking"
    assert _state(_st(flags=paused | am, errc=err)) == "error"
    assert _state(_st(state=lt.torrent_status.finished)) == "seeding"
    assert _state(_st(state=lt.torrent_status.seeding)) == "seeding"
    assert _state(_st()) == "downloading"


def test_file_paths_are_absolute_real_files(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    folder = tmp_path / "dl" / "Сериал S01"
    assert e.file_paths(tid) == [str(folder / "серия 1.bin"), str(folder / "серия 2.bin")]
    magnet = e.add_magnet("magnet:?xt=urn:btih:" + "ab" * 20, str(tmp_path / "dl"), start=False)
    assert e.file_paths(magnet) == []  # no metadata yet
    assert e.file_paths("0" * 40) == []
