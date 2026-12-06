"""Значок в области уведомлений: подсказка со скоростями, меню, уведомление о завершении."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from torrentclient.engine import Engine
from torrentclient.ui.formatting import format_size

ICON_PATH = Path(__file__).with_name("icon.svg")


def app_icon() -> QIcon:
    return QIcon(str(ICON_PATH))


class Tray(QObject):
    def __init__(self, window, engine: Engine) -> None:
        super().__init__(window)
        self._window = window
        self._engine = engine
        # Без трея (например, на нестандартной оболочке) окно нельзя прятать: вернуть его нечем.
        self.available = QSystemTrayIcon.isSystemTrayAvailable()
        self.icon = QSystemTrayIcon(app_icon(), self)
        self.menu = QMenu(window)
        self.open_action = self.menu.addAction("Открыть")
        self.menu.addSeparator()
        self.pause_action = self.menu.addAction("Приостановить всё")
        self.resume_action = self.menu.addAction("Продолжить всё")
        self.menu.addSeparator()
        self.exit_action: QAction = self.menu.addAction("Выход")
        self.open_action.triggered.connect(window.bring_to_front)
        self.pause_action.triggered.connect(lambda: self._engine.pause_all())
        self.resume_action.triggered.connect(lambda: self._engine.resume_all())
        self.exit_action.triggered.connect(window.quit_app)
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self._on_activated)
        self.icon.setToolTip("TorrentClient")
        if self.available:
            self.icon.show()

    def _on_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._window.bring_to_front()

    def update_tooltip(self, down: int, up: int) -> None:
        self.icon.setToolTip(f"TorrentClient\n↓ {format_size(down)}/с  ↑ {format_size(up)}/с")

    def notify_finished(self, name: str) -> None:
        if self.available:
            self.icon.showMessage("Загрузка завершена", name)

    def hide(self) -> None:
        self.icon.hide()
