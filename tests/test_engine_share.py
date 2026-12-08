"""«Поделиться с друзьями» в движке: торрент «только по ссылке» (нигде не объявляется)."""

import os
import time
from pathlib import Path

import libtorrent as lt
import pytest
from conftest import wait_until

from torrentclient.engine import (
    ShareCancelled,
    TorrentFinished,
    make_share_torrent,
    read_torrent,
)
from torrentclient.settings import Settings

HIDDEN = (int(lt.torrent_flags.disable_dht) | int(lt.torrent_flags.disable_lsd)
          | int(lt.torrent_flags.disable_pex))


def _folder(root: Path) -> Path:
    folder = root / "Семья 2026"
    folder.mkdir(parents=True)
    (folder / "фото.jpg").write_bytes(os.urandom(200 * 1024))
    (folder / "видео.mp4").write_bytes(os.urandom(300 * 1024))
    return folder


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _write(tmp_path, data: bytes) -> str:
    path = tmp_path / "shared.torrent"
    path.write_bytes(data)
    return str(path)


def test_make_share_torrent_folder_and_file(tmp_path):
    folder = _folder(tmp_path)
    progress = []
    meta = read_torrent(_write(tmp_path, make_share_torrent(str(folder), progress.append)))
    assert meta.name == "Семья 2026"
    assert sorted(Path(p).name for p, _ in meta.files) == ["видео.mp4", "фото.jpg"]
    assert progress and progress[-1] == pytest.approx(1.0)
    single = read_torrent(_write(tmp_path, make_share_torrent(str(folder / "фото.jpg"))))
    assert single.name == "фото.jpg"
    assert b"announce" not in make_share_torrent(str(folder))


def test_make_share_torrent_cancel(tmp_path):
    with pytest.raises(ShareCancelled):
        make_share_torrent(str(_folder(tmp_path)), cancelled=lambda: True)


def _share(make_engine, tmp_path, settings=None):
    folder = _folder(tmp_path / "mine")
    sender = make_engine("sender", settings)
    tid = sender.add_share(make_share_torrent(str(folder)), str(folder.parent))
    wait_until(lambda: _view(sender, tid).state == "seeding", sender)
    return sender, tid, folder


def test_add_share_is_hidden_and_always_active(make_engine, tmp_path):
    sender, tid, _ = _share(make_engine, tmp_path)
    flags = int(sender._handles[tid].flags())
    assert flags & HIDDEN == HIDDEN
    assert not flags & int(lt.torrent_flags.auto_managed)
    assert sender.is_own_share(tid) and sender.is_private_share(tid)
    view = _view(sender, tid)
    assert view.own_share and view.private_share


def test_friend_gets_files_by_link_and_stays_hidden(make_engine, tmp_path):
    sender, tid, folder = _share(make_engine, tmp_path)
    link = sender.share_link(tid, ["127.0.0.1"])
    assert f"x.pe=127.0.0.1:{sender.listen_port()}" in link
    assert "x.sparrow=private" in link and "tr=" not in link
    friend = make_engine("friend")
    got = friend.add_magnet(link, str(tmp_path / "dl"))
    assert got == tid
    assert int(friend._handles[tid].flags()) & HIDDEN == HIDDEN
    assert friend.is_private_share(tid) and not friend.is_own_share(tid)
    events = []
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               sender, friend, events=events)
    assert (tmp_path / "dl" / "Семья 2026" / "фото.jpg").read_bytes() == \
        (folder / "фото.jpg").read_bytes()
    friend.save_dirty()
    wait_until(lambda: not friend._saving, friend)
    friend.shutdown()
    again = make_engine("friend")
    assert int(again._handles[tid].flags()) & HIDDEN == HIDDEN
    assert again.is_private_share(tid)


def test_ordinary_magnet_is_not_hidden(make_engine, tmp_path):
    e = make_engine()
    tid = e.add_magnet("magnet:?xt=urn:btih:" + "ab" * 20 + "&dn=x", str(tmp_path / "dl"))
    assert not int(e._handles[tid].flags()) & HIDDEN
    assert not e.is_private_share(tid)


def test_trackers_dropped_from_private_link(make_engine, tmp_path):
    e = make_engine()
    link = ("magnet:?xt=urn:btih:" + "cd" * 20 + "&dn=x&tr=udp%3A%2F%2Ftracker.example%3A1337"
            "&x.sparrow=private")
    tid = e.add_magnet(link, str(tmp_path / "dl"))
    assert e._handles[tid].trackers() == []


def test_own_share_ignores_seed_limit(make_engine, tmp_path):
    sender, tid, _ = _share(make_engine, tmp_path, Settings(seed_limit="ratio1"))
    sender._seed_stats[tid] = (10**9, 1, 10**9, time.monotonic())
    sender._apply_seed_limits()
    assert _view(sender, tid).state == "seeding"


def test_network_alerts(make_engine):
    e = make_engine()
    assert e.external_address == "" and e.port_mapped is None

    class Ext:
        external_address = "203.0.113.7"

    e._network_alert(Ext())
    assert e.external_address == "203.0.113.7"
    e._port_mapping(False)
    assert e.port_mapped is False
    e._port_mapping(True)
    assert e.port_mapped is True


# --- итоговая проверка 0.6.0 ---

def test_own_share_stays_out_of_queue_after_resume(make_engine, tmp_path):
    sender, tid, _ = _share(make_engine, tmp_path)
    sender.pause([tid])
    sender.resume([tid])
    assert not int(sender._handles[tid].flags()) & int(lt.torrent_flags.auto_managed)
    sender.resume_all()
    assert not int(sender._handles[tid].flags()) & int(lt.torrent_flags.auto_managed)


def test_own_share_is_not_rechecked(make_engine, tmp_path):
    folder = _folder(tmp_path / "mine")
    sender = make_engine("sender")
    tid = sender.add_share(make_share_torrent(str(folder)), str(folder.parent))
    assert int(sender._handles[tid].flags()) & int(lt.torrent_flags.seed_mode)


def test_port_status_success_wins_over_other_transport_error(make_engine):
    e = make_engine()
    e._port_mapping(True)
    e._port_mapping(False)  # например, NAT-PMP не ответил, а UPnP открыл порт
    assert e.port_mapped is True
    other = make_engine("other")
    other._port_mapping(False)
    assert other.port_mapped is False


def test_vpn_change_forgets_external_address(make_engine):
    e = make_engine("data", Settings(hide_mode="vpn", vpn_adapter="{g}"))

    class Ext:
        external_address = "198.51.100.9"

    e._network_alert(Ext())
    e.set_vpn_addresses(["10.8.0.2"])
    assert e.external_address == ""


def test_fast_reconnect_only_while_link_download(make_engine, tmp_path):
    e = make_engine()
    assert e._ses.get_settings()["min_reconnect_time"] == 60
    link = "magnet:?xt=urn:btih:" + "ef" * 20 + "&dn=x&x.pe=127.0.0.1:1&x.sparrow=private"
    tid = e.add_magnet(link, str(tmp_path / "dl"))
    wait_until(lambda: e._ses.get_settings()["min_reconnect_time"] == 10, e)
    e.remove([tid])
    wait_until(lambda: e._ses.get_settings()["min_reconnect_time"] == 60, e)
