"""Темы оформления: палитры макета, цвет акцента, размер текста, QSS для всех виджетов.

Палитры и стили — из `docs/superpowers/specs/assets/vorobey/mockup.html`. Основа — стиль Fusion:
на нём QSS ложится одинаково для всех виджетов. Тёмный или светлый заголовок окна и
скруглённые всплывающие окна ставит `winshell` (DWM).
"""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path
from string import Template

from PySide6.QtCore import QEvent, QObject, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QWidget

from torrentclient import DATA_DIR_NAME, winshell
from torrentclient.settings import Settings
from torrentclient.ui import icons


@dataclass(frozen=True)
class Palette:
    bg: str
    surface: str
    surface2: str
    surface3: str
    line: str
    text: str
    muted: str
    # `faint` макета не дотягивает до AA (4,5:1) на поверхностях: им рисуются только недоступные
    # элементы (WCAG их не требует) и значки-украшения. Текст, который нужно прочесть, — цветом
    # `faint_text()`.
    faint: str
    accent: str
    accent2: str
    good: str
    warn: str
    bad: str
    queue: str
    dark: bool


DARK = Palette(
    bg="#101416", surface="#171d20", surface2="#1d2528", surface3="#253034", line="#354146",
    text="#f3f7f6", muted="#9eacae", faint="#738084", accent="#2fb8b0", accent2="#83e5dc",
    good="#53c98b", warn="#e5b75a", bad="#ed777d", queue="#88a7c5", dark=True,
)
LIGHT = Palette(
    bg="#eef2f3", surface="#ffffff", surface2="#f6f8f8", surface3="#e9eff0", line="#d5dfe1",
    text="#172126", muted="#617075", faint="#89979b", accent="#168e88", accent2="#08716c",
    good="#238553", warn="#a56e09", bad="#bb3e4b", queue="#55799c", dark=False,
)

# Цвет акцента в тёмной и в светлой теме. Светлые варианты, кроме бирюзового, затемнены до
# контраста AA на белом.
ACCENTS: dict[str, tuple[str, str]] = {
    "teal": ("#2fb8b0", "#168e88"),
    "blue": ("#5884db", "#3a67c0"),
    "purple": ("#c477d1", "#9a4fa8"),
    "orange": ("#e29a4a", "#b4691b"),
    "pink": ("#e06d78", "#b94653"),
}
# Тёмный текст на светлом акценте — как у главной кнопки в макете.
ON_LIGHT = "#082624"
ON_DARK = "#ffffff"

FONT_FAMILIES = ["Segoe UI Variable Text", "Segoe UI"]
BASE_PX = 13
LARGE_PX = 15
# WCAG AA для обычного текста.
AA_TEXT = 4.5
# Насколько наведение и нажатие сдвигают заливку главной кнопки — всегда в сторону большего
# контраста с текстом.
_HOVER_STEP = 0.14
_PRESSED_STEP = 0.28
# Акцентные подложки: выбранный раздел настроек (`#2fb8b014` на `--surface-2`, как выбранный
# фильтр), выбранная строка и нажатая кнопка-переключатель (16 %). `accent_text` рассчитан на
# каждую из них.
NAV_TINT = 0x14 / 255
SOFT_TINT = 0.08
SEL_TINT = 0.16


# --- Цвета ---

def _rgb(color: str) -> tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def mix(a: str, b: str, t: float) -> str:
    """Смесь цветов: `t` — доля `b` (0 — чистый `a`, 1 — чистый `b`)."""
    ca, cb = _rgb(a), _rgb(b)
    r, g, bl = (int(x * (1 - t) + y * t + 0.5) for x, y in zip(ca, cb))
    return f"#{r:02x}{g:02x}{bl:02x}"


def rgba(color: str, alpha: float) -> str:
    """Цвет с прозрачностью для QSS (`alpha` от 0 до 1)."""
    r, g, b = _rgb(color)
    return f"rgba({r}, {g}, {b}, {round(alpha * 255)})"


def luminance(color: str) -> float:
    """Относительная яркость по WCAG 2."""
    def channel(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(v) for v in _rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    """Контраст по WCAG 2: от 1 до 21."""
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def on_color(background: str) -> str:
    """Цвет текста на заливке `background` — тёмный или белый, у какого контраст выше."""
    return ON_LIGHT if contrast(ON_LIGHT, background) >= contrast(ON_DARK, background) else ON_DARK


def _step_until(color: str, toward: str, ok) -> str:
    """Первый цвет на пути от `color` к `toward` (шагом 2 %), для которого `ok(цвет)` истинно."""
    for i in range(51):
        c = mix(color, toward, i / 50)
        if ok(c):
            return c
    return toward


def accent_ink(p: Palette) -> str:
    """Цвет текста и значков на заливке акцента (главная кнопка, выделенный текст)."""
    return on_color(p.accent)


def accent_fill(p: Palette, state: str = "normal") -> str:
    """Заливка под текстом цвета `accent_ink`: акцент, при нужде затемнённый (под белым текстом)
    или осветлённый (под тёмным) до контраста AA. Наведение и нажатие сдвигают её дальше в ту
    же сторону, так что контраст только растёт. `state`: normal, hover, pressed."""
    ink = accent_ink(p)
    toward = "#ffffff" if ink == ON_LIGHT else "#000000"
    base = _step_until(p.accent, toward, lambda c: contrast(ink, c) >= AA_TEXT)
    shift = {"normal": 0.0, "hover": _HOVER_STEP, "pressed": _PRESSED_STEP}[state]
    return mix(base, toward, shift)


def accent_tints(p: Palette) -> list[str]:
    """Акцентные подложки (8 и 16 % акцента) поверх фона и поверхностей, на которых бывает
    акцентный текст: выбранный фильтр, раздел настроек, нажатая кнопка-переключатель."""
    return [mix(b, p.accent, t) for b in (p.bg, p.surface, p.surface2)
            for t in (NAV_TINT, SOFT_TINT, SEL_TINT)]


def text_backgrounds(p: Palette) -> tuple[str, ...]:
    """Фон и поверхности, на которых лежит текст."""
    return p.bg, p.surface, p.surface2


def accent_text(p: Palette) -> str:
    """Акцентный цвет для текста на фоне и поверхностях (ссылки, выбранный фильтр): accent2,
    при нужде сдвинутый до контраста AA со всеми поверхностями и акцентными подложками."""
    backgrounds = (*text_backgrounds(p), p.surface3, *accent_tints(p))
    toward = "#ffffff" if p.dark else "#000000"
    return _step_until(p.accent2, toward,
                       lambda c: min(contrast(c, b) for b in backgrounds) >= AA_TEXT)


def faint_text(p: Palette) -> str:
    """Самый бледный цвет для текста, который нужно прочесть (подписи разделов, заполнитель
    поля, файлы «Не скачивать»): `faint`, при нужде сдвинутый к `text` до контраста AA на фоне
    и поверхностях."""
    backgrounds = text_backgrounds(p)
    return _step_until(p.faint, p.text,
                       lambda c: min(contrast(c, b) for b in backgrounds) >= AA_TEXT)


def palette_for(settings: Settings, system_dark: bool) -> Palette:
    """Палитра по настройкам; `system_dark` нужен для темы «Как в Windows»."""
    dark = settings.theme == "dark" or (settings.theme == "system" and system_dark)
    base = DARK if dark else LIGHT
    if settings.accent == "teal" or settings.accent not in ACCENTS:
        return replace(base)
    on_dark_theme, on_light_theme = ACCENTS[settings.accent]
    if dark:
        return replace(base, accent=on_dark_theme, accent2=mix(on_dark_theme, "#ffffff", 0.45))
    return replace(base, accent=on_light_theme, accent2=mix(on_light_theme, "#000000", 0.20))


def qpalette(p: Palette) -> QPalette:
    """QPalette приложения: то, что QSS не задаёт (рисование Fusion, ссылки, делегаты)."""
    pal = QPalette()
    R, G = QPalette.ColorRole, QPalette.ColorGroup
    roles = {
        R.Window: p.surface, R.WindowText: p.text, R.Base: p.surface, R.AlternateBase: p.surface2,
        R.ToolTipBase: p.surface3, R.ToolTipText: p.text, R.PlaceholderText: faint_text(p),
        R.Text: p.text, R.Button: p.surface2, R.ButtonText: p.text, R.BrightText: "#ffffff",
        R.Light: p.surface3, R.Midlight: mix(p.surface3, p.line, 0.5), R.Mid: p.line,
        R.Dark: mix(p.line, p.bg, 0.5), R.Shadow: "#000000",
        R.Highlight: accent_fill(p), R.HighlightedText: accent_ink(p),
        R.Link: accent_text(p), R.LinkVisited: accent_text(p), R.Accent: p.accent,
    }
    for role, color in roles.items():
        pal.setColor(role, QColor(color))
    for role in (R.WindowText, R.Text, R.ButtonText):
        pal.setColor(G.Disabled, role, QColor(p.faint))
    pal.setColor(G.Disabled, R.Highlight, QColor(p.surface3))
    pal.setColor(G.Disabled, R.HighlightedText, QColor(p.faint))
    return pal


def app_font(large_text: bool) -> QFont:
    font = QFont()
    font.setFamilies(FONT_FAMILIES)
    font.setPixelSize(LARGE_PX if large_text else BASE_PX)
    return font


# --- Картинки для QSS (стрелки, галочки) ---

def _assets_dirs() -> list[Path]:
    dirs = [Path(tempfile.gettempdir()) / f"{DATA_DIR_NAME}-theme"]
    local = os.environ.get("LOCALAPPDATA")
    if local:
        dirs.append(Path(local) / DATA_DIR_NAME / "theme")
    return dirs


def _asset(svg: str) -> str:
    """Путь к файлу с этим SVG (для `url()` в QSS) или "", если записать его некуда (тогда QSS
    обходится без картинки). Файлы называются по содержимому, поэтому создаются один раз."""
    name = hashlib.sha1(svg.encode("utf-8")).hexdigest()[:16] + ".svg"
    for folder in _assets_dirs():
        path = folder / name
        try:
            if not path.exists():
                folder.mkdir(parents=True, exist_ok=True)
                tmp = path.with_suffix(".tmp")
                tmp.write_text(svg, encoding="utf-8")
                tmp.replace(path)
            return path.as_posix()
        except OSError:
            continue
    return ""


_NO_IMAGE = re.compile(r'\s*image:\s*url\(""\);')


def _icon_asset(name: str, color: str, rotate: int = 0) -> str:
    svg = icons.svg_text(name, color)
    if rotate:
        svg = svg.replace("<g ", f'<g transform="rotate({rotate} 12 12)" ', 1)
    return _asset(svg)


def _dot_asset(color: str) -> str:
    return _asset('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="16" '
                  f'height="16"><circle cx="8" cy="8" r="3.5" fill="{color}"/></svg>')


def _dash_asset(color: str) -> str:
    return _asset('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" '
                  f'height="24"><path d="M7 12h10" fill="none" stroke="{color}" '
                  'stroke-width="2.5" stroke-linecap="round"/></svg>')


# --- QSS ---

# Комментарии внутри QSS — по-английски: это строка программы, а кириллица в строках есть только
# в словарях (`tests/test_i18n_coverage.py`).
_QSS = Template("""
/* ---------- Base ---------- */
QWidget { color: $text; font-size: ${fs13}px; }
QWidget:disabled { color: $faint; }
QMainWindow, QDialog, QMessageBox { background-color: $surface; }
QMainWindow::separator { background: $line; width: 1px; height: 1px; }
QLabel { background: transparent; }
QLabel[role="display"] { font-size: ${fs25}px; font-weight: 600; }
QLabel[role="title"] { font-size: ${fs18}px; font-weight: 700; }
QLabel[role="section"] { font-size: ${fs17}px; font-weight: 700; }
QLabel[role="strong"] { font-size: ${fs14}px; font-weight: 600; }
QLabel[role="muted"] { color: $muted; }
QLabel[role="small"] { color: $muted; font-size: ${fs12}px; }
QLabel[role="caption"] { color: $faint_text; font-size: ${fs11}px; font-weight: 600; }
QLabel[role="hint"] { color: $muted; font-size: ${fs11}px; }
QLabel[role="hint-good"] { color: $good; font-size: ${fs11}px; }
QLabel[role="hint-bad"] { color: $bad; font-size: ${fs11}px; }
QLabel[role="good"] { color: $good; }
QLabel[role="warn"] { color: $warn; }
QLabel[role="bad"] { color: $bad; }
QLabel[role="link"] { color: $accent_text; }

/* ---------- Surfaces ---------- */
QFrame[role="card"] { background: $surface; border: 1px solid $line; border-radius: 9px; }
QFrame[role="sidebar"] { background: $surface2; border: none; border-right: 1px solid $line; }
QFrame[role="inset"] { background: $surface2; border: 1px solid $line; border-radius: 8px; }
QFrame[role="outline"] { background: transparent; border: 1px solid $line; border-radius: 7px; }
QFrame[role="notice-warn"] { background: $surface2; border: 1px solid $warn; border-radius: 7px; }
QFrame[role="notice-bad"] { background: $surface2; border: 1px solid $bad; border-radius: 7px; }
QFrame[role="header"] { background: $surface; border: none; border-bottom: 1px solid $line; }
QFrame[role="toolbar"] { background: $surface; border: none; border-bottom: 1px solid $line; }
QFrame[role="footer"] { background: $surface2; border: none; border-top: 1px solid $line; }
QFrame[role="page"] { background: $bg; border: none; }
QFrame[role="panel"] { background: $surface; border: none; border-top: 1px solid $line; }
QFrame[frameShape="4"], QFrame[frameShape="5"] { background: $line; border: none; }
QFrame[frameShape="4"] { max-height: 1px; min-height: 1px; }
QFrame[frameShape="5"] { max-width: 1px; min-width: 1px; }
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QAbstractScrollArea::corner { background: transparent; border: none; }

/* ---------- Buttons ---------- */
QPushButton {
    background: $surface2; color: $text; border: 1px solid $line; border-radius: 7px;
    padding: 6px 14px; min-height: 20px;
}
QPushButton:hover { background: $surface3; }
QPushButton:pressed { background: $pressed; }
QPushButton:checked { background: $sel; border-color: $accent; color: $accent_text; }
QPushButton:disabled { background: $surface; color: $faint; border-color: $line_soft; }
QPushButton:default { border-color: $accent; }
QPushButton:flat { background: transparent; border-color: transparent; }
QPushButton:flat:hover { background: $surface3; }
QPushButton[primary="true"] {
    background: $fill; border-color: $fill; color: $on_accent; font-weight: 600;
}
QPushButton[primary="true"]:hover { background: $fill_hover; border-color: $fill_hover; }
QPushButton[primary="true"]:pressed { background: $fill_pressed; border-color: $fill_pressed; }
QPushButton[primary="true"]:disabled { background: $primary_disabled; border-color: transparent; color: $on_primary_disabled; }
QPushButton[role="link"] {
    background: transparent; border-color: transparent; color: $accent_text;
    padding: 3px 6px; min-height: 18px; font-size: ${fs12}px; border-radius: 6px;
}
QPushButton[role="link"]:hover { background: $surface3; }
QPushButton[role="link"]:disabled { background: transparent; color: $faint; }
QPushButton[compact="true"] { padding: 3px 9px; min-height: 18px; font-size: ${fs12}px; border-radius: 6px; }
QFrame[role="toolbar"] QPushButton { padding: 6px 12px; }
QFrame[role="toolbar"] QPushButton[iconOnly="true"] { padding: 0; }
QPushButton::menu-indicator {
    image: url("$chevron_down"); subcontrol-origin: padding; subcontrol-position: center right;
    width: 12px; height: 12px; right: -4px;
}

QToolButton {
    background: transparent; color: $muted; border: 1px solid transparent; border-radius: 6px;
    padding: 5px;
}
QToolButton:hover { background: $surface3; color: $text; }
QToolButton:pressed { background: $pressed; color: $text; }
QToolButton:checked { background: $sel_soft; color: $accent_text; }
QToolButton:disabled { color: $faint; background: transparent; }
QToolButton[popupMode="1"] { padding-right: 18px; }
QToolButton::menu-button { border: none; width: 16px; }
QToolButton::menu-indicator, QToolButton::menu-arrow { image: url("$chevron_down"); width: 10px; height: 10px; }
QToolButton::menu-indicator { subcontrol-position: center right; right: 4px; }
QToolBar { background: $surface; border: none; border-bottom: 1px solid $line; padding: 8px 12px; spacing: 8px; }
QToolBar::separator { background: $line; width: 1px; margin: 6px 4px; }
QToolBar QToolButton {
    background: $surface2; color: $text; border: 1px solid $line; border-radius: 7px; padding: 6px 10px;
}
QToolBar QToolButton:hover { background: $surface3; }
QToolBar QToolButton:pressed { background: $pressed; }
QToolBar QToolButton:disabled { background: $surface; color: $faint; border-color: $line_soft; }
/* Button order as in the mockup: Cancel on the left, the main button on the right
   (MacLayout); both in QMessageBox and in QInputDialog. */
QDialogButtonBox { dialogbuttonbox-buttons-have-icons: 0; button-layout: 1; }

/* ---------- Input fields ---------- */
QLineEdit, QAbstractSpinBox, QComboBox {
    background: $surface2; color: $text; border: 1px solid $line; border-radius: 7px;
    padding: 6px 9px; min-height: 20px;
    selection-background-color: $fill; selection-color: $on_accent;
}
QPlainTextEdit, QTextEdit {
    background: $surface2; color: $text; border: 1px solid $line; border-radius: 7px; padding: 4px;
    selection-background-color: $fill; selection-color: $on_accent;
}
QLineEdit:hover, QAbstractSpinBox:hover, QComboBox:hover, QPlainTextEdit:hover, QTextEdit:hover {
    border-color: $line_hover;
}
QLineEdit:focus, QAbstractSpinBox:focus, QComboBox:focus, QPlainTextEdit:focus, QTextEdit:focus {
    border-color: $accent;
}
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled, QPlainTextEdit:disabled,
QTextEdit:disabled { background: $surface; color: $faint; border-color: $line_soft; }
QLineEdit[readOnly="true"], QPlainTextEdit[readOnly="true"], QTextEdit[readOnly="true"] {
    background: $surface;
}
QTextBrowser { background: $surface2; }
QLineEdit[compact="true"], QComboBox[compact="true"], QAbstractSpinBox[compact="true"] {
    padding: 2px 6px; min-height: 18px; font-size: ${fs12}px; border-radius: 6px;
}

QComboBox { padding-right: 28px; combobox-popup: 0; }
QComboBox[compact="true"] { padding-right: 22px; }
QComboBox::drop-down {
    subcontrol-origin: padding; subcontrol-position: center right; width: 24px; border: none;
}
QComboBox::down-arrow { image: url("$chevron_down"); width: 12px; height: 12px; }
QComboBox::down-arrow:disabled { image: url("$chevron_down_off"); }
QComboBox QAbstractItemView {
    background: $surface; border: 1px solid $line; border-radius: 0px; padding: 4px; outline: 0;
    selection-background-color: $surface3; selection-color: $text;
}
QComboBox QAbstractItemView::item { min-height: 26px; padding: 0 8px; border-radius: 5px; }
QComboBox QAbstractItemView::item:hover, QComboBox QAbstractItemView::item:selected {
    background: $surface3; color: $text;
}

QAbstractSpinBox { padding-right: 26px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {
    subcontrol-origin: border; width: 20px; border: none; border-radius: 4px; background: transparent;
}
QAbstractSpinBox::up-button { subcontrol-position: top right; margin: 4px 4px 0 0; }
QAbstractSpinBox::down-button { subcontrol-position: bottom right; margin: 0 4px 4px 0; }
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover { background: $surface3; }
QAbstractSpinBox::up-arrow { image: url("$chevron_up"); width: 10px; height: 10px; }
QAbstractSpinBox::down-arrow { image: url("$chevron_down"); width: 10px; height: 10px; }
QAbstractSpinBox::up-arrow:disabled, QAbstractSpinBox::up-arrow:off { image: url("$chevron_up_off"); }
QAbstractSpinBox::down-arrow:disabled, QAbstractSpinBox::down-arrow:off { image: url("$chevron_down_off"); }

/* ---------- Check boxes and radio buttons ---------- */
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }
QCheckBox::indicator, QRadioButton::indicator, QAbstractItemView::indicator, QGroupBox::indicator {
    width: 16px; height: 16px; border: 1px solid $indicator_border; background: $surface2;
}
QCheckBox::indicator, QAbstractItemView::indicator, QGroupBox::indicator { border-radius: 4px; }
QRadioButton::indicator { border-radius: 9px; }
QCheckBox::indicator:hover, QRadioButton::indicator:hover, QAbstractItemView::indicator:hover {
    border-color: $accent;
}
QCheckBox::indicator:checked, QAbstractItemView::indicator:checked, QGroupBox::indicator:checked {
    background: $accent; border-color: $accent; image: url("$check_on_accent");
}
QCheckBox::indicator:indeterminate, QAbstractItemView::indicator:indeterminate {
    background: $accent; border-color: $accent; image: url("$dash_on_accent");
}
QRadioButton::indicator:checked { background: $accent; border-color: $accent; image: url("$dot_on_accent"); }
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled, QAbstractItemView::indicator:disabled {
    background: $surface; border-color: $line;
}
QCheckBox::indicator:checked:disabled, QRadioButton::indicator:checked:disabled,
QAbstractItemView::indicator:checked:disabled { background: $primary_disabled; border-color: transparent; }

/* ---------- Menus ---------- */
QMenuBar { background: $surface; border-bottom: 1px solid $line; padding: 2px 4px; }
QMenuBar::item { background: transparent; padding: 6px 10px; border-radius: 5px; }
QMenuBar::item:selected, QMenuBar::item:pressed { background: $surface3; }
QMenu {
    background: $surface; border: 1px solid $line; padding: 5px; font-size: ${fs12}px;
}
QMenu::item {
    background: transparent; color: $text; padding: 6px 28px 6px 10px; border-radius: 5px;
    border: 1px solid transparent;
}
QMenu::item:selected { background: $surface3; }
QMenu::item:disabled { color: $faint; background: transparent; }
QMenu::separator { height: 1px; background: $line; margin: 4px 6px; }
QMenu::icon { padding-left: 6px; }
QMenu::indicator { width: 14px; height: 14px; padding-left: 6px; }
QMenu::indicator:non-exclusive:checked { image: url("$check_accent"); }
QMenu::indicator:exclusive:checked { image: url("$dot_accent"); }
QMenu::right-arrow { image: url("$chevron_right"); width: 12px; height: 12px; padding-right: 6px; }

QToolTip {
    background: $surface3; color: $text; border: 1px solid $line; padding: 5px 8px;
    font-size: ${fs12}px;
}

/* ---------- Tabs ---------- */
QTabWidget::pane { border: none; border-top: 1px solid $line; background: transparent; top: -1px; }
QTabWidget::tab-bar { left: 14px; }
QTabBar { qproperty-drawBase: 0; background: transparent; }
QTabBar::tab {
    background: transparent; color: $muted; border: none; border-bottom: 2px solid transparent;
    padding: 10px 12px 8px 12px; margin: 0;
}
QTabBar::tab:hover { color: $text; }
QTabBar::tab:selected { color: $text; border-bottom-color: $accent; }
QTabBar::tab:disabled { color: $faint; }
QTabBar::close-button { subcontrol-position: right; }
QTabBar QToolButton { background: $surface; border: 1px solid $line; }

/* ---------- Lists, trees, tables ---------- */
QAbstractItemView {
    background: $surface; alternate-background-color: $surface2; color: $text;
    border: 1px solid $line; border-radius: 8px; outline: 0;
    selection-background-color: $sel; selection-color: $text;
}
QAbstractItemView::item { padding: 3px 6px; border: none; }
QAbstractItemView::item:hover { background: $hover; }
QAbstractItemView::item:selected { background: $sel; color: $text; }
QAbstractItemView::item:selected:!active { background: $sel_inactive; }
QAbstractItemView::item:disabled { color: $faint; }
QTreeView { show-decoration-selected: 0; }
QTreeView::branch { background: transparent; }
QTreeView::branch:has-children:closed { image: url("$chevron_right"); }
QTreeView::branch:has-children:open { image: url("$chevron_down"); }
QTableView { gridline-color: $line; }
QTableView QTableCornerButton::section { background: $surface; border: none; border-bottom: 1px solid $line; }
QHeaderView { background: transparent; border: none; }
QHeaderView::section {
    background: $surface; color: $muted; border: none; border-bottom: 1px solid $line;
    padding: 6px 8px; font-size: ${fs12}px; font-weight: 600;
}
QHeaderView::section:hover { color: $text; }
QHeaderView::down-arrow { image: url("$chevron_down"); width: 10px; height: 10px; }
QHeaderView::up-arrow { image: url("$chevron_up"); width: 10px; height: 10px; }

/* Settings window sections (`.settings-nav` in the mockup). */
QListWidget[role="nav"] { background: transparent; border: none; border-radius: 0; padding: 0; }
QListWidget[role="nav"]::item {
    color: $muted; padding: 9px; margin-bottom: 3px; border: none; border-radius: 6px;
}
QListWidget[role="nav"]::item:hover { background: $hover; color: $text; }
QListWidget[role="nav"]::item:selected, QListWidget[role="nav"]::item:selected:!active {
    background: $nav_sel; color: $accent_text;
}

/* ---------- Scroll bars ---------- */
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; border: none; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; border: none; }
QScrollBar::handle { background: $scroll; border-radius: 3px; }
QScrollBar::handle:vertical { min-height: 32px; }
QScrollBar::handle:horizontal { min-width: 32px; }
QScrollBar::handle:hover, QScrollBar::handle:pressed { background: $scroll_hover; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; border: none; background: none; }
QScrollBar::add-page, QScrollBar::sub-page { background: none; }

/* ---------- Other ---------- */
QSplitter::handle { background: transparent; }
/* Card list and details: the splitter gap has the list background colour, not the
   lighter surface (visible when the details are collapsed). */
QSplitter[role="cards"] { background: $bg; }
QSplitter::handle:hover { background: $sel; }
QSplitter::handle:horizontal { width: 6px; }
QSplitter::handle:vertical { height: 6px; }

QStatusBar { background: $surface; border-top: 1px solid $line; color: $muted; min-height: 30px; }
QStatusBar::item { border: none; }
QStatusBar QLabel { color: $muted; font-size: ${fs11}px; padding: 0 6px; }
QStatusBar QPushButton, QStatusBar QToolButton {
    background: transparent; border: none; color: $muted; font-size: ${fs11}px; padding: 3px 6px;
    min-height: 0;
}
QStatusBar QPushButton:hover, QStatusBar QToolButton:hover { background: $surface3; color: $text; }

QProgressBar {
    background: $surface3; border: none; border-radius: 4px; text-align: center; color: $text;
    font-size: ${fs11}px; min-height: 16px;
}
QProgressBar[textVisible="false"] { border-radius: 3px; max-height: 6px; min-height: 6px; }
QProgressBar::chunk { background: $accent; border-radius: 3px; }

QGroupBox {
    border: 1px solid $line; border-radius: 8px; margin-top: 18px; padding: 12px 10px 10px 10px;
}
QGroupBox::title {
    subcontrol-origin: margin; subcontrol-position: top left; left: 6px; padding: 0 4px;
    color: $muted; font-weight: 600;
}

QSlider:horizontal { min-height: 22px; }
QSlider::groove:horizontal { height: 4px; background: $surface3; border-radius: 2px; }
QSlider::sub-page:horizontal { background: $accent; border-radius: 2px; }
QSlider::handle:horizontal {
    width: 14px; height: 14px; margin: -7px 0; border-radius: 9px; background: $accent;
    border: 2px solid $surface;
}
QSlider::handle:horizontal:hover { background: $fill_hover; }
""")


def stylesheet(p: Palette, large_text: bool) -> str:
    """QSS для всех виджетов по стилям макета. Размер текста: обычный 13 px, крупный 15 px;
    шкала заголовков 11–25 px растёт вместе с ним."""
    base = LARGE_PX if large_text else BASE_PX
    sizes = {f"fs{px}": str(round(px * base / BASE_PX)) for px in (11, 12, 13, 14, 17, 18, 25)}
    primary_disabled = mix(p.accent, p.surface, 0.6)
    values = {
        **{name: getattr(p, name) for name in (
            "bg", "surface", "surface2", "surface3", "line", "text", "muted", "faint", "accent",
            "accent2", "good", "warn", "bad", "queue")},
        **sizes,
        "on_accent": accent_ink(p),
        "fill": accent_fill(p),
        "fill_hover": accent_fill(p, "hover"),
        "fill_pressed": accent_fill(p, "pressed"),
        "accent_text": accent_text(p),
        "faint_text": faint_text(p),
        "primary_disabled": primary_disabled,
        "on_primary_disabled": mix(on_color(primary_disabled), primary_disabled, 0.35),
        "pressed": mix(p.surface3, p.line, 0.5),
        "line_soft": mix(p.line, p.surface, 0.4),
        "line_hover": mix(p.line, p.muted, 0.35),
        "indicator_border": mix(p.line, p.muted, 0.45),
        "hover": rgba(p.text, 0.05),
        "sel": rgba(p.accent, SEL_TINT),
        "sel_soft": rgba(p.accent, SOFT_TINT),
        "sel_inactive": rgba(p.accent, 0.09),
        "nav_sel": mix(p.surface2, p.accent, NAV_TINT),
        "scroll": mix(p.line, p.surface, 0.1) if p.dark else p.line,
        "scroll_hover": p.faint,
        "chevron_down": _icon_asset("chevron", p.muted),
        "chevron_down_off": _icon_asset("chevron", p.faint),
        "chevron_up": _icon_asset("chevron", p.muted, 180),
        "chevron_up_off": _icon_asset("chevron", p.faint, 180),
        "chevron_right": _icon_asset("chevron", p.muted, -90),
        "check_on_accent": _icon_asset("check", on_color(p.accent)),
        "check_accent": _icon_asset("check", p.accent),
        "dash_on_accent": _dash_asset(on_color(p.accent)),
        "dot_on_accent": _dot_asset(on_color(p.accent)),
        "dot_accent": _dot_asset(p.accent),
    }
    return _NO_IMAGE.sub("", _QSS.substitute(values))


# --- Применение ---

_current: ThemeManager | None = None


class ThemeManager(QObject):
    """Применяет тему ко всему приложению: стиль Fusion, QPalette, шрифт, QSS и заголовки окон.

    При теме «Как в Windows» следует за системной темой на лету. Сигнал `changed` — после
    каждого применения (делегаты перерисовываются по нему)."""

    changed = Signal()

    def __init__(self, app: QApplication) -> None:
        super().__init__(app)
        global _current
        previous = _current if _current is not None and _current._app is app else None
        self._app = app
        self._settings = Settings()
        self._palette = palette_for(self._settings, self._system_dark())
        self._applied = False
        self._applying = False
        self._disposed = False
        # Закрепление цветовой схемы переходит от прежнего менеджера: иначе «Как в Windows»
        # его не снимет.
        self._forced_scheme = previous._forced_scheme if previous else False
        if previous:
            previous.dispose()
        app.styleHints().colorSchemeChanged.connect(self._on_color_scheme)
        _current = self

    def palette(self) -> Palette:
        return self._palette

    def apply(self, settings: Settings) -> None:
        self._settings = replace(settings)
        self._applying = True
        try:
            self._sync_color_scheme(settings.theme)
            p = palette_for(settings, self._system_dark())
            self._palette = p
            if not self._applied:
                self._app.setStyle("Fusion")
                self._app.installEventFilter(self)
                self._applied = True
            self._app.setPalette(qpalette(p))
            self._app.setFont(app_font(settings.large_text))
            self._app.setStyleSheet(stylesheet(p, settings.large_text))
            for w in self._app.topLevelWidgets():
                if w.isVisible():
                    self._decorate(w)
        finally:
            self._applying = False
        self.changed.emit()

    def dispose(self) -> None:
        """Отключает менеджер от приложения; новый ThemeManager делает это с прежним сам.
        Повторный вызов ничего не делает."""
        global _current
        if self._disposed:
            return
        self._disposed = True
        self._applied = False
        self._app.removeEventFilter(self)
        try:
            self._app.styleHints().colorSchemeChanged.disconnect(self._on_color_scheme)
        except (RuntimeError, TypeError):
            pass
        if _current is self:
            _current = None
        self.deleteLater()

    # Явная тема закрепляется и для Qt: тогда Qt сам не перекрасит заголовки окон, когда
    # Windows сменит тему. «Как в Windows» снимает закрепление.
    def _sync_color_scheme(self, theme: str) -> None:
        hints = self._app.styleHints()
        if theme == "system":
            if self._forced_scheme:
                self._forced_scheme = False
                hints.unsetColorScheme()
        else:
            self._forced_scheme = True
            hints.setColorScheme(Qt.ColorScheme.Dark if theme == "dark" else Qt.ColorScheme.Light)

    def _system_dark(self) -> bool:
        return self._app.styleHints().colorScheme() != Qt.ColorScheme.Light

    def _on_color_scheme(self, _scheme) -> None:
        if self._applied and not self._applying and self._settings.theme == "system":
            self.apply(self._settings)

    def _decorate(self, w: QWidget) -> None:
        kind = w.windowType()
        hwnd = int(w.winId())
        if kind in (Qt.WindowType.Popup, Qt.WindowType.ToolTip):
            winshell.set_popup_frame(hwnd, self._palette.line)
        else:
            winshell.set_dark_title_bar(hwnd, self._palette.dark)

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.Show and isinstance(obj, QWidget) and obj.isWindow():
            self._decorate(obj)
        return False


def theme_manager() -> ThemeManager:
    """Текущий менеджер тем. Его создаёт `__main__.main()`; если его нет (тесты), создаётся
    менеджер с настройками по умолчанию — без применения к приложению."""
    app = QApplication.instance()
    if app is None:
        raise RuntimeError("theme_manager() requires a QApplication")
    if _current is None or _current._app is not app:
        ThemeManager(app)
    assert _current is not None
    return _current
