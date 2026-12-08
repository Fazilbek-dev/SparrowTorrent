"""Полоса «в торренте есть программы»: над списком файлов в окне добавления и на вкладке
«Файлы». Жёлтая — программы не скачиваются (кнопка «Скачать и их»), красная — есть файлы,
которые выдают себя за другие (их включают только вручную, поштучно)."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from torrentclient.i18n import t

MAX_NAMES = 3  # дальше — «и ещё N»


def names_text(names: list[str]) -> str:
    shown = ", ".join(names[:MAX_NAMES])
    if len(names) > MAX_NAMES:
        return t("programs.more", names=shown, count=len(names) - MAX_NAMES)
    return shown


class ProgramsBar(QFrame):
    download_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("role", "notice-warn")
        row = QHBoxLayout(self)
        row.setContentsMargins(10, 7, 8, 7)
        row.setSpacing(10)
        texts = QVBoxLayout()
        texts.setSpacing(4)
        self.programs_label = QLabel()
        self.disguised_label = QLabel()
        self.disguised_label.setProperty("role", "bad")
        for label in (self.programs_label, self.disguised_label):
            label.setWordWrap(True)
            texts.addWidget(label)
        row.addLayout(texts, 1)
        self.download_button = QPushButton()
        self.download_button.setProperty("compact", True)
        self.download_button.setAutoDefault(False)
        self.download_button.clicked.connect(self.download_requested)
        row.addWidget(self.download_button)
        self._state: tuple[list[str], list[str], bool, bool] = ([], [], True, False)
        self.retranslate()
        self.hide()

    def set_state(self, names: list[str], disguised: list[str], pending: bool,
                  offer_button: bool) -> None:
        """`names` — программы, снятые правилом (не маскирующиеся); `pending` — какие-то из
        них ещё не выбраны; `disguised` — маскирующиеся программы."""
        self._state = (list(names), list(disguised), pending, offer_button)
        self._show()

    def retranslate(self) -> None:
        self.download_button.setText(t("programs.download"))
        self._show()

    def _show(self) -> None:
        names, disguised, pending, offer = self._state
        if names:
            self.programs_label.setText(t("programs.found", names=names_text(names)) if pending
                                        else t("programs.will_download"))
        self.programs_label.setVisible(bool(names))
        if disguised:
            self.disguised_label.setText(t("programs.disguised", names=names_text(disguised)))
        self.disguised_label.setVisible(bool(disguised))
        self.download_button.setVisible(offer)
        role = "notice-bad" if disguised else "notice-warn"
        if self.property("role") != role:
            self.setProperty("role", role)
            self.style().unpolish(self)
            self.style().polish(self)
        self.setVisible(bool(names or disguised))
