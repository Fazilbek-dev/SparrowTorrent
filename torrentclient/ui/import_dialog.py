"""Окно «Перенести из другой программы» (0.6.2): торренты qBittorrent / uTorrent / BitTorrent
с галочками. Файлы не двигаются; данные другой программы только читаются.

- Уже есть в Sparrow Torrent и нечитаемые записи — без галочки и недоступны.
- «Файлы не найдены» — без галочки, но её можно поставить (тогда торрент качается туда же).
- Пока программа запущена — её строки недоступны и «Закройте <программа>…»; «Проверить снова»
  перечитывает данные и смотрит, закрыта ли она.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from torrentclient.i18n import t
from torrentclient.importers import PROGRAM_NAMES, Found, ImportEntry
from torrentclient.ui.formatting import format_size

_ENABLED = Qt.ItemFlag.ItemIsEnabled
_CHECKABLE = Qt.ItemFlag.ItemIsUserCheckable


class ImportDialog(QDialog):
    def __init__(self, found: list[Found], present: set[str], running: Callable[[str], bool],
                 refresh: Callable[[object, Callable[[list[Found]], None]], None],
                 parent=None) -> None:
        """`refresh(receiver, done)` — перечитать данные в фоне и вызвать `done(found)` в потоке
        окна, если `receiver` (это окно) ещё жив."""
        super().__init__(parent)
        self.setWindowTitle(t("import.title"))
        self._present = present
        self._running_check = running
        self._refresh = refresh
        self._entries: dict[tuple[str, str], ImportEntry] = {}
        self._notices: dict[str, str] = {}
        self._blocked: set[str] = set()
        self.items: dict[tuple[str, str], QTreeWidgetItem] = {}

        layout = QVBoxLayout(self)
        self.empty_label = QLabel(t("import.nothing"))
        self.empty_label.setWordWrap(True)
        layout.addWidget(self.empty_label)
        self.tree = QTreeWidget()
        self.tree.setColumnCount(4)
        self.tree.setHeaderHidden(True)
        self.tree.setRootIsDecorated(False)
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in (1, 2, 3):
            self.tree.header().setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.itemChanged.connect(self._item_changed)
        self._touched: set[tuple[str, str]] = set()  # строки, где человек менял галочку
        layout.addWidget(self.tree, 1)
        row = QHBoxLayout()
        self.recheck_button = QPushButton(t("import.recheck"))
        self.recheck_button.clicked.connect(self._recheck)
        row.addWidget(self.recheck_button)
        row.addStretch(1)
        self.import_button = QPushButton()
        self.import_button.setDefault(True)
        self.import_button.clicked.connect(self.accept)
        row.addWidget(self.import_button)
        cancel = QPushButton(t("button.cancel"))
        cancel.clicked.connect(self.reject)
        row.addWidget(cancel)
        layout.addLayout(row)
        self._fill(found)
        self.resize(720, 420)

    # --- заполнение ---

    def _fill(self, found: list[Found]) -> None:
        self.tree.blockSignals(True)
        self.tree.clear()
        self.items.clear()
        self._entries.clear()
        self._notices.clear()
        self._blocked.clear()
        for f in found:
            name = PROGRAM_NAMES.get(f.program, f.program)
            if f.unsupported == "sqlite":
                notice = t("import.sqlite", program=name)
            elif self._running_check(f.program):
                notice = t("import.close_program", program=name)
                self._blocked.add(f.program)
            else:
                notice = ""
            self._notices[f.program] = notice
            header = QTreeWidgetItem(self.tree, [name + (f" — {notice}" if notice else "")])
            header.setFlags(_ENABLED)
            font = header.font(0)
            font.setBold(True)
            header.setFont(0, font)
            header.setFirstColumnSpanned(True)
            for entry in f.entries:
                self._add_row(entry, f.program in self._blocked)
        self.tree.blockSignals(False)
        self.empty_label.setHidden(bool(found))
        self.tree.setHidden(not found)
        self._update_button()

    def _add_row(self, entry: ImportEntry, blocked: bool) -> None:
        key = (entry.program, entry.tid or entry.name)
        if entry.broken:
            status, enabled, checked = t("import.broken"), False, False
        elif entry.tid in self._present:
            status, enabled, checked = t("import.present"), False, False
        elif entry.files_missing:
            status, enabled, checked = t("import.missing"), True, False
        else:
            status, enabled, checked = t(f"import.state.{entry.state}"), True, True
        size = format_size(entry.size) if entry.size else ""
        item = QTreeWidgetItem([entry.name, size, entry.save_path, status])
        flags = _CHECKABLE | (_ENABLED if enabled and not blocked else Qt.ItemFlag(0))
        item.setFlags(flags)
        item.setCheckState(0, Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        self.tree.addTopLevelItem(item)
        self.items[key] = item
        self._entries[key] = entry

    # --- действия ---

    def _item_changed(self, item, _column) -> None:
        for key, row in self.items.items():
            if row is item:
                self._touched.add(key)
                break
        self._update_button()

    def _recheck(self) -> None:
        # Пока ждём ответа, список и «Перенести» недоступны: ответ перестроит список (0.6.4).
        self.recheck_button.setEnabled(False)
        self.tree.setEnabled(False)
        self.import_button.setEnabled(False)
        self._refresh(self, self._refilled)

    def _refilled(self, found: list[Found]) -> None:
        # Галочки, которые человек ставил или снимал, переносятся на те же торренты.
        ticks = {key: item.checkState(0) for key, item in self.items.items()
                 if key in self._touched}
        self.recheck_button.setEnabled(True)
        self.tree.setEnabled(True)
        self._fill(found)
        self.tree.blockSignals(True)
        for key, state in ticks.items():
            item = self.items.get(key)
            if item is not None and item.flags() & _ENABLED:
                item.setCheckState(0, state)
        self.tree.blockSignals(False)
        self._update_button()

    def _update_button(self) -> None:
        count = len(self.chosen())
        self.import_button.setText(t("import.button", count=count))
        self.import_button.setEnabled(count > 0)

    def notice(self, program: str) -> str:
        """Пояснение у программы («Закройте…», «база SQLite») или ""."""
        return self._notices.get(program, "")

    def chosen(self) -> list[ImportEntry]:
        """Отмеченные торренты у незапущенных программ, в порядке списка."""
        out = []
        for key, item in self.items.items():
            entry = self._entries[key]
            if (entry.program not in self._blocked and item.flags() & _ENABLED
                    and item.checkState(0) == Qt.CheckState.Checked):
                out.append(entry)
        return out
