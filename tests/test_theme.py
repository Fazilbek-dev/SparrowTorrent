from dataclasses import replace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QWidget

from torrentclient.settings import Settings
from torrentclient.ui import icons, theme
from torrentclient.ui.icons import icon
from torrentclient.ui.theme import (
    ACCENTS,
    DARK,
    LIGHT,
    ThemeManager,
    contrast,
    on_color,
    palette_for,
    stylesheet,
    theme_manager,
)


@pytest.fixture
def clean_app(qapp):
    """Тема меняет QApplication на весь прогон: после теста всё возвращается как было."""
    style = qapp.style().name()
    sheet, palette, font = qapp.styleSheet(), QPalette(qapp.palette()), QFont(qapp.font())
    managers: list[ThemeManager] = []
    real_init = ThemeManager.__init__

    def tracking_init(self, app):
        real_init(self, app)
        managers.append(self)

    ThemeManager.__init__ = tracking_init
    try:
        yield qapp
    finally:
        ThemeManager.__init__ = real_init
        for m in managers:
            m.dispose()
        qapp.styleHints().unsetColorScheme()
        qapp.setStyleSheet(sheet)
        if style:
            qapp.setStyle(style)
        qapp.setPalette(palette)
        qapp.setFont(font)


def test_palettes_match_mockup():
    assert (DARK.bg, DARK.accent, LIGHT.bg, LIGHT.accent) == ("#101416", "#2fb8b0", "#eef2f3", "#168e88")
    assert (DARK.surface, DARK.line, DARK.text, DARK.queue) == ("#171d20", "#354146", "#f3f7f6", "#88a7c5")
    assert (LIGHT.surface, LIGHT.line, LIGHT.text, LIGHT.queue) == ("#ffffff", "#d5dfe1", "#172126", "#55799c")
    assert DARK.dark and not LIGHT.dark


def test_palette_for_theme_and_accent():
    assert palette_for(Settings(theme="light"), system_dark=True) == replace(LIGHT)
    assert palette_for(Settings(theme="dark"), system_dark=False) == replace(DARK)
    p = palette_for(Settings(theme="system", accent="blue"), system_dark=True)
    assert p.dark and p.accent == "#5884db"
    p = palette_for(Settings(theme="system", accent="orange"), system_dark=False)
    assert not p.dark and p.accent == "#b4691b"


def test_accent2_for_non_teal_is_mixed():
    # 45 % белого в тёмной теме и 20 % чёрного в светлой.
    dark = palette_for(Settings(theme="dark", accent="blue"), system_dark=True)
    light = palette_for(Settings(theme="light", accent="blue"), system_dark=True)
    assert dark.accent2 == "#a3bbeb"  # 0x58·0,55 + 255·0,45 = 163 = 0xa3 …
    assert light.accent2 == "#2e529a"  # 0x3a·0,8 = 46 = 0x2e …
    teal = palette_for(Settings(theme="light", accent="teal"), system_dark=True)
    assert teal.accent2 == "#08716c"  # у бирюзового — из макета


def test_all_accents_defined():
    assert set(ACCENTS) == {"teal", "blue", "purple", "orange", "pink"}
    assert ACCENTS["teal"] == ("#2fb8b0", "#168e88")


def test_text_on_accent_is_readable():
    for name in ACCENTS:
        for dark in (True, False):
            p = palette_for(Settings(theme="dark" if dark else "light", accent=name), dark)
            assert contrast(on_color(p.accent), p.accent) >= 3.0, (name, dark)
    assert on_color(DARK.accent) == "#082624"  # как в макете


def test_stylesheet_covers_widgets():
    qss = stylesheet(DARK, large_text=False)
    for selector in ('QPushButton[primary="true"]', "QLineEdit", "QComboBox", "QMenu::item",
                     "QTabBar::tab:selected", "QScrollBar:vertical", "QCheckBox::indicator",
                     "QToolTip", "QSplitter::handle", "QStatusBar", 'QFrame[role="card"]',
                     'QFrame[role="sidebar"]', "QHeaderView::section", "QProgressBar::chunk"):
        assert selector in qss, selector
    assert DARK.accent in qss and DARK.surface in qss


def test_large_text_increases_font(clean_app):
    assert "font-size: 13px" in stylesheet(DARK, large_text=False)
    assert "font-size: 15px" in stylesheet(DARK, large_text=True)
    assert "font-size: 15px" not in stylesheet(DARK, large_text=False)
    tm = ThemeManager(clean_app)
    tm.apply(Settings(large_text=True))
    assert clean_app.font().pixelSize() == 15
    tm.apply(Settings(large_text=False))
    assert clean_app.font().pixelSize() == 13


def test_apply_changes_stylesheet_and_follows_system(clean_app):
    tm = ThemeManager(clean_app)
    tm.apply(Settings(theme="dark"))
    assert "#101416" in clean_app.styleSheet()
    sheet = clean_app.styleSheet()
    clean_app.setStyleSheet("")  # иначе style() — обёртка QSS без имени
    assert clean_app.style().name().lower() == "fusion"
    clean_app.setStyleSheet(sheet)
    assert clean_app.palette().color(QPalette.ColorRole.Window) == QColor(DARK.surface)
    tm.apply(Settings(theme="system"))
    clean_app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    QTest.qWait(50)
    assert tm.palette().bg == "#eef2f3"
    assert "#eef2f3" in clean_app.styleSheet()
    clean_app.styleHints().setColorScheme(Qt.ColorScheme.Dark)
    QTest.qWait(50)
    assert tm.palette().bg == "#101416"


def test_explicit_theme_ignores_system_changes(clean_app):
    tm = ThemeManager(clean_app)
    tm.apply(Settings(theme="light"))
    clean_app.styleHints().setColorScheme(Qt.ColorScheme.Dark)
    QTest.qWait(50)
    assert tm.palette().bg == LIGHT.bg


def test_changed_signal_and_accent(clean_app, qtbot):
    tm = ThemeManager(clean_app)
    with qtbot.waitSignal(tm.changed, timeout=1000):
        tm.apply(Settings(theme="dark", accent="pink"))
    assert tm.palette().accent == "#e06d78"
    assert "#e06d78" in clean_app.styleSheet()


def test_title_bar_follows_theme_for_new_windows(clean_app, qtbot, monkeypatch):
    calls = []
    monkeypatch.setattr(theme.winshell, "set_dark_title_bar", lambda hwnd, dark: calls.append((hwnd, dark)))
    tm = ThemeManager(clean_app)
    tm.apply(Settings(theme="light"))
    w = QWidget()
    qtbot.addWidget(w)
    w.show()
    assert (int(w.winId()), False) in calls
    calls.clear()
    tm.apply(Settings(theme="dark"))
    assert (int(w.winId()), True) in calls


def test_set_dark_title_bar_ignores_failures():
    from torrentclient import winshell
    assert winshell.set_dark_title_bar(0, True) is False  # нет окна — без исключения


def test_theme_manager_without_main(clean_app, monkeypatch):
    monkeypatch.setattr(theme, "_current", None)
    tm = theme_manager()
    assert isinstance(tm, ThemeManager) and theme_manager() is tm
    assert tm.palette() == DARK


def test_icon_is_recolored(qapp):
    img = icon("pause", "#ff0000", 16).pixmap(16, 16).toImage()
    assert any(QColor(img.pixel(x, y)).red() > 200 and QColor(img.pixel(x, y)).green() < 60
               for x in range(img.width()) for y in range(img.height()))
    img = icon("pause", "#00ff00", 16).pixmap(16, 16).toImage()
    assert not any(QColor(img.pixel(x, y)).red() > 200
                   for x in range(img.width()) for y in range(img.height()))


def test_icon_set_complete():
    names = {p.stem for p in icons.ICONS_DIR.glob("*.svg")}
    assert {"add", "magnet", "play", "pause", "trash", "search", "gear", "folder", "more", "all",
            "download", "seed", "queue", "error", "file", "chevron", "copy"} <= names


@pytest.mark.parametrize("name", sorted(p.stem for p in icons.ICONS_DIR.glob("*.svg")))
def test_every_icon_renders(qapp, name):
    img = icons.pixmap(name, "#ffffff", 24, 1.0).toImage()
    assert img.width() == 24
    assert sum(QColor.fromRgba(img.pixel(x, y)).alpha() > 0 for x in range(24) for y in range(24)) > 10


def test_pixmap_is_cached(qapp):
    assert icons.pixmap("gear", "#123456", 16, 2.0).cacheKey() == \
        icons.pixmap("gear", "#123456", 16, 2.0).cacheKey()
    assert icons.pixmap("gear", "#123456", 16, 2.0).width() == 32
