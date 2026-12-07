"""Модель таблицы торрентов и делегаты её колонок."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QAbstractTableModel, QModelIndex, QPersistentModelIndex, QSize, Qt
from PySide6.QtWidgets import (
    QStyle,
    QStyledItemDelegate,
    QStyleOptionProgressBar,
    QStyleOptionViewItem,
)

from torrentclient.engine import TorrentView
from torrentclient.ui.formatting import format_eta, format_ratio, format_size, format_speed

SORT_ROLE = Qt.UserRole + 1

COLUMNS = ["Имя", "Размер", "Готово", "Состояние", "↓", "↑", "Сиды/Пиры", "Осталось", "Рейтинг",
           "Добавлен"]
(COL_NAME, COL_SIZE, COL_PROGRESS, COL_STATE, COL_DOWN, COL_UP, COL_PEERS, COL_ETA, COL_RATIO,
 COL_ADDED) = range(len(COLUMNS))

STATE_TEXT = {"metadata": "Метаданные", "checking": "Проверка", "downloading": "Загрузка",
              "seeding": "Раздача", "paused": "Пауза", "queued": "В очереди", "error": "Ошибка"}

_HEADER_TIPS = {COL_DOWN: "Скорость скачивания", COL_UP: "Скорость отдачи",
                COL_PEERS: "Подключено (всего в рое)"}
_RIGHT = {COL_SIZE, COL_DOWN, COL_UP, COL_ETA, COL_RATIO}


def progress_text(progress: float) -> str:
    # Вниз, а не по правилам округления: 99.6 % не должно выглядеть как готовый торрент.
    return f"{int(progress * 100)}%"


def _size_text(v: TorrentView) -> str:
    # Пока нет метаданных, размер неизвестен; «0 Б» выглядело бы как пустой торрент.
    return "—" if v.state == "metadata" and v.total_size == 0 else format_size(v.total_size)


def _added_text(ts: int) -> str:
    return datetime.fromtimestamp(ts).strftime("%d.%m.%Y %H:%M") if ts > 0 else "—"


# По колонкам, в порядке COLUMNS: текст для показа и ключ сортировки (SORT_ROLE).
_DISPLAY = [
    lambda v: v.name,
    lambda v: _size_text(v),
    lambda v: progress_text(v.progress),
    lambda v: STATE_TEXT.get(v.state, v.state),
    lambda v: format_speed(v.down_rate) or "—",
    lambda v: format_speed(v.up_rate) or "—",
    lambda v: f"{v.seeds} ({v.seeds_total})/{v.peers} ({v.peers_total})",
    lambda v: format_eta(v.eta),
    lambda v: format_ratio(v.ratio),
    lambda v: _added_text(v.added),
]
_SORT_KEY = [
    lambda v: v.name.casefold(),
    lambda v: v.total_size,
    lambda v: v.progress,
    lambda v: STATE_TEXT.get(v.state, v.state),
    lambda v: v.down_rate,
    lambda v: v.up_rate,
    lambda v: v.seeds,
    # Неизвестное время — в конец при сортировке по возрастанию.
    lambda v: float(v.eta) if v.eta is not None else float("inf"),
    lambda v: v.ratio,
    lambda v: v.added,
]


class TorrentTableModel(QAbstractTableModel):
    """Строки обновляются на месте (`dataChanged`), а не сбросом модели: иначе выделение
    и прокрутка сбрасывались бы каждую секунду."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._rows: list[TorrentView] = []

    def update(self, views: list[TorrentView]) -> None:
        new = {v.tid: v for v in views}
        for row in reversed(range(len(self._rows))):
            if self._rows[row].tid not in new:
                self.beginRemoveRows(QModelIndex(), row, row)
                del self._rows[row]
                self.endRemoveRows()
        last = len(COLUMNS) - 1
        for row, old in enumerate(self._rows):
            v = new.pop(old.tid)
            if v != old:
                self._rows[row] = v
                self.dataChanged.emit(self.index(row, 0), self.index(row, last))
        if new:
            first = len(self._rows)
            self.beginInsertRows(QModelIndex(), first, first + len(new) - 1)
            self._rows.extend(new.values())
            self.endInsertRows()

    def tid_at(self, row: int) -> str:
        return self._rows[row].tid

    def view_at(self, row: int) -> TorrentView:
        return self._rows[row]

    def row_of(self, tid: str) -> int | None:
        return next((r for r, v in enumerate(self._rows) if v.tid == tid), None)

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._rows)

    def columnCount(self, parent: QModelIndex | QPersistentModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(COLUMNS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        v = self._rows[index.row()]
        col = index.column()
        if role == Qt.ItemDataRole.DisplayRole:
            return _DISPLAY[col](v)
        if role == SORT_ROLE:
            return _SORT_KEY[col](v)
        if role == Qt.ItemDataRole.ToolTipRole:
            if col == COL_NAME:
                return v.name
            if col == COL_STATE and v.error:
                return v.error
        if role == Qt.ItemDataRole.TextAlignmentRole and col in _RIGHT:
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation != Qt.Orientation.Horizontal or not 0 <= section < len(COLUMNS):
            return None
        if role == Qt.ItemDataRole.DisplayRole:
            return COLUMNS[section]
        if role == Qt.ItemDataRole.ToolTipRole:
            return _HEADER_TIPS.get(section)
        return None


class ProgressDelegate(QStyledItemDelegate):
    """Рисует колонку «Готово» прогресс-баром; доля берётся из SORT_ROLE (0..1)."""

    def sizeHint(self, option, index) -> QSize:
        # Строка таблицы по высоте берётся по самой высокой ячейке: место для полосы.
        size = super().sizeHint(option, index)
        return QSize(size.width(), max(size.height(), option.fontMetrics.height() + 10))

    def paint(self, painter, option, index) -> None:
        option = QStyleOptionViewItem(option)
        self.initStyleOption(option, index)
        widget = option.widget
        style = widget.style() if widget is not None else None
        if style is None:
            return super().paint(painter, option, index)
        style.drawPrimitive(QStyle.PrimitiveElement.PE_PanelItemViewItem, option, painter, widget)
        bar = QStyleOptionProgressBar()
        bar.rect = option.rect.adjusted(3, 3, -3, -3)
        bar.minimum = 0
        bar.maximum = 1000
        bar.progress = int((index.data(SORT_ROLE) or 0.0) * 1000)
        bar.text = index.data(Qt.ItemDataRole.DisplayRole)
        bar.textVisible = True
        bar.textAlignment = Qt.AlignmentFlag.AlignCenter
        bar.state = QStyle.StateFlag.State_Enabled | QStyle.StateFlag.State_Horizontal
        bar.palette = option.palette
        bar.fontMetrics = option.fontMetrics
        style.drawControl(QStyle.ControlElement.CE_ProgressBar, bar, painter, widget)
