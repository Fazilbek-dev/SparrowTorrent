"""Программы в торрентах (движок): снятие у magnet-ссылки по приходе сведений, список снятых
правилом в meta.json, «Скачать и их», пауза торрента из одних программ, пометка «из интернета»."""

import time
from pathlib import Path

import libtorrent as lt
from conftest import make_payload, wait_until

from torrentclient import engine as engine_mod
from torrentclient import safety
from torrentclient.engine import ProgramsSkipped, TorrentFinished, read_torrent
from torrentclient.storage import Storage

ZONE = b"[ZoneTransfer]\r\nZoneId=3\r\n"


def _magnet(torrent: str) -> str:
    return lt.make_magnet_uri(lt.load_torrent_buffer(Path(torrent).read_bytes()).ti)


def _index(e, tid, name):
    return next(f.index for f in e.files(tid) if Path(f.path).name == name)


def _torrent_index(payload, name):
    return [Path(p).name for p, _ in read_torrent(payload.torrent).files].index(name)


def _seed(make_engine, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    return seed


def _skipped_event(seed, leech, tid, events):
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, ProgramsSkipped) for ev in events),
               seed, leech, events=events)
    return next(ev for ev in events if isinstance(ev, ProgramsSkipped))


def _idle(seconds, *engines, events):
    deadline = time.monotonic() + seconds
    wait_until(lambda: time.monotonic() > deadline, *engines, events=events)


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def test_magnet_programs_skipped_on_metadata(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    assert Storage(tmp_path / "leech").load_meta()[tid]["skip_programs"] is True
    events = []
    ev = _skipped_event(seed, leech, tid, events)
    assert (ev.tid, ev.count, ev.disguised) == (tid, 1, 0)
    exe, mkv = _index(leech, tid, "codec.exe"), _index(leech, tid, "фильм.mkv")
    prios = {f.index: f.priority for f in leech.files(tid)}
    assert (prios[exe], prios[mkv]) == (0, 4)
    assert leech.skipped_programs(tid) == [exe]
    assert leech.disguised_files(tid) == []
    meta = Storage(tmp_path / "leech").load_meta()[tid]
    assert meta["skip_programs_applied"] is True and meta["skipped_programs"] == [exe]


def test_magnet_rule_not_reapplied_after_restart(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    events = []
    _skipped_event(seed, leech, tid, events)
    leech.set_file_priorities(tid, [4, 4])
    assert leech.skipped_programs(tid) == []
    leech.save_dirty()
    wait_until(lambda: not leech._saving, leech)
    leech.shutdown()
    again = make_engine("leech")
    later = []
    _idle(2, seed, again, events=later)
    assert [f.priority for f in again.files(tid)] == [4, 4]
    assert not any(isinstance(ev, ProgramsSkipped) for ev in later)


def test_magnet_without_programs_downloads_everything(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("a.mkv", "b.txt"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    assert not any(isinstance(ev, ProgramsSkipped) for ev in events)
    assert [f.priority for f in leech.files(tid)] == [4, 4]
    assert leech._meta[tid]["skip_programs_applied"] is True


def test_old_magnet_without_flag_untouched(make_engine, tmp_path, monkeypatch):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    seed = _seed(make_engine, payload)
    # До 0.5.0 magnet-ссылка добавлялась без «пропустить» у файлов.
    monkeypatch.setattr(engine_mod, "MAGNET_HOLD_FILES", 0)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    # Так выглядит magnet-ссылка, добавленная до 0.5.0.
    del leech._meta[tid]["skip_programs"]
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    assert not any(isinstance(ev, ProgramsSkipped) for ev in events)
    assert [f.priority for f in leech.files(tid)] == [4, 4]


def test_all_programs_magnet_is_paused(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("data.exe", "setup.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    events = []
    ev = _skipped_event(seed, leech, tid, events)
    assert ev.count == 2
    _idle(2, seed, leech, events=events)
    assert _view(leech, tid).state == "paused"
    # Ни байта программ не скачано: до правила все файлы стояли на «пропустить».
    assert all(not Path(p).exists() or Path(p).stat().st_size == 0
               for p in leech.file_paths(tid))
    assert not any(isinstance(e, TorrentFinished) for e in events)
    assert leech._meta[tid]["programs_paused"] is True
    leech.download_programs(tid)
    assert [f.priority for f in leech.files(tid)] == [4, 4]
    assert "programs_paused" not in leech._meta[tid]
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(e, TorrentFinished) for e in events),
               seed, leech, events=events)


def test_disguised_not_downloaded_by_button(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("a.exe", "фильм.mp4.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    events = []
    ev = _skipped_event(seed, leech, tid, events)
    assert (ev.count, ev.disguised) == (2, 1)
    fake, plain = _index(leech, tid, "фильм.mp4.exe"), _index(leech, tid, "a.exe")
    assert leech.disguised_files(tid) == [fake]
    leech.download_programs(tid)
    prios = {f.index: f.priority for f in leech.files(tid)}
    assert (prios[fake], prios[plain]) == (0, 4)
    assert leech.skipped_programs(tid) == [fake]


def test_torrent_file_keeps_list_and_manual_tick_leaves_it(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    e = make_engine()
    exe = _torrent_index(payload, "codec.exe")
    prios = [0 if i == exe else 4 for i in range(2)]
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False,
                             file_priorities=prios, skipped_programs=[exe])
    assert e.skipped_programs(tid) == [exe]
    assert Storage(tmp_path / "data").load_meta()[tid]["skipped_programs"] == [exe]
    e.set_file_priorities(tid, [4, 4])
    assert e.skipped_programs(tid) == []


def test_finished_files_get_mark(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("a.mkv", "b.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    dl = tmp_path / "dl"
    tid = leech.add_torrent_file(payload.torrent, str(dl))
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    for path in leech.file_paths(tid):
        assert Path(path + ":Zone.Identifier").read_bytes() == ZONE


def test_unwanted_file_gets_no_mark(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("a.mkv", "b.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    exe = _torrent_index(payload, "b.exe")
    prios = [0 if i == exe else 4 for i in range(2)]
    tid = leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"), file_priorities=prios)
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    paths = leech.file_paths(tid)
    unwanted = paths[exe]
    wanted = paths[1 - exe]
    assert Path(wanted + ":Zone.Identifier").read_bytes() == ZONE
    assert not Path(unwanted).exists() or not Path(unwanted + ":Zone.Identifier").exists()


def test_mark_failure_does_not_break_finish(make_engine, tmp_path, monkeypatch):
    payload = make_payload(tmp_path / "p")
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    marked = []
    monkeypatch.setattr(safety, "mark_from_internet", lambda p: marked.append(p) or False)
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    assert len(marked) == 2


def test_hold_survives_restart_before_metadata(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("data.exe", "setup.exe"))
    first = make_engine("leech")
    tid = first.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    first.shutdown()
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    events = []
    _skipped_event(seed, leech, tid, events)
    _idle(2, seed, leech, events=events)
    assert all(not Path(p).exists() or Path(p).stat().st_size == 0
               for p in leech.file_paths(tid))


def test_hand_ticked_program_in_paused_torrent_finishes_with_mark(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("data.exe", "фильм.mp4.exe"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"))
    events = []
    _skipped_event(seed, leech, tid, events)
    _idle(1, seed, leech, events=events)
    assert _view(leech, tid).state == "paused"
    fake = _index(leech, tid, "фильм.mp4.exe")
    leech.set_file_priorities(tid, [4 if i == fake else 0 for i in range(2)])
    assert "programs_paused" not in leech._meta[tid]
    leech.resume([tid])
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(e, TorrentFinished) for e in events),
               seed, leech, events=events)
    assert Path(leech.file_paths(tid)[fake] + ":Zone.Identifier").read_bytes() == ZONE


def test_magnet_select_only_is_kept(make_engine, tmp_path):
    # BEP 53: «&so=» выбирает файлы; правило «программа» этот выбор не расширяет.
    payload = make_payload(tmp_path / "p", file_names=("a.mkv", "b.txt"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    first = [Path(p).name for p, _ in read_torrent(payload.torrent).files][0]
    tid = leech.add_magnet(_magnet(payload.torrent) + "&so=0", str(tmp_path / "dl"))
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(e, TorrentFinished) for e in events),
               seed, leech, events=events)
    prios = {Path(f.path).name: f.priority for f in leech.files(tid)}
    assert prios[first] == 4
    assert [p for name, p in prios.items() if name != first] == [0]
