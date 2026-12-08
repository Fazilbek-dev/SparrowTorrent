"""Сетевые подключения Windows (для «Через VPN»): только чтение, без прав администратора."""

import re

import pytest

from torrentclient.netif import Adapter, _keep_address, list_adapters, usable


def test_lists_real_adapters_readonly():
    adapters = list_adapters()
    assert isinstance(adapters, list)
    for a in adapters:
        assert isinstance(a, Adapter)
        assert re.fullmatch(r"\{[0-9A-Fa-f-]{36}\}", a.guid), a.guid
        assert a.name
        assert "127.0.0.1" not in a.addresses and "::1" not in a.addresses


def test_usable():
    assert not usable(Adapter("{g}", "n", True, ()))
    assert not usable(Adapter("{g}", "n", False, ("10.8.0.2",)))
    assert usable(Adapter("{g}", "n", True, ("10.8.0.2",)))


@pytest.mark.parametrize("ip,keep", [("fe80::1", False), ("169.254.1.2", False),
                                     ("127.0.0.1", False), ("::1", False),
                                     ("10.8.0.2", True), ("2001:db8::5", True),
                                     ("192.168.1.10", True)])
def test_keep_address(ip, keep):
    assert _keep_address(ip) is keep
