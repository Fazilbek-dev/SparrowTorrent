"""«Скрыть мой адрес» в движке: режимы, привязка к VPN, пауза из-за VPN, прокси SOCKS5."""

import logging
from pathlib import Path

import libtorrent as lt
from conftest import make_payload, wait_until
from socks5_server import Socks5Server

from torrentclient import secret
from torrentclient.engine import TorrentFinished, _settings_pack
from torrentclient.settings import Settings
from torrentclient.storage import Storage



def test_off_mode_unchanged():
    p = _settings_pack(Settings(listen_port=50000, enable_upnp=True, enable_lsd=True))
    assert p["listen_interfaces"] == "0.0.0.0:50000,[::]:50000"
    assert p["enable_upnp"] and p["enable_natpmp"] and p["enable_lsd"]
    assert "outgoing_interfaces" not in p or p["outgoing_interfaces"] == ""
    assert p["proxy_type"] == int(lt.proxy_type_t.none)
    assert p["anonymous_mode"] is False


def test_vpn_binds_to_addresses_and_turns_off_mapping():
    s = Settings(listen_port=50000, hide_mode="vpn", enable_upnp=True, enable_lsd=True)
    p = _settings_pack(s, bind=["10.8.0.2", "fd00::2"])
    assert p["listen_interfaces"] == "10.8.0.2:50000,[fd00::2]:50000"
    assert p["outgoing_interfaces"] == "10.8.0.2,fd00::2"
    assert not p["enable_upnp"] and not p["enable_natpmp"] and not p["enable_lsd"]


def test_vpn_without_addresses_binds_to_loopback():
    s = Settings(listen_port=50000, hide_mode="vpn")
    for bind in (None, []):
        p = _settings_pack(s, bind=bind)
        assert p["listen_interfaces"] == "127.0.0.1:50000"
        assert p["outgoing_interfaces"] == "127.0.0.1"


def test_proxy_settings():
    s = Settings(listen_port=50000, hide_mode="proxy", proxy_host="proxy.example",
                 proxy_port=1080, proxy_user="ivan", enable_upnp=True, anonymous_mode=True)
    p = _settings_pack(s, proxy_password="pw")
    assert p["proxy_type"] == int(lt.proxy_type_t.socks5_pw)
    assert (p["proxy_hostname"], p["proxy_port"]) == ("proxy.example", 1080)
    assert (p["proxy_username"], p["proxy_password"]) == ("ivan", "pw")
    assert p["proxy_hostnames"] and p["proxy_peer_connections"] and p["proxy_tracker_connections"]
    assert not p["enable_upnp"] and not p["enable_natpmp"] and not p["enable_lsd"]
    assert p["anonymous_mode"] is True
    anon = _settings_pack(Settings(listen_port=50000, hide_mode="proxy", proxy_host="h",
                                   proxy_port=1))
    assert anon["proxy_type"] == int(lt.proxy_type_t.socks5)


# --- пауза из-за VPN ---

def _vpn_engine(make_engine, name="data"):
    return make_engine(name, Settings(hide_mode="vpn", vpn_adapter="{g}"))


def _states(e):
    return {v.tid: v.state for v in e.torrents()}


def _add(e, tmp_path, n, start=True):
    payload = make_payload(tmp_path / f"p{n}", name=f"T{n}")
    return e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=start)


def test_vpn_loss_pauses_and_return_resumes_only_its_own(make_engine, tmp_path):
    e = _vpn_engine(make_engine)
    a, b = _add(e, tmp_path, 1), _add(e, tmp_path, 2)
    mine = _add(e, tmp_path, 3, start=False)
    e.set_vpn_addresses(None)
    wait_until(lambda: all(st == "paused" for st in _states(e).values()), e)
    assert sorted(e.vpn_paused()) == sorted([a, b])
    e.set_vpn_addresses(["127.0.0.1"])
    wait_until(lambda: _states(e)[a] != "paused" and _states(e)[b] != "paused", e)
    assert _states(e)[mine] == "paused"
    assert e.vpn_paused() == []


def test_user_resume_clears_flag(make_engine, tmp_path):
    e = _vpn_engine(make_engine)
    a = _add(e, tmp_path, 1)
    e.set_vpn_addresses(None)
    e.resume([a])
    assert e.vpn_paused() == []


def test_vpn_paused_survives_restart(make_engine, tmp_path):
    e = _vpn_engine(make_engine)
    a = _add(e, tmp_path, 1)
    e.set_vpn_addresses(None)
    assert Storage(tmp_path / "data").load_meta()[a]["vpn_paused"] is True
    e.save_dirty()
    wait_until(lambda: not e._saving, e)
    e.shutdown()
    again = _vpn_engine(make_engine)
    assert again.vpn_paused() == [a]
    again.set_vpn_addresses(["127.0.0.1"])
    wait_until(lambda: _states(again)[a] != "paused", again)


def test_leaving_vpn_mode_resumes(make_engine, tmp_path):
    e = _vpn_engine(make_engine)
    a = _add(e, tmp_path, 1)
    e.set_vpn_addresses(None)
    e.apply_settings(Settings(listen_port=e._settings.listen_port))
    wait_until(lambda: _states(e)[a] != "paused", e)
    assert e.vpn_paused() == []


def test_vpn_calls_ignored_outside_vpn_mode(make_engine, tmp_path):
    e = make_engine()
    a = _add(e, tmp_path, 1)
    e.set_vpn_addresses(None)
    assert e.vpn_paused() == [] and _states(e)[a] != "paused"


def test_engine_starts_bound_to_loopback_in_vpn_mode(make_engine):
    e = _vpn_engine(make_engine)
    assert e._bind is None
    assert _settings_pack(e._settings, bind=e._bind)["outgoing_interfaces"] == "127.0.0.1"


# --- прокси ---

def test_download_through_proxy(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p")
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    with Socks5Server(udp=False, user="u", password="p") as srv:
        s = Settings(hide_mode="proxy", proxy_host="127.0.0.1", proxy_port=srv.port,
                     proxy_user="u", proxy_password=secret.protect("p"))
        leech = make_engine("leech", s)
        tid = leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
        events = []
        leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
        wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
                   seed, leech, events=events)
        assert any(entry[0] == "cmd" and entry[1] == 1 for entry in srv.log)
        assert ("auth", True) in srv.log


def test_bad_password_blob_means_empty_password(make_engine, caplog):
    s = Settings(hide_mode="proxy", proxy_host="127.0.0.1", proxy_port=1, proxy_user="u",
                 proxy_password="bm90IGEgYmxvYg==")
    with caplog.at_level(logging.WARNING, logger="torrentclient"):
        make_engine("data", s)
    text = " ".join(r.getMessage() for r in caplog.records)
    assert "bm90IGEgYmxvYg==" not in text and text


# --- итоговая проверка 0.5.1 ---

def test_session_state_never_stores_proxy_password(make_engine, tmp_path):
    s = Settings(hide_mode="proxy", proxy_host="127.0.0.1", proxy_port=1, proxy_user="u",
                 proxy_password=secret.protect("SuperSecret123"))
    e = make_engine("data", s)
    e.shutdown()
    data = (tmp_path / "data" / "session.dat").read_bytes()
    assert b"SuperSecret123" not in data


def test_person_pause_clears_vpn_flag(make_engine, tmp_path):
    e = _vpn_engine(make_engine)
    a, b = _add(e, tmp_path, 1), _add(e, tmp_path, 2)
    e.set_vpn_addresses(None)
    e.pause([a])  # человек: «Приостановить» (или «Приостановить все» в трее)
    e.set_vpn_addresses(["127.0.0.1"])
    wait_until(lambda: _states(e)[b] not in ("paused", "checking")
               and _states(e)[a] == "paused", e)
    assert e.vpn_paused() == []


def test_flags_left_outside_vpn_mode_resume_at_start(make_engine, tmp_path):
    e = _vpn_engine(make_engine)
    a = _add(e, tmp_path, 1)
    e.set_vpn_addresses(None)
    e.save_dirty()
    wait_until(lambda: not e._saving, e)
    e.shutdown()
    # Программа закрылась после записи «Не скрывать», но до apply_settings (или файл правили).
    again = make_engine("data", Settings())
    wait_until(lambda: _states(again)[a] != "paused", again)
    assert again.vpn_paused() == []


def test_vpn_binding_reaches_libtorrent(tmp_path):
    from torrentclient.engine import Engine
    e = Engine(Storage(tmp_path / "data"), Settings(hide_mode="vpn", vpn_adapter="{g}"),
               {"enable_dht": False, "enable_upnp": False, "enable_natpmp": False,
                "enable_lsd": False})
    try:
        assert e._ses.get_settings()["outgoing_interfaces"] == "127.0.0.1"
        e.set_vpn_addresses(["127.0.0.1"])
        e.set_vpn_addresses(None)
        assert e._ses.get_settings()["outgoing_interfaces"] == "127.0.0.1"
        assert e._ses.get_settings()["listen_interfaces"].startswith("127.0.0.1:")
    finally:
        e.shutdown()
