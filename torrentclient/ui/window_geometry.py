"""Положение главного окна: размер при первом запуске, запоминание и возврат на экран.

Хранится base64 от `QWidget.saveGeometry()`: туда входят положение, размер, монитор и
«развёрнуто». Если сохранённое окно не видно ни на одном экране (монитор отключили), оно
открывается по центру основного экрана целиком.
"""

from __future__ import annotations

import base64
import logging

from PySide6.QtCore import QByteArray, QMargins, QPoint, QRect, QSize
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget

log = logging.getLogger(__name__)

# Размер окна при первом запуске (`.window` макета).
DEFAULT_SIZE = QSize(1180, 720)
# Запас на рамку и заголовок окна: до показа окна их размер ещё неизвестен.
FRAME_MARGINS = QMargins(8, 32, 8, 8)


def available_screens() -> tuple[list[QRect], QRect]:
    """Доступные области всех экранов и основного."""
    screens = [s.availableGeometry() for s in QGuiApplication.screens()]
    primary = QGuiApplication.primaryScreen()
    if primary is not None:
        return screens, primary.availableGeometry()
    return screens, screens[0] if screens else QRect(QPoint(0, 0), DEFAULT_SIZE)


def centered(size: QSize, area: QRect) -> QRect:
    """Окно размера `size` (не больше экрана) по центру `area` вместе с рамкой."""
    inner = area.marginsRemoved(FRAME_MARGINS)
    rect = QRect(QPoint(0, 0), size.boundedTo(inner.size()))
    rect.moveCenter(inner.center())
    return rect


def fit_on_screens(rect: QRect, screens: list[QRect], primary: QRect) -> QRect:
    """`rect`, если окно видно хоть на одном экране; иначе — по центру основного экрана."""
    if any(s.intersects(rect) for s in screens):
        return rect
    return centered(rect.size(), primary)


def save(window: QWidget) -> str:
    """Положение окна для настроек."""
    return window.saveGeometry().toBase64().data().decode("ascii")


def restore(window: QWidget, data: str) -> None:
    """Ставит окно туда, где оно было; при первом запуске, при повреждённом значении и если окно
    оказалось вне всех экранов — по центру основного экрана."""
    restored = False
    if data:
        try:
            raw = base64.b64decode(data, validate=True)
        except ValueError:
            raw = b""
        restored = bool(raw) and window.restoreGeometry(QByteArray(raw))
        if not restored:
            log.warning("Сохранённое положение окна не прочитано, окно — по центру экрана")
    screens, primary = available_screens()
    if not restored:
        window.setGeometry(centered(DEFAULT_SIZE, primary))
        return
    fitted = fit_on_screens(window.geometry(), screens, primary)
    if fitted != window.geometry():
        window.setGeometry(fitted)
