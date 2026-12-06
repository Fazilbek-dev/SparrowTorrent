"""Главное окно: таблица торрентов, панель подробностей, строка состояния."""

from __future__ import annotations

import logging
import os
import time
from collections import deque
from dataclasses import dataclass

from PySide6.QtCore import QItemSelectionModel, QModelIndex, QSortFilterProxyModel, Qt, QTimer
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QFileDialog,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QSizePolicy,
    QSplitter,
    QTreeView,
    QWidget,
)

from torrentclient.args import AddRequest
from torrentclient.engine import AlreadyAddedError, Engine, Event, read_torrent_files
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui.add_dialog import AddTorrentDialog
from torrentclient.ui.details import DetailsPanel
from torrentclient.ui.formatting import format_size, plural
from torrentclient.ui.remove_flow import RemoveFlow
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
# Одинаковый запрос, пришедший вскоре после уже обработанного (повторная отправка из второй
# копии программы), не открывает диалог снова, а только выделяет торрент, секунды.
DUPLICATE_SECONDS = 10.0


def _rate(bps: int) -> str:
    return f"{format_size(bps)}/с"


def _limit(kib: int) -> str:
    return f"{format_size(kib * 1024)}/с" if kib > 0 else "нет"


def _request_key(req: AddRequest) -> tuple[str, str]:
    if req.kind == "file":
        return req.kind, os.path.normcase(os.path.abspath(req.value))
    return req.kind, req.value.strip()


def _dropped_torrents(mime) -> list[str]:
    if not mime.hasUrls():
        return []
    paths = [os.path.normpath(u.toLocalFile()) for u in mime.urls() if u.isLocalFile()]
    return [p for p in paths if p.lower().endswith(".torrent") and os.path.isfile(p)]


@dataclass
class _Handled:
    """Чем закончилась обработка запроса: когда и с каким торрентом (None — отмена или ошибка)."""
    finished: float
    tid: str | None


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
        self.setAcceptDrops(True)

        self.remove_flow = RemoveFlow(engine, self)
        self._queue: deque[tuple[AddRequest, float]] = deque()
        self._handling = False
        self._handled: dict[tuple[str, str], _Handled] = {}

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
        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(
            lambda pos: self.context_menu().popup(table.viewport().mapToGlobal(pos)))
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
        self.act_recheck = action("Проверить файлы", "Проверить файлы")
        self.act_open_folder = action("Открыть папку", "Открыть папку")
        self.act_settings = action("Настройки…", "⚙")
        self.act_settings.setToolTip("Настройки")
        self.act_add_file.triggered.connect(self._add_file)
        self.act_add_magnet.triggered.connect(self._add_magnet)
        self.act_resume.triggered.connect(lambda: self._engine.resume(self.selected_tids()))
        self.act_pause.triggered.connect(lambda: self._engine.pause(self.selected_tids()))
        self.act_remove.triggered.connect(lambda: self.remove_flow.start(self.selected_tids()))
        self.act_recheck.triggered.connect(lambda: self._engine.recheck(self.selected_tids()))
        self.act_open_folder.triggered.connect(self._open_folder)
        # Настройки подключает задача 10.
        self.act_settings.setEnabled(False)
        # Действия над выделенными торрентами: доступны, только когда что-то выделено.
        self._selection_actions = [self.act_resume, self.act_pause, self.act_remove,
                                   self.act_recheck, self.act_open_folder]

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
        self.torrent_menu.addSeparator()
        self.torrent_menu.addActions([self.act_recheck, self.act_open_folder])

    def context_menu(self) -> QMenu:
        """Контекстное меню списка: кнопки панели над выделенными плюс «Открыть папку»."""
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        menu.addActions([self.act_resume, self.act_pause, self.act_remove])
        menu.addSeparator()
        menu.addActions([self.act_recheck, self.act_open_folder])
        return menu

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
        """Все события движка проходят здесь (TorrentFinished подключает задача 10)."""
        for ev in events:
            log.debug("Событие движка: %s", ev)
            self.remove_flow.on_event(ev)

    def _refresh_details(self) -> None:
        row = self._details_row()
        self.details.set_torrent(self.model.view_at(row) if row is not None else None)

    def _refresh_status(self) -> None:
        down, up = self._engine.totals()
        s = self._settings
        self.down_label.setText(f"↓ {_rate(down)} (лимит: {_limit(s.download_limit_kib)})")
        self.up_label.setText(f"↑ {_rate(up)} (лимит: {_limit(s.upload_limit_kib)})")
        n = self._engine.dht_nodes()
        self.dht_label.setText(f"DHT: {n} {plural(n, 'узел', 'узла', 'узлов')}")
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

    def select_tid(self, tid: str) -> None:
        """Выделяет строку торрента (одну) и прокручивает к ней."""
        row = self.model.row_of(tid)
        if row is None:
            self.model.update(self._engine.torrents())
            row = self.model.row_of(tid)
        if row is None:
            return
        index = self.proxy.mapFromSource(self.model.index(row, 0))
        flags = (QItemSelectionModel.SelectionFlag.ClearAndSelect
                 | QItemSelectionModel.SelectionFlag.Rows)
        self.table.selectionModel().setCurrentIndex(index, flags)
        self.table.scrollTo(index)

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
        """Открывает диалог добавления для каждого запроса по очереди.

        Запросы, пришедшие, пока открыт диалог (вторая копия программы, перетаскивание),
        встают в ту же очередь, а не открывают второй диалог поверх первого.
        """
        now = time.monotonic()
        self._queue.extend((r, now) for r in reqs)
        if self._handling:
            return
        self._handling = True
        try:
            while self._queue:
                req, arrived = self._queue.popleft()
                self._handle_one(req, arrived)
        finally:
            self._handling = False

    def _handle_one(self, req: AddRequest, arrived: float) -> None:
        log.info("Запрос на добавление: %s %s", req.kind, req.value)
        key = _request_key(req)
        prev = self._handled.get(key)
        # Повтор: пришёл, пока такой же запрос ещё обрабатывался, или вскоре после того, как
        # он добавил торрент. Повторную отправку из второй копии программы так не видно.
        if prev is not None and (arrived <= prev.finished
                                 or (prev.tid is not None
                                     and arrived - prev.finished < DUPLICATE_SECONDS)):
            if prev.tid is not None:
                self.select_tid(prev.tid)
            return
        tid = self._add(req)
        now = time.monotonic()
        self._handled = {k: h for k, h in self._handled.items()
                         if now - h.finished < DUPLICATE_SECONDS}
        self._handled[key] = _Handled(now, tid)

    def _add(self, req: AddRequest) -> str | None:
        """Диалог добавления и добавление в движок. Возвращает tid добавленного (или уже
        бывшего в списке) торрента, None — если отменено или не удалось."""
        files = None
        if req.kind == "file":
            try:
                files = read_torrent_files(req.value)
            except (RuntimeError, OSError) as e:
                self._show_warning(f"Не удалось открыть торрент: {e}")
                return None
        s = self._settings
        dialog = AddTorrentDialog(req, s.last_save_dir or s.download_dir, files, self)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return None
            save_dir, start, wanted = dialog.result_values()
        finally:
            dialog.deleteLater()
        try:
            if req.kind == "file":
                tid = self._engine.add_torrent_file(req.value, save_dir, start, wanted)
            else:
                tid = self._engine.add_magnet(req.value, save_dir, start)
        except AlreadyAddedError as e:
            self.select_tid(e.tid)
            self._show_info("Этот торрент уже есть в списке")
            return e.tid
        except (RuntimeError, OSError) as e:
            self._show_warning(f"Не удалось открыть торрент: {e}")
            return None
        s.last_save_dir = save_dir
        try:
            self._storage.save_settings(s)
        except OSError:
            log.exception("Не удалось сохранить настройки")
        self.select_tid(tid)
        return tid

    # --- действия ---

    def _add_file(self) -> None:
        s = self._settings
        paths, _ = QFileDialog.getOpenFileNames(self, "Добавить торрент",
                                                s.last_save_dir or s.download_dir,
                                                "Торрент-файлы (*.torrent)")
        if paths:
            self.handle_requests([AddRequest("file", os.path.normpath(p)) for p in paths])

    def _clipboard_text(self) -> str:
        return QGuiApplication.clipboard().text()

    def _add_magnet(self) -> None:
        clip = self._clipboard_text().strip()
        text, ok = QInputDialog.getText(self, "Добавить magnet-ссылку", "Magnet-ссылка:",
                                        QLineEdit.EchoMode.Normal,
                                        clip if clip.lower().startswith("magnet:?") else "")
        text = text.strip()
        if ok and text:
            self.handle_requests([AddRequest("magnet", text)])

    def _open_folder(self) -> None:
        row = self._details_row()
        if row is None:
            return
        path = self.model.view_at(row).save_path
        try:
            os.startfile(path)
        except OSError as e:
            self._show_warning(f"Не удалось открыть папку {path}: {e}")

    def _show_info(self, text: str) -> None:
        QMessageBox.information(self, "TorrentClient", text)

    def _show_warning(self, text: str) -> None:
        QMessageBox.warning(self, "TorrentClient", text)

    # --- перетаскивание ---

    def dragEnterEvent(self, event) -> None:
        if _dropped_torrents(event.mimeData()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event) -> None:
        self.dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        paths = _dropped_torrents(event.mimeData())
        if not paths:
            event.ignore()
            return
        event.acceptProposedAction()
        reqs = [AddRequest("file", p) for p in paths]
        # После возврата из dropEvent: модальный диалог внутри него держал бы Проводник.
        QTimer.singleShot(0, self, lambda: self.handle_requests(reqs))
