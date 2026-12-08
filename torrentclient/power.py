"""Сон и выключение компьютера (0.6.0). Без Qt; вызовы Windows — через ctypes и shutdown.exe,
прав администратора не нужно.

`set_keep_awake(True)` просит Windows не засыпать, пока программа держит просьбу (Windows снимает
её и сама, когда процесс завершается). `busy` — есть ли сейчас настоящая работа, `unfinished` —
осталось ли что докачивать (для «выключить, когда всё скачается»).
"""

from __future__ import annotations

import ctypes
import subprocess
from collections.abc import Callable, Iterable

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001

_awake: bool | None = None  # что последним сказано Windows


def _set_state(flags: int) -> int:
    return ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(flags))


def set_keep_awake(on: bool) -> None:
    """Не давать компьютеру уснуть (или снова разрешить). Повтор того же — без вызова."""
    global _awake
    if on == _awake:
        return
    _awake = on
    _set_state(ES_CONTINUOUS | ES_SYSTEM_REQUIRED if on else ES_CONTINUOUS)


def shutdown_now(run: Callable[..., object] = subprocess.Popen) -> None:
    """Обычное выключение Windows (без окна консоли)."""
    run(["shutdown", "/s", "/t", "0"], creationflags=subprocess.CREATE_NO_WINDOW)


def busy(views: Iterable) -> bool:
    """Идёт ли настоящая работа: скачивание, получение сведений, проверка."""
    return any(v.state in ("downloading", "metadata", "checking") or v.moving for v in views)


def unfinished(views: Iterable, vpn_paused: set[str], programs_paused: set[str]) -> bool:
    """Осталось ли что докачивать. Не в счёт: пауза, поставленная человеком, и ошибка. В счёт:
    пауза из-за пропажи VPN и из-за «только программы» — иначе компьютер выключился бы с
    недокачанным."""
    for v in views:
        if v.moving:
            return True  # файлы ещё переносятся в папку назначения
        if v.progress >= 1 or v.state == "error":
            continue
        if v.state == "paused" and v.tid not in vpn_paused and v.tid not in programs_paused:
            continue
        return True
    return False
