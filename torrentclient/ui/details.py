"""Панель подробностей выбранного торрента: «Общее», «Файлы», «Трекеры», «Пиры»."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFormLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)

from torrentclient.engine import Engine, FileView, TorrentView
from torrentclient.ui.formatting import format_size, format_speed
from torrentclient.ui.torrent_model import progress_text

_CHECKED = Qt.CheckState.Checked
_UNCHECKED = Qt.CheckState.Unchecked


def _value_label() -> QLabel:
    label = QLabel()
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    label.setWordWrap(True)
    return label


def _read_only_table(headers: list[str]) -> QTableWidget:
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.verticalHeader().hide()
    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    return table


def _fill_table(table: QTableWidget, rows: list[list[str]]) -> None:
    """Заполняет таблицу на месте, чтобы не сбрасывать прокрутку и выделение."""
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            item = table.item(r, c)
            if item is None:
                table.setItem(r, c, QTableWidgetItem(text))
            elif item.text() != text:
                item.setText(text)


class DetailsPanel(QTabWidget):
    """Показывает торрент, переданный в `set_torrent`. Обновляется только видимая вкладка:
    списки файлов и пиров у больших торрентов дорого запрашивать каждую секунду."""

    def __init__(self, engine: Engine, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._engine = engine
        self._view: TorrentView | None = None

        self.general_tab = QWidget()
        form = QFormLayout(self.general_tab)
        self.path_label = _value_label()
        self.size_label = _value_label()
        self.hash_label = _value_label()
        self.error_label = _value_label()
        form.addRow("Путь:", self.path_label)
        form.addRow("Размер:", self.size_label)
        form.addRow("Хеш:", self.hash_label)
        form.addRow("Ошибка:", self.error_label)

        self.files_tab = QTreeWidget()
        self.files_tab.setHeaderLabels(["Имя", "Размер", "Готово"])
        self.files_tab.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.files_tab.header().setStretchLastSection(False)
        self.files_tab.itemChanged.connect(self._on_item_changed)
        self._file_items: list[QTreeWidgetItem] = []  # по FileView.index
        self._file_paths: list[str] = []
        self._filling = False  # галочки ставит программа, а не пользователь
        self._apply_tid: str | None = None  # выбор файлов ждёт отправки в движок

        self.trackers_tab = _read_only_table(["Адрес", "Состояние"])
        self.peers_tab = _read_only_table(["Адрес", "Клиент", "↓", "↑", "Готово"])

        self.addTab(self.general_tab, "Общее")
        self.addTab(self.files_tab, "Файлы")
        self.addTab(self.trackers_tab, "Трекеры")
        self.addTab(self.peers_tab, "Пиры")
        self.currentChanged.connect(lambda _: self.refresh())

    @property
    def tid(self) -> str | None:
        return self._view.tid if self._view is not None else None

    def set_torrent(self, view: TorrentView | None) -> None:
        if (view.tid if view is not None else None) != self.tid:
            self._clear_files()
        self._view = view
        self.refresh()

    def file_items(self) -> list[QTreeWidgetItem]:
        return list(self._file_items)

    def refresh(self) -> None:
        self._fill_general()
        current = self.currentWidget()
        if current is self.files_tab:
            self._fill_files()
        elif current is self.trackers_tab:
            trackers = self._engine.trackers(self.tid) if self.tid else []
            _fill_table(self.trackers_tab, [[t.url, t.status] for t in trackers])
        elif current is self.peers_tab:
            peers = self._engine.peers(self.tid) if self.tid else []
            _fill_table(self.peers_tab, [
                [p.address, p.client, format_speed(p.down_rate) or "—", format_speed(p.up_rate) or "—",
                 progress_text(p.progress)] for p in peers])

    # --- «Общее» ---

    def _fill_general(self) -> None:
        v = self._view
        self.path_label.setText(v.save_path if v else "")
        self.size_label.setText(format_size(v.total_size) if v else "")
        self.hash_label.setText(v.tid if v else "")
        self.error_label.setText((v.error or "—") if v else "")

    # --- «Файлы» ---

    def _clear_files(self) -> None:
        self._filling = True
        try:
            self.files_tab.clear()
        finally:
            self._filling = False
        self._file_items = []
        self._file_paths = []
        self._apply_tid = None

    def _fill_files(self) -> None:
        # Без метаданных список пуст; дерево строится, как только они появятся.
        files = self._engine.files(self.tid) if self.tid else []
        if [f.path for f in files] != self._file_paths:
            self._clear_files()
            self._build_tree(files)
        self._filling = True
        try:
            for f, item in zip(files, self._file_items):
                # Пока выбор пользователя не отправлен, галочки не трогаем.
                state = _CHECKED if f.wanted else _UNCHECKED
                if self._apply_tid is None and item.checkState(0) != state:
                    item.setCheckState(0, state)
                text = progress_text(f.progress)
                if item.text(2) != text:
                    item.setText(2, text)
        finally:
            self._filling = False

    def _build_tree(self, files: list[FileView]) -> None:
        self._filling = True
        try:
            folders: dict[tuple[str, ...], QTreeWidgetItem] = {}
            folder_sizes: dict[tuple[str, ...], int] = {}
            for f in files:
                parts = tuple(f.path.replace("\\", "/").split("/"))
                parent = self.files_tab.invisibleRootItem()
                for depth in range(1, len(parts)):
                    key = parts[:depth]
                    if key not in folders:
                        folders[key] = QTreeWidgetItem(parent, [parts[depth - 1]])
                        folders[key].setFlags(Qt.ItemFlag.ItemIsEnabled
                                              | Qt.ItemFlag.ItemIsUserCheckable
                                              | Qt.ItemFlag.ItemIsAutoTristate)
                    parent = folders[key]
                    folder_sizes[key] = folder_sizes.get(key, 0) + f.size
                item = QTreeWidgetItem(parent, [parts[-1], format_size(f.size), ""])
                item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
                              | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(0, _CHECKED if f.wanted else _UNCHECKED)
                self._file_items.append(item)
            for key, folder in folders.items():
                folder.setText(1, format_size(folder_sizes[key]))
            right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            for item in [*self._file_items, *folders.values()]:
                item.setTextAlignment(1, right)
                item.setTextAlignment(2, right)
            self.files_tab.expandAll()
        finally:
            self._filling = False
        self._file_paths = [f.path for f in files]

    def _on_item_changed(self, item: QTreeWidgetItem, column: int) -> None:
        if self._filling or column != 0 or self.tid is None:
            return
        # Галочка у папки меняет всех потомков, и на каждого приходит itemChanged:
        # в движок отправляется один итоговый выбор.
        if self._apply_tid is None:
            self._apply_tid = self.tid
            QTimer.singleShot(0, self, self._apply_wanted)

    def _apply_wanted(self) -> None:
        tid, self._apply_tid = self._apply_tid, None
        if tid is None or tid != self.tid or not self._file_items:
            return
        self._engine.set_file_priorities(
            tid, [4 if i.checkState(0) == _CHECKED else 0 for i in self._file_items])
