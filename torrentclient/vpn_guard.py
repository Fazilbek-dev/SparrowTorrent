"""Сторож VPN для «Скрыть мой адрес → Через VPN». Без Qt: главное окно вызывает `tick` по
таймеру, а сторож решает, что сказать движку.

Движку сообщается только перемена (подключение появилось, пропало, сменились адреса) и первый
опрос после включения режима — на каждом опросе ничего не перенастраивается.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from torrentclient.netif import Adapter, usable
from torrentclient.settings import Settings

State = Literal["off", "up", "down"]


class VpnGuard:
    def __init__(self, engine, list_adapters: Callable[[], list[Adapter]]) -> None:
        self._engine = engine
        self._list = list_adapters
        # Что последним сказано движку: адреса, None (подключения нет); _unset — ещё ничего.
        self._reported: object = _unset
        self.adapter_name = ""  # имя выбранного подключения, когда его видели последний раз

    def tick(self, s: Settings) -> State:
        if s.hide_mode != "vpn":
            self._reported = _unset
            return "off"
        adapter = next((a for a in self._list() if a.guid == s.vpn_adapter), None)
        if adapter is not None:
            self.adapter_name = adapter.name
        addresses = list(adapter.addresses) if adapter is not None and usable(adapter) else None
        if addresses != self._reported:
            self._reported = addresses
            self._engine.set_vpn_addresses(addresses)
        return "up" if addresses else "down"


_unset = object()
