"""Значок Sparrow Torrent: torrentclient/ui/icon.ico из docs/superpowers/specs/assets/vorobey/icon-source.png.

Запуск из корня репозитория: .venv\\Scripts\\python.exe -m tools.make_icon

Только Qt (QImage, QPainter). В исходнике (1024×1024) плитка со скруглёнными углами лежит на
чёрном фоне: края плитки — от 7 до 1015 px, радиус углов около 250 px (замерено по пикселям).
Скрипт вырезает плитку чуть внутри этого края маской скруглённого квадрата (углы прозрачные,
чёрное внутрь не попадает), масштабирует её в нужные размеры и сам собирает ICO из PNG
(Windows Vista и новее читают PNG внутри ICO).
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

from PySide6.QtCore import QBuffer, QIODevice, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "superpowers" / "specs" / "assets" / "vorobey" / "icon-source.png"
OUT = ROOT / "torrentclient" / "ui" / "icon.ico"
SIZES = (16, 20, 24, 32, 40, 48, 64, 256)

# Плитка в исходнике: от TILE_START до 1024 - TILE_START (с запасом 3 px внутрь от
# замеренного края 7 px), радиус чуть меньше замеренного, чтобы дуга маски шла внутри дуги плитки.
TILE_START = 10
TILE_RADIUS = 246
# Мелкие размеры после уменьшения слегка размыты; лёгкая резкость возвращает контур птицы.
SHARPEN = {16: 0.45, 20: 0.35, 24: 0.25}


def tile(source: QImage) -> QImage:
    """Квадрат плитки с прозрачными скруглёнными углами (ARGB32 с предумножением)."""
    side = source.width() - 2 * TILE_START
    out = QImage(side, side, QImage.Format.Format_ARGB32_Premultiplied)
    out.fill(Qt.GlobalColor.transparent)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, side, side), TILE_RADIUS, TILE_RADIUS)
    # Маска — отдельная картинка со сглаженным краем (обрезка setClipPath в Qt без сглаживания);
    # DestinationIn по всей площади оставляет плитку внутри маски и обнуляет углы.
    mask = QImage(side, side, QImage.Format.Format_ARGB32_Premultiplied)
    mask.fill(Qt.GlobalColor.transparent)
    p = QPainter(mask)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.fillPath(path, QColor(0, 0, 0, 255))
    p.end()
    p = QPainter(out)
    p.drawImage(0, 0, source, TILE_START, TILE_START, side, side)
    p.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    p.drawImage(0, 0, mask)
    p.end()
    return out


def _sharpen(image: QImage, amount: float) -> QImage:
    """Нерезкая маска 3×3 по цветам (альфа не трогается): out = in + amount·(in − среднее)."""
    src = image.convertToFormat(QImage.Format.Format_ARGB32)
    out = src.copy()
    w, h = src.width(), src.height()
    for y in range(h):
        for x in range(w):
            c = src.pixelColor(x, y)
            if c.alpha() == 0:
                continue
            acc = [0.0, 0.0, 0.0]
            n = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        q = src.pixelColor(nx, ny)
                        if q.alpha() == 0:
                            continue
                        acc[0] += q.redF()
                        acc[1] += q.greenF()
                        acc[2] += q.blueF()
                        n += 1
            mean = [v / n for v in acc]
            own = (c.redF(), c.greenF(), c.blueF())
            r, g, b = (min(1.0, max(0.0, v + amount * (v - m))) for v, m in zip(own, mean))
            out.setPixelColor(x, y, QColor.fromRgbF(r, g, b, c.alphaF()))
    return out


def scaled(tile_image: QImage, size: int) -> QImage:
    image = tile_image.scaled(size, size, Qt.AspectRatioMode.IgnoreAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
    if size in SHARPEN:
        image = _sharpen(image, SHARPEN[size])
    return image.convertToFormat(QImage.Format.Format_ARGB32)


def png_bytes(image: QImage) -> bytes:
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buffer, "PNG"):
        raise RuntimeError("Не удалось сохранить PNG")
    return bytes(buffer.data())


def build_ico(images: dict[int, bytes]) -> bytes:
    """ICO: ICONDIR, записи ICONDIRENTRY (256 записывается как 0), затем данные PNG."""
    sizes = sorted(images)
    header = struct.pack("<HHH", 0, 1, len(sizes))
    offset = len(header) + 16 * len(sizes)
    entries, blobs = [], []
    for size in sizes:
        data = images[size]
        side = 0 if size >= 256 else size
        entries.append(struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(data), offset))
        blobs.append(data)
        offset += len(data)
    return header + b"".join(entries) + b"".join(blobs)


def make(source: Path = SOURCE, out: Path = OUT) -> dict[int, QImage]:
    image = QImage(str(source))
    if image.isNull():
        raise FileNotFoundError(f"Не удалось прочитать {source}")
    big = tile(image)
    images = {size: scaled(big, size) for size in SIZES}
    Path(out).write_bytes(build_ico({s: png_bytes(i) for s, i in images.items()}))
    return images


def main() -> int:
    # QPainter и чтение PNG требуют живого QGuiApplication; ссылка держит его до конца.
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    make()
    del app
    print(f"Значок: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
