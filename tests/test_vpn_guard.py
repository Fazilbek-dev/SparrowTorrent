"""Сторож VPN: решает по списку подключений, что сказать движку (без Qt)."""

from torrentclient.netif import Adapter
from torrentclient.settings import Settings
from torrentclient.vpn_guard import VpnGuard

VPN = Settings(hide_mode="vpn", vpn_adapter="{vpn}")
UP = Adapter("{vpn}", "WireGuard", True, ("10.8.0.2",))
OTHER = Adapter("{eth}", "Ethernet", True, ("192.168.1.2",))


class FakeEngine:
    def __init__(self):
        self.calls = []

    def set_vpn_addresses(self, addresses):
        self.calls.append(addresses)


def _guard(adapters):
    engine = FakeEngine()
    box = {"list": adapters}
    return VpnGuard(engine, lambda: box["list"]), engine, box


def test_off_mode_leaves_engine_alone():
    guard, engine, _ = _guard([UP])
    assert guard.tick(Settings()) == "off"
    assert engine.calls == []


def test_up_reports_addresses_once():
    guard, engine, _ = _guard([OTHER, UP])
    assert guard.tick(VPN) == "up"
    assert guard.tick(VPN) == "up"
    assert engine.calls == [["10.8.0.2"]]


def test_first_tick_without_adapter_reports_down():
    guard, engine, _ = _guard([OTHER])
    assert guard.tick(VPN) == "down"
    assert engine.calls == [None]


def test_loss_and_return():
    guard, engine, box = _guard([UP])
    guard.tick(VPN)
    for gone in ([], [Adapter("{vpn}", "WireGuard", False, ("10.8.0.2",))],
                 [Adapter("{vpn}", "WireGuard", True, ())]):
        box["list"] = gone
        assert guard.tick(VPN) == "down"
        box["list"] = [UP]
        assert guard.tick(VPN) == "up"
    assert engine.calls == [["10.8.0.2"], None, ["10.8.0.2"]] * 1 + [None, ["10.8.0.2"]] * 2


def test_address_change_is_reported():
    guard, engine, box = _guard([UP])
    guard.tick(VPN)
    box["list"] = [Adapter("{vpn}", "WireGuard", True, ("10.8.0.9",))]
    guard.tick(VPN)
    assert engine.calls == [["10.8.0.2"], ["10.8.0.9"]]


def test_reentering_vpn_mode_reports_again():
    guard, engine, _ = _guard([UP])
    guard.tick(VPN)
    guard.tick(Settings())
    guard.tick(VPN)
    assert engine.calls == [["10.8.0.2"], ["10.8.0.2"]]


def test_adapter_name_is_kept():
    guard, _, _ = _guard([UP])
    guard.tick(VPN)
    assert guard.adapter_name == "WireGuard"
