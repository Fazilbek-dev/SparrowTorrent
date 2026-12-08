from PySide6.QtCore import Qt
from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import QLabel

from torrentclient.settings import Settings
from torrentclient.ui.formatting import NBSP
from torrentclient.ui.sidebar import FilterRow, FilterSidebar
from torrentclient.ui.theme import accent_text, mix, palette_for
from torrentclient.ui.torrent_list import FILTERS
from torrentclient.i18n import forbidden


def _sidebar(qtbot) -> FilterSidebar:
    s = FilterSidebar()
    qtbot.addWidget(s)
    s.resize(220, 600)
    return s


def test_rows_in_order_with_icons(qtbot):
    s = _sidebar(qtbot)
    assert [r.key for r in s.rows()] == list(FILTERS)
    assert [r.text() for r in s.rows()] == [
        "Все", "Качаются", "Раздаются", "На паузе", "В очереди", "С ошибкой"]
    assert all(not r.icon_name == "" for r in s.rows())
    assert s.current() == "all"
    assert s.row("all").isChecked()


def test_click_changes_filter_once(qtbot):
    s = _sidebar(qtbot)
    s.show()
    spy = QSignalSpy(s.filter_changed)
    qtbot.mouseClick(s.row("paused"), Qt.MouseButton.LeftButton)
    assert s.current() == "paused"
    assert spy.count() == 1 and spy.at(0) == ["paused"]
    assert s.row("paused").isChecked() and not s.row("all").isChecked()
    # Щелчок по уже выбранному фильтру ничего не меняет.
    qtbot.mouseClick(s.row("paused"), Qt.MouseButton.LeftButton)
    assert spy.count() == 1


def test_set_current_emits(qtbot):
    s = _sidebar(qtbot)
    spy = QSignalSpy(s.filter_changed)
    s.set_current("error")
    assert s.current() == "error" and spy.count() == 1
    s.set_current("error")
    assert spy.count() == 1


def test_counts(qtbot):
    s = _sidebar(qtbot)
    counts = {"all": 6, "downloading": 2, "seeding": 1, "paused": 1, "queued": 1, "error": 1}
    s.set_counts(counts)
    assert {r.key: r.count() for r in s.rows()} == counts
    s.set_counts({"all": 0})
    assert s.row("all").count() == 0 and s.row("downloading").count() == 0


def test_icon_text_gap_is_nine_pixels(qtbot):
    s = _sidebar(qtbot)
    s.show()
    row = s.row("downloading")
    icon, text = row.icon_rect(), row.text_rect()
    assert text.left() - (icon.left() + icon.width()) == FilterRow.GAP == 9
    count = row.count_rect()
    assert count.right() < row.width() and count.left() > text.left()


def test_active_row_uses_accent_tint_and_accent_text(qtbot):
    s = _sidebar(qtbot)
    p = palette_for(Settings(), system_dark=True)
    bg, fg, icon = s.row("all").colors(p)
    assert bg == mix(p.surface2, p.accent, 0.08)
    assert fg == accent_text(p) and icon == p.accent
    bg, fg, icon = s.row("paused").colors(p)
    assert bg is None and fg == p.muted and icon == p.muted


def test_speeds(qtbot):
    s = _sidebar(qtbot)
    s.set_speeds(0, 0)
    assert s.down_label.text() == f"↓ 0{NBSP}Б/с"
    assert s.up_label.text() == f"↑ 0{NBSP}Б/с"
    assert s.down_bits.text() == "" and s.up_bits.text() == ""
    # При нуле строки «≈ … Мбит/с» нет совсем: под скоростью не остаётся пустой строки.
    assert not s.down_bits.isVisibleTo(s) and not s.up_bits.isVisibleTo(s)
    s.set_speeds(4_000_000, 400_000)
    assert s.down_label.text() == f"↓ 3,8{NBSP}МБ/с"
    assert s.down_bits.text() == f"≈{NBSP}32{NBSP}Мбит/с"
    assert s.up_label.text() == f"↑ 391{NBSP}КБ/с"
    assert s.up_bits.text() == f"≈{NBSP}3,2{NBSP}Мбит/с"
    assert s.down_bits.isVisibleTo(s) and s.up_bits.isVisibleTo(s)


def test_texts_have_no_forbidden_words(qtbot):
    s = _sidebar(qtbot)
    s.set_speeds(1000, 1000)
    texts = [r.text() for r in s.rows()] + [l.text() for l in s.findChildren(QLabel)]
    texts += [r.toolTip() for r in s.rows()]
    joined = " ".join(texts).casefold()
    assert "скорость сейчас" in joined
    assert not [w for w in forbidden() if w in joined]


def test_large_text_grows_rows(qtbot):
    s = _sidebar(qtbot)
    row = s.row("all")
    normal = row.sizeHint().height()
    font = row.font()
    font.setPixelSize(15)
    row.setFont(font)
    assert row.sizeHint().height() > normal


def test_captions_are_letter_spaced_only_in_cased_scripts(qtbot):
    """Подписи разделов — прописными с разрядкой; у иероглифов и каны прописных нет, и разрядки
    тоже (она бы разорвала слово)."""
    from PySide6.QtGui import QFont

    from torrentclient import i18n
    from torrentclient.ui.sidebar import CAPTION_SPACING

    s = _sidebar(qtbot)
    captions = (s._title, s._speed_title)

    def spacing() -> list[float]:  # Qt хранит разрядку в 1/64 px
        return [round(c.font().letterSpacing(), 1) for c in captions]

    assert all(c.font().capitalization() == QFont.Capitalization.AllUppercase for c in captions)
    assert spacing() == [CAPTION_SPACING] * 2
    try:
        for code in ("ja", "zh"):
            i18n.set_language(code)
            s.retranslate()
            assert spacing() == [0.0, 0.0], code
        i18n.set_language("de")
        s.retranslate()
        assert spacing() == [CAPTION_SPACING] * 2
    finally:
        i18n.set_language("ru")


def test_category_rows_and_signals(qtbot):
    from torrentclient.categories import Category
    sb = _sidebar(qtbot)
    sb.set_categories([Category("video", "Фильмы", "C:/f", "video"),
                       Category("other", "Разное", "C:/o", "other")])
    assert [r.text().split()[0] for r in sb.category_rows()] == ["Фильмы", "Разное", "Без"]
    seen = []
    sb.category_changed.connect(seen.append)
    sb.category_rows()[0].click()
    assert seen == ["video"]
    sb.category_rows()[2].click()
    assert seen == ["video", ""]
    states = []
    sb.filter_changed.connect(states.append)
    sb.set_current("all")
    sb._rows["downloading"].click()
    assert states[-1] == "downloading"
    sb.set_category_counts({"video": 2, "other": 0, "": 1})
    assert sb.category_rows()[0].count() == 2 and sb.category_rows()[2].count() == 1
