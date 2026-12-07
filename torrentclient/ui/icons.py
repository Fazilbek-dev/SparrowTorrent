"""Линейные значки интерфейса: SVG из `ui/icons`, перекрашиваемые под тему.

В файлах цвет линий — `currentColor`; при загрузке он заменяется нужным цветом, картинка
рисуется через QSvgRenderer. Готовые картинки кэшируются.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QGuiApplication, QIcon, QImage, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

ICONS_DIR = Path(__file__).with_name("icons")
# Неактивный значок — тот же цвет, но полупрозрачный (сгенерированный Qt серый плохо виден в
# тёмной теме).
DISABLED_OPACITY = 0.38

_pixmaps: dict[tuple[str, str, int, float, bool], QPixmap] = {}
_icons: dict[tuple[str, str, int], QIcon] = {}


@lru_cache(maxsize=None)
def _source(name: str) -> str:
    return (ICONS_DIR / f"{name}.svg").read_text(encoding="utf-8")


def svg_text(name: str, color: str) -> str:
    """Текст SVG значка с подставленным цветом."""
    return _source(name).replace("currentColor", color)


def _screen_ratio() -> float:
    app = QGuiApplication.instance()
    if app is None:
        return 1.0
    return max((s.devicePixelRatio() for s in QGuiApplication.screens()), default=1.0)


def _render(name: str, color: str, size: int, dpr: float, disabled: bool) -> QPixmap:
    side = max(1, round(size * dpr))
    img = QImage(side, side, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(QByteArray(svg_text(name, color).encode("utf-8")))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    if disabled:
        p.setOpacity(DISABLED_OPACITY)
    renderer.render(p, QRectF(0, 0, side, side))
    p.end()
    pm = QPixmap.fromImage(img)
    pm.setDevicePixelRatio(dpr)
    return pm


def pixmap(name: str, color: str, size: int = 16, dpr: float | None = None,
           disabled: bool = False) -> QPixmap:
    """Картинка значка `name` цвета `color` размером `size` логических пикселей.

    `dpr` — масштаб экрана; по умолчанию наибольший из подключённых экранов."""
    ratio = float(dpr) if dpr else _screen_ratio()
    key = (name, color.lower(), size, ratio, disabled)
    pm = _pixmaps.get(key)
    if pm is None:
        pm = _pixmaps[key] = _render(name, color, size, ratio, disabled)
    return pm


def icon(name: str, color: str, size: int = 16) -> QIcon:
    """QIcon со значком для обычного масштаба, масштабов экранов и 2×; у неактивного состояния —
    тот же значок, полупрозрачный."""
    key = (name, color.lower(), size)
    ic = _icons.get(key)
    if ic is None:
        ic = QIcon()
        ratios = {1.0, 2.0, _screen_ratio()}
        for ratio in sorted(ratios):
            ic.addPixmap(pixmap(name, color, size, ratio), QIcon.Mode.Normal)
            ic.addPixmap(pixmap(name, color, size, ratio, disabled=True), QIcon.Mode.Disabled)
        _icons[key] = ic
    return ic
