"""Мелкие виджеты общего вида: кнопка «значок + текст» с промежутком как в макете и панель,
которая в тесном окне оставляет у кнопок только значки.

Промежуток между значком и текстом у QPushButton задаёт стиль (около 4 px), из QSS его не
поменять. Поэтому кнопка рисует фон и рамку стилем (QSS действует как обычно), а значок и текст
раскладывает сама.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QRect, QSize, Qt
from PySide6.QtGui import QFont, QFontInfo, QIcon
from PySide6.QtWidgets import (
    QBoxLayout,
    QFrame,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyleOptionButton,
    QStylePainter,
    QWidget,
)

# Размер обычного текста темы, px (`theme.BASE_PX`): от него считаются масштабы «Крупного».
BASE_PX = 13


def pixel_size(font: QFont) -> int:
    """Размер шрифта в пикселях (у шрифта в пунктах — фактический). Без шрифтов в системе
    (платформа offscreen) Qt отвечает -1 — тогда обычный размер."""
    px = font.pixelSize() if font.pixelSize() > 0 else QFontInfo(font).pixelSize()
    return px if px > 0 else BASE_PX


def text_scale(widget: QWidget) -> float:
    """Во сколько раз текст виджета крупнее обычного (не меньше 1)."""
    return max(1.0, pixel_size(widget.font()) / BASE_PX)


class IconTextButton(QPushButton):
    """QPushButton, у которого между значком и текстом ровно `GAP` пикселей (`.btn` макета:
    `gap: 7px`). Размер значка — `iconSize()`.

    В сжатом виде (`set_compact(True)`) рисуется только значок, а текст уходит в подсказку."""

    GAP = 7

    def __init__(self, text: str = "", parent: QWidget | None = None, gap: int | None = None):
        super().__init__(text, parent)
        if gap is not None:
            self.GAP = gap
        self._compact = False
        self._can_compact = False
        self._tip = ""

    # --- Сжатый вид ---

    def set_can_compact(self, can: bool) -> None:
        """Можно ли кнопку сжимать до значка: тогда её наименьший размер — сжатый."""
        self._can_compact = can
        self.updateGeometry()

    def is_compact(self) -> bool:
        return self._compact

    def set_compact(self, compact: bool) -> None:
        if compact == self._compact:
            return
        if compact:
            self._tip = self.toolTip()
        self._compact = compact
        self.setToolTip(self.text() if compact and not self._tip else self._tip)
        self.updateGeometry()
        self.update()

    def setText(self, text: str) -> None:
        """Новая подпись (например, после смены языка); у сжатой кнопки — и в подсказке."""
        super().setText(text)
        if self._compact and not self._tip:
            self.setToolTip(text)

    def _shown_text(self) -> str:
        return "" if self._compact and not self.icon().isNull() else self.text()

    # --- Размеры ---

    def _icon_width(self) -> int:
        return 0 if self.icon().isNull() else self.iconSize().width()

    def _content_size(self, text: str) -> QSize:
        fm = self.fontMetrics()
        iw = self._icon_width()
        tw = fm.horizontalAdvance(text) if text else 0
        gap = self.GAP if iw and tw else 0
        h = max(fm.height(), self.iconSize().height() if iw else 0)
        return QSize(iw + gap + tw, h)

    def _option(self) -> QStyleOptionButton:
        opt = QStyleOptionButton()
        self.initStyleOption(opt)
        return opt

    def _hint_for(self, text: str) -> QSize:
        self.ensurePolished()
        opt = self._option()
        opt.text, opt.icon = "", QIcon()
        return self.style().sizeFromContents(QStyle.ContentsType.CT_PushButton, opt,
                                             self._content_size(text), self)

    def full_size_hint(self) -> QSize:
        """Размер с текстом, даже если кнопка сейчас сжата."""
        return self._hint_for(self.text())

    def sizeHint(self) -> QSize:
        return self._hint_for(self._shown_text())

    def minimumSizeHint(self) -> QSize:
        if self._can_compact and not self.icon().isNull():
            return self._hint_for("")
        return self.sizeHint()

    def _layout(self) -> tuple[QRect, QRect]:
        """Где рисуются значок и текст (в координатах кнопки)."""
        contents = self.style().subElementRect(QStyle.SubElement.SE_PushButtonContents,
                                               self._option(), self)
        text = self._shown_text()
        size = self._content_size(text)
        x = contents.x() + (contents.width() - size.width()) // 2
        iw = self._icon_width()
        ih = self.iconSize().height()
        icon = QRect(x, contents.y() + (contents.height() - ih) // 2, iw, ih) if iw else QRect()
        tx = x + iw + (self.GAP if iw and text else 0)
        text_rect = QRect(tx, contents.y(), size.width() - (tx - x), contents.height())
        return icon, text_rect

    def icon_rect(self) -> QRect:
        return self._layout()[0]

    def text_rect(self) -> QRect:
        return self._layout()[1]

    def paintEvent(self, event) -> None:
        painter = QStylePainter(self)
        opt = self._option()
        bevel = QStyleOptionButton(opt)
        bevel.text, bevel.icon = "", QIcon()
        painter.drawControl(QStyle.ControlElement.CE_PushButtonBevel, bevel)
        icon_rect, text_rect = self._layout()
        if not icon_rect.isNull():
            mode = QIcon.Mode.Normal if self.isEnabled() else QIcon.Mode.Disabled
            self.icon().paint(painter, icon_rect, Qt.AlignmentFlag.AlignCenter, mode)
        text = self._shown_text()
        if text:
            label = QStyleOptionButton(opt)
            label.icon = QIcon()
            label.text = text
            label.rect = text_rect
            painter.drawControl(QStyle.ControlElement.CE_PushButtonLabel, label)


class CollapsingToolbar(QFrame):
    """Панель кнопок в строку. Если окно уже, чем нужно для всех подписей, кнопки из
    `collapsible` показывают только значки (подпись — в подсказке); минимальная ширина панели —
    уже со значками."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._collapsible: list[IconTextButton] = []

    def set_collapsible(self, buttons: list[IconTextButton]) -> None:
        self._collapsible = list(buttons)
        for b in self._collapsible:
            # Кнопку можно ужать до значка: её наименьший размер — сжатый.
            b.setSizePolicy(QSizePolicy.Policy.Preferred, b.sizePolicy().verticalPolicy())
            b.set_can_compact(True)
        self.update_compact()

    def full_width(self) -> int:
        """Ширина, при которой у всех кнопок видны подписи."""
        layout = self.layout()
        if not isinstance(layout, QBoxLayout):
            return 0
        margins = layout.contentsMargins()
        total = margins.left() + margins.right()
        visible = 0
        for i in range(layout.count()):
            item = layout.itemAt(i)
            w = item.widget()
            if w is None:
                spacer = item.spacerItem()
                total += spacer.sizeHint().width() if spacer is not None else 0
                continue
            if w.isHidden():
                continue
            visible += 1
            if isinstance(w, IconTextButton):
                total += w.full_size_hint().width()
            else:
                total += max(w.minimumSizeHint().width(), w.minimumWidth())
        return total + layout.spacing() * max(0, visible - 1)

    def update_compact(self) -> None:
        # Пока панель не показана, её ширина — случайная (по умолчанию Qt), и решать рано.
        compact = self.isVisible() and self.width() < self.full_width()
        for b in self._collapsible:
            b.set_compact(compact)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.update_compact()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.update_compact()

    def event(self, event: QEvent) -> bool:
        handled = super().event(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange,
                            QEvent.Type.LayoutRequest):
            self.update_compact()
        return handled
