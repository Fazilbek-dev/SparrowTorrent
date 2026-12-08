"""Сетевые подключения Windows — для «Скрыть мой адрес → Через VPN». Без Qt и без сети:
только чтение списка через `GetAdaptersAddresses` (iphlpapi), прав администратора не нужно.

Подключение запоминается по GUID адаптера (`Adapter.guid`): он не меняется, когда подключение
переименовывают. Адреса — те, к которым можно привязать торренты: IPv4 и глобальные IPv6, без
петлевых и локальных для канала (`169.254.*`, `fe80::`).
"""

from __future__ import annotations

import ctypes
import ipaddress
import logging
from ctypes import wintypes
from dataclasses import dataclass

log = logging.getLogger(__name__)

AF_UNSPEC, AF_INET, AF_INET6 = 0, 2, 23
GAA_FLAG_SKIP_ANYCAST = 0x2
GAA_FLAG_SKIP_MULTICAST = 0x4
GAA_FLAG_SKIP_DNS_SERVER = 0x8
ERROR_BUFFER_OVERFLOW = 111
IF_TYPE_SOFTWARE_LOOPBACK = 24
IF_OPER_STATUS_UP = 1


@dataclass(frozen=True)
class Adapter:
    guid: str  # «{…}» — постоянный идентификатор
    name: str  # как подключение называется в Windows
    up: bool  # Windows считает его работающим
    addresses: tuple[str, ...]


def usable(a: Adapter) -> bool:
    """Через подключение можно работать: оно включено и у него есть адрес."""
    return a.up and bool(a.addresses)


def _keep_address(ip: str) -> bool:
    addr = ipaddress.ip_address(ip)
    return not (addr.is_loopback or addr.is_link_local or addr.is_unspecified)


class _SocketAddress(ctypes.Structure):
    _fields_ = [("lpSockaddr", ctypes.c_void_p), ("iSockaddrLength", ctypes.c_int)]


class _Unicast(ctypes.Structure):
    pass


_Unicast._fields_ = [("Length", wintypes.ULONG), ("Flags", wintypes.DWORD),
                     ("Next", ctypes.POINTER(_Unicast)), ("Address", _SocketAddress)]


class _Adapter(ctypes.Structure):
    pass


_Adapter._fields_ = [
    ("Length", wintypes.ULONG), ("IfIndex", wintypes.DWORD),
    ("Next", ctypes.POINTER(_Adapter)),
    ("AdapterName", ctypes.c_char_p),
    ("FirstUnicastAddress", ctypes.POINTER(_Unicast)),
    ("FirstAnycastAddress", ctypes.c_void_p),
    ("FirstMulticastAddress", ctypes.c_void_p),
    ("FirstDnsServerAddress", ctypes.c_void_p),
    ("DnsSuffix", ctypes.c_wchar_p),
    ("Description", ctypes.c_wchar_p),
    ("FriendlyName", ctypes.c_wchar_p),
    ("PhysicalAddress", ctypes.c_ubyte * 8),
    ("PhysicalAddressLength", wintypes.ULONG),
    ("Flags", wintypes.ULONG),
    ("Mtu", wintypes.ULONG),
    ("IfType", wintypes.ULONG),
    ("OperStatus", ctypes.c_int),
]


def _ip(sa: _SocketAddress) -> str | None:
    """Текст адреса из SOCKADDR (IPv4 или IPv6), иначе None."""
    if not sa.lpSockaddr:
        return None
    family = ctypes.c_ushort.from_address(sa.lpSockaddr).value
    if family == AF_INET:
        raw = ctypes.string_at(sa.lpSockaddr + 4, 4)
        return str(ipaddress.IPv4Address(raw))
    if family == AF_INET6:
        raw = ctypes.string_at(sa.lpSockaddr + 8, 16)
        return str(ipaddress.IPv6Address(raw))
    return None


def list_adapters() -> list[Adapter]:
    """Подключения Windows (без петлевого). Ошибка Windows — пустой список и запись в журнал."""
    fn = ctypes.WinDLL("iphlpapi").GetAdaptersAddresses
    fn.argtypes = [wintypes.ULONG, wintypes.ULONG, ctypes.c_void_p, ctypes.c_void_p,
                   ctypes.POINTER(wintypes.ULONG)]
    fn.restype = wintypes.ULONG
    flags = GAA_FLAG_SKIP_ANYCAST | GAA_FLAG_SKIP_MULTICAST | GAA_FLAG_SKIP_DNS_SERVER
    size = wintypes.ULONG(16 * 1024)
    for _ in range(4):  # список мог вырасти между вызовами
        buf = ctypes.create_string_buffer(size.value)
        rc = fn(AF_UNSPEC, flags, None, buf, ctypes.byref(size))
        if rc != ERROR_BUFFER_OVERFLOW:
            break
    if rc != 0:
        log.warning("Не удалось получить список сетевых подключений (код %s)", rc)
        return []
    out = []
    node = ctypes.cast(buf, ctypes.POINTER(_Adapter))
    while node:
        a = node.contents
        if a.IfType != IF_TYPE_SOFTWARE_LOOPBACK:
            addresses = []
            u = a.FirstUnicastAddress
            while u:
                ip = _ip(u.contents.Address)
                if ip is not None and _keep_address(ip):
                    addresses.append(ip)
                u = u.contents.Next
            guid = (a.AdapterName or b"").decode("ascii", "replace")
            out.append(Adapter(guid, a.FriendlyName or a.Description or guid,
                               a.OperStatus == IF_OPER_STATUS_UP, tuple(addresses)))
        node = a.Next
    return out
