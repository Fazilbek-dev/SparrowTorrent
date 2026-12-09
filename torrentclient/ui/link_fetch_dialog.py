"""Окно «Скачиваем торрент…» (0.6.2): скачивание по ссылке в фоне, кнопка «Отмена».

Скачивание — в отдельном потоке (окно не замирает); результат приходит сигналом в поток окна.
`result` — `Fetched` при успехе, `error` — `FetchError` (в том числе `FetchCancelled`).
"""

from __future__ import annotations

import threading
from collections.abc import Callable

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout

from torrentclient import link_fetch
from torrentclient.i18n import t
from torrentclient.link_fetch import FetchCancelled, FetchError, Fetched, Route


class _Bridge(QObject):
    """Без родителя: живёт, пока на него ссылается поток, даже если окно уже закрыто."""
    done = Signal(object, object)


class LinkFetchDialog(QDialog):
    def __init__(self, url: str, route: Route, parent=None,
                 fetch: Callable[..., Fetched] = link_fetch.fetch) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("magnet.title"))
        self.result: Fetched | None = None
        self.error: FetchError | None = None
        self._cancel = threading.Event()
        self._bridge = _Bridge()
        self._bridge.done.connect(self._finished)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(t("link.fetching")))
        bar = QProgressBar()
        bar.setRange(0, 0)
        bar.setTextVisible(False)
        layout.addWidget(bar)
        row = QHBoxLayout()
        row.addStretch(1)
        self.cancel_button = QPushButton(t("button.cancel"))
        self.cancel_button.clicked.connect(self.reject)
        row.addWidget(self.cancel_button)
        layout.addLayout(row)
        self.resize(max(self.sizeHint().width(), 360), self.sizeHint().height())
        self._thread = threading.Thread(target=self._run, args=(fetch, url, route, self._bridge),
                                        daemon=True, name="link-fetch")
        self._started = False

    def _run(self, fetch, url: str, route: Route, bridge: _Bridge) -> None:
        try:
            result = fetch(url, route, cancel=self._cancel)
        except FetchError as e:
            bridge.done.emit(None, e)
        except Exception as e:  # noqa: BLE001 — любая неожиданность: окно не должно зависнуть
            bridge.done.emit(None, FetchError(str(e) or type(e).__name__))
        else:
            bridge.done.emit(result, None)

    def _start(self) -> None:
        if not self._started:
            self._started = True
            self._thread.start()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._start()

    def exec(self) -> int:
        self._start()
        if self.result is not None or self.error is not None:
            return self._code()
        return super().exec()

    def _code(self) -> QDialog.DialogCode:
        return (QDialog.DialogCode.Accepted if self.result is not None
                else QDialog.DialogCode.Rejected)

    def _finished(self, result: Fetched | None, error: FetchError | None) -> None:
        if self.result is not None or self.error is not None:
            return  # уже отменено
        self.result, self.error = result, error
        self.done(self._code())

    def reject(self) -> None:
        self._cancel.set()
        if self.result is None and self.error is None:
            self.error = FetchCancelled("cancelled")
        super().reject()

    def join(self, timeout: float | None = None) -> None:
        if self._started:
            self._thread.join(timeout)
