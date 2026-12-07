"""Значок в области уведомлений: подсказка со скоростями, меню, уведомления о завершении
загрузки и о новой версии."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from torrentclient import APP_NAME
from torrentclient.engine import Engine
from torrentclient.i18n import t
from torrentclient.ui.formatting import format_rate

ICON_PATH = Path(__file__).with_name("icon.ico")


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
        self.open_action = self.menu.addAction("")
        self.menu.addSeparator()
        self.pause_action = self.menu.addAction("")
        self.resume_action = self.menu.addAction("")
        self.menu.addSeparator()
        self.exit_action: QAction = self.menu.addAction("")
        self.retranslate()
        self.open_action.triggered.connect(window.bring_to_front)
        self.pause_action.triggered.connect(lambda: self._engine.pause_all())
        self.resume_action.triggered.connect(lambda: self._engine.resume_all())
        self.exit_action.triggered.connect(window.quit_app)
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self._on_activated)
        # Клик по уведомлению открывает окно обновления, только если последним было
        # уведомление об обновлении, а не о завершённой загрузке.
        self._update_message = False
        self.icon.messageClicked.connect(self._on_message_clicked)
        self.icon.setToolTip(APP_NAME)
        if self.available:
            self.icon.show()

    def retranslate(self) -> None:
        """Пункты меню на текущем языке; подсказку со скоростями окно обновляет каждую секунду
        (`update_tooltip`)."""
        for action, key in ((self.open_action, "tray.open"),
                            (self.pause_action, "tray.pause_all"),
                            (self.resume_action, "tray.resume_all"),
                            (self.exit_action, "main.exit")):
            action.setText(t(key))

    def _on_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._window.bring_to_front()

    def update_tooltip(self, down: int, up: int) -> None:
        self.icon.setToolTip(f"{APP_NAME}\n↓ {format_rate(down)}  ↑ {format_rate(up)}")

    def _on_message_clicked(self) -> None:
        if self._update_message:
            self._window.updates.show_pending()

    def notify_finished(self, name: str) -> None:
        if self.available:
            self._update_message = False
            self.icon.showMessage(APP_NAME, t("tray.finished", name=name))

    def notify_update(self, version: str) -> None:
        if self.available:
            self._update_message = True
            self.icon.showMessage(t("update.available"),
                                  t("tray.update", app=APP_NAME, version=version))

    def hide(self) -> None:
        self.icon.hide()
