import _winapi
import gc
import importlib.util
import os
import shutil
import time

import libtorrent as lt
import pytest
from PySide6.QtWidgets import QWidget

from conftest import make_payload, wait_until
from torrentclient import i18n
from torrentclient.engine import TorrentRemoved
from torrentclient.ui import remove_flow
from torrentclient.ui.remove_flow import RemoveFlow

FIRST_TEXT = "Удалить 1 торрент из списка?"
CHECKBOX = "Удалить скачанные файлы (в Корзину)"
NO_BIN_TEXT = "На этом диске нет Корзины, файлы будут удалены навсегда. Удалить?"
DELETE_FOREVER = "Удалить навсегда"


class Asker:
    """Stands in for the confirmation dialog: returns the queued answers in order."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = []

    def __call__(self, text, details="", checkbox=None, safe_default=False, confirm=None):
        self.calls.append({"text": text, "details": details, "checkbox": checkbox,
                           "safe_default": safe_default, "confirm": confirm})
        return self.answers.pop(0)


class Fake:
    """Records calls; raises the queued exceptions in order (None = succeed)."""

    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = []
        self.times = []

    def __call__(self, paths):
        self.calls.append(list(paths))
        self.times.append(time.monotonic())
        outcome = self.outcomes.pop(0) if self.outcomes else None
        if outcome is not None:
            raise outcome


def _make_dir_link(target, link):
    """A directory symlink, or a junction when symlinks need privileges."""
    try:
        os.symlink(target, link, target_is_directory=True)
    except OSError:
        _winapi.CreateJunction(str(target), str(link))


class Warnings(list):
    """Stands in for the warning box: records the texts."""

    def __call__(self, text):
        self.append(text)


@pytest.fixture
def parent(qtbot):
    w = QWidget()
    qtbot.addWidget(w)
    return w


@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def seeded(engine, payload):
    """A torrent whose files are already on disk (save path = the payload's parent)."""
    tid = engine.add_torrent_file(payload.torrent, str(payload.parent))
    return tid, payload.parent / "Сериал S01"


def _flow(engine, parent, ask, warn=None, recycle=None, nuke=None, bin_=True):
    return RemoveFlow(engine, parent, ask=ask, warn=Warnings() if warn is None else warn,
                      has_recycle_bin=lambda p: bin_,
                      move_to_recycle_bin=recycle or Fake(),
                      delete_permanently=nuke or Fake())


def _deliver_removed(engine, flow, tid):
    events = []
    wait_until(lambda: TorrentRemoved(tid) in events, engine, events=events)
    for ev in events:
        flow.on_event(ev)


def test_remove_cancelled_keeps_torrent(parent, engine, seeded):
    tid, folder = seeded
    recycle = Fake()
    flow = _flow(engine, parent, Asker((False, True)), recycle=recycle)
    flow.start([tid])
    assert [v.tid for v in engine.torrents()] == [tid]
    assert recycle.calls == []


def test_remove_without_files_keeps_disk(parent, engine, seeded):
    tid, folder = seeded
    ask, recycle, nuke = Asker((True, False)), Fake(), Fake()
    # No Recycle Bin either: without the checkbox there is no second question.
    flow = _flow(engine, parent, ask, recycle=recycle, nuke=nuke, bin_=False)
    flow.start([tid])

    assert ask.calls == [{"text": FIRST_TEXT, "details": "", "checkbox": CHECKBOX,
                          "safe_default": False, "confirm": None}]
    assert engine.torrents() == []
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [] and nuke.calls == []
    assert folder.is_dir()


def test_remove_question_counts_torrents(parent, engine, tmp_path):
    tids = [engine.add_torrent_file(make_payload(tmp_path / str(i), f"T{i}").torrent,
                                    str(tmp_path / "dl"), start=False) for i in range(2)]
    ask = Asker((False, False))
    _flow(engine, parent, ask).start(tids)
    assert ask.calls[0]["text"] == "Удалить 2 торрента из списка?"


def test_remove_with_files_waits_for_event_then_recycles(parent, engine, seeded):
    tid, folder = seeded
    recycle, warn = Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle)
    flow.start([tid])
    assert engine.torrents() == []
    assert recycle.calls == []  # not before TorrentRemoved

    events = []
    wait_until(lambda: TorrentRemoved(tid) in events, engine, events=events)
    assert recycle.calls == []
    for ev in events:
        flow.on_event(ev)
    assert recycle.calls == [[str(folder)]]
    # A repeated or unrelated event does nothing more.
    flow.on_event(TorrentRemoved(tid))
    flow.on_event(TorrentRemoved("0" * 40))
    assert recycle.calls == [[str(folder)]]
    assert warn == []


def test_part_file_is_recycled_with_the_torrent(parent, engine, seeded):
    tid, folder = seeded
    parts = folder.parent / f".{tid}.parts"  # части невыбранных файлов (см. Engine.remove)
    parts.write_bytes(b"p")
    recycle, warn = Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [[str(folder), str(parts)]]
    assert warn == []


def test_recycle_permission_error_retried_once_after_a_second(qtbot, parent, engine, seeded):
    tid, folder = seeded
    recycle, warn = Fake(PermissionError("busy"), None), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert len(recycle.calls) == 1
    qtbot.waitUntil(lambda: len(recycle.calls) == 2, timeout=3000)
    assert recycle.times[1] - recycle.times[0] >= 0.9
    assert recycle.calls[1] == [str(folder)]
    assert warn == []


@pytest.mark.parametrize("how", ["file", "magnet"])
def test_torrent_readded_before_retry_keeps_its_files(qtbot, parent, engine, seeded, payload,
                                                      how):
    tid, folder = seeded
    recycle, warn = Fake(PermissionError("busy"), None), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert len(recycle.calls) == 1
    # Within the retry window the same torrent is added again: its files are its own now.
    # (A magnet without metadata has no file list, so only this check protects them.)
    if how == "file":
        assert engine.add_torrent_file(payload.torrent, str(payload.parent)) == tid
    else:
        assert engine.add_magnet(f"magnet:?xt=urn:btih:{tid}", str(payload.parent)) == tid
    qtbot.wait(1300)
    assert len(recycle.calls) == 1
    assert folder.is_dir() and warn == []


def test_recycle_failing_twice_warns_with_paths(qtbot, parent, engine, seeded):
    tid, folder = seeded
    recycle = Fake(PermissionError("busy"), PermissionError("busy"))
    nuke, warn = Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle, nuke=nuke)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    qtbot.waitUntil(lambda: len(warn) == 1, timeout=3000)
    assert str(folder) in warn[0]
    qtbot.wait(1300)
    assert len(recycle.calls) == 2  # exactly one retry
    assert nuke.calls == []  # never falls back to permanent deletion
    assert folder.is_dir()


def test_recycle_other_error_warns_at_once_without_retry(qtbot, parent, engine, seeded):
    tid, folder = seeded
    recycle, nuke, warn = Fake(OSError("Перемещение в Корзину прервано")), Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle, nuke=nuke)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert len(warn) == 1
    assert str(folder) in warn[0]
    qtbot.wait(1300)
    assert len(recycle.calls) == 1
    assert nuke.calls == []
    assert folder.is_dir()


def test_remove_with_files_when_nothing_on_disk_is_quiet(parent, engine, payload, tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "empty"), start=False)
    recycle, warn = Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [] and warn == []


@pytest.mark.parametrize("confirm", [False, True])
def test_remove_on_drive_without_recycle_bin_needs_second_confirmation(parent, engine, seeded,
                                                                      confirm):
    tid, folder = seeded
    ask, recycle, warn = Asker((True, True), (confirm, False)), Fake(), Warnings()
    # The real permanent deletion: the folder is in tmp_path.
    flow = RemoveFlow(engine, parent, ask=ask, warn=warn, has_recycle_bin=lambda p: False,
                      move_to_recycle_bin=recycle)
    flow.start([tid])

    assert len(ask.calls) == 2
    second = ask.calls[1]
    assert second["text"] == NO_BIN_TEXT
    assert second["checkbox"] is None
    assert second["safe_default"] is True  # «Отмена» is the default button
    assert second["confirm"] == DELETE_FOREVER  # the button says the deletion is for good
    assert engine.torrents() == []  # removed from the list either way
    assert folder.is_dir()  # nothing deleted before TorrentRemoved

    _deliver_removed(engine, flow, tid)
    assert recycle.calls == []
    assert folder.exists() is not confirm
    assert warn == []


def test_delete_permanently_removes_files_and_folders(tmp_path):
    folder = tmp_path / "папка"
    (folder / "sub").mkdir(parents=True)
    (folder / "sub" / "a.bin").write_bytes(b"a")
    single = tmp_path / "один.bin"
    single.write_bytes(b"b")
    remove_flow.delete_permanently([str(folder), str(single)])
    assert not folder.exists() and not single.exists()


def test_delete_permanently_removes_a_link_not_its_target(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "keep.bin").write_bytes(b"k")
    link = tmp_path / "link"
    _make_dir_link(target, link)
    remove_flow.delete_permanently([str(link)])
    assert not os.path.lexists(link)
    assert (target / "keep.bin").exists()


@pytest.mark.parametrize("layout", ["same_folder", "nested_save_path"])
def test_files_used_by_another_torrent_are_kept(parent, engine, seeded, tmp_path, layout):
    tid, folder = seeded
    other = make_payload(tmp_path / "other", "Сериал S01" if layout == "same_folder" else "B")
    save = folder.parent if layout == "same_folder" else folder / "extras"
    other_tid = engine.add_torrent_file(other.torrent, str(save), start=False)
    recycle, nuke, warn = Fake(), Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle, nuke=nuke)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [] and nuke.calls == []
    assert len(warn) == 1 and str(folder) in warn[0]
    assert [v.tid for v in engine.torrents()] == [other_tid]


def test_removed_event_during_second_question_waits_for_the_answer(parent, engine, seeded):
    tid, folder = seeded
    nuke = Fake()
    flow = None

    def ask(text, details="", checkbox=None, safe_default=False, confirm=None):
        if checkbox is not None:
            return True, True
        # The poll timer keeps running while the modal question is open.
        flow.on_event(TorrentRemoved(tid))
        assert nuke.calls == []
        return True, False

    flow = _flow(engine, parent, ask, nuke=nuke, bin_=False)
    flow.start([tid])
    assert nuke.calls == [[str(folder)]]


def test_question_box_texts_buttons_and_checkbox(parent):
    box, yes = remove_flow.question_box(parent, FIRST_TEXT, checkbox=CHECKBOX)
    gc.collect()  # the checkbox must outlive its Python wrapper
    assert box.text() == FIRST_TEXT
    assert box.checkBox().text() == CHECKBOX
    assert not box.checkBox().isChecked()  # off by default
    assert box.defaultButton() is yes and yes.text() == "Удалить"

    box, yes = remove_flow.question_box(parent, NO_BIN_TEXT, details=r"E:\Загрузки",
                                        safe_default=True, confirm=DELETE_FOREVER)
    assert box.checkBox() is None
    assert box.informativeText() == r"E:\Загрузки"
    assert box.defaultButton().text() == "Отмена"
    assert yes.text() == DELETE_FOREVER


@pytest.mark.parametrize("code", [c for c in i18n.LANGUAGES
                                  if importlib.util.find_spec(f"{i18n.__name__}.{c}")])
def test_no_bin_question_button_says_delete_permanently(code, parent, engine, seeded):
    """Вопрос о безвозвратном удалении (диск без Корзины): на кнопке на любом языке —
    «Удалить навсегда», а не «Удалить» из списка."""
    tid, folder = seeded
    texts = []

    def ask(text, details="", checkbox=None, safe_default=False, confirm=None):
        box, yes = remove_flow.question_box(parent, text, details, checkbox, safe_default,
                                            confirm)
        texts.append(yes.text())
        return checkbox is not None, checkbox is not None  # first: yes + files; second: no

    # The real permanent deletion: declining must keep the folder even after TorrentRemoved.
    flow = RemoveFlow(engine, parent, ask=ask, warn=Warnings(), has_recycle_bin=lambda p: False,
                      move_to_recycle_bin=Fake())
    i18n.set_language(code)
    try:
        flow.start([tid])
        assert texts == [i18n.t("remove.button"), i18n.t("remove.delete_permanently")]
        assert texts[1] != texts[0]
    finally:
        i18n.set_language("ru")
    if code == "en":
        assert texts[1] == "Delete permanently"
    if code == "ru":
        assert texts[1] == DELETE_FOREVER
    _deliver_removed(engine, flow, tid)
    assert folder.is_dir()  # «Отмена» on the second question: nothing deleted


def test_default_ask_returns_button_and_checkbox(qtbot, parent):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QMessageBox

    def answer():
        box = QApplication.activeModalWidget()
        assert isinstance(box, QMessageBox)
        box.checkBox().setChecked(True)
        next(b for b in box.buttons() if b.text() == "Удалить").click()

    QTimer.singleShot(50, answer)
    assert remove_flow._dialog_ask(parent)(FIRST_TEXT, checkbox=CHECKBOX) == (True, True)

    QTimer.singleShot(50, lambda: QApplication.activeModalWidget().reject())
    assert remove_flow._dialog_ask(parent)(NO_BIN_TEXT, safe_default=True) == (False, False)


def test_default_warn_does_not_block(qtbot, parent):
    from PySide6.QtWidgets import QMessageBox
    remove_flow._dialog_warn(parent)("Не удалось переместить в Корзину")
    [box] = parent.findChildren(QMessageBox)
    assert box.isVisible() and box.text() == "Не удалось переместить в Корзину"
    box.close()


# --- Only the torrent's own files are deleted (review fix) ---


def make_nested_payload(root, name="Альбом"):
    """`root/src/<name>/CD1/a.bin`, `CD2/sub/b.bin` and `root/<name>.torrent`."""
    folder = root / "src" / name
    (folder / "CD1").mkdir(parents=True)
    (folder / "CD2" / "sub").mkdir(parents=True)
    (folder / "CD1" / "a.bin").write_bytes(os.urandom(64 * 1024))
    (folder / "CD2" / "sub" / "b.bin").write_bytes(os.urandom(32 * 1024))
    ct = lt.create_torrent(lt.list_files(str(folder)))
    lt.set_piece_hashes(ct, str(folder.parent))
    torrent = root / f"{name}.torrent"
    torrent.write_bytes(lt.bencode(ct.generate()))
    return str(torrent), folder


def _removing_fake(*outcomes):
    """A recycle/delete fake that really removes the given files (to see folder cleanup)."""
    fake = Fake(*outcomes)
    record = fake.__call__

    def call(paths):
        record(paths)
        for p in paths:
            os.remove(p)
    return call, fake


def test_folder_with_foreign_file_recycles_only_torrent_files(parent, engine, seeded):
    tid, folder = seeded
    foreign = folder / "мои заметки.txt"
    foreign.write_text("не из торрента", encoding="utf-8")
    recycle, warn = Fake(), Warnings()
    flow = _flow(engine, parent, Asker((True, True)), warn=warn, recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [[str(folder / "серия 1.bin"), str(folder / "серия 2.bin")]]
    assert foreign.exists() and folder.is_dir()
    assert warn == []


def test_folder_with_only_torrent_files_recycled_as_a_unit(parent, engine, seeded):
    tid, folder = seeded
    (folder / "пустая").mkdir()  # empty folders do not count as foreign content
    recycle = Fake()
    flow = _flow(engine, parent, Asker((True, True)), recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [[str(folder)]]


def test_no_recycle_bin_deletes_only_torrent_files_and_says_so(parent, engine, seeded):
    tid, folder = seeded
    foreign = folder / "чужой.bin"
    foreign.write_bytes(b"x")
    ask, recycle, warn = Asker((True, True), (True, False)), Fake(), Warnings()
    flow = RemoveFlow(engine, parent, ask=ask, warn=warn, has_recycle_bin=lambda p: False,
                      move_to_recycle_bin=recycle)  # the real delete_permanently
    flow.start([tid])
    details = ask.calls[1]["details"]
    assert str(folder) in details and "2 файла торрента" in details
    _deliver_removed(engine, flow, tid)
    assert foreign.exists() and folder.is_dir()
    assert not (folder / "серия 1.bin").exists() and not (folder / "серия 2.bin").exists()
    assert recycle.calls == [] and warn == []


def test_no_recycle_bin_whole_folder_is_named_as_a_folder(parent, engine, seeded):
    tid, folder = seeded
    ask = Asker((True, True), (False, False))
    _flow(engine, parent, ask, bin_=False).start([tid])
    assert ask.calls[1]["details"] == str(folder)


def test_nested_folders_emptied_by_deletion_are_removed(parent, engine, tmp_path):
    torrent, folder = make_nested_payload(tmp_path)
    tid = engine.add_torrent_file(torrent, str(folder.parent))
    foreign = folder / "CD1" / "чужой.txt"
    foreign.write_text("x", encoding="utf-8")
    unrelated_empty = folder / "пустая чужая"
    unrelated_empty.mkdir()
    recycle, fake = _removing_fake()
    flow = _flow(engine, parent, Asker((True, True)), recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert fake.calls == [[str(folder / "CD1" / "a.bin"), str(folder / "CD2" / "sub" / "b.bin")]]
    assert not (folder / "CD2").exists()  # sub, then CD2 became empty
    assert foreign.exists() and (folder / "CD1").is_dir() and folder.is_dir()
    assert unrelated_empty.is_dir()  # not the torrent's folder: left alone


def test_torrent_files_behind_a_link_are_not_deleted(parent, engine, tmp_path):
    torrent, folder = make_nested_payload(tmp_path)
    tid = engine.add_torrent_file(torrent, str(folder.parent), start=False)
    (folder / "CD1" / "чужой.txt").write_text("x", encoding="utf-8")
    recycle, fake = _removing_fake()
    flow = _flow(engine, parent, Asker((True, True)), recycle=recycle)
    flow.start([tid])
    # Before deletion, CD2 is swapped for a link to another folder with a same-named file.
    elsewhere = tmp_path / "elsewhere"
    (elsewhere / "sub").mkdir(parents=True)
    (elsewhere / "sub" / "b.bin").write_bytes(b"keep")
    shutil.rmtree(folder / "CD2")
    _make_dir_link(elsewhere, folder / "CD2")
    _deliver_removed(engine, flow, tid)
    assert fake.calls == [[str(folder / "CD1" / "a.bin")]]
    assert (elsewhere / "sub" / "b.bin").read_bytes() == b"keep"


def _foreign_folder_at_torrent_file(tmp_path):
    """A nested torrent whose file CD1/a.bin is, on disk, the user's own folder."""
    torrent, folder = make_nested_payload(tmp_path)
    a = folder / "CD1" / "a.bin"
    a.unlink()
    a.mkdir()
    (a / "моё.txt").write_text("не из торрента", encoding="utf-8")
    return torrent, folder, a


def test_foreign_folder_at_a_torrent_file_path_is_not_recycled(parent, engine, tmp_path):
    torrent, folder, a = _foreign_folder_at_torrent_file(tmp_path)
    tid = engine.add_torrent_file(torrent, str(folder.parent), start=False)
    recycle, fake = _removing_fake()
    flow = _flow(engine, parent, Asker((True, True)), recycle=recycle)
    flow.start([tid])
    _deliver_removed(engine, flow, tid)
    assert fake.calls == [[str(folder / "CD2" / "sub" / "b.bin")]]
    assert (a / "моё.txt").exists()


def test_foreign_folder_at_a_torrent_file_path_survives_permanent_branch(parent, engine,
                                                                         tmp_path):
    torrent, folder, a = _foreign_folder_at_torrent_file(tmp_path)
    tid = engine.add_torrent_file(torrent, str(folder.parent), start=False)
    ask = Asker((True, True), (True, False))
    flow = RemoveFlow(engine, parent, ask=ask, warn=Warnings(), has_recycle_bin=lambda p: False,
                      move_to_recycle_bin=Fake())  # the real delete_permanently
    flow.start([tid])
    assert "1 файл торрента" in ask.calls[1]["details"]
    _deliver_removed(engine, flow, tid)
    assert (a / "моё.txt").exists()
    assert not (folder / "CD2" / "sub" / "b.bin").exists()


def test_question_box_cancel_left_delete_right(qtbot, parent, clean_app):
    # Порядок кнопок программы (как в макете): «Отмена» слева, действие справа.
    from torrentclient.settings import Settings
    from torrentclient.ui.theme import ThemeManager

    ThemeManager(clean_app).apply(Settings())
    for safe in (False, True):
        box, yes = remove_flow.question_box(parent, FIRST_TEXT, safe_default=safe)
        box.show()
        qtbot.waitExposed(box)
        no = next(b for b in box.buttons() if b.text() == "Отмена")
        assert no.x() < yes.x()
        box.close()


def _own_share(engine, tmp_path):
    from torrentclient.engine import make_share_torrent
    folder = tmp_path / "mine" / "Семья 2026"
    folder.mkdir(parents=True)
    (folder / "фото.jpg").write_bytes(b"x" * 50000)
    tid = engine.add_share(make_share_torrent(str(folder)), str(folder.parent))
    return tid, folder


def test_own_share_removal_never_offers_files(parent, engine, tmp_path):
    tid, folder = _own_share(engine, tmp_path)
    ask, recycle = Asker((True, True)), Fake()
    flow = _flow(engine, parent, ask, recycle=recycle)
    flow.start([tid])
    assert ask.calls[0]["checkbox"] is None
    assert engine.torrents() == []
    _deliver_removed(engine, flow, tid)
    assert recycle.calls == [] and (folder / "фото.jpg").is_file()


def test_mixed_removal_keeps_own_share_files(parent, engine, seeded, tmp_path):
    tid, folder = seeded
    own, own_folder = _own_share(engine, tmp_path)
    recycle = Fake()
    flow = _flow(engine, parent, Asker((True, True)), recycle=recycle)
    flow.start([tid, own])
    events = []
    wait_until(lambda: TorrentRemoved(tid) in events and TorrentRemoved(own) in events,
               engine, events=events)
    for ev in events:
        flow.on_event(ev)
    recycled = [p for call in recycle.calls for p in call]
    assert recycled and all("mine" not in p for p in recycled)
    assert (own_folder / "фото.jpg").is_file()
