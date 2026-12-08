"""Окно «Поделиться с друзьями» (0.6.0): выбрать файл или папку → торрент «только по ссылке»
(нигде не объявляется) → ссылка для друга с адресами этого компьютера.

Торрент создаётся в фоне (большая папка считается минутами): доля готовности опрашивается
таймером, «Отмена» прерывает подсчёт. Ссылка собирается заново каждую секунду — адрес мог
смениться или стать известным.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from torrentclient.engine import AlreadyAddedError, Engine, ShareCancelled, make_share_torrent
from torrentclient.i18n import t
from torrentclient.ui.background import run_in_background

POLL_MS = 150  # доля готовности при создании
LINK_MS = 1000  # ссылка и состояние доступа


def _pick_file(parent) -> str:
    return QFileDialog.getOpenFileName(parent, t("share.title"))[0]


def _pick_folder(parent) -> str:
    return QFileDialog.getExistingDirectory(parent, t("share.title"))


class ShareDialog(QDialog):
    def __init__(self, engine: Engine, parent: QWidget | None,
                 addresses: Callable[[], list[str]], hide_mode: str,
                 pick_file: Callable[[QWidget], str] = _pick_file,
                 pick_folder: Callable[[QWidget], str] = _pick_folder) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("share.title"))
        self._engine = engine
        self._addresses = addresses
        self._hide_mode = hide_mode
        self._pick_file = pick_file
        self._pick_folder = pick_folder
        self._path = ""
        self._fraction = 0.0
        self._cancel = threading.Event()
        self._busy = False
        self.tid: str | None = None

        col = QVBoxLayout(self)
        col.setContentsMargins(20, 18, 20, 18)
        col.setSpacing(10)
        intro = QLabel(t("share.intro"))
        intro.setWordWrap(True)
        col.addWidget(intro)
        row = QHBoxLayout()
        self.file_button = QPushButton(t("share.pick_file"))
        self.folder_button = QPushButton(t("share.pick_folder"))
        for button in (self.file_button, self.folder_button):
            button.setAutoDefault(False)
            row.addWidget(button)
        row.addStretch(1)
        col.addLayout(row)
        self.path_label = QLabel("")
        self.path_label.setProperty("role", "muted")
        self.path_label.setWordWrap(True)
        col.addWidget(self.path_label)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.hide()
        col.addWidget(self.progress)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.cancel_button = QPushButton(t("button.cancel"))
        self.cancel_button.setAutoDefault(False)
        self.create_button = QPushButton(t("share.create"))
        self.create_button.setProperty("primary", True)
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.create_button)
        col.addLayout(buttons)

        # Готово: ссылка, «Скопировать», состояние доступа.
        self.link_box = QWidget()
        link_col = QVBoxLayout(self.link_box)
        link_col.setContentsMargins(0, 0, 0, 0)
        link_row = QHBoxLayout()
        self.link_edit = QLineEdit()
        self.link_edit.setReadOnly(True)
        self.copy_button = QPushButton(t("share.copy"))
        self.copy_button.setAutoDefault(False)
        link_row.addWidget(self.link_edit, 1)
        link_row.addWidget(self.copy_button)
        link_col.addLayout(link_row)
        self.link_box.hide()
        col.addWidget(self.link_box)
        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        col.addWidget(self.status_label)
        hint = QLabel(t("share.hint"))
        hint.setProperty("role", "hint")
        hint.setWordWrap(True)
        col.addWidget(hint)

        self.file_button.clicked.connect(lambda: self._choose(self._pick_file(self)))
        self.folder_button.clicked.connect(lambda: self._choose(self._pick_folder(self)))
        self.create_button.clicked.connect(self._create)
        self.cancel_button.clicked.connect(self._on_cancel)
        self.copy_button.clicked.connect(self._copy)
        self._poll = QTimer(self)
        self._poll.setInterval(POLL_MS)
        self._poll.timeout.connect(self._show_progress)
        self._link_timer = QTimer(self)
        self._link_timer.setInterval(LINK_MS)
        self._link_timer.timeout.connect(self._show_link)
        self.resize(560, self.sizeHint().height())
        self._update()

    # --- выбор и создание ---

    def _choose(self, path: str) -> None:
        if path:
            self._path = path
            self.path_label.setText(path)
        self._update()

    def _update(self) -> None:
        proxy = self._hide_mode == "proxy"
        if proxy:
            self.status_label.setText(t("share.no_proxy"))
        elif self._hide_mode == "vpn" and self.tid is None:
            self.status_label.setText(t("share.vpn_hint"))
        self.create_button.setEnabled(bool(self._path) and not self._busy and not proxy
                                      and self.tid is None)
        for button in (self.file_button, self.folder_button):
            button.setEnabled(not self._busy and self.tid is None)

    def _create(self) -> None:
        path = self._path
        self._busy = True
        self._cancel.clear()
        self._fraction = 0.0
        self.progress.setValue(0)
        self.progress.show()
        self._poll.start()
        self._update()

        def progress(fraction: float) -> None:
            self._fraction = fraction

        def work():
            try:
                return ("ok", make_share_torrent(path, progress, self._cancel.is_set))
            except ShareCancelled:
                return ("cancelled", None)
            except (OSError, RuntimeError) as e:
                return ("error", str(e))

        run_in_background(work, self, self._created, name="share-create")

    def _show_progress(self) -> None:
        self.progress.setValue(round(self._fraction * 100))
        self.progress.setFormat(t("share.preparing", percent=round(self._fraction * 100)))

    def _on_cancel(self) -> None:
        if self._busy:
            self._cancel.set()
        else:
            self.reject()

    def _created(self, result) -> None:
        self._poll.stop()
        self.progress.hide()
        self._busy = False
        kind, value = result
        if kind == "ok":
            try:
                self.tid = self._engine.add_share(value, str(Path(self._path).parent))
            except AlreadyAddedError as e:
                self.tid = e.tid
            self.link_box.show()
            self.cancel_button.setText(t("share.close"))
            self._show_link()
            self._link_timer.start()
        elif kind == "error":
            self.status_label.setText(t("share.failed", error=value))
        self._update()

    # --- ссылка ---

    def _show_link(self) -> None:
        if self.tid is None:
            return
        addresses = self._addresses()
        link = self._engine.share_link(self.tid, addresses) if addresses else ""
        if self.link_edit.text() != link:
            self.link_edit.setText(link)
        self.copy_button.setEnabled(bool(link))
        self.status_label.setText(self._status(addresses))

    def _status(self, addresses: list[str]) -> str:
        external, mapped = self._engine.network_reach()
        if not addresses:
            return t("share.address_unknown")
        if not external or external not in addresses:
            return t("share.home_only")
        port = self._engine.listen_port()
        if mapped is False:
            return t("share.port_closed", address=external, port=port)
        if mapped:
            return t("share.port_open", address=external, port=port)
        return t("share.address", address=external, port=port)

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self.link_edit.text())
