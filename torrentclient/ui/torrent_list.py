"""Список торрентов карточками: модель, прокси (фильтр, поиск, порядок), делегат и вид.

Карточка — по разделу «Карточка торрента» спецификации и `.card` макета: имя, метки состояния и
приоритета, строка размера, полоса прогресса цвета состояния, внизу — что происходит и скорость.
Цвета берутся из темы при каждой отрисовке, размеры — от шрифта вида («Крупный» их увеличивает).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache

from PySide6.QtCore import (
    QAbstractListModel,
    QEvent,
    QModelIndex,
    QPersistentModelIndex,
    QPoint,
    QRect,
    QRectF,
    QSize,
    QSortFilterProxyModel,
    Qt,
    Signal,
)
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QListView,
    QStyle,
    QStyledItemDelegate,
    QToolTip,
    QWidget,
)

from torrentclient.engine import TorrentView
from torrentclient.i18n import t
from torrentclient.i18n.translit import CYRILLIC_TO_LATIN
from torrentclient.ui import icons
from torrentclient.ui.formatting import format_bits, format_speed
from torrentclient.ui.theme import AA_TEXT, Palette, accent_text, contrast, mix, theme_manager
from torrentclient.ui.widgets import pixel_size
from torrentclient.ui.wording import (
    ACTIONS,
    action_label,
    can_relocate,
    display_state,
    error_text,
    priority_label,
    remaining,
    size_line,
    state_label,
    status_line,
)

VIEW_ROLE = Qt.ItemDataRole.UserRole + 1
STALLED_ROLE = Qt.ItemDataRole.UserRole + 2

# Скорость 0 при скачивании дольше этого — «Ждём участников…».
STALL_SECONDS = 30.0

# Фильтры слева: ключ — какие состояния показывать (None — все). Состояние — как его видит
# пользователь (`display_state`): готовый торрент в очереди — среди раздающихся.
FILTERS: dict[str, frozenset[str] | None] = {
    "all": None,
    "downloading": frozenset({"downloading", "metadata", "checking"}),
    "seeding": frozenset({"seeding"}),
    "paused": frozenset({"paused"}),
    "queued": frozenset({"queued"}),
    "error": frozenset({"error"}),
}

_PRIORITY_RANK = {"high": 0, "normal": 1, "low": 2}


# --- Модель ---

class TorrentListModel(QAbstractListModel):
    """Строки обновляются на месте (`dataChanged` только у изменившихся, вставка и удаление
    диапазонами), а не сбросом модели: иначе выделение и прокрутка сбрасывались бы каждую
    секунду."""

    def __init__(self, parent=None, clock: Callable[[], float] = time.monotonic) -> None:
        super().__init__(parent)
        self._rows: list[TorrentView] = []
        self._clock = clock
        # С какого момента у качающегося торрента скорость 0.
        self._zero_since: dict[str, float] = {}
        # Кого последний `update` показал «застрявшим»: смена этого перерисовывает строку.
        self._stalled_shown: set[str] = set()

    def update(self, views: list[TorrentView]) -> None:
        new = {v.tid: v for v in views}
        self._remove_missing(new)
        now = self._clock()
        self._track_stalls(new.values(), now)
        changed: list[int] = []
        for row, old in enumerate(self._rows):
            v = new.pop(old.tid)
            stalled = self._stalled_at(v.tid, now)
            if v != old or stalled != (v.tid in self._stalled_shown):
                self._rows[row] = v
                changed.append(row)
            if stalled:
                self._stalled_shown.add(v.tid)
            else:
                self._stalled_shown.discard(v.tid)
        for first, last in _runs(changed):
            self.dataChanged.emit(self.index(first), self.index(last))
        if new:
            first = len(self._rows)
            self.beginInsertRows(QModelIndex(), first, first + len(new) - 1)
            self._rows.extend(new.values())
            self.endInsertRows()
            self._stalled_shown.update(tid for tid in new if self._stalled_at(tid, now))

    def _remove_missing(self, new: dict[str, TorrentView]) -> None:
        gone = [row for row, v in enumerate(self._rows) if v.tid not in new]
        for first, last in reversed(_runs(gone)):
            self.beginRemoveRows(QModelIndex(), first, last)
            for v in self._rows[first:last + 1]:
                self._zero_since.pop(v.tid, None)
                self._stalled_shown.discard(v.tid)
            del self._rows[first:last + 1]
            self.endRemoveRows()

    def _track_stalls(self, views, now: float) -> None:
        for v in views:
            if v.state == "downloading" and v.down_rate == 0:
                self._zero_since.setdefault(v.tid, now)
            else:
                self._zero_since.pop(v.tid, None)

    def _stalled_at(self, tid: str, now: float) -> bool:
        since = self._zero_since.get(tid)
        return since is not None and now - since > STALL_SECONDS

    def tid_at(self, row: int) -> str:
        return self._rows[row].tid

    def view_at(self, row: int) -> TorrentView:
        return self._rows[row]

    def row_of(self, tid: str) -> int | None:
        return next((r for r, v in enumerate(self._rows) if v.tid == tid), None)

    def views(self) -> list[TorrentView]:
        return list(self._rows)

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._rows):
            return None
        v = self._rows[index.row()]
        if role == VIEW_ROLE:
            return v
        if role == STALLED_ROLE:
            return self._stalled_at(v.tid, self._clock())
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.ToolTipRole):
            return v.name
        return None


def _runs(rows: list[int]) -> list[tuple[int, int]]:
    """Возрастающие номера строк — подряд идущими диапазонами (первая, последняя)."""
    runs: list[tuple[int, int]] = []
    for row in rows:
        if runs and runs[-1][1] == row - 1:
            runs[-1] = (runs[-1][0], row)
        else:
            runs.append((row, row))
    return runs


# --- Прокси: фильтр, поиск, порядок ---

def _sort_key(mode: str) -> Callable[[TorrentView], tuple]:
    """Ключ порядка: меньший ключ — выше в списке."""
    if mode == "name":
        return lambda v: (v.name.casefold(), -v.added)
    if mode == "size":
        return lambda v: (-v.total_size, v.name.casefold())
    if mode == "progress":
        return lambda v: (-v.progress, v.name.casefold())
    if mode == "priority":
        return lambda v: (_PRIORITY_RANK.get(v.priority, 1), -v.added, v.name.casefold())
    return lambda v: (-v.added, v.name.casefold())  # newest


class TorrentProxy(QSortFilterProxyModel):
    """Фильтр слева, поиск по названию и порядок карточек поверх `TorrentListModel`."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._filter = "all"
        self._category: str | None = None  # None — все; "" — без категории; иначе id
        self._search = ""
        self._search_latin = ""
        self._mode = "newest"
        self._key = _sort_key(self._mode)
        self.setDynamicSortFilter(True)

    def setSourceModel(self, model) -> None:
        super().setSourceModel(model)
        self.sort(0, Qt.SortOrder.AscendingOrder)

    def set_filter(self, key: str) -> None:
        if key not in FILTERS:
            raise ValueError(key)
        self.beginFilterChange()
        self._filter = key
        self.endFilterChange()

    def set_category(self, cid: str | None) -> None:
        """Фильтр по категории: None — все, "" — без категории, иначе id."""
        self.beginFilterChange()
        self._category = cid
        self.endFilterChange()

    def category_counts(self) -> dict[str, int]:
        """Сколько торрентов в каждой категории ("" — без категории), без учёта поиска."""
        src = self.sourceModel()
        out: dict[str, int] = {}
        for v in (src.views() if src is not None else []):
            key = v.category or ""
            out[key] = out.get(key, 0) + 1
        return out

    def set_search(self, text: str) -> None:
        self.beginFilterChange()
        self._search = text.strip().casefold()
        latin = self._search.translate(CYRILLIC_TO_LATIN)
        # Запрос из одних «ъ»/«ь» латиницей пуст — пустая строка нашлась бы в любом имени.
        self._search_latin = latin if latin != self._search else ""
        self.endFilterChange()

    def set_sort(self, mode: str) -> None:
        self._mode = mode
        self._key = _sort_key(mode)
        self.invalidate()

    def sort_mode(self) -> str:
        return self._mode

    def counts(self) -> dict[str, int]:
        """Сколько торрентов в каждом фильтре — по всей модели, без учёта поиска."""
        src = self.sourceModel()
        views = src.views() if src is not None else []
        shown = [display_state(v) for v in views]
        return {key: len(shown) if states is None else sum(s in states for s in shown)
                for key, states in FILTERS.items()}

    def filterAcceptsRow(self, source_row: int, source_parent) -> bool:
        v = self.sourceModel().view_at(source_row)
        states = FILTERS[self._filter]
        if states is not None and display_state(v) not in states:
            return False
        if self._category is not None and (v.category or "") != self._category:
            return False
        if not self._search:
            return True
        name = v.name.casefold()
        return self._search in name or bool(self._search_latin and self._search_latin in name)

    def lessThan(self, left, right) -> bool:
        src = self.sourceModel()
        return self._key(src.view_at(left.row())) < self._key(src.view_at(right.row()))


# --- Делегат ---

BASE_PX = 13
CARD_HEIGHT = 88
ERROR_CARD_HEIGHT = 112

# Цвет метки и полосы по состоянию (имя поля палитры; "accent" — акцент).
_STATE_TONE = {
    "downloading": "accent",
    "seeding": "good",
    "paused": "muted",
    "queued": "queue",
    "metadata": "queue",
    "checking": "queue",
    "error": "bad",
}
# Метадата ещё не пришла — неподвижная полоса на эту долю.
_INDETERMINATE = 0.38
# Прозрачность фона метки состояния и рамки метки приоритета (`#…18` и `#…55` макета).
_CHIP_FILL = 0x18 / 255
_CHIP_BORDER = 0x55 / 255



def _pixel_size(font: QFont) -> int:
    return pixel_size(font)


def _font(base: QFont, px: int, weight: QFont.Weight = QFont.Weight.Normal,
          tabular: bool = False) -> QFont:
    f = QFont(base)
    f.setPixelSize(px)
    f.setWeight(weight)
    if tabular:
        f.setFeature(QFont.Tag("tnum"), 1)
    return f


@dataclass(frozen=True)
class _Metrics:
    """Размеры карточки при данном шрифте: всё из макета, умноженное на `k`."""
    k: float
    title: QFont
    meta: QFont
    chip: QFont
    foot: QFont
    small: QFont

    def s(self, px: float) -> int:
        return round(px * self.k)

    @property
    def fm_title(self) -> QFontMetrics:
        return _fm(self.title)

    @property
    def fm_meta(self) -> QFontMetrics:
        return _fm(self.meta)

    @property
    def fm_chip(self) -> QFontMetrics:
        return _fm(self.chip)

    @property
    def fm_foot(self) -> QFontMetrics:
        return _fm(self.foot)

    @property
    def fm_small(self) -> QFontMetrics:
        return _fm(self.small)


_fm_cache: dict[str, QFontMetrics] = {}


def _fm(font: QFont) -> QFontMetrics:
    key = font.key()
    fm = _fm_cache.get(key)
    if fm is None:
        fm = _fm_cache[key] = QFontMetrics(font)
    return fm


@lru_cache(maxsize=8)
def _metrics_for(font_key: str, px: int, families: tuple[str, ...]) -> _Metrics:
    base = QFont()
    base.setFamilies(list(families))
    k = max(1.0, px / BASE_PX)

    def size(n: int) -> int:
        return round(n * k)

    return _Metrics(
        k=k,
        title=_font(base, size(14), QFont.Weight.DemiBold),
        meta=_font(base, size(12), tabular=True),
        chip=_font(base, size(11)),
        foot=_font(base, size(12), tabular=True),
        small=_font(base, size(11), tabular=True),
    )


def _metrics(font: QFont) -> _Metrics:
    return _metrics_for(font.key(), _pixel_size(font), tuple(font.families() or [font.family()]))


def _has_error_row(v: TorrentView) -> bool:
    return v.state == "error" and can_relocate(v)


def _resumes(v: TorrentView) -> bool:
    """Быстрая кнопка toggle — ▶ «Продолжить» (а не «Пауза»)."""
    return v.state in ("paused", "error")


def speed_segments(v: TorrentView) -> list[tuple[str, str]]:
    """Правая часть нижней строки по кусочкам: (текст, вид) — вид down, bits, time или up."""
    if v.state == "downloading":
        speed = format_speed(v.down_rate)
        if not speed:
            return []
        parts = [(f"↓ {speed}", "down"), (format_bits(v.down_rate), "bits")]
        if v.eta is not None:
            parts.append((f"· {remaining(v.eta)}", "time"))
        return parts
    if v.state == "seeding":
        speed = format_speed(v.up_rate)
        return [(f"↑ {speed}", "up")] if speed else []
    return []


def speed_text(v: TorrentView) -> str:
    """«↓ 4,0 МБ/с ≈ 32 Мбит/с · Осталось 10 мин 23 с»; у раздачи — «↑ 117 КБ/с»."""
    return " ".join(text for text, _ in speed_segments(v))


def _tone(p: Palette, state: str) -> str:
    name = _STATE_TONE.get(state, "muted")
    return p.accent if name == "accent" else getattr(p, name)


def readable(color: str, background: str, dark: bool) -> str:
    """`color`, при нужде осветлённый (тёмная тема) или затемнённый (светлая) до контраста AA
    с `background`."""
    toward = "#ffffff" if dark else "#000000"
    for i in range(51):
        c = mix(color, toward, i / 50)
        if contrast(c, background) >= AA_TEXT:
            return c
    return toward


def state_chip_colors(p: Palette, state: str) -> tuple[str, str]:
    """Метка состояния: (цвет текста, заливка). Заливка — цвет состояния `#…18` поверх
    карточки, текст — читаемый на ней."""
    tone = _tone(p, state)
    fill = mix(p.surface, tone, _CHIP_FILL)
    base = accent_text(p) if state == "downloading" else tone
    return readable(base, fill, p.dark), fill


def priority_chip_colors(p: Palette, priority: str) -> tuple[str, str]:
    """Метка приоритета (без заливки): (цвет текста, цвет рамки до прозрачности)."""
    base = p.warn if priority == "high" else p.muted
    return readable(base, p.surface, p.dark), base


def _qcolor(color: str, alpha: float = 1.0) -> QColor:
    c = QColor(color)
    c.setAlphaF(alpha)
    return c


class CardDelegate(QStyledItemDelegate):
    """Рисует карточку торрента и знает, где на ней кнопки."""

    def _base_font(self) -> QFont:
        parent = self.parent()
        return parent.font() if isinstance(parent, QWidget) else QApplication.font()

    def _metrics(self) -> _Metrics:
        return _metrics(self._base_font())

    def card_height(self, v: TorrentView | None) -> int:
        m = self._metrics()
        return m.s(ERROR_CARD_HEIGHT if v is not None and _has_error_row(v) else CARD_HEIGHT)

    def sizeHint(self, option, index) -> QSize:
        # Ширина 0: в списке карточка растягивается на всю ширину вида.
        return QSize(0, self.card_height(index.data(VIEW_ROLE)))

    # --- Где что лежит ---

    def _quick_keys(self, v: TorrentView) -> list[str]:
        # «Пауза» или ▶ «Продолжить» есть всегда; у ошибки ▶ снимает её и пробует снова (как
        # кнопка панели), даже если выбрать другую папку нельзя (нет места и т. п.).
        keys = ["watch"] if v.stream == "ready" else []
        keys.append("toggle")
        if v.state not in ("metadata", "error"):
            keys.append("folder")
        keys.append("more")
        return keys

    def _title_line(self, rect: QRect, m: _Metrics) -> QRect:
        return QRect(rect.left() + m.s(12), rect.top() + m.s(10),
                     rect.width() - m.s(24), m.s(18))

    def button_rects(self, rect: QRect, view: TorrentView, hovered: bool) -> dict[str, QRect]:
        """Прямоугольники кнопок карточки в `rect`: быстрые (toggle, folder, more) — только
        при наведении или выделении (`hovered`), «Выбрать другую папку» (relocate) — всегда,
        когда её можно нажать."""
        m = self._metrics()
        rects: dict[str, QRect] = {}
        if hovered:
            line = self._title_line(rect, m)
            w, h, gap = m.s(25), m.s(24), m.s(4)
            right = line.right() + 1
            top = line.center().y() - h // 2 + 1
            for key in reversed(self._quick_keys(view)):
                rects[key] = QRect(right - w, top, w, h)
                right -= w + gap
        if _has_error_row(view):
            rects["relocate"] = self._relocate_layout(rect, view, m)[1]
        return rects

    def _bar_rect(self, rect: QRect, m: _Metrics) -> QRect:
        return QRect(rect.left() + m.s(12), rect.top() + m.s(53), rect.width() - m.s(24), m.s(6))

    def _relocate_layout(self, rect: QRect, v: TorrentView, m: _Metrics) -> tuple[QRect, QRect]:
        """Строка ошибки: прямоугольник текста и кнопки сразу за ним (как в макете)."""
        bar = self._bar_rect(rect, m)
        top, bottom = bar.bottom() + 1 + m.s(4), rect.bottom() + 1 - m.s(8)
        bh = m.s(26)
        by = top + (bottom - top - bh) // 2
        bw = m.fm_chip.horizontalAdvance(t("relocate.button")) + m.s(18)
        left, avail = bar.left(), bar.width()
        gap = m.s(10)
        tw = min(m.fm_foot.horizontalAdvance(error_text(v)), max(0, avail - bw - gap))
        text = QRect(left, by, tw, bh)
        return text, QRect(left + tw + gap, by, bw, bh)

    # --- Рисование ---

    def paint(self, painter: QPainter, option, index) -> None:
        v: TorrentView | None = index.data(VIEW_ROLE)
        if v is None:
            return
        p = theme_manager().palette()
        m = self._metrics()
        widget = option.widget
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        if isinstance(widget, TorrentListView):
            hovered = widget.hovered_index() == index
        mouse = widget.mouse_pos() if isinstance(widget, TorrentListView) else None
        stalled = bool(index.data(STALLED_ROLE))
        rect = QRect(option.rect)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self._paint_frame(painter, rect, p, selected, hovered)
        buttons = self.button_rects(rect, v, hovered or selected)
        chips_left = self._paint_chips(painter, rect, v, p, m, buttons)
        self._paint_title(painter, rect, v, p, m, chips_left)
        self._paint_buttons(painter, v, p, m, buttons, mouse)
        self._paint_meta(painter, rect, v, p, m)
        self._paint_bar(painter, rect, v, p, m)
        if _has_error_row(v):
            self._paint_error_row(painter, rect, v, p, m, buttons["relocate"], mouse)
        else:
            self._paint_foot(painter, rect, v, p, m, stalled)
        painter.restore()

    def _paint_frame(self, painter: QPainter, rect: QRect, p: Palette, selected: bool,
                     hovered: bool) -> None:
        r = QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5)
        radius = 9.0
        if selected:
            border = p.accent
        elif hovered:
            border = mix(p.line, p.muted, 0.35)
        else:
            border = p.line
        painter.setPen(QPen(QColor(border), 1))
        painter.setBrush(QColor(p.surface))
        painter.drawRoundedRect(r, radius, radius)
        if selected:
            # Мягкое второе кольцо (`box-shadow: 0 0 0 1px` макета), внутри карточки.
            painter.setPen(QPen(_qcolor(p.accent, 0.25), 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), radius - 1, radius - 1)

    def _chip(self, painter: QPainter, right: int, center_y: int, text: str, m: _Metrics,
              color: str, fill: QColor | None, border: QColor | None) -> int:
        """Метка, прижатая правым краем к `right`; возвращает её левый край."""
        fm = m.fm_chip
        w = fm.horizontalAdvance(text) + m.s(12)
        h = fm.height() + m.s(5)
        r = QRectF(right - w, center_y - h / 2, w, h)
        painter.setPen(QPen(border, 1) if border is not None else Qt.PenStyle.NoPen)
        painter.setBrush(fill if fill is not None else Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 5, 5)
        painter.setFont(m.chip)
        painter.setPen(QColor(color))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
        return int(r.left())

    def _tone(self, p: Palette, state: str) -> str:
        return _tone(p, state)

    def _paint_chips(self, painter: QPainter, rect: QRect, v: TorrentView, p: Palette,
                     m: _Metrics, buttons: dict[str, QRect]) -> int:
        line = self._title_line(rect, m)
        quick = [r for key, r in buttons.items() if key != "relocate"]
        right = (min(r.left() for r in quick) - m.s(8)) if quick else line.right() + 1
        cy = line.center().y() + 1
        if v.priority in ("high", "low"):
            text, base = priority_chip_colors(p, v.priority)
            right = self._chip(painter, right, cy, priority_label(v.priority), m, text, None,
                               _qcolor(base, _CHIP_BORDER)) - m.s(6)
        state = display_state(v)
        text, fill = state_chip_colors(p, state)
        return self._chip(painter, right, cy, state_label(state), m, text, QColor(fill), None)

    def _paint_title(self, painter: QPainter, rect: QRect, v: TorrentView, p: Palette,
                     m: _Metrics, chips_left: int) -> None:
        line = self._title_line(rect, m)
        line.setRight(chips_left - m.s(10))
        painter.setFont(m.title)
        painter.setPen(QColor(p.text))
        text = m.fm_title.elidedText(v.name, Qt.TextElideMode.ElideRight, line.width())
        painter.drawText(line, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)

    def _paint_buttons(self, painter: QPainter, v: TorrentView, p: Palette, m: _Metrics,
                       buttons: dict[str, QRect], mouse: QPoint | None) -> None:
        names = {"toggle": "play" if _resumes(v) else "pause", "folder": "folder",
                 "more": "more", "watch": "watch"}
        size = m.s(14)
        for key, r in buttons.items():
            if key not in names:
                continue
            hot = mouse is not None and r.contains(mouse)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(mix(p.surface3, p.line, 0.5) if hot else p.surface3))
            painter.drawRoundedRect(QRectF(r), 5, 5)
            pm = icons.pixmap(names[key], p.text if hot else p.muted, size)
            painter.drawPixmap(r.center().x() - size // 2 + 1, r.center().y() - size // 2 + 1, pm)

    def _paint_meta(self, painter: QPainter, rect: QRect, v: TorrentView, p: Palette,
                    m: _Metrics) -> None:
        line = self._title_line(rect, m)
        r = QRect(line.left(), line.bottom() + 1 + m.s(3), line.width(), m.s(16))
        painter.setFont(m.meta)
        painter.setPen(QColor(p.muted))
        text = m.fm_meta.elidedText(size_line(v), Qt.TextElideMode.ElideRight, r.width())
        painter.drawText(r, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)

    def _paint_bar(self, painter: QPainter, rect: QRect, v: TorrentView, p: Palette,
                   m: _Metrics) -> None:
        bar = QRectF(self._bar_rect(rect, m))
        radius = bar.height() / 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(p.surface3))
        painter.drawRoundedRect(bar, radius, radius)
        if v.state == "metadata":
            fraction, color = _INDETERMINATE, p.queue
        else:
            fraction, color = max(0.0, min(1.0, v.progress)), self._tone(p, display_state(v))
        if fraction <= 0:
            return
        fill = QRectF(bar)
        fill.setWidth(max(bar.height(), bar.width() * fraction))
        path = QPainterPath()
        path.addRoundedRect(fill, radius, radius)
        painter.setBrush(QColor(color))
        painter.drawPath(path)

    def _foot_rect(self, rect: QRect, m: _Metrics) -> QRect:
        bar = self._bar_rect(rect, m)
        top = bar.bottom() + 1 + m.s(6)
        return QRect(bar.left(), top, bar.width(), rect.bottom() + 1 - m.s(7) - top)

    def _paint_foot(self, painter: QPainter, rect: QRect, v: TorrentView, p: Palette,
                    m: _Metrics, stalled: bool) -> None:
        foot = self._foot_rect(rect, m)
        align = Qt.AlignmentFlag.AlignVCenter
        colors = {"down": accent_text(p), "bits": p.muted, "time": p.muted, "up": p.good}
        right = foot.right() + 1
        for text, kind in reversed(speed_segments(v)):
            font, fm = (m.small, m.fm_small) if kind == "bits" else (m.foot, m.fm_foot)
            w = fm.horizontalAdvance(text)
            painter.setFont(font)
            painter.setPen(QColor(colors[kind]))
            painter.drawText(QRect(right - w, foot.top(), w, foot.height()),
                             align | Qt.AlignmentFlag.AlignLeft, text)
            right -= w + m.fm_foot.horizontalAdvance(" ")
        status = status_line(v, stalled)
        left = QRect(foot.left(), foot.top(), max(0, right - m.s(16) - foot.left()),
                     foot.height())
        painter.setFont(m.foot)
        painter.setPen(QColor(p.bad if v.state == "error" else p.muted))
        text = m.fm_foot.elidedText(status, Qt.TextElideMode.ElideRight, left.width())
        painter.drawText(left, align | Qt.AlignmentFlag.AlignLeft, text)

    def _paint_error_row(self, painter: QPainter, rect: QRect, v: TorrentView, p: Palette,
                         m: _Metrics, button: QRect, mouse: QPoint | None) -> None:
        text_rect, _ = self._relocate_layout(rect, v, m)
        painter.setFont(m.foot)
        painter.setPen(QColor(p.bad))
        text = m.fm_foot.elidedText(error_text(v), Qt.TextElideMode.ElideRight,
                                    text_rect.width())
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                         text)
        hot = mouse is not None and button.contains(mouse)
        painter.setPen(QPen(QColor(p.line), 1))
        painter.setBrush(QColor(p.surface3 if hot else p.surface2))
        painter.drawRoundedRect(QRectF(button).adjusted(0.5, 0.5, -0.5, -0.5), 6, 6)
        painter.setFont(m.chip)
        painter.setPen(QColor(p.text))
        painter.drawText(button, Qt.AlignmentFlag.AlignCenter, t("relocate.button"))

    def button_tip(self, key: str, v: TorrentView) -> str | None:
        if key == "toggle":
            return action_label("resume" if _resumes(v) else "pause")
        return action_label(key) if key in ACTIONS else None


# --- Вид ---

class TorrentListView(QListView):
    """Список карточек. Кнопки на карточках выдают сигналы и не меняют выделение."""

    toggle_requested = Signal(str)
    watch_requested = Signal(str)  # «Смотреть» (просмотр во время загрузки)
    open_folder_requested = Signal(str)
    menu_requested = Signal(str, QPoint)
    relocate_requested = Signal(str)
    activated_tid = Signal(str)

    # Промежуток между карточками и отступ от краёв. QListView ставит `spacing` вокруг каждой
    # строки (между строками — вдвое), поэтому половина — промежутком, половина — полями.
    GAP = 8

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._delegate = CardDelegate(self)
        self.setItemDelegate(self._delegate)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setUniformItemSizes(False)
        self.setSpacing(self.GAP // 2)
        half = self.GAP - self.GAP // 2
        self.setViewportMargins(half, half, half, half)
        self.setResizeMode(QListView.ResizeMode.Adjust)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setMouseTracking(True)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setFrameShape(QListView.Shape.NoFrame)
        self._hover = QPersistentModelIndex()
        self._mouse: QPoint | None = None
        # Нажатая кнопка карточки: (ключ, строка) — сигнал при отпускании над ней же.
        self._pressed: tuple[str, QPersistentModelIndex] | None = None
        # Высота карточки зависит от вида ошибки: при её смене нужна новая раскладка.
        self._tall: dict[str, bool] = {}
        tm = theme_manager()
        tm.changed.connect(self._on_theme)
        self._apply_colors(tm.palette())

    # --- Тема ---

    def _apply_colors(self, p: Palette) -> None:
        self.setStyleSheet(f"TorrentListView {{ background: {p.bg}; border: none; }}")

    def _on_theme(self) -> None:
        self._apply_colors(theme_manager().palette())
        self.scheduleDelayedItemsLayout()
        self.viewport().update()

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.FontChange:
            self.scheduleDelayedItemsLayout()

    # --- Наведение ---

    def hovered_index(self) -> QPersistentModelIndex:
        return self._hover

    def mouse_pos(self) -> QPoint | None:
        return self._mouse

    def _set_hover(self, pos: QPoint | None) -> None:
        old = QPersistentModelIndex(self._hover)
        self._mouse = pos
        idx = self.indexAt(pos) if pos is not None else QModelIndex()
        self._hover = QPersistentModelIndex(idx)
        for i in (old, self._hover):
            if i.isValid():
                self.viewport().update(self.visualRect(QModelIndex(i)))

    def mouseMoveEvent(self, event) -> None:
        self._set_hover(event.position().toPoint())
        if self._pressed is None:
            super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:
        self._set_hover(None)
        super().leaveEvent(event)

    def _button_at(self, pos: QPoint) -> tuple[str, QModelIndex] | None:
        idx = self.indexAt(pos)
        if not idx.isValid():
            return None
        v = idx.data(VIEW_ROLE)
        rects = self._delegate.button_rects(self.visualRect(idx), v, True)
        for key, r in rects.items():
            if r.contains(pos):
                return key, idx
        return None

    # --- Мышь ---

    def mousePressEvent(self, event) -> None:
        pos = event.position().toPoint()
        hit = self._button_at(pos) if event.button() == Qt.MouseButton.LeftButton else None
        if hit is None:
            self._pressed = None
            super().mousePressEvent(event)
            return
        self._pressed = (hit[0], QPersistentModelIndex(hit[1]))
        event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if self._pressed is None:
            super().mouseReleaseEvent(event)
            return
        key, pressed = self._pressed
        self._pressed = None
        event.accept()
        hit = self._button_at(event.position().toPoint())
        if hit is None or hit[0] != key or QPersistentModelIndex(hit[1]) != pressed:
            return
        idx = hit[1]
        tid = idx.data(VIEW_ROLE).tid
        if key == "toggle":
            self.toggle_requested.emit(tid)
        elif key == "watch":
            self.watch_requested.emit(tid)
        elif key == "folder":
            self.open_folder_requested.emit(tid)
        elif key == "relocate":
            self.relocate_requested.emit(tid)
        elif key == "more":
            r = self._delegate.button_rects(self.visualRect(idx), idx.data(VIEW_ROLE), True)["more"]
            self.menu_requested.emit(tid, self.viewport().mapToGlobal(r.bottomLeft()))

    def mouseDoubleClickEvent(self, event) -> None:
        pos = event.position().toPoint()
        if event.button() == Qt.MouseButton.LeftButton and self._button_at(pos) is not None:
            # Как у обычной кнопки: второй щелчок двойного — ещё одно нажатие.
            self.mousePressEvent(event)
            return
        super().mouseDoubleClickEvent(event)
        idx = self.indexAt(pos)
        if event.button() == Qt.MouseButton.LeftButton and idx.isValid():
            self.activated_tid.emit(idx.data(VIEW_ROLE).tid)

    def contextMenuEvent(self, event) -> None:
        idx = self.indexAt(event.pos())
        if idx.isValid():
            self.menu_requested.emit(idx.data(VIEW_ROLE).tid, event.globalPos())

    def viewportEvent(self, event: QEvent) -> bool:
        if event.type() == QEvent.Type.ToolTip:
            hit = self._button_at(event.pos())
            if hit is not None:
                tip = self._delegate.button_tip(hit[0], hit[1].data(VIEW_ROLE))
                if tip:
                    QToolTip.showText(event.globalPos(), tip, self.viewport())
                    return True
        return super().viewportEvent(event)

    # --- Модель ---

    def reset(self) -> None:
        self._tall.clear()
        super().reset()

    def rowsAboutToBeRemoved(self, parent, start: int, end: int) -> None:
        model = self.model()
        for row in range(start, end + 1):
            v = model.index(row, 0, parent).data(VIEW_ROLE)
            if v is not None:
                self._tall.pop(v.tid, None)
        super().rowsAboutToBeRemoved(parent, start, end)

    def rowsInserted(self, parent, start: int, end: int) -> None:
        super().rowsInserted(parent, start, end)
        model = self.model()
        for row in range(start, end + 1):
            v = model.index(row, 0, parent).data(VIEW_ROLE)
            if v is not None:
                self._tall[v.tid] = _has_error_row(v)

    def tall_rows(self) -> dict[str, bool]:
        """Какие карточки последний раз были высокими (со строкой ошибки), по tid."""
        return dict(self._tall)

    def dataChanged(self, top_left, bottom_right, roles=()) -> None:
        super().dataChanged(top_left, bottom_right, roles)
        relayout = False
        for row in range(top_left.row(), bottom_right.row() + 1):
            v = self.model().index(row, 0).data(VIEW_ROLE)
            if v is None:
                continue
            tall = _has_error_row(v)
            if self._tall.get(v.tid, False) != tall:
                self._tall[v.tid] = tall
                relayout = True
        if relayout:
            self.scheduleDelayedItemsLayout()
