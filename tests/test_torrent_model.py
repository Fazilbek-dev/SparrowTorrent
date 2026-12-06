from dataclasses import replace

from PySide6.QtCore import Qt

from torrentclient.engine import TorrentView
from torrentclient.ui.torrent_model import COLUMNS, SORT_ROLE, STATE_TEXT, TorrentTableModel


def _view(tid: str, **kw) -> TorrentView:
    base = dict(tid=tid, name=f"torrent {tid}", total_size=1024, progress=0.5, state="downloading",
                down_rate=0, up_rate=0, seeds=0, peers=0, seeds_total=0, peers_total=0, eta=None,
                ratio=0.0, added=1_700_000_000, save_path="C:/dl", error="")
    return TorrentView(**(base | kw))


class _Recorder:
    def __init__(self, model):
        self.calls: list[tuple] = []
        model.dataChanged.connect(lambda tl, br, roles=(): self.calls.append(("changed", tl.row(), br.row())))
        model.modelReset.connect(lambda: self.calls.append(("reset",)))
        model.rowsInserted.connect(lambda p, first, last: self.calls.append(("inserted", first, last)))
        model.rowsRemoved.connect(lambda p, first, last: self.calls.append(("removed", first, last)))


def test_model_update_preserves_rows_and_emits_data_changed(qtmodeltester):
    model = TorrentTableModel()
    a, b, c = _view("a"), _view("b"), _view("c")
    model.update([a, b, c])
    assert model.rowCount() == 3
    rec = _Recorder(model)

    # b changes, c disappears, d appears.
    model.update([a, replace(b, progress=0.75), _view("d")])

    assert ("reset",) not in rec.calls
    assert ("removed", 2, 2) in rec.calls
    assert ("changed", 1, 1) in rec.calls
    assert ("inserted", 2, 2) in rec.calls
    # Unchanged rows are not reported.
    assert not any(call[0] == "changed" and call[1] <= 0 <= call[2] for call in rec.calls)
    assert [model.tid_at(r) for r in range(model.rowCount())] == ["a", "b", "d"]
    assert model.data(model.index(1, 2), SORT_ROLE) == 0.75

    rec.calls.clear()
    model.update([a, replace(b, progress=0.75), _view("d")])
    assert rec.calls == []
    qtmodeltester.check(model)


def test_model_display_values():
    model = TorrentTableModel()
    model.update([_view("a", total_size=6_549_825_126, state="downloading", progress=0.649,
                       seeds=41, seeds_total=120, peers=12, peers_total=30)])

    def text(col):
        return model.data(model.index(0, col), Qt.ItemDataRole.DisplayRole)

    headers = [model.headerData(i, Qt.Orientation.Horizontal) for i in range(model.columnCount())]
    assert headers == ["Имя", "Размер", "Готово", "Состояние", "↓", "↑", "Сиды/Пиры", "Осталось",
                       "Рейтинг", "Добавлен"]
    assert headers == COLUMNS
    assert text(0) == "torrent a"
    assert text(1) == "6.1 ГБ"
    assert text(2) == "64%"
    assert text(3) == "Загрузка"
    assert text(6) == "41 (120)/12 (30)"
    assert text(7) == "—"
    size_sort = model.data(model.index(0, 1), SORT_ROLE)
    assert isinstance(size_sort, int) and size_sort == 6_549_825_126
    assert set(STATE_TEXT) == {"metadata", "checking", "downloading", "seeding", "paused", "queued",
                               "error"}


def test_model_progress_never_rounds_up_to_complete():
    model = TorrentTableModel()
    model.update([_view("a", progress=0.999), _view("b", progress=1.0)])
    assert model.data(model.index(0, 2)) == "99%"
    assert model.data(model.index(1, 2)) == "100%"
