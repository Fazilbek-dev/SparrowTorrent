"""Работа в фоновом потоке с ответом в главном потоке Qt (проверка прокси и т. п.).

Ответ, пришедший к уже удалённому получателю (окно закрыли, пока шла проверка), молча
выбрасывается."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable

import shiboken6
from PySide6.QtCore import QObject, Signal, Slot

log = logging.getLogger(__name__)

_alive: set[QObject] = set()  # посредники, чьи ответы ещё не пришли


class _Relay(QObject):
    done = Signal(object)

    def __init__(self, receiver: QObject, on_done: Callable[[object], None]) -> None:
        super().__init__()  # живёт в главном потоке: ответ из потока приходит очередью
        self._receiver = receiver
        self._on_done = on_done
        self.done.connect(self._deliver)

    @Slot(object)
    def _deliver(self, result: object) -> None:
        _alive.discard(self)
        self.deleteLater()
        if shiboken6.isValid(self._receiver):
            self._on_done(result)


def run_in_background(work: Callable[[], object], receiver: QObject,
                      on_done: Callable[[object], None], name: str = "background") -> None:
    """`work()` в потоке-демоне; `on_done(результат)` — в главном потоке, если `receiver` ещё
    жив. Исключение из `work` записывается в журнал, ответа тогда нет."""
    relay = _Relay(receiver, on_done)
    _alive.add(relay)

    def run() -> None:
        try:
            result = work()
        except Exception:
            log.exception("Фоновая работа %s завершилась ошибкой", name)
            return
        relay.done.emit(result)

    threading.Thread(target=run, daemon=True, name=name).start()
