from pathlib import Path
from types import SimpleNamespace

import libtorrent as lt
import pytest
from conftest import LOCAL, wait_until

from torrentclient.engine import (
    AlreadyAddedError,
    Engine,
    TorrentFinished,
    _settings_pack,
    _state,
)
from torrentclient.settings import Settings
from torrentclient.storage import Storage


def test_transfer_between_two_engines(tmp_path, payload):
    seed = Engine(Storage(tmp_path / "s"), Settings(), LOCAL)
    leech = Engine(Storage(tmp_path / "l"), Settings(), LOCAL)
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


def test_duplicate_file_and_magnet_raise(tmp_path, payload):
    e = Engine(Storage(tmp_path), Settings(), LOCAL)
    tid = e.add_torrent_file(payload.torrent, str(tmp_path))
    with pytest.raises(AlreadyAddedError) as ei:
        e.add_magnet(f"magnet:?xt=urn:btih:{tid}", str(tmp_path))
    assert ei.value.tid == tid and len(e.torrents()) == 1
    with pytest.raises(AlreadyAddedError):
        e.add_torrent_file(payload.torrent, str(tmp_path))
    assert len(e.torrents()) == 1


def test_magnet_starts_in_metadata_state(tmp_path):
    e = Engine(Storage(tmp_path), Settings(), LOCAL)
    e.add_magnet("magnet:?xt=urn:btih:" + "c" * 40 + "&dn=x", str(tmp_path))
    e.poll()
    assert e.torrents()[0].state == "metadata"


def test_add_unchecked_file_not_downloaded(tmp_path, payload):
    seed = Engine(Storage(tmp_path / "s"), Settings(), LOCAL)
    leech = Engine(Storage(tmp_path / "l"), Settings(), LOCAL)
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"), wanted=[True, False])
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: TorrentFinished(tid, "Сериал S01") in events
               and leech.torrents()[0].state == "seeding", leech, seed, events=events)
    second = tmp_path / "dl" / "Сериал S01" / "серия 2.bin"
    assert not second.exists() or second.stat().st_size == 0
    assert (tmp_path / "dl" / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_complete_torrent_gives_no_finished_event(tmp_path, payload):
    e = Engine(Storage(tmp_path / "s"), Settings(), LOCAL)
    e.add_torrent_file(payload.torrent, str(payload.parent))
    events = wait_until(lambda: e.torrents()[0].state == "seeding", e)
    assert not [ev for ev in events if isinstance(ev, TorrentFinished)]
    view = e.torrents()[0]
    assert view.progress == 1.0 and view.eta is None and view.total_size == 500 * 1024


def test_torrent_file_copy_saved(tmp_path, payload):
    e = Engine(Storage(tmp_path / "data"), Settings(), LOCAL)
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    saved = tmp_path / "data" / "torrents" / f"{tid}.torrent"
    assert saved.read_bytes() == Path(payload.torrent).read_bytes()


def test_add_without_start_is_paused(tmp_path, payload):
    e = Engine(Storage(tmp_path / "data"), Settings(), LOCAL)
    e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    e.poll()
    assert e.torrents()[0].state == "paused"


def test_random_port_chosen_and_saved(tmp_path):
    st = Storage(tmp_path)
    s = Settings(listen_port=80)  # вне 1024–65535 — считается как 0
    Engine(st, s, LOCAL)
    assert 49152 <= s.listen_port <= 65000
    assert st.load_settings().listen_port == s.listen_port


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
    assert _settings_pack(Settings(listen_port=50000))["out_enc_policy"] == int(lt.enc_policy.enabled)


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
