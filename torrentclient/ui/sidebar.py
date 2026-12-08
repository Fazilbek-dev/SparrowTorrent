"""Боковая панель главного окна: фильтры со значками и счётчиками и «Скорость сейчас».

По `.sidebar` макета: строки фильтров с промежутком 9 px между значком и текстом, счётчик справа,
выбранная строка — мягкая заливка акцентом и акцентный текст. Строки рисуются сами: у кнопок Qt
промежуток между значком и текстом задаёт стиль, и из QSS его не поменять.
"""

from __future__ import annotations

from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractButton,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from torrentclient.i18n import t
from torrentclient.ui import icons
from torrentclient.ui.formatting import format_bits, format_rate
from torrentclient.ui.theme import Palette, accent_text, mix, theme_manager
from torrentclient.ui.torrent_list import FILTERS, readable
from torrentclient.ui.widgets import BASE_PX, pixel_size, text_scale
from torrentclient.ui.wording import filter_label

# Значок каждого фильтра (файлы `ui/icons/<имя>.svg`).
FILTER_ICON = {
    "all": "all",
    "downloading": "download",
    "seeding": "seed",
    "paused": "pause",
    "queued": "queue",
    "error": "error",
}

# Ширина панели при обычном размере текста (`grid-template-columns: 220px 1fr`).
WIDTH = 220
# Мягкая заливка выбранной строки (`#2fb8b014`) и строки под мышью.
_ACTIVE_TINT = 0x14 / 255
_HOVER_TINT = 0.05


class FilterRow(QAbstractButton):
    """Строка фильтра: значок, название и справа счётчик."""

    GAP = 9  # между значком и текстом
    PAD = 9  # поля строки
    ICON = 17
    RADIUS = 7

    def __init__(self, key: str, text: str, icon_name: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.key = key
        self.icon_name = icon_name
        self._count = 0
        self.setText(text)
        self.setCheckable(True)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    # --- Данные ---

    def count(self) -> int:
        return self._count

    def set_count(self, n: int) -> None:
        if n != self._count:
            self._count = n
            self.update()

    # --- Размеры ---

    def _k(self) -> float:
        return text_scale(self)

    def _count_font(self) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(round(pixel_size(self.font()) * 12 / BASE_PX))
        f.setFeature(QFont.Tag("tnum"), 1)
        return f

    def _icon_px(self) -> int:
        return round(self.ICON * self._k())

    def sizeHint(self) -> QSize:
        fm = QFontMetrics(self.font())
        cm = QFontMetrics(self._count_font())
        pad = round(self.PAD * self._k())
        gap = round(self.GAP * self._k())
        h = 2 * pad + max(fm.height(), self._icon_px())
        w = (2 * pad + self._icon_px() + gap + fm.horizontalAdvance(self.text()) + gap
             + cm.horizontalAdvance("999"))
        return QSize(w, h)

    def minimumSizeHint(self) -> QSize:
        return QSize(0, self.sizeHint().height())

    def icon_rect(self) -> QRect:
        pad = round(self.PAD * self._k())
        side = self._icon_px()
        return QRect(pad, (self.height() - side) // 2, side, side)

    def count_rect(self) -> QRect:
        pad = round(self.PAD * self._k())
        w = QFontMetrics(self._count_font()).horizontalAdvance(str(self._count))
        return QRect(self.width() - pad - w, 0, w, self.height())

    def text_rect(self) -> QRect:
        icon = self.icon_rect()
        left = icon.left() + icon.width() + round(self.GAP * self._k())
        right = self.count_rect().left() - round(self.GAP * self._k())
        tw = QFontMetrics(self.font()).horizontalAdvance(self.text())
        return QRect(left, 0, max(0, min(tw, right - left)), self.height())

    # --- Цвета и рисование ---

    def colors(self, p: Palette) -> tuple[str | None, str, str]:
        """(заливка или None, цвет текста, цвет значка) для текущего состояния строки."""
        if self.isChecked():
            return mix(p.surface2, p.accent, _ACTIVE_TINT), accent_text(p), p.accent
        if self.underMouse():
            return mix(p.surface2, p.text, _HOVER_TINT), p.text, p.text
        return None, p.muted, p.muted

    def paintEvent(self, event) -> None:
        p = theme_manager().palette()
        bg, fg, icon_color = self.colors(p)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        radius = self.RADIUS * self._k()
        if bg is not None:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(bg))
            painter.drawRoundedRect(rect, radius, radius)
        if self.hasFocus():
            painter.setPen(QPen(QColor(p.accent), 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect.adjusted(0, 0, -1, -1), radius, radius)
        icon = self.icon_rect()
        painter.drawPixmap(icon, icons.pixmap(self.icon_name, icon_color, icon.width(),
                                              self.devicePixelRatioF()))
        text = self.text_rect()
        painter.setFont(self.font())
        painter.setPen(QColor(fg))
        elided = QFontMetrics(self.font()).elidedText(self.text(), Qt.TextElideMode.ElideRight,
                                                      text.width() + 1)
        painter.drawText(text.adjusted(0, 0, 1, 0),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, elided)
        painter.setFont(self._count_font())
        painter.setPen(QColor(readable(p.faint, bg or p.surface2, p.dark)))
        painter.drawText(self.count_rect(),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
                         str(self._count))
        painter.end()


CAPTION_SPACING = 0.9  # разрядка подписи раздела, px (`letter-spacing` макета)


def _set_caption(label: QLabel, text: str) -> None:
    """Текст подписи раздела. Разрядка — только у письма с прописными буквами: иероглифы и
    кана прописных не имеют, и разрядка лишь разрывает слово («現 在 の 速 度»)."""
    font = label.font()
    cased = any(ch.isupper() or ch.islower() for ch in text)
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, CAPTION_SPACING if cased else 0.0)
    label.setFont(font)
    label.setText(text)


class FilterSidebar(QFrame):
    """Фильтры «Все / Качаются / …» и блок «Скорость сейчас»."""

    filter_changed = Signal(str)
    category_changed = Signal(str)  # id категории; "" — «Без категории»

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("role", "sidebar")
        self._current = "all"
        self._rows: dict[str, FilterRow] = {}
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 13, 10, 13)
        layout.setSpacing(0)
        self._title = self._caption(9, 8)
        layout.addWidget(self._title)
        for key in FILTERS:
            row = FilterRow(key, "", FILTER_ICON[key])
            row.clicked.connect(lambda _=False, k=key: self._on_clicked(k))
            self._group.addButton(row)
            self._rows[key] = row
            layout.addWidget(row)
        self._rows["all"].setChecked(True)
        # Категории (0.6.1): строки строятся по набору категорий (`set_categories`).
        self._cat_title = self._caption(9, 8)
        self._cat_title.setContentsMargins(9, 14, 9, 8)
        layout.addWidget(self._cat_title)
        self._cat_box = QWidget()
        self._cat_layout = QVBoxLayout(self._cat_box)
        self._cat_layout.setContentsMargins(0, 0, 0, 0)
        self._cat_layout.setSpacing(0)
        layout.addWidget(self._cat_box)
        self._cat_rows: dict[str, FilterRow] = {}
        layout.addWidget(self._speed_box())
        layout.addStretch(1)
        self.retranslate()

        theme_manager().changed.connect(self._on_theme)
        self._update_width()

    def retranslate(self) -> None:
        """Надписи на текущем языке (при построении и при смене языка)."""
        _set_caption(self._title, t("sidebar.title"))
        _set_caption(self._cat_title, t("sidebar.categories"))
        none_row = self._cat_rows.get("")
        if none_row is not None:
            none_row.setText(t("category.none"))
        for key, row in self._rows.items():
            row.setText(filter_label(key))
            row.updateGeometry()
        _set_caption(self._speed_title, t("sidebar.speed_now"))
        self._down_note.setText(t("sidebar.speed_in"))
        self._up_note.setText(t("sidebar.speed_out"))
        self.set_speeds(*self._speeds)

    # --- Построение ---

    @staticmethod
    def _caption(side: int, bottom: int) -> QLabel:
        """Подпись раздела: мелко, прописными, с разрядкой (`.side-title` макета)."""
        label = QLabel()
        label.setProperty("role", "caption")
        font = label.font()
        font.setCapitalization(QFont.Capitalization.AllUppercase)
        label.setFont(font)
        label.setContentsMargins(side, 0, side, bottom)
        return label

    def _speed_box(self) -> QWidget:
        box = QWidget()
        outer = QVBoxLayout(box)
        outer.setContentsMargins(5, 15, 5, 0)
        outer.setSpacing(0)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        outer.addWidget(line)
        outer.addSpacing(14)
        inner = QVBoxLayout()
        inner.setContentsMargins(5, 0, 5, 0)
        inner.setSpacing(0)
        self._speed_title = self._caption(0, 8)
        inner.addWidget(self._speed_title)
        self.down_label, self.down_bits, self._down_note = self._speed_row(inner, "link")
        inner.addSpacing(6)
        self.up_label, self.up_bits, self._up_note = self._speed_row(inner, "good")
        outer.addLayout(inner)
        self._speeds = (0, 0)
        return box

    @staticmethod
    def _speed_row(layout: QVBoxLayout, role: str) -> tuple[QLabel, QLabel, QLabel]:
        """Строка скорости: (скорость, «≈ … Мбит/с» под ней, подпись «загрузка» / «отдача»)."""
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        speed = QLabel()
        speed.setProperty("role", role)
        note = QLabel()
        note.setProperty("role", "hint")
        row.addWidget(speed)
        row.addStretch(1)
        row.addWidget(note)
        layout.addLayout(row)
        bits = QLabel()
        bits.setProperty("role", "hint")
        layout.addWidget(bits)
        return speed, bits, note

    # --- Фильтры ---

    def rows(self) -> list[FilterRow]:
        return list(self._rows.values())

    def row(self, key: str) -> FilterRow:
        return self._rows[key]

    def current(self) -> str:
        return self._current

    def set_current(self, key: str) -> None:
        self._rows[key].setChecked(True)
        self._on_clicked(key)

    def _on_clicked(self, key: str) -> None:
        if key == self._current:
            return
        self._current = key
        self.filter_changed.emit(key)

    def set_categories(self, categories) -> None:
        """Строки категорий (и «Без категории» в конце). Выбор сбрасывается на «Все»."""
        for row in self._cat_rows.values():
            self._group.removeButton(row)
            row.deleteLater()
        self._cat_rows = {}
        for cid, name in [(c.id, c.name) for c in categories] + [("", t("category.none"))]:
            row = FilterRow(f"cat:{cid}", name, "folder")
            row.clicked.connect(lambda _=False, c=cid: self._on_category(c))
            self._group.addButton(row)
            self._cat_rows[cid] = row
            self._cat_layout.addWidget(row)
        if self._current.startswith("cat:"):
            self._current = ""
            self.set_current("all")

    def category_rows(self) -> list[FilterRow]:
        return list(self._cat_rows.values())

    def _on_category(self, cid: str) -> None:
        key = f"cat:{cid}"
        if key == self._current:
            return
        self._current = key
        self.category_changed.emit(cid)

    def set_category_counts(self, counts: dict[str, int]) -> None:
        for cid, row in self._cat_rows.items():
            row.set_count(counts.get(cid, 0))

    def set_counts(self, counts: dict[str, int]) -> None:
        for key, row in self._rows.items():
            row.set_count(counts.get(key, 0))

    # --- Скорость ---

    def set_speeds(self, down: int, up: int) -> None:
        self._speeds = (down, up)
        self.down_label.setText(f"↓ {format_rate(down)}")
        self.up_label.setText(f"↑ {format_rate(up)}")
        # «≈ … Мбит/с» при нуле не показывается, и строка под скоростью не остаётся пустой.
        for label, bps in ((self.down_bits, down), (self.up_bits, up)):
            label.setText(format_bits(bps))
            label.setVisible(bps > 0)

    # --- Тема и размер текста ---

    def _update_width(self) -> None:
        self.setFixedWidth(round(WIDTH * text_scale(self)))

    def _on_theme(self) -> None:
        for row in [*self._rows.values(), *self._cat_rows.values()]:
            row.update()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == event.Type.FontChange:
            self._update_width()
