"""Окно «Компьютер выключится через N с» с «Отмена» (0.6.0): появляется поверх других окон,
когда отмечено «Выключить компьютер, когда всё скачается» и всё докачалось."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from torrentclient.i18n import t

COUNTDOWN = 60  # секунд


class ShutdownDialog(QDialog):
    expired = Signal()  # отсчёт закончился — выключать

    def __init__(self, parent: QWidget | None = None, seconds: int = COUNTDOWN) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("shutdown.title"))
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.seconds_left = seconds
        col = QVBoxLayout(self)
        col.setContentsMargins(20, 18, 20, 18)
        self.label = QLabel()
        col.addWidget(self.label)
        row = QHBoxLayout()
        row.addStretch(1)
        self.cancel_button = QPushButton(t("button.cancel"))
        self.cancel_button.setDefault(True)
        self.cancel_button.clicked.connect(self.reject)
        row.addWidget(self.cancel_button)
        col.addLayout(row)
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._step)
        self._timer.start()
        self._show()

    def _show(self) -> None:
        self.label.setText(t("shutdown.countdown", seconds=self.seconds_left))

    def _step(self) -> None:
        self.seconds_left -= 1
        if self.seconds_left <= 0:
            self._timer.stop()
            self.expired.emit()
            self.accept()
            return
        self._show()
