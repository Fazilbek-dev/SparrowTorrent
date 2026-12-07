"""Мелкие виджеты общего вида: кнопка «значок + текст» с промежутком как в макете.

Промежуток между значком и текстом у QPushButton задаёт стиль (около 4 px), из QSS его не
поменять. Поэтому кнопка рисует фон и рамку стилем (QSS действует как обычно), а значок и текст
раскладывает сама.
"""

from __future__ import annotations

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QFont, QFontInfo, QIcon
from PySide6.QtWidgets import QPushButton, QStyle, QStyleOptionButton, QStylePainter, QWidget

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
    `gap: 7px`). Размер значка — `iconSize()`."""

    GAP = 7

    def __init__(self, text: str = "", parent: QWidget | None = None, gap: int | None = None):
        super().__init__(text, parent)
        if gap is not None:
            self.GAP = gap

    def _icon_width(self) -> int:
        return 0 if self.icon().isNull() else self.iconSize().width()

    def _content_size(self) -> QSize:
        fm = self.fontMetrics()
        iw = self._icon_width()
        tw = fm.horizontalAdvance(self.text()) if self.text() else 0
        gap = self.GAP if iw and tw else 0
        h = max(fm.height(), self.iconSize().height() if iw else 0)
        return QSize(iw + gap + tw, h)

    def _option(self) -> QStyleOptionButton:
        opt = QStyleOptionButton()
        self.initStyleOption(opt)
        return opt

    def sizeHint(self) -> QSize:
        self.ensurePolished()
        opt = self._option()
        opt.text, opt.icon = "", QIcon()
        return self.style().sizeFromContents(QStyle.ContentsType.CT_PushButton, opt,
                                             self._content_size(), self)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def _layout(self) -> tuple[QRect, QRect]:
        """Где рисуются значок и текст (в координатах кнопки)."""
        contents = self.style().subElementRect(QStyle.SubElement.SE_PushButtonContents,
                                               self._option(), self)
        size = self._content_size()
        x = contents.x() + (contents.width() - size.width()) // 2
        iw = self._icon_width()
        ih = self.iconSize().height()
        icon = QRect(x, contents.y() + (contents.height() - ih) // 2, iw, ih) if iw else QRect()
        tx = x + iw + (self.GAP if iw and self.text() else 0)
        text = QRect(tx, contents.y(), size.width() - (tx - x), contents.height())
        return icon, text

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
        if self.text():
            label = QStyleOptionButton(opt)
            label.icon = QIcon()
            label.rect = text_rect
            painter.drawControl(QStyle.ControlElement.CE_PushButtonLabel, label)
