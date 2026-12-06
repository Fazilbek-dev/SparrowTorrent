"""Главное окно: таблица торрентов, панель подробностей, строка состояния."""

from __future__ import annotations

import logging

from PySide6.QtCore import QModelIndex, QSortFilterProxyModel, Qt, QTimer
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QMainWindow,
    QSizePolicy,
    QSplitter,
    QTreeView,
    QWidget,
)

from torrentclient.args import AddRequest
from torrentclient.engine import Engine, Event
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui.details import DetailsPanel
from torrentclient.ui.formatting import format_size
from torrentclient.ui.torrent_model import (
    COL_ADDED,
    COL_PROGRESS,
    SORT_ROLE,
    ProgressDelegate,
    TorrentTableModel,
)

log = logging.getLogger(__name__)

REFRESH_MS = 1000
_COLUMN_WIDTHS = [270, 80, 120, 95, 85, 85, 115, 90, 70, 120]
_NO_INCOMING_TIP = ("Скорость может быть ниже. Включите UPnP на роутере или пробросьте "
                    "порт {port} вручную.")


def _rate(bps: int) -> str:
    return f"{format_size(bps)}/с"


def _limit(kib: int) -> str:
    return f"{format_size(kib * 1024)}/с" if kib > 0 else "нет"


def _plural(n: int, one: str, few: str, many: str) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


class MainWindow(QMainWindow):
    def __init__(self, engine: Engine, storage: Storage, settings: Settings) -> None:
        super().__init__()
        self._engine = engine
        self._storage = storage
        self._settings = settings
        self.setWindowTitle("TorrentClient")
        self.resize(1150, 680)

        self.model = TorrentTableModel(self)
        self.proxy = QSortFilterProxyModel(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.setSortRole(SORT_ROLE)
        self.table = self._create_table()
        self.details = DetailsPanel(engine)
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self.table)
        splitter.addWidget(self.details)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        splitter.setChildrenCollapsible(False)
        self.setCentralWidget(splitter)

        self._create_actions()
        self._create_status_bar()
        selection = self.table.selectionModel()
        selection.selectionChanged.connect(self._on_selection_changed)
        selection.currentRowChanged.connect(lambda *_: self._refresh_details())

        self.timer = QTimer(self)
        self.timer.setInterval(REFRESH_MS)
        self.timer.timeout.connect(self._tick)
        self.timer.start()
        self._tick()
        self._update_actions()

    # --- построение ---

    def _create_table(self) -> QTreeView:
        # Плоский QTreeView, а не QTableView: стиль Windows 11 рисует выделение QTableView
        # по ячейкам (с меткой в каждой), а у QTreeView — целой строкой.
        table = QTreeView()
        table.setModel(self.proxy)
        table.setRootIsDecorated(False)
        table.setItemsExpandable(False)
        table.setUniformRowHeights(True)
        table.setAllColumnsShowFocus(True)
        table.setItemDelegateForColumn(COL_PROGRESS, ProgressDelegate(table))
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setWordWrap(False)
        header = table.header()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(False)
        header.setHighlightSections(False)
        for col, width in enumerate(_COLUMN_WIDTHS):
            table.setColumnWidth(col, width)
        table.setSortingEnabled(True)
        table.sortByColumn(COL_ADDED, Qt.SortOrder.AscendingOrder)
        return table

    def _create_actions(self) -> None:
        def action(text: str, icon_text: str) -> QAction:
            a = QAction(text, self)
            a.setIconText(icon_text)
            return a

        self.act_add_file = action("Добавить файл…", "+ Файл")
        self.act_add_magnet = action("Добавить magnet-ссылку…", "+ Magnet")
        self.act_resume = action("Продолжить", "▶ Продолжить")
        # «❚❚», а не «⏸»: тот в Windows рисуется цветным эмодзи.
        self.act_pause = action("Пауза", "❚❚ Пауза")
        self.act_remove = action("Удалить…", "✕ Удалить")
        self.act_settings = action("Настройки…", "⚙")
        self.act_settings.setToolTip("Настройки")
        self.act_resume.triggered.connect(lambda: self._engine.resume(self.selected_tids()))
        self.act_pause.triggered.connect(lambda: self._engine.pause(self.selected_tids()))
        # Добавление и удаление подключает задача 9, настройки — задача 10.
        for a in (self.act_add_file, self.act_add_magnet, self.act_remove, self.act_settings):
            a.setEnabled(False)
        # Действия над выделенными торрентами: доступны, только когда что-то выделено.
        self._selection_actions = [self.act_resume, self.act_pause]

        self.toolbar = self.addToolBar("Панель инструментов")
        self.toolbar.setObjectName("toolbar")
        self.toolbar.setMovable(False)
        self.toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.toolbar.addActions([self.act_add_file, self.act_add_magnet])
        self.toolbar.addSeparator()
        self.toolbar.addActions([self.act_resume, self.act_pause, self.act_remove])
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.toolbar.addWidget(spacer)
        self.toolbar.addAction(self.act_settings)

        self.file_menu = self.menuBar().addMenu("Файл")
        self.file_menu.addActions([self.act_add_file, self.act_add_magnet])
        self.file_menu.addSeparator()
        self.file_menu.addAction(self.act_settings)
        self.torrent_menu = self.menuBar().addMenu("Торрент")
        self.torrent_menu.addActions([self.act_resume, self.act_pause])
        self.torrent_menu.addSeparator()
        self.torrent_menu.addAction(self.act_remove)

    def _create_status_bar(self) -> None:
        bar = self.statusBar()
        self.down_label = QLabel()
        self.up_label = QLabel()
        self.dht_label = QLabel()
        self.port_label = QLabel()
        for label in (self.down_label, self.up_label, self.dht_label):
            bar.addWidget(label)
        bar.addPermanentWidget(self.port_label)

    # --- обновление ---

    def _tick(self) -> None:
        self._on_events(self._engine.poll())
        self.model.update(self._engine.torrents())
        self._refresh_details()
        self._refresh_status()

    def _on_events(self, events: list[Event]) -> None:
        """Все события движка проходят здесь (TorrentRemoved — задача 9, TorrentFinished — 10)."""
        for ev in events:
            log.debug("Событие движка: %s", ev)

    def _refresh_details(self) -> None:
        row = self._details_row()
        self.details.set_torrent(self.model.view_at(row) if row is not None else None)

    def _refresh_status(self) -> None:
        down, up = self._engine.totals()
        s = self._settings
        self.down_label.setText(f"↓ {_rate(down)} (лимит: {_limit(s.download_limit_kib)})")
        self.up_label.setText(f"↑ {_rate(up)} (лимит: {_limit(s.upload_limit_kib)})")
        n = self._engine.dht_nodes()
        self.dht_label.setText(f"DHT: {n} {_plural(n, 'узел', 'узла', 'узлов')}")
        port = self._engine.listen_port()
        if self._engine.has_incoming():
            self.port_label.setText("Порт открыт")
            self.port_label.setToolTip(f"Порт {port} принимает входящие подключения.")
        else:
            self.port_label.setText("Входящих подключений нет")
            self.port_label.setToolTip(_NO_INCOMING_TIP.format(port=port))

    # --- выделение ---

    def _selected_source_rows(self) -> list[int]:
        rows = sorted(self.table.selectionModel().selectedRows(), key=lambda i: i.row())
        return [self.proxy.mapToSource(i).row() for i in rows]

    def selected_tids(self) -> list[str]:
        return [self.model.tid_at(r) for r in self._selected_source_rows()]

    def _details_row(self) -> int | None:
        """Строка для панели подробностей: текущая, если она выделена, иначе первая выделенная."""
        selection = self.table.selectionModel()
        current = selection.currentIndex()
        if current.isValid() and selection.isRowSelected(current.row(), QModelIndex()):
            return self.proxy.mapToSource(current).row()
        rows = self._selected_source_rows()
        return rows[0] if rows else None

    def _on_selection_changed(self, *_) -> None:
        self._update_actions()
        self._refresh_details()

    def _update_actions(self) -> None:
        has_selection = self.table.selectionModel().hasSelection()
        for a in self._selection_actions:
            a.setEnabled(has_selection)

    # --- запросы на добавление ---

    def activate_and_handle(self, reqs: list[AddRequest]) -> None:
        """Повторный запуск программы: окно выходит на передний план, затем обрабатываются
        запросы (список бывает пустым — тогда только показать окно)."""
        self.bring_to_front()
        self.handle_requests(reqs)

    def bring_to_front(self) -> None:
        # Снимается только «свёрнуто»: развёрнутое на весь экран окно таким и останется.
        self.setWindowState((self.windowState() & ~Qt.WindowState.WindowMinimized)
                            | Qt.WindowState.WindowActive)
        self.show()
        self.raise_()
        self.activateWindow()

    def handle_requests(self, reqs: list[AddRequest]) -> None:
        # ВРЕМЕННО (до задачи 9): диалоги добавления подключает задача 9.
        for r in reqs:
            log.info("Запрос на добавление: %s %s", r.kind, r.value)
