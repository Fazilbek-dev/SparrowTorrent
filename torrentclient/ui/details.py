"""Панель выбранного торрента (под списком): вкладки «Файлы» и «Подробнее».

«Файлы» — дерево папок и файлов: галочка и имя, размер, готовность (мини-полоса), приоритет.
Снятая галочка — то же, что «Не скачивать». «Подробнее» — где лежит, когда добавлен, сколько
отдано, сколько людей подключено и свёрнутый блок «Для опытных»: хеш, трекеры, участники.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

from PySide6.QtCore import QModelIndex, QPoint, QRect, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (
    QActionGroup,
    QColor,
    QGuiApplication,
    QIcon,
    QPainter,
    QPen,
    QTransform,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMenu,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from torrentclient import media, safety
from torrentclient.engine import FILE_PRIORITIES, Engine, FileView, TorrentView
from torrentclient.i18n import t
from torrentclient.ui import icons
from torrentclient.ui.formatting import format_percent, format_size, format_speed
from torrentclient.ui.programs_bar import ProgramsBar
from torrentclient.ui.theme import Palette, faint_text, theme_manager
from torrentclient.ui.widgets import pixel_size, text_scale
from torrentclient.ui.wording import (
    action_label,
    added_text,
    details_tabs,
    file_columns,
    file_priority_label,
    peer_columns,
    people,
    ratio_text,
    tracker_columns,
    menu_label,
)

_CHECKED = Qt.CheckState.Checked
_UNCHECKED = Qt.CheckState.Unchecked

COL_NAME, COL_SIZE, COL_DONE, COL_PRIORITY = range(4)
INDEX_ROLE = Qt.ItemDataRole.UserRole  # у файла — FileView.index (колонка имени)
PROGRESS_ROLE = Qt.ItemDataRole.UserRole + 1  # 0..1 (колонка «Готово»)
PRIORITY_ROLE = Qt.ItemDataRole.UserRole + 2  # priority_level(); у папки «Разный» — None
DANGER_ROLE = Qt.ItemDataRole.UserRole + 3  # маскирующаяся программа: имя красным (колонка имени)
NORMAL = 4  # «Обычный»: его получает файл, на котором снова поставили галочку

# Размеры по макету (`.file-row`, `.mini-progress`, `select`), px при обычном тексте.
ROW_HEIGHT = 30
BAR_WIDTH = 44
BAR_HEIGHT = 5
BAR_GAP = 6
SELECT_HEIGHT = 22
SELECT_MAX_WIDTH = 132
COLUMN_WIDTHS = {COL_SIZE: 86, COL_DONE: 104, COL_PRIORITY: 148}


def priority_level(priority: int) -> int:
    """Ближайший известный уровень (из FILE_PRIORITIES) для показа: libtorrent допускает 0–7,
    и файл продолжения от другой программы может хранить, например, 2 или 6."""
    if priority <= 0:
        return 0
    if priority < NORMAL:
        return 1
    return NORMAL if priority == NORMAL else 7


def _qcolor(color: str) -> QColor:
    return QColor(color)


def _px(widget: QWidget, base: int) -> int:
    return round(base * text_scale(widget))


# --- «Файлы» ---

class _FileDelegate(QStyledItemDelegate):
    """Колонка «Готово» — мини-полоса и «63 %», колонка «Приоритет» — поле, как выпадающий
    список макета (по щелчку открывается меню). Файл «Не скачивать» — бледнее."""

    def sizeHint(self, option, index) -> QSize:
        hint = super().sizeHint(option, index)
        return QSize(hint.width(), max(hint.height(), _px(self.parent(), ROW_HEIGHT)))

    def initStyleOption(self, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        super().initStyleOption(option, index)
        if index.column() in (COL_DONE, COL_PRIORITY):
            option.text = ""  # их рисует paint()
        elif index.data(DANGER_ROLE):
            option.palette.setColor(option.palette.ColorRole.Text,
                                    _qcolor(theme_manager().palette().bad))
        elif index.siblingAtColumn(COL_PRIORITY).data(PRIORITY_ROLE) == 0:
            option.palette.setColor(option.palette.ColorRole.Text,
                                    _qcolor(faint_text(theme_manager().palette())))

    def paint(self, painter: QPainter, option, index) -> None:
        super().paint(painter, option, index)
        column = index.column()
        if column not in (COL_DONE, COL_PRIORITY):
            return
        p = theme_manager().palette()
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = option.font
        font.setPixelSize(max(1, round(pixel_size(option.font) * 11 / 13)))
        painter.setFont(font)
        if column == COL_DONE:
            self._paint_progress(painter, option.rect, index, p)
        else:
            self._paint_select(painter, option.rect, index, p)
        painter.restore()

    def _paint_progress(self, painter: QPainter, rect: QRect, index, p: Palette) -> None:
        w = self.parent()
        bar = QRectF(rect.left() + _px(w, 8), rect.center().y() - _px(w, BAR_HEIGHT) / 2 + 1,
                     _px(w, BAR_WIDTH), _px(w, BAR_HEIGHT))
        radius = bar.height() / 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_qcolor(p.surface3))
        painter.drawRoundedRect(bar, radius, radius)
        fraction = max(0.0, min(1.0, float(index.data(PROGRESS_ROLE) or 0.0)))
        if fraction > 0:
            fill = QRectF(bar)
            fill.setWidth(max(bar.height(), bar.width() * fraction))
            painter.setBrush(_qcolor(p.accent))
            painter.drawRoundedRect(fill, radius, radius)
        text_rect = QRect(round(bar.right()) + _px(w, BAR_GAP), rect.top(),
                          rect.right() - round(bar.right()) - _px(w, BAR_GAP), rect.height())
        painter.setPen(_qcolor(p.muted))
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                         index.data(Qt.ItemDataRole.DisplayRole) or "")

    def _paint_select(self, painter: QPainter, rect: QRect, index, p: Palette) -> None:
        text = index.data(Qt.ItemDataRole.DisplayRole) or ""
        if not text:
            return
        w = self.parent()
        pad = _px(w, 6)
        height = _px(w, SELECT_HEIGHT)
        box = QRectF(rect.left() + pad, rect.center().y() - height / 2 + 1,
                     min(rect.width() - 2 * pad, _px(w, SELECT_MAX_WIDTH)), height)
        hovered = bool(self.parent().hovered_priority_cell(index))
        painter.setPen(QPen(_qcolor(p.muted if hovered else p.line), 1))
        painter.setBrush(_qcolor(p.surface3 if hovered else p.surface2))
        painter.drawRoundedRect(box.adjusted(0.5, 0.5, -0.5, -0.5), 5, 5)
        chevron = _px(w, 10)
        pm = icons.pixmap("chevron", p.muted, chevron)
        painter.drawPixmap(round(box.right()) - chevron - _px(w, 6),
                           round(box.center().y() - chevron / 2), pm)
        quiet = index.data(PRIORITY_ROLE) in (0, None)
        painter.setPen(_qcolor(p.muted if quiet else p.text))
        text_rect = box.adjusted(_px(w, 8), 0, -(chevron + _px(w, 10)), 0).toRect()
        elided = painter.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight,
                                                  text_rect.width())
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                         elided)


class FileTree(QTreeWidget):
    """Дерево файлов торрента с галочками и приоритетами.

    Приоритеты хранятся здесь (`priorities()`, по FileView.index); любое изменение их
    пользователем — сигнал `edited`. Приоритет папки — у всех файлов внутри.

    `set_marks` отмечает программы (значок) и маскирующиеся программы (красным): маскирующиеся
    «заперты» — галочка и приоритет папки их не включают, только действие на самом файле.
    `show_progress=False` прячет колонку «Готово» (в окне добавления ещё нечего показывать)."""

    edited = Signal()

    def __init__(self, parent: QWidget | None = None, show_progress: bool = True) -> None:
        super().__init__(parent)
        self.setColumnCount(len(file_columns()))
        self.setColumnHidden(COL_DONE, not show_progress)
        self.setItemDelegate(_FileDelegate(self))
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setUniformRowHeights(True)
        self.setMouseTracking(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("FileTree { border: none; border-radius: 0px; "
                           "background: transparent; }")
        header = self.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(COL_NAME, QHeaderView.ResizeMode.Stretch)
        for column in COLUMN_WIDTHS:
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
        self._sync_widths()
        right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        self.headerItem().setTextAlignment(COL_SIZE, right)
        self.itemChanged.connect(self._on_item_changed)
        self.itemClicked.connect(self._on_item_clicked)

        self._items: list[QTreeWidgetItem] = []  # файлы по FileView.index
        self._paths: list[str] = []
        self._sizes: list[int] = []
        self._prios: list[int] = []
        self._progress: list[float] = []
        # Папки и номера файлов внутри них (на любой глубине), от внутренних к внешним.
        self._folders: list[tuple[QTreeWidgetItem, list[int]]] = []
        self._filling = False  # галочки ставит программа, а не пользователь
        self._hover = QModelIndex()
        # (готовность, приоритеты) из движка при последнем показе; None — сверить заново.
        self._shown: tuple | None = None
        self._programs: set[int] = set()
        self._locked: set[int] = set()
        self.retranslate()
        theme_manager().changed.connect(self._show_marks)

    def retranslate(self) -> None:
        """Язык сменился: заголовки колонок, размеры, проценты и приоритеты — заново."""
        header = self.headerItem()
        for column, text in enumerate(file_columns()):
            header.setText(column, text)
        self._shown = None
        self._filling = True
        try:
            for index, item in enumerate(self._items):
                item.setText(COL_SIZE, format_size(self._sizes[index]))
                self._show_file(index)
            for folder, indexes in self._folders:
                folder.setText(COL_SIZE, format_size(sum(self._sizes[i] for i in indexes)))
            self._show_folders()
        finally:
            self._filling = False
        self._show_marks()

    # --- данные ---

    def file_items(self) -> list[QTreeWidgetItem]:
        return list(self._items)

    def priorities(self) -> list[int]:
        return list(self._prios)

    def clear_files(self) -> None:
        self._filling = True
        try:
            self.clear()
        finally:
            self._filling = False
        self._items, self._paths, self._sizes, self._prios, self._progress = [], [], [], [], []
        self._folders = []
        self._shown: tuple | None = None
        self._programs, self._locked = set(), set()

    def set_marks(self, programs: Iterable[int], disguised: Iterable[int]) -> None:
        """Программы и маскирующиеся программы (номера FileView.index) для текущих файлов."""
        self._programs = set(programs)
        self._locked = set(disguised)
        self._show_marks()

    def locked(self) -> set[int]:
        """Маскирующиеся программы: папкой их не включить."""
        return set(self._locked)

    def set_files(self, files: list[FileView], keep_priorities: bool = False) -> None:
        """Показывает файлы. Если список путей тот же, дерево не перестраивается (прокрутка и
        раскрытие сохраняются). `keep_priorities` — выбор пользователя ещё не отправлен, и
        приоритеты из движка не трогают его."""
        if [f.path for f in files] != self._paths:
            self.clear_files()
            self._build(files)
        # Каждую секунду обычно ничего не меняется: тогда файлы не перебираются. Пока выбор
        # пользователя не отправлен, снимок не запоминается — следующий показ сверит всё.
        snapshot = (tuple(f.progress for f in files), tuple(f.priority for f in files))
        if snapshot == self._shown:
            return
        self._shown = None if keep_priorities else snapshot
        self._filling = True
        try:
            for f in files:
                self._progress[f.index] = f.progress
                if not keep_priorities and self._prios[f.index] != f.priority:
                    self._prios[f.index] = f.priority
                self._show_file(f.index)
            self._show_folders()
        finally:
            self._filling = False

    def set_file_priority(self, index: int, priority: int) -> None:
        self._set_priorities([index], priority)

    def set_folder_priority(self, item: QTreeWidgetItem, priority: int) -> None:
        """Приоритет файлу или всем файлам папки. Включение папки пропускает запертые файлы."""
        indexes = self._indexes_under(item)
        if priority > 0 and item.data(COL_NAME, INDEX_ROLE) is None:
            indexes = [i for i in indexes if i not in self._locked]
        self._set_priorities(indexes, priority)

    def set_priorities(self, indexes: list[int], priority: int) -> None:
        """Приоритет сразу нескольким файлам — одним сигналом `edited`."""
        self._set_priorities(list(indexes), priority)

    def _set_priorities(self, indexes: list[int], priority: int) -> None:
        if priority not in FILE_PRIORITIES:
            raise ValueError(f"unknown file priority: {priority}")
        self._filling = True
        try:
            for i in indexes:
                self._prios[i] = priority
                self._show_file(i)
            self._show_folders()
        finally:
            self._filling = False
        if indexes:
            self.edited.emit()

    def _indexes_under(self, item: QTreeWidgetItem) -> list[int]:
        index = item.data(COL_NAME, INDEX_ROLE)
        if index is not None:
            return [index]
        return next((indexes for folder, indexes in self._folders if folder is item), [])

    # --- построение и показ ---

    def _build(self, files: list[FileView]) -> None:
        self._filling = True
        try:
            folders: dict[tuple[str, ...], QTreeWidgetItem] = {}
            members: dict[tuple[str, ...], list[int]] = {}
            right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            for f in files:
                parts = tuple(f.path.replace("\\", "/").split("/"))
                parent = self.invisibleRootItem()
                for depth in range(1, len(parts)):
                    key = parts[:depth]
                    if key not in folders:
                        folder = QTreeWidgetItem(parent, [parts[depth - 1]])
                        # Без ItemIsAutoTristate: галочку папки разбирает _on_item_changed
                        # (запертые файлы она не включает), состояние — _show_folders.
                        folder.setFlags(Qt.ItemFlag.ItemIsEnabled
                                        | Qt.ItemFlag.ItemIsUserCheckable)
                        folder.setCheckState(COL_NAME, _UNCHECKED)
                        folder.setTextAlignment(COL_SIZE, right)
                        font = folder.font(COL_NAME)
                        font.setWeight(font.Weight.DemiBold)
                        folder.setFont(COL_NAME, font)
                        folders[key] = folder
                        members[key] = []
                    members[key].append(f.index)
                    parent = folders[key]
                item = QTreeWidgetItem(parent, [parts[-1], format_size(f.size)])
                item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
                item.setData(COL_NAME, INDEX_ROLE, f.index)
                item.setTextAlignment(COL_SIZE, right)
                item.setCheckState(COL_NAME, _CHECKED if f.wanted else _UNCHECKED)
                self._items.append(item)
            self._paths = [f.path for f in files]
            self._sizes = [f.size for f in files]
            self._prios = [f.priority for f in files]
            self._progress = [f.progress for f in files]
            # Сначала вложенные: папка повыше считается после своих подпапок.
            for key in sorted(folders, key=len, reverse=True):
                folders[key].setText(COL_SIZE, format_size(
                    sum(self._sizes[i] for i in members[key])))
                self._folders.append((folders[key], members[key]))
            self.expandAll()
        finally:
            self._filling = False

    def _show_file(self, index: int) -> None:
        item = self._items[index]
        priority = self._prios[index]
        state = _CHECKED if priority > 0 else _UNCHECKED
        if item.checkState(COL_NAME) != state:
            item.setCheckState(COL_NAME, state)
        self._set_cell(item, self._progress[index], priority_level(priority))

    def _show_folders(self) -> None:
        for folder, indexes in self._folders:
            wanted_count = sum(1 for i in indexes if self._prios[i] > 0)
            state = (_CHECKED if wanted_count == len(indexes)
                     else _UNCHECKED if wanted_count == 0 else Qt.CheckState.PartiallyChecked)
            if folder.checkState(COL_NAME) != state:
                folder.setCheckState(COL_NAME, state)
            prios = {priority_level(self._prios[i]) for i in indexes}
            wanted = [i for i in indexes if self._prios[i] > 0] or indexes
            total = sum(self._sizes[i] for i in wanted)
            done = sum(self._sizes[i] * self._progress[i] for i in wanted)
            progress = done / total if total else 1.0
            self._set_cell(folder, progress, prios.pop() if len(prios) == 1 else None)

    def _set_cell(self, item: QTreeWidgetItem, progress: float, priority: int | None) -> None:
        percent = format_percent(progress)
        if item.text(COL_DONE) != percent:
            item.setText(COL_DONE, percent)
        if item.data(COL_DONE, PROGRESS_ROLE) != progress:
            item.setData(COL_DONE, PROGRESS_ROLE, progress)
        label = file_priority_label(priority) if priority is not None else t("priority.mixed")
        if item.text(COL_PRIORITY) != label:
            item.setText(COL_PRIORITY, label)
        if item.data(COL_PRIORITY, PRIORITY_ROLE) != priority:
            item.setData(COL_PRIORITY, PRIORITY_ROLE, priority)

    # --- галочки, меню приоритета ---

    def _on_item_changed(self, item: QTreeWidgetItem, column: int) -> None:
        if self._filling or column != COL_NAME:
            return
        index = item.data(COL_NAME, INDEX_ROLE)
        if index is None:
            self._on_folder_toggled(item)
            return
        checked = item.checkState(COL_NAME) == _CHECKED
        current = self._prios[index]
        new = (current or NORMAL) if checked else 0
        if new != current:
            self._set_priorities([index], new)

    def _on_folder_toggled(self, folder: QTreeWidgetItem) -> None:
        """Галочка папки. Снята — все файлы «Не скачивать». Поставлена — невыбранные файлы,
        кроме запертых, «Обычный»; если они и так все выбраны (щелчок по частично выбранной
        папке, где не выбраны только запертые), — снимаются все."""
        under = self._indexes_under(folder)
        free = [i for i in under if i not in self._locked]
        if folder.checkState(COL_NAME) == _UNCHECKED or all(self._prios[i] > 0 for i in free):
            self._set_priorities(under, 0)
        else:
            self._set_priorities([i for i in free if self._prios[i] == 0], NORMAL)
        if not under:
            return
        # Состояние папки могло не измениться (все файлы уже такие): показать настоящее.
        self._filling = True
        try:
            self._show_folders()
        finally:
            self._filling = False

    def _show_marks(self) -> None:
        """Значок и подсказка у программ, красное имя у маскирующихся."""
        p = theme_manager().palette()
        size = _px(self, 14)
        for index, item in enumerate(self._items):
            if index in self._locked:
                item.setIcon(COL_NAME, icons.icon("error", p.bad, size))
                item.setToolTip(COL_NAME, t("programs.disguised_tip"))
                item.setData(COL_NAME, DANGER_ROLE, True)
            elif index in self._programs:
                item.setIcon(COL_NAME, icons.icon("program", p.warn, size))
                item.setToolTip(COL_NAME, t("programs.program_tip"))
                item.setData(COL_NAME, DANGER_ROLE, None)
            elif item.data(COL_NAME, DANGER_ROLE) is not None or not item.icon(COL_NAME).isNull():
                item.setIcon(COL_NAME, QIcon())
                item.setToolTip(COL_NAME, "")
                item.setData(COL_NAME, DANGER_ROLE, None)

    def priority_menu(self, item: QTreeWidgetItem) -> QMenu:
        """Меню «Высокий / Обычный / Низкий / Не скачивать» для файла или папки; отмечен
        текущий приоритет (у папки с разными — ничего)."""
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        group = QActionGroup(menu)
        group.setExclusive(True)
        current = item.data(COL_PRIORITY, PRIORITY_ROLE)
        for priority in FILE_PRIORITIES:
            action = menu.addAction(file_priority_label(priority))
            action.setCheckable(True)
            action.setChecked(priority == current)
            group.addAction(action)
            action.triggered.connect(
                lambda _=False, it=item, pr=priority: self.set_folder_priority(it, pr))
        return menu

    def _on_item_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        if column != COL_PRIORITY or not item.text(COL_PRIORITY):
            return
        rect = self.visualItemRect(item)
        left = self.header().sectionViewportPosition(COL_PRIORITY) + _px(self, 6)
        self.priority_menu(item).popup(self.viewport().mapToGlobal(QPoint(left, rect.bottom())))

    # --- вид ---

    def hovered_priority_cell(self, index: QModelIndex) -> bool:
        return self._hover.isValid() and self._hover == index

    def _set_hover(self, index: QModelIndex) -> None:
        if index.isValid() and index.column() != COL_PRIORITY:
            index = QModelIndex()
        if index != self._hover:
            old, self._hover = self._hover, index
            for i in (old, index):
                if i.isValid():
                    self.viewport().update(self.visualRect(i))
        self.viewport().setCursor(Qt.CursorShape.PointingHandCursor if index.isValid()
                                  else Qt.CursorShape.ArrowCursor)

    def mouseMoveEvent(self, event) -> None:
        super().mouseMoveEvent(event)
        self._set_hover(self.indexAt(event.position().toPoint()))

    def leaveEvent(self, event) -> None:
        super().leaveEvent(event)
        self._set_hover(QModelIndex())

    def drawRow(self, painter: QPainter, option, index) -> None:
        """Строки разделены линией во всю ширину, как `.file-row` макета."""
        super().drawRow(painter, option, index)
        painter.save()
        painter.setPen(QPen(_qcolor(theme_manager().palette().line), 1))
        y = option.rect.bottom()
        painter.drawLine(0, y, self.viewport().width(), y)
        painter.restore()

    def _sync_widths(self) -> None:
        for column, width in COLUMN_WIDTHS.items():
            self.header().resizeSection(column, _px(self, width))

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == event.Type.FontChange:
            self._sync_widths()


# --- «Подробнее» ---

class _InfoLine(QWidget):
    """Строка «Отдано: 0,12× от скачанного»: до двоеточия — приглушённо, после — обычным
    текстом и пожирнее (`.inset p` и `strong` макета). `text()` — вся строка."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(_px(self, 4))
        self._key = QLabel()
        self._key.setProperty("role", "muted")
        self._value = QLabel()
        self._value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font = self._value.font()
        font.setWeight(font.Weight.DemiBold)
        self._value.setFont(font)
        layout.addWidget(self._key)
        layout.addWidget(self._value)
        layout.addStretch(1)
        self._text = ""

    def text(self) -> str:
        return self._text

    def setText(self, text: str) -> None:
        self._text = text
        key, sep, value = text.partition(": ")
        self._key.setText(key + ":" if sep else "")
        self._value.setText(value if sep else text)


class _PathLabel(QLabel):
    """Путь, который в тесном месте сокращается многоточием посередине; целиком — в подсказке
    и в `full_text()`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._full = ""
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        font = self.font()
        font.setWeight(font.Weight.DemiBold)
        self.setFont(font)

    def full_text(self) -> str:
        return self._full

    def set_full_text(self, text: str) -> None:
        if text == self._full:
            return
        self._full = text
        self.setToolTip(text)
        self._elide()

    def _elide(self) -> None:
        shown = self.fontMetrics().elidedText(self._full, Qt.TextElideMode.ElideMiddle,
                                              max(0, self.contentsRect().width()))
        if shown != self.text():
            self.setText(shown)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._elide()


class _LinkLabel(QLabel):
    """Подпись цвета ссылки, по щелчку — сигнал `clicked`."""

    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("role", "link")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mouseReleaseEvent(self, event) -> None:
        super().mouseReleaseEvent(event)
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(
                event.position().toPoint()):
            self.clicked.emit()


def _read_only_table(columns: int) -> QTableWidget:
    """Таблица только для чтения; заголовки колонок ставит владелец (и при смене языка)."""
    table = QTableWidget(0, columns)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setShowGrid(False)
    table.setWordWrap(False)
    table.verticalHeader().hide()
    header = table.horizontalHeader()
    header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    table.setMinimumHeight(_px(table, 150))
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


def _caption() -> QLabel:
    """Мелкая подпись над частью панели; текст ставит `DetailsPanel._set_texts`."""
    label = QLabel()
    label.setProperty("role", "small")
    return label


class DetailsPanel(QTabWidget):
    """Показывает торрент, переданный в `set_torrent`. Обновляется только видимая вкладка, а
    таблицы «Для опытных» — только пока блок раскрыт: списки файлов и участников у больших
    торрентов дорого запрашивать каждую секунду.

    `open_folder(tid)` — что делает кнопка «Открыть папку» (то же, что в меню торрента)."""

    def __init__(self, engine: Engine, parent: QWidget | None = None,
                 open_folder: Callable[[str], None] | None = None,
                 watch: Callable[[str], None] | None = None) -> None:
        super().__init__(parent)
        self._engine = engine
        self._watch = watch
        self._open_folder = open_folder
        self._view: TorrentView | None = None
        self._apply_tid: str | None = None  # выбор файлов ждёт отправки в движок

        self.files_tab = FileTree()
        self.files_tab.edited.connect(self._on_files_edited)
        # Правый щелчок по видеофайлу — «Смотреть, пока качается» / «Смотреть».
        self.files_tab.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.files_tab.customContextMenuRequested.connect(self._on_files_menu)
        # Вкладка «Файлы»: полоса «программы не скачиваются» над деревом файлов.
        self.files_page = QWidget()
        files_col = QVBoxLayout(self.files_page)
        files_col.setContentsMargins(0, 0, 0, 0)
        files_col.setSpacing(0)
        self.programs_bar = ProgramsBar()
        self.programs_bar.download_requested.connect(self._download_programs)
        bar_row = QHBoxLayout()
        bar_row.setContentsMargins(12, 8, 12, 4)
        bar_row.addWidget(self.programs_bar)
        self._bar_row = QWidget()
        self._bar_row.setLayout(bar_row)
        self._bar_row.hide()
        files_col.addWidget(self._bar_row)
        files_col.addWidget(self.files_tab, 1)
        self._marked_paths: tuple[str, ...] | None = None  # для каких путей посчитаны метки
        self._disguised: list[int] = []
        self.details_tab = self._create_details_tab()
        self.addTab(self.files_page, "")
        self.addTab(self.details_tab, "")
        self._set_texts()
        self.currentChanged.connect(lambda _: self.refresh())
        theme_manager().changed.connect(self._on_theme)
        self._on_theme()

    def _set_texts(self) -> None:
        """Постоянные надписи панели на текущем языке."""
        tabs = details_tabs()
        self.setTabText(self.indexOf(self.files_page), tabs["files"])
        self.setTabText(self.indexOf(self.details_tab), tabs["details"])
        self.location_title.setText(t("details.location"))
        self.open_folder_button.setText(action_label("folder"))
        self.ratio_hint.setText(t("details.ratio_hint"))
        self.advanced_button.setText(t("details.advanced"))
        self.advanced_hint.setText(t("details.advanced_hint"))
        self.hash_caption.setText(t("details.hash"))
        self.copy_hash_button.setText(t("details.copy"))
        self.trackers_caption.setText(t("details.trackers"))
        self.peers_caption.setText(t("details.peers"))
        self.trackers_table.setHorizontalHeaderLabels(list(tracker_columns()))
        self.peers_table.setHorizontalHeaderLabels(list(peer_columns()))

    def retranslate(self) -> None:
        """Язык сменился: надписи, заголовки колонок, приоритеты файлов и строки «Подробнее»
        (дата, отдача, люди, состояние трекеров) — заново. Открытая вкладка и блок «Для
        опытных» остаются как были."""
        self._set_texts()
        self.files_tab.retranslate()
        self.programs_bar.retranslate()
        self._fill_files()
        self._fill_details()

    # --- «Подробнее»: построение ---

    def _create_details_tab(self) -> QScrollArea:
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        root = QVBoxLayout(content)
        root.setContentsMargins(15, 12, 15, 14)
        root.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(16)
        location = QFrame()
        location.setProperty("role", "inset")
        box = QVBoxLayout(location)
        box.setContentsMargins(12, 10, 12, 12)
        box.setSpacing(6)
        self.location_title = _caption()
        self.path_label = _PathLabel()
        self.open_folder_button = QPushButton()
        self.open_folder_button.setProperty("compact", True)
        self.open_folder_button.clicked.connect(self._on_open_folder)
        button_row = QHBoxLayout()
        button_row.setContentsMargins(0, 4, 0, 0)
        button_row.addWidget(self.open_folder_button)
        button_row.addStretch(1)
        box.addWidget(self.location_title)
        box.addWidget(self.path_label)
        box.addLayout(button_row)
        top.addWidget(location, 3)

        facts = QVBoxLayout()
        facts.setSpacing(6)
        facts.setContentsMargins(0, 2, 0, 0)
        self.added_line = _InfoLine()
        self.ratio_line = _InfoLine()
        self.ratio_hint = QLabel()
        self.ratio_hint.setProperty("role", "hint")
        self.people_line = _LinkLabel()
        self.people_line.clicked.connect(lambda: self.advanced_button.setChecked(True))
        facts.addWidget(self.added_line)
        ratio = QVBoxLayout()
        ratio.setSpacing(1)
        ratio.addWidget(self.ratio_line)
        ratio.addWidget(self.ratio_hint)
        facts.addLayout(ratio)
        facts.addWidget(self.people_line)
        facts.addStretch(1)
        top.addLayout(facts, 2)
        root.addLayout(top)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        root.addWidget(line)
        toggle_row = QHBoxLayout()
        toggle_row.setSpacing(8)
        self.advanced_button = QToolButton()
        self.advanced_button.setCheckable(True)
        self.advanced_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        # Раскрывашка, а не переключатель: у раскрытой нет заливки, только стрелка вниз.
        self.advanced_button.setStyleSheet("QToolButton:checked { background: transparent; }")
        self.advanced_button.toggled.connect(self._on_advanced_toggled)
        self.advanced_hint = QLabel()
        self.advanced_hint.setProperty("role", "hint")
        toggle_row.addWidget(self.advanced_button)
        toggle_row.addWidget(self.advanced_hint)
        toggle_row.addStretch(1)
        root.addLayout(toggle_row)

        self.advanced_box = QWidget()
        advanced = QVBoxLayout(self.advanced_box)
        advanced.setContentsMargins(0, 0, 0, 0)
        advanced.setSpacing(10)
        hash_row = QHBoxLayout()
        hash_row.setSpacing(10)
        self.hash_label = QLabel()
        self.hash_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.copy_hash_button = QPushButton()
        self.copy_hash_button.setProperty("compact", True)
        self.copy_hash_button.clicked.connect(self._copy_hash)
        self.hash_caption = _caption()
        hash_row.addWidget(self.hash_caption)
        hash_row.addWidget(self.hash_label)
        hash_row.addWidget(self.copy_hash_button)
        hash_row.addStretch(1)
        advanced.addLayout(hash_row)
        tables = QHBoxLayout()
        tables.setSpacing(16)
        self.trackers_table = _read_only_table(len(tracker_columns()))
        self.peers_table = _read_only_table(len(peer_columns()))
        self.trackers_caption = _caption()
        self.peers_caption = _caption()
        for caption, table, stretch in ((self.trackers_caption, self.trackers_table, 2),
                                        (self.peers_caption, self.peers_table, 3)):
            column = QVBoxLayout()
            column.setSpacing(6)
            column.addWidget(caption)
            column.addWidget(table)
            tables.addLayout(column, stretch)
        advanced.addLayout(tables)
        self.advanced_box.hide()
        root.addWidget(self.advanced_box)
        root.addStretch(1)
        area.setWidget(content)
        return area

    # --- общее ---

    @property
    def tid(self) -> str | None:
        return self._view.tid if self._view is not None else None

    def set_torrent(self, view: TorrentView | None) -> None:
        if (view.tid if view is not None else None) != self.tid:
            # Выбор файлов прежнего торрента уходит в движок до смены.
            self._apply_priorities()
            self.files_tab.clear_files()
            self._marked_paths = None
        self._view = view
        self.refresh()

    def refresh(self) -> None:
        current = self.currentWidget()
        if current is self.files_page:
            self._fill_files()
        elif current is self.details_tab:
            self._fill_details()

    def _on_theme(self) -> None:
        p = theme_manager().palette()
        size = _px(self, 12)
        angle = 0 if self.advanced_button.isChecked() else -90
        pm = icons.pixmap("chevron", p.muted, size)
        if angle:
            ratio = pm.devicePixelRatio()
            pm = pm.transformed(QTransform().rotate(angle),
                                Qt.TransformationMode.SmoothTransformation)
            pm.setDevicePixelRatio(ratio)
        self.advanced_button.setIcon(pm)
        self.advanced_button.setIconSize(QSize(size, size))
        self.files_tab.viewport().update()

    # --- «Файлы» ---

    def file_items(self) -> list[QTreeWidgetItem]:
        return self.files_tab.file_items()

    def set_file_priority(self, index: int, priority: int) -> None:
        self.files_tab.set_file_priority(index, priority)

    def set_folder_priority(self, item: QTreeWidgetItem, priority: int) -> None:
        self.files_tab.set_folder_priority(item, priority)

    def priority_menu(self, item: QTreeWidgetItem) -> QMenu:
        return self.files_tab.priority_menu(item)

    def file_menu(self, item: QTreeWidgetItem) -> QMenu | None:
        """Меню видеофайла (None — не видео или торрента нет)."""
        index = item.data(COL_NAME, INDEX_ROLE)
        tid = self.tid
        if index is None or tid is None:
            return None
        files = self._engine.files(tid)
        if not 0 <= index < len(files) or not media.is_video(files[index].path):
            return None
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        view = self._view
        if (self._watch is not None and view is not None and view.stream == "ready"
                and self._engine.stream_file(tid) == index):
            menu.addAction(menu_label("watch")).triggered.connect(lambda: self._watch(tid))
        if files[index].progress < 1:
            menu.addAction(menu_label("watch_start")).triggered.connect(
                lambda: self._start_watch(tid, index))
        return menu if menu.actions() else None

    def _start_watch(self, tid: str, index: int) -> None:
        self._apply_priorities()  # неотправленный выбор файлов — до просмотра
        self._engine.start_stream(tid, index)
        self.refresh()

    def _on_files_menu(self, pos) -> None:
        item = self.files_tab.itemAt(pos)
        menu = self.file_menu(item) if item is not None else None
        if menu is not None:
            menu.popup(self.files_tab.viewport().mapToGlobal(pos))

    def _fill_files(self) -> None:
        # Без метаданных список пуст; дерево строится, как только они появятся.
        files = self._engine.files(self.tid) if self.tid else []
        self.files_tab.set_files(files, keep_priorities=self._apply_tid is not None)
        self._show_programs(files)

    def _show_programs(self, files: list[FileView]) -> None:
        """Значки программ в дереве и полоса над ним: программы, снятые правилом и ещё снятые
        (снятые самим человеком полосы не дают)."""
        paths = tuple(f.path for f in files)
        if paths != self._marked_paths:
            self._marked_paths = paths
            programs, self._disguised = safety.classify(list(paths))
            self.files_tab.set_marks(programs, self._disguised)
        skipped = self._engine.skipped_programs(self.tid) if self.tid and files else []
        locked = set(self._disguised)
        plain = [i for i in skipped if i not in locked]
        fake = [i for i in skipped if i in locked]
        names = [Path(files[i].path).name for i in plain]
        self.programs_bar.set_state(names, [Path(files[i].path).name for i in fake],
                                    bool(plain), bool(plain))
        self._bar_row.setVisible(bool(skipped))

    def _download_programs(self) -> None:
        if self.tid is not None:
            self._apply_priorities()  # неотправленный выбор — до кнопки
            self._engine.download_programs(self.tid)
            self._fill_files()

    def _on_files_edited(self) -> None:
        # Галочка у папки меняет все файлы внутри, и о каждом приходит сигнал: в движок
        # уходит один итоговый выбор.
        if self._apply_tid is None and self.tid is not None:
            self._apply_tid = self.tid
            QTimer.singleShot(0, self, self._apply_priorities)

    def _apply_priorities(self) -> None:
        tid, self._apply_tid = self._apply_tid, None
        prios = self.files_tab.priorities()
        if tid is None or tid != self.tid or not prios:
            return
        self._engine.set_file_priorities(tid, prios)

    # --- «Подробнее» ---

    def _fill_details(self) -> None:
        v = self._view
        self.open_folder_button.setEnabled(v is not None and self._open_folder is not None)
        if v is None:
            self.path_label.set_full_text("")
            for line in (self.added_line, self.ratio_line):
                line.setText("")
            self.people_line.setText("")
            self.hash_label.setText("")
            _fill_table(self.trackers_table, [])
            _fill_table(self.peers_table, [])
            return
        self.path_label.set_full_text(self._engine.content_path(v.tid) or v.save_path)
        self.added_line.setText(added_text(v.added))
        self.ratio_line.setText(ratio_text(v.ratio))
        self.people_line.setText(people(v.seeds + v.peers))
        if self.advanced_button.isChecked():
            self._fill_advanced(v)

    def _fill_advanced(self, v: TorrentView) -> None:
        self.hash_label.setText(v.tid)
        _fill_table(self.trackers_table,
                    [[tr.url, tr.status] for tr in self._engine.trackers(v.tid)])
        _fill_table(self.peers_table, [
            [p.address, p.client, format_speed(p.down_rate) or "—",
             format_speed(p.up_rate) or "—", format_percent(p.progress)]
            for p in self._engine.peers(v.tid)])

    def _on_advanced_toggled(self, shown: bool) -> None:
        self.advanced_box.setVisible(shown)
        self._on_theme()  # стрелка: вправо у свёрнутого, вниз у раскрытого
        if shown:
            self.refresh()

    def _on_open_folder(self) -> None:
        if self.tid is not None and self._open_folder is not None:
            self._open_folder(self.tid)

    def _copy_hash(self) -> None:
        if self.hash_label.text():
            self.set_clipboard_text(self.hash_label.text())

    def set_clipboard_text(self, text: str) -> None:
        QGuiApplication.clipboard().setText(text)

