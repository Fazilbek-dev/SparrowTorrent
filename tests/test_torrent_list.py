import time
from dataclasses import replace

import pytest
from PySide6.QtCore import QItemSelectionModel, QRect, Qt
from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import QApplication

from torrentclient.engine import TorrentView
from torrentclient.settings import Settings
from torrentclient.ui.torrent_list import (
    FILTERS,
    STALLED_ROLE,
    VIEW_ROLE,
    CardDelegate,
    TorrentListModel,
    TorrentListView,
    TorrentProxy,
    priority_chip_colors,
    speed_text,
    state_chip_colors,
)
from torrentclient.ui.theme import contrast, palette_for
from torrentclient.ui.wording import action_label


def _view(tid: str, **kw) -> TorrentView:
    base = dict(tid=tid, name=f"torrent {tid}", total_size=1024, progress=0.5, state="downloading",
                down_rate=0, up_rate=0, seeds=1, peers=1, seeds_total=0, peers_total=0, eta=None,
                ratio=0.0, added=1_700_000_000, save_path="C:/dl", error="")
    return TorrentView(**(base | kw))


class _Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def _tids(model) -> list[str]:
    return [model.data(model.index(r, 0), VIEW_ROLE).tid for r in range(model.rowCount())]


# --- Модель ---

def test_update_emits_data_changed_only_for_changed_row(qtmodeltester):
    model = TorrentListModel()
    a, b, c = _view("a"), _view("b"), _view("c")
    model.update([a, b, c])
    spy = QSignalSpy(model.dataChanged)
    resets = QSignalSpy(model.modelReset)

    model.update([a, replace(b, progress=0.75), c])

    assert spy.count() == 1
    top_left, bottom_right = spy.at(0)[0], spy.at(0)[1]
    assert (top_left.row(), bottom_right.row()) == (1, 1)
    assert resets.count() == 0
    assert model.data(model.index(1), VIEW_ROLE).progress == 0.75
    assert model.data(model.index(1), Qt.ItemDataRole.DisplayRole) == "torrent b"

    model.update([a, replace(b, progress=0.75), c])
    assert spy.count() == 1
    qtmodeltester.check(model)


def test_remove_and_insert_keep_selection():
    model = TorrentListModel()
    model.update([_view("a"), _view("b"), _view("c")])
    selection = QItemSelectionModel(model)
    selection.select(model.index(1), QItemSelectionModel.SelectionFlag.ClearAndSelect)
    removed = QSignalSpy(model.rowsRemoved)
    inserted = QSignalSpy(model.rowsInserted)

    model.update([_view("b"), _view("c"), _view("d"), _view("e")])

    assert removed.count() == 1 and inserted.count() == 1
    assert (inserted.at(0)[1], inserted.at(0)[2]) == (2, 3)
    assert [model.tid_at(r) for r in range(model.rowCount())] == ["b", "c", "d", "e"]
    assert [i.row() for i in selection.selectedIndexes()] == [0]
    assert model.view_at(0).tid == "b"
    assert model.row_of("d") == 2
    assert model.row_of("a") is None


def test_stalled_role_after_thirty_seconds():
    clock = _Clock()
    model = TorrentListModel(clock=clock)
    model.update([_view("a", down_rate=0), _view("b", down_rate=5000)])
    idx_a, idx_b = model.index(0), model.index(1)
    clock.now += 29
    model.update([_view("a", down_rate=0), _view("b", down_rate=5000)])
    assert model.data(idx_a, STALLED_ROLE) is False
    clock.now += 2
    spy = QSignalSpy(model.dataChanged)
    model.update([_view("a", down_rate=0), _view("b", down_rate=5000)])
    assert model.data(idx_a, STALLED_ROLE) is True
    assert model.data(idx_b, STALLED_ROLE) is False
    # Вид не изменился, но строка «Ждём участников…» должна перерисоваться.
    assert spy.count() == 1 and spy.at(0)[0].row() == 0
    # Скорость появилась — счёт с нуля.
    model.update([_view("a", down_rate=10), _view("b", down_rate=5000)])
    assert model.data(idx_a, STALLED_ROLE) is False
    model.update([_view("a", down_rate=0), _view("b", down_rate=5000)])
    clock.now += 29
    assert model.data(idx_a, STALLED_ROLE) is False


def test_stalled_only_while_downloading():
    clock = _Clock()
    model = TorrentListModel(clock=clock)
    model.update([_view("a", state="paused", down_rate=0)])
    clock.now += 60
    assert model.data(model.index(0), STALLED_ROLE) is False


# --- Прокси ---

SIX = [
    _view("dl", name="Ubuntu 24.04", state="downloading"),
    _view("md", name="Debian", state="metadata"),
    _view("ck", name="Arch", state="checking"),
    _view("sd", name="Blender", state="seeding"),
    _view("ps", name="Фильм", state="paused"),
    _view("er", name="Old", state="error"),
    _view("qu", name="Сериал", state="queued"),
]


def _proxy(views) -> tuple[TorrentListModel, TorrentProxy]:
    model = TorrentListModel()
    model.update(views)
    proxy = TorrentProxy()
    proxy.setSourceModel(model)
    return model, proxy


def test_counts_filters_and_search(qtmodeltester):
    _, proxy = _proxy(SIX)
    assert set(FILTERS) == {"all", "downloading", "seeding", "paused", "queued", "error"}
    assert proxy.counts() == {"all": 7, "downloading": 3, "seeding": 1, "paused": 1,
                              "queued": 1, "error": 1}
    proxy.set_filter("downloading")
    assert sorted(_tids(proxy)) == ["ck", "dl", "md"]
    proxy.set_filter("all")
    proxy.set_search("убу")
    assert _tids(proxy) == ["dl"]
    proxy.set_search("UBU")
    assert _tids(proxy) == ["dl"]
    proxy.set_search("фил")
    assert _tids(proxy) == ["ps"]
    # Счётчики — без учёта поиска.
    assert proxy.counts()["all"] == 7
    proxy.set_search("")
    proxy.set_filter("seeding")
    assert _tids(proxy) == ["sd"]
    qtmodeltester.check(proxy)


def test_finished_torrent_waiting_in_queue_counts_as_seeding(qtmodeltester):
    # Готовый, но не раздающийся из-за очереди — «Раздаются», а не «В очереди».
    views = [_view("qd", state="queued", progress=1.0), _view("qu", state="queued"),
             _view("sd", state="seeding", progress=1.0)]
    _, proxy = _proxy(views)
    counts = proxy.counts()
    assert (counts["seeding"], counts["queued"]) == (2, 1)
    proxy.set_filter("seeding")
    assert sorted(_tids(proxy)) == ["qd", "sd"]
    proxy.set_filter("queued")
    assert _tids(proxy) == ["qu"]
    qtmodeltester.check(proxy)


def test_finished_torrent_waiting_in_queue_has_ready_chip(qtbot, monkeypatch):
    chips, tones = [], []
    chip, tone = CardDelegate._chip, CardDelegate._tone

    def record_chip(self, painter, right, cy, text, m, color, fill, border):
        chips.append((text, color, fill.name() if fill is not None else None))
        return chip(self, painter, right, cy, text, m, color, fill, border)

    def record_tone(self, p, state):
        tones.append(state)
        return tone(self, p, state)

    monkeypatch.setattr(CardDelegate, "_chip", record_chip)
    monkeypatch.setattr(CardDelegate, "_tone", record_tone)
    view, _ = _shown_view(qtbot, [_view("qd", state="queued", progress=1.0)])
    view.grab()
    from torrentclient.ui.theme import theme_manager
    text, fill = state_chip_colors(theme_manager().palette(), "seeding")
    assert chips and set(chips) == {("Готово", text, fill)}
    assert tones and set(tones) == {"seeding"}


def test_search_casefold_and_transliteration():
    _, proxy = _proxy([_view("u", name="Ubuntu 24.04"), _view("s", name="Сериал ФИЛЬМ"),
                       _view("d", name="Debian")])
    proxy.set_search("  фильм ")
    assert _tids(proxy) == ["s"]
    proxy.set_search("ubu")
    assert _tids(proxy) == ["u"]
    proxy.set_search("дебиан")
    assert _tids(proxy) == ["d"]
    proxy.set_search("xyz")
    assert _tids(proxy) == []
    # «ъ»/«ь» латиницей пусты — запрос не должен находить всё подряд.
    proxy.set_search("ъ")
    assert _tids(proxy) == []
    proxy.set_search("ьъ")
    assert _tids(proxy) == []


FOUR = [
    _view("a", name="beta", added=200, total_size=300, progress=0.2, priority="normal"),
    _view("b", name="Alpha", added=400, total_size=100, progress=0.9, priority="low"),
    _view("c", name="gamma", added=100, total_size=900, progress=0.5, priority="high"),
    _view("d", name="delta", added=300, total_size=500, progress=0.1, priority="normal"),
]


@pytest.mark.parametrize("mode, expected", [
    ("newest", ["b", "d", "a", "c"]),
    ("name", ["b", "a", "d", "c"]),
    ("size", ["c", "d", "a", "b"]),
    ("progress", ["b", "c", "a", "d"]),
    ("priority", ["c", "d", "a", "b"]),
])
def test_sort_modes(mode, expected):
    _, proxy = _proxy(FOUR)
    proxy.set_sort(mode)
    assert _tids(proxy) == expected


def test_default_sort_is_newest_and_follows_updates():
    model, proxy = _proxy(FOUR)
    assert _tids(proxy) == ["b", "d", "a", "c"]
    model.update(FOUR + [_view("e", added=999)])
    assert _tids(proxy)[0] == "e"
    proxy.set_sort("progress")
    model.update([replace(v, progress=1.0) if v.tid == "d" else v for v in FOUR])
    assert _tids(proxy)[0] == "d"


# --- Делегат и вид ---

def test_speed_text():
    v = _view("a", down_rate=4_000_000, eta=623)
    assert speed_text(v) == "↓ 3,8\u00a0МБ/с ≈\u00a032\u00a0Мбит/с · Осталось 10\u00a0мин 23\u00a0с"
    assert speed_text(_view("a", down_rate=0, eta=None)) == ""
    seed = _view("s", state="seeding", progress=1.0, up_rate=120_000, down_rate=0)
    assert speed_text(seed) == "↑ 117\u00a0КБ/с"
    assert speed_text(_view("p", state="paused", down_rate=0)) == ""


def _shown_view(qtbot, views, size=(1180, 600)) -> tuple[TorrentListView, TorrentProxy]:
    _, proxy = _proxy(views)
    view = TorrentListView()
    view.setModel(proxy)
    view.resize(*size)
    view.show()
    qtbot.addWidget(view)
    qtbot.waitExposed(view)
    return view, proxy


def test_card_heights(qtbot):
    no_access = _view("e1", state="error", error_kind="no_access", added=3)
    disk_full = _view("e2", state="error", error_kind="disk_full", added=2)
    normal = _view("n", added=1)
    view, proxy = _shown_view(qtbot, [no_access, disk_full, normal])
    heights = [view.visualRect(proxy.index(r, 0)).height() for r in range(3)]
    assert heights == [112, 88, 88]
    first, second = view.visualRect(proxy.index(0, 0)), view.visualRect(proxy.index(1, 0))
    assert second.top() - first.bottom() - 1 == 8
    # Поля от краёв вида (не только области прокрутки) — тоже 8.
    port = view.viewport().geometry()
    assert port.left() + first.left() == 8 and port.top() + first.top() == 8
    assert view.width() - (port.left() + first.right() + 1) == 8


def test_relocate_only_for_folder_errors(qtbot):
    delegate = CardDelegate()
    rect = QRect(0, 0, 1000, 112)
    assert "relocate" in delegate.button_rects(rect, _view("e", state="error",
                                                           error_kind="no_access"), False)
    assert "relocate" not in delegate.button_rects(rect, _view("e", state="error",
                                                               error_kind="disk_full"), True)
    assert "relocate" not in delegate.button_rects(rect, _view("d"), True)
    shown = delegate.button_rects(rect, _view("d"), True)
    assert {"toggle", "folder", "more"} <= set(shown)
    assert all(rect.contains(r) for r in shown.values())
    assert not {"toggle", "folder", "more"} & set(delegate.button_rects(rect, _view("d"), False))


def test_click_on_toggle_emits_and_keeps_selection(qtbot):
    view, proxy = _shown_view(qtbot, [_view("a", added=2), _view("b", added=1)])
    target = proxy.index(1, 0)
    view.selectionModel().select(target, QItemSelectionModel.SelectionFlag.ClearAndSelect)
    before = [i.row() for i in view.selectionModel().selectedRows()]
    rects = view.itemDelegate().button_rects(view.visualRect(target), target.data(VIEW_ROLE),
                                             True)
    with qtbot.waitSignal(view.toggle_requested, timeout=1000) as blocker:
        qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=rects["toggle"].center())
    assert blocker.args == ["b"]
    assert [i.row() for i in view.selectionModel().selectedRows()] == before

    # Кнопка невыделенной строки тоже срабатывает и выделение не трогает.
    other = proxy.index(0, 0)
    rects = view.itemDelegate().button_rects(view.visualRect(other), other.data(VIEW_ROLE), True)
    with qtbot.waitSignal(view.open_folder_requested, timeout=1000) as blocker:
        qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=rects["folder"].center())
    assert blocker.args == ["a"]
    assert [i.row() for i in view.selectionModel().selectedRows()] == before

    with qtbot.waitSignal(view.menu_requested, timeout=1000) as blocker:
        qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=rects["more"].center())
    assert blocker.args[0] == "a"
    assert [i.row() for i in view.selectionModel().selectedRows()] == before


def test_error_card_has_resume_button(qtbot, monkeypatch):
    # Ошибку, которую не исправить выбором папки (нет места и т. п.), можно повторить ▶.
    delegate = CardDelegate()
    rect = QRect(0, 0, 1000, 88)
    for kind in ("disk_full", "other", "no_access"):
        err = _view("e", state="error", error_kind=kind)
        assert {"toggle", "more"} <= set(delegate.button_rects(rect, err, True))
        assert "folder" not in delegate.button_rects(rect, err, True)
        assert delegate.button_tip("toggle", err) == action_label("resume")
    err = _view("e", state="error", error_kind="disk_full")
    view, proxy = _shown_view(qtbot, [err])
    idx = proxy.index(0, 0)
    rects = view.itemDelegate().button_rects(view.visualRect(idx), err, True)
    with qtbot.waitSignal(view.toggle_requested, timeout=1000) as blocker:
        qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=rects["toggle"].center())
    assert blocker.args == ["e"]
    # Рисуется ▶, как у остановленного.
    from torrentclient.ui import torrent_list
    names = []
    pixmap = torrent_list.icons.pixmap

    def record(name, *args, **kw):
        names.append(name)
        return pixmap(name, *args, **kw)

    view.selectionModel().select(idx, QItemSelectionModel.SelectionFlag.ClearAndSelect)
    monkeypatch.setattr(torrent_list.icons, "pixmap", record)
    view.grab()
    assert "play" in names and "pause" not in names


def test_click_on_card_selects_and_double_click_activates(qtbot):
    view, proxy = _shown_view(qtbot, [_view("a", added=2), _view("b", added=1)])
    center = view.visualRect(proxy.index(1, 0)).center()
    qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=center)
    assert [i.row() for i in view.selectionModel().selectedRows()] == [1]
    with qtbot.waitSignal(view.activated_tid, timeout=1000) as blocker:
        qtbot.mouseDClick(view.viewport(), Qt.MouseButton.LeftButton, pos=center)
    assert blocker.args == ["b"]


def test_relocate_click(qtbot):
    err = _view("e", state="error", error_kind="no_access", save_path="D:/Фильмы")
    view, proxy = _shown_view(qtbot, [err])
    idx = proxy.index(0, 0)
    rect = view.itemDelegate().button_rects(view.visualRect(idx), err, False)["relocate"]
    with qtbot.waitSignal(view.relocate_requested, timeout=1000) as blocker:
        qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=rect.center())
    assert blocker.args == ["e"]
    assert view.selectionModel().selectedRows() == []


def test_multiple_selection(qtbot):
    view, _ = _shown_view(qtbot, [_view("a")])
    assert view.selectionMode() == view.SelectionMode.ExtendedSelection
    assert not view.uniformItemSizes()
    assert view.hasMouseTracking()


def test_large_text_scales_cards(qtbot, clean_app):
    from torrentclient.ui.theme import ThemeManager

    tm = ThemeManager(clean_app)
    tm.apply(Settings(large_text=False))
    view, proxy = _shown_view(qtbot, [_view("a")])
    normal = view.visualRect(proxy.index(0, 0)).height()
    tm.apply(Settings(large_text=True))
    QApplication.processEvents()
    large = view.visualRect(proxy.index(0, 0)).height()
    assert normal == 88
    assert large == round(88 * 15 / 13)


def test_paints_all_states_in_both_themes(qtbot, clean_app):
    from torrentclient.ui.theme import ThemeManager

    views = [
        _view("1", state="downloading", priority="high", down_rate=4_000_000, eta=623),
        _view("2", state="queued", waiting_for="Ubuntu", priority="low"),
        _view("3", state="seeding", progress=1.0, up_rate=120_000),
        _view("4", state="paused"),
        _view("5", state="metadata", total_size=0, progress=0.0),
        _view("6", state="error", error_kind="no_access", progress=0.0),
        _view("7", state="checking"),
        _view("8", state="error", error_kind="disk_full"),
    ]
    tm = ThemeManager(clean_app)
    for theme in ("dark", "light"):
        tm.apply(Settings(theme=theme))
        view, _ = _shown_view(qtbot, views, size=(700, 900))
        image = view.grab().toImage()
        assert not image.isNull()


def test_updates_are_fast(qtbot):
    views = [_view(f"t{i}", name=f"Торрент {i}", added=i, down_rate=1000 + i, eta=60 + i,
                   total_size=10**9) for i in range(200)]
    model = TorrentListModel()
    model.update(views)
    proxy = TorrentProxy()
    proxy.setSourceModel(model)
    view = TorrentListView()
    view.setModel(proxy)
    view.resize(1180, 720)
    view.show()
    qtbot.addWidget(view)
    qtbot.waitExposed(view)
    view.selectionModel().select(proxy.index(3, 0),
                                 QItemSelectionModel.SelectionFlag.ClearAndSelect)
    start = time.perf_counter()
    for step in range(60):
        model.update([replace(v, progress=(step + 1) / 61, down_rate=v.down_rate + step)
                      for v in views])
        QApplication.processEvents()
    elapsed = time.perf_counter() - start
    assert elapsed < 3.0, elapsed
    assert len(view.selectionModel().selectedRows()) == 1


@pytest.mark.parametrize("theme", ["dark", "light"])
@pytest.mark.parametrize("accent", ["teal", "blue", "purple", "orange", "pink"])
def test_chip_texts_are_readable(theme, accent):
    p = palette_for(Settings(theme=theme, accent=accent), system_dark=True)
    for state in ("metadata", "checking", "downloading", "seeding", "paused", "queued", "error"):
        text, fill = state_chip_colors(p, state)
        assert contrast(text, fill) >= 4.5, (state, text, fill)
    for priority in ("high", "low"):
        text, _ = priority_chip_colors(p, priority)
        assert contrast(text, p.surface) >= 4.5, (priority, text)


def test_button_tips_come_from_wording():
    delegate = CardDelegate()
    assert delegate.button_tip("toggle", _view("a")) == action_label("pause")
    assert delegate.button_tip("toggle", _view("a", state="paused")) == action_label("resume")
    assert delegate.button_tip("folder", _view("a")) == action_label("folder")
    assert delegate.button_tip("more", _view("a")) == action_label("more")


def test_tall_rows_pruned_when_rows_go(qtbot):
    err = _view("e", state="error", error_kind="no_access", added=2)
    view, proxy = _shown_view(qtbot, [err, _view("n", added=1)])
    model = proxy.sourceModel()
    model.update([replace(err, progress=0.1), _view("n", added=1, progress=0.2)])
    assert view.tall_rows().get("e") is True
    model.update([_view("n", added=1, progress=0.2)])
    assert "e" not in view.tall_rows()
    # Строка, скрытая фильтром, тоже забывается.
    model.update([replace(err, progress=0.3), _view("n", added=1, progress=0.2)])
    assert view.tall_rows().get("e") is True
    proxy.set_filter("seeding")
    assert view.tall_rows() == {}


def test_click_on_quick_button_with_large_text(qtbot, clean_app):
    from torrentclient.ui.theme import ThemeManager

    tm = ThemeManager(clean_app)
    tm.apply(Settings(large_text=True))
    view, proxy = _shown_view(qtbot, [_view("a", added=2), _view("b", added=1)])
    target = proxy.index(1, 0)
    assert view.visualRect(target).height() == round(88 * 15 / 13)
    view.selectionModel().select(target, QItemSelectionModel.SelectionFlag.ClearAndSelect)
    rects = view.itemDelegate().button_rects(view.visualRect(target), target.data(VIEW_ROLE),
                                             True)
    assert rects["toggle"].width() == round(25 * 15 / 13)
    with qtbot.waitSignal(view.toggle_requested, timeout=1000) as blocker:
        qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=rects["toggle"].center())
    assert blocker.args == ["b"]
    assert [i.row() for i in view.selectionModel().selectedRows()] == [1]


def test_search_ukrainian_letters_transliterate():
    """Украинские і, ї, є, ґ тоже латиницей: «кіно» находит «Kino», «ґанок» — «Ganok»."""
    _, proxy = _proxy([_view("k", name="Kino 2020"), _view("g", name="Ganok"),
                       _view("e", name="Yevhen"), _view("y", name="Yizhak")])
    for query, tid in (("кіно", "k"), ("ґанок", "g"), ("євхен", "e"), ("їжак", "y")):
        proxy.set_search(query)
        assert _tids(proxy) == [tid]


def test_watch_button_only_when_ready(qtbot):
    delegate = CardDelegate()
    rect = QRect(0, 0, 1000, 112)
    assert "watch" in delegate.button_rects(rect, _view("w", stream="ready"), True)
    assert "watch" not in delegate.button_rects(rect, _view("w", stream="preparing"), True)
    assert "watch" not in delegate.button_rects(rect, _view("w"), True)


def test_proxy_category_filter(qtbot):
    from torrentclient.ui.torrent_list import TorrentListModel, TorrentProxy
    model = TorrentListModel()
    model.update([_view("a", category="video"), _view("b", category=None),
                  _view("c", category="video")])
    proxy = TorrentProxy()
    proxy.setSourceModel(model)
    assert proxy.rowCount() == 3
    proxy.set_category("video")
    assert proxy.rowCount() == 2
    proxy.set_category("")
    assert proxy.rowCount() == 1
    proxy.set_category(None)
    assert proxy.rowCount() == 3
    assert proxy.category_counts() == {"video": 2, "": 1}
