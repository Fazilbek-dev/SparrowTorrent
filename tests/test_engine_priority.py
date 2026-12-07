"""Приоритет торрента: порядок очереди, «Скачивать первым», текст ожидания, хранение в meta.json."""

import json
import time

import pytest
from conftest import make_payload, wait_until

from torrentclient.settings import Settings

# Без этих переопределений торренты без участников не занимают места в очереди.
QUEUE = {"dont_count_slow_torrents": False, "auto_manage_startup": 0}


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _state(e, tid):
    return _view(e, tid).state


def _engine(make_engine, slots=1, name="data"):
    return make_engine(name, settings=Settings(max_active_downloads=slots), **QUEUE)


def _payloads(tmp_path, *names):
    return [make_payload(tmp_path / n, name=n) for n in names]


def _hold(e, seconds=2.0):
    """poll() в течение `seconds`: даёт очереди сессии время что-нибудь (не) сделать."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        e.poll()
        time.sleep(0.1)


@pytest.fixture
def three(make_engine, tmp_path):
    e = _engine(make_engine)
    dl = str(tmp_path / "dl")
    t1, t2, t3 = (e.add_torrent_file(p.torrent, dl) for p in _payloads(tmp_path, "T1", "T2", "T3"))
    # Добавленный при занятом месте торренты сначала запускаются, очередь ставит их на место позже.
    wait_until(lambda: _state(e, t1) == "downloading"
               and _state(e, t2) == "queued" and _state(e, t3) == "queued", e)
    return e, t1, t2, t3


def test_high_takes_slot_and_lowest_waits(three):
    e, t1, t2, t3 = three  # t1 качается, t2 и t3 в очереди
    wait_until(lambda: _state(e, t1) == "downloading", e)
    e.set_priority([t3], "high")
    wait_until(lambda: _state(e, t3) == "downloading" and _state(e, t1) == "queued", e, timeout=10)
    assert _view(e, t1).waiting_for == "T3" and _view(e, t3).priority == "high"
    assert _state(e, t2) == "queued" and _view(e, t2).waiting_for == ""
    assert _view(e, t3).waiting_for == ""


def test_waiting_for_cleared_when_downloading_again_or_paused(three):
    e, t1, t2, t3 = three
    wait_until(lambda: _state(e, t1) == "downloading", e)
    e.set_priority([t3], "high")
    wait_until(lambda: _view(e, t1).waiting_for == "T3", e, timeout=10)
    e.set_priority([t3], "low")
    wait_until(lambda: _state(e, t1) == "downloading", e, timeout=10)
    assert _view(e, t1).waiting_for == ""

    e.move_to_top([t2])
    wait_until(lambda: _view(e, t1).waiting_for == "T2", e, timeout=10)
    e.pause([t1])
    assert _view(e, t1).waiting_for == ""
    _hold(e, 1)
    assert _state(e, t1) == "paused" and _view(e, t1).waiting_for == ""


def test_move_to_top_sets_high_and_goes_first(three):
    e, t1, t2, t3 = three
    wait_until(lambda: _state(e, t1) == "downloading", e)
    e.set_priority([t2], "high")
    wait_until(lambda: _state(e, t2) == "downloading", e, timeout=10)
    e.move_to_top([t3])
    wait_until(lambda: _state(e, t3) == "downloading" and _state(e, t2) == "queued", e, timeout=10)
    assert _view(e, t3).priority == "high" and _view(e, t2).waiting_for == "T3"


def test_added_after_promotion_is_not_blamed_on_it(three, tmp_path):
    e, t1, t2, t3 = three
    e.set_priority([t2], "high")
    wait_until(lambda: _view(e, t1).waiting_for == "T2", e, timeout=10)
    (p,) = _payloads(tmp_path, "T4")
    t4 = e.add_torrent_file(p.torrent, str(tmp_path / "dl"))
    wait_until(lambda: _state(e, t4) == "queued", e, timeout=10)
    _hold(e, 1)
    assert _view(e, t4).waiting_for == "" and _view(e, t3).waiting_for == ""


def test_waiting_for_empty_when_pusher_removed(three):
    e, t1, t2, t3 = three
    e.set_priority([t3], "high")
    wait_until(lambda: _view(e, t1).waiting_for == "T3", e, timeout=10)
    e.pause([t2])  # иначе после удаления T3 место занял бы T1, а нужно, чтобы он остался в очереди
    e.move_to_top([t2])
    e.remove([t3])
    assert _state(e, t1) == "queued" and _view(e, t1).waiting_for == ""
    _hold(e, 1)
    assert _view(e, t1).waiting_for == ""


def test_later_reorder_keeps_earlier_displacement(make_engine, tmp_path):
    e = _engine(make_engine)
    dl = str(tmp_path / "dl")
    p1, p2, pl, p4 = _payloads(tmp_path, "T1", "T2", "L", "T4")
    t1 = e.add_torrent_file(p1.torrent, dl)
    t2 = e.add_torrent_file(p2.torrent, dl)
    low = e.add_torrent_file(pl.torrent, dl, priority="low")
    wait_until(lambda: _state(e, t1) == "downloading"
               and _state(e, t2) == "queued" and _state(e, low) == "queued", e)
    e.set_priority([t2], "high")
    # Сразу, до ухода T1 в очередь: обычный встаёт перед низким, очередь переставляется ещё раз.
    e.add_torrent_file(p4.torrent, dl)
    wait_until(lambda: _state(e, t1) == "queued", e, timeout=10)
    wait_until(lambda: _view(e, t1).waiting_for == "T2", e, timeout=5)


def test_queue_order_after_restore(make_engine, tmp_path):
    e = _engine(make_engine)
    dl = str(tmp_path / "dl")
    a, b = (e.add_torrent_file(p.torrent, dl) for p in _payloads(tmp_path, "A", "B"))
    # Данные возобновления читаются по порядку имён файлов (tid): низким делается первый из них.
    low, normal = sorted([a, b])
    e.set_priority([low], "low")
    e.shutdown()

    e2 = _engine(make_engine)
    assert e2._handles[low].queue_position() > e2._handles[normal].queue_position()
    wait_until(lambda: _state(e2, normal) == "downloading" and _state(e2, low) == "queued", e2)


def test_high_with_free_slot_displaces_nobody(make_engine, tmp_path):
    e = _engine(make_engine, slots=3)
    dl = str(tmp_path / "dl")
    t1, t2 = (e.add_torrent_file(p.torrent, dl) for p in _payloads(tmp_path, "T1", "T2"))
    wait_until(lambda: _state(e, t1) == "downloading" and _state(e, t2) == "downloading", e)
    e.set_priority([t2], "high")
    _hold(e, 6)
    assert _state(e, t1) == "downloading" and _state(e, t2) == "downloading"
    assert _view(e, t1).waiting_for == "" and _view(e, t2).priority == "high"


def test_paused_torrent_is_not_started_or_queued(make_engine, tmp_path):
    e = _engine(make_engine)
    dl = str(tmp_path / "dl")
    p1, p2 = _payloads(tmp_path, "T1", "T2")
    t1 = e.add_torrent_file(p1.torrent, dl)
    t2 = e.add_torrent_file(p2.torrent, dl, start=False)
    wait_until(lambda: _state(e, t1) == "downloading", e)
    assert _state(e, t2) == "paused"
    e.set_priority([t2], "high")
    e.move_to_top([t2])
    # Позиции в очереди публично не видны: проверяем через handle.
    assert e._handles[t2].queue_position() == 0
    _hold(e, 6)
    assert _state(e, t2) == "paused" and _view(e, t2).priority == "high"
    assert _state(e, t1) == "downloading" and _view(e, t1).waiting_for == ""


def test_priority_order_low_last(make_engine, tmp_path):
    e = _engine(make_engine)
    dl = str(tmp_path / "dl")
    p1, p2, p3 = _payloads(tmp_path, "T1", "T2", "T3")
    low = e.add_torrent_file(p1.torrent, dl, priority="low")
    n2 = e.add_torrent_file(p2.torrent, dl)
    n3 = e.add_torrent_file(p3.torrent, dl)
    # Низкий добавлен первым, но место получает обычный; низкий — в очереди после обоих обычных.
    wait_until(lambda: _state(e, n2) == "downloading"
               and _state(e, low) == "queued" and _state(e, n3) == "queued", e, timeout=10)
    assert _view(e, low).priority == "low"
    e.remove([n2])
    wait_until(lambda: _state(e, n3) == "downloading", e, timeout=10)
    assert _state(e, low) == "queued"


def test_magnet_priority(make_engine, tmp_path):
    e = _engine(make_engine)
    tid = e.add_magnet("magnet:?xt=urn:btih:" + "ab" * 20, str(tmp_path / "dl"), priority="high")
    assert _view(e, tid).priority == "high"


def test_unknown_priority_rejected(three):
    e, t1, _, _ = three
    with pytest.raises(ValueError):
        e.set_priority([t1], "urgent")


def test_priority_survives_restart_and_old_data(make_engine, tmp_path):
    e = _engine(make_engine)
    (p,) = _payloads(tmp_path, "T1")
    tid = e.add_torrent_file(p.torrent, str(tmp_path / "dl"))
    assert _view(e, tid).priority == "normal"
    e.set_priority([tid], "high")
    e.shutdown()

    e2 = _engine(make_engine)
    assert _view(e2, tid).priority == "high"
    e2.shutdown()

    (tmp_path / "data" / "meta.json").unlink()
    e3 = _engine(make_engine)
    assert _view(e3, tid).priority == "normal"
    assert _view(e3, tid).waiting_for == ""


def test_normal_add_writes_no_meta(make_engine, tmp_path):
    e = _engine(make_engine)
    (p,) = _payloads(tmp_path, "T1")
    e.add_torrent_file(p.torrent, str(tmp_path / "dl"))
    assert not (tmp_path / "data" / "meta.json").exists()


def test_remove_drops_meta_entry(make_engine, tmp_path):
    e = _engine(make_engine)
    p1, p2 = _payloads(tmp_path, "T1", "T2")
    dl = str(tmp_path / "dl")
    t1 = e.add_torrent_file(p1.torrent, dl, priority="high")
    t2 = e.add_torrent_file(p2.torrent, dl, priority="low")
    meta = tmp_path / "data" / "meta.json"
    assert json.loads(meta.read_text("utf-8"))[t1]["priority"] == "high"
    e.remove([t1])
    assert t1 not in json.loads(meta.read_text("utf-8"))
    assert json.loads(meta.read_text("utf-8"))[t2]["priority"] == "low"
