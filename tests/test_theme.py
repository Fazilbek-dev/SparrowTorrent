from dataclasses import replace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette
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
    accent_fill,
    accent_ink,
    accent_text,
    accent_tints,
    contrast,
    faint_text,
    on_color,
    palette_for,
    stylesheet,
    theme_manager,
)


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


def _all_palettes():
    for name in ACCENTS:
        for dark in (True, False):
            yield name, palette_for(Settings(theme="dark" if dark else "light", accent=name), dark)


def test_text_on_accent_is_readable():
    # WCAG AA: текст на заливке акцента — не ниже 4,5:1 в любом состоянии кнопки.
    for name, p in _all_palettes():
        ink = accent_ink(p)
        for state in ("normal", "hover", "pressed"):
            assert contrast(ink, accent_fill(p, state)) >= 4.5, (name, p.dark, state)
        assert accent_fill(p, "hover") != accent_fill(p, "normal") != accent_fill(p, "pressed")
    assert on_color(DARK.accent) == "#082624"  # как в макете
    assert accent_fill(DARK) == DARK.accent  # бирюзовый в тёмной теме и так читается


def test_hover_and_pressed_move_away_from_ink():
    for name, p in _all_palettes():
        ink = accent_ink(p)
        normal, hover, pressed = (contrast(ink, accent_fill(p, s)) for s in ("normal", "hover", "pressed"))
        assert normal <= hover <= pressed, (name, p.dark)


def test_accent_as_text_is_readable():
    for name, p in _all_palettes():
        color = accent_text(p)
        for bg in (p.bg, p.surface, p.surface2, p.surface3):
            assert contrast(color, bg) >= 4.5, (name, p.dark, bg)


def test_text_contrast_aa():
    """WCAG AA (4,5:1 для обычного текста) в обеих темах: основной, приглушённый и самый бледный
    читаемый текст на фоне и поверхностях; акцентный текст — ещё и на акцентных подложках
    (8 % — выбранный фильтр и раздел настроек, 16 % — нажатая кнопка-переключатель)."""
    for name, p in _all_palettes():
        surfaces = {"bg": p.bg, "surface": p.surface, "surface2": p.surface2}
        colors = {"text": p.text, "muted": p.muted, "faint_text": faint_text(p)}
        for fg_name, fg in colors.items():
            for bg_name, bg in surfaces.items():
                assert contrast(fg, bg) >= 4.5, (name, p.dark, fg_name, bg_name)
        tints = {f"{b}+{t:.3f}": theme.mix(c, p.accent, t)
                 for b, c in surfaces.items() for t in (theme.NAV_TINT, 0.08, 0.16)}
        assert set(tints.values()) <= set(accent_tints(p))
        for bg_name, bg in {**surfaces, "surface3": p.surface3, **tints}.items():
            assert contrast(accent_text(p), bg) >= 4.5, (name, p.dark, bg_name)
    # Бледный цвет макета сам до AA не дотягивает — читаемый текст рисуется faint_text.
    assert contrast(LIGHT.faint, LIGHT.surface) < 4.5
    assert faint_text(DARK) != DARK.faint and faint_text(LIGHT) != LIGHT.faint


def test_readable_faint_is_used_for_text():
    for p in (DARK, LIGHT):
        qss = stylesheet(p, large_text=False)
        assert f'QLabel[role="caption"] {{ color: {faint_text(p)};' in qss
        # Недоступные элементы остаются бледным цветом макета.
        assert f"QWidget:disabled {{ color: {p.faint}; }}" in qss
        pal = theme.qpalette(p)
        assert pal.color(QPalette.ColorRole.PlaceholderText).name() == faint_text(p)
        # Нажатая кнопка-переключатель — 16 % акцента, под неё рассчитан accent_text.
        assert f"QPushButton:checked {{ background: {theme.rgba(p.accent, 0.16)};" in qss


def test_stylesheet_uses_readable_accent_colors():
    p = palette_for(Settings(theme="light", accent="orange"), system_dark=False)
    qss = stylesheet(p, large_text=False)
    assert f"color: {accent_ink(p)}" in qss and accent_fill(p) in qss
    assert f"color: {accent_text(p)}" in qss
    # Выбранный фильтр боковой панели — 8 % акцента, как #2fb8b014 в макете.
    assert f"QToolButton:checked {{ background: {theme.rgba(p.accent, 0.08)};" in qss
    pal = theme.qpalette(p)
    assert contrast(pal.color(QPalette.ColorRole.HighlightedText).name(),
                    pal.color(QPalette.ColorRole.Highlight).name()) >= 4.5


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


def test_apply_changes_stylesheet_and_follows_system(clean_app, monkeypatch):
    tm = ThemeManager(clean_app)
    tm.apply(Settings(theme="dark"))
    assert "#101416" in clean_app.styleSheet()
    sheet = clean_app.styleSheet()
    clean_app.setStyleSheet("")  # иначе style() — обёртка QSS без имени
    assert clean_app.style().name().lower() == "fusion"
    clean_app.setStyleSheet(sheet)
    assert clean_app.palette().color(QPalette.ColorRole.Window) == QColor(DARK.surface)
    # Системная схема подменяется на уровне чтения (не зависит от платформы Qt); смену
    # системной темы изображаем сигналом colorSchemeChanged.
    system = {"dark": False}
    monkeypatch.setattr(tm, "_system_dark", lambda: system["dark"])
    hints = clean_app.styleHints()
    tm.apply(Settings(theme="system"))  # читает текущую системную схему (светлую)
    assert tm.palette().bg == "#eef2f3"
    assert "#eef2f3" in clean_app.styleSheet()
    system["dark"] = True
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Dark)  # система сменила схему
    assert tm.palette().bg == "#101416"
    assert "#101416" in clean_app.styleSheet()
    system["dark"] = False
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Light)
    assert tm.palette().bg == "#eef2f3"


def test_follows_real_system_color_scheme(clean_app):
    if QGuiApplication.platformName() == "offscreen":
        pytest.skip("платформа offscreen игнорирует QStyleHints.setColorScheme")
    tm = ThemeManager(clean_app)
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


def test_gear_icon_is_symmetric(qapp):
    """Шестерёнка симметрична: отступы до зубцов слева и справа, сверху и снизу одинаковые
    (раньше зубцы были на 0,7 выше оси, и значок выглядел кривым)."""
    size = 96
    img = icons.pixmap("gear", "#ffffff", size, 1.0).toImage()
    ink = [(x, y) for x in range(size) for y in range(size)
           if QColor.fromRgba(img.pixel(x, y)).alpha() > 128]
    xs, ys = [x for x, _ in ink], [y for _, y in ink]
    assert abs(min(xs) - (size - 1 - max(xs))) <= 1
    assert abs(min(ys) - (size - 1 - max(ys))) <= 1


def test_pixmap_is_cached(qapp):
    assert icons.pixmap("gear", "#123456", 16, 2.0).cacheKey() == \
        icons.pixmap("gear", "#123456", 16, 2.0).cacheKey()
    assert icons.pixmap("gear", "#123456", 16, 2.0).width() == 32


def test_new_manager_replaces_previous(clean_app):
    first = ThemeManager(clean_app)
    first.apply(Settings())
    second = ThemeManager(clean_app)
    assert theme_manager() is second
    assert first._disposed and not first._applied
    first.dispose()  # повторно — без ошибок


def test_assets_fall_back_when_temp_is_unwritable(tmp_path, monkeypatch):
    blocker = tmp_path / "not-a-dir"
    blocker.write_text("x")
    monkeypatch.setattr(theme.tempfile, "gettempdir", lambda: str(blocker))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    qss = stylesheet(LIGHT, large_text=False)
    assert (tmp_path / "local" / "SparrowTorrent" / "theme").is_dir()
    assert (tmp_path / "local" / "SparrowTorrent" / "theme").as_posix() in qss


def test_assets_skipped_when_nowhere_writable(tmp_path, monkeypatch):
    blocker = tmp_path / "not-a-dir"
    blocker.write_text("x")
    monkeypatch.setattr(theme.tempfile, "gettempdir", lambda: str(blocker))
    monkeypatch.setenv("LOCALAPPDATA", str(blocker))
    qss = stylesheet(DARK, large_text=False)  # без исключения
    assert 'url("")' not in qss and "url(" not in qss
    assert "QComboBox::drop-down" in qss
