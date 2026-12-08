import logging
import os
import shutil
import time
from pathlib import Path

import libtorrent as lt
from conftest import make_payload, wait_until

import torrentclient.engine as engine_mod
from torrentclient.engine import MetadataReceived, TorrentFinished, TorrentRemoved
from torrentclient.storage import Storage

MAGNET_HASH = "c" * 40


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _download(make_engine, tmp_path, payload, name="l"):
    """Раздающий на `s`, качающий на `name`; ждёт, пока тот докачает. Возвращает (leech, tid)."""
    seed, leech = make_engine("s"), make_engine(name)
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: TorrentFinished(tid, "Сериал S01") in events
               and _view(leech, tid).state == "seeding", leech, seed, events=events)
    return leech, tid


def _corrupt_keeping_size_and_mtime(path: Path) -> None:
    """Меняет первый байт файла; размер и время изменения остаются прежними."""
    st = path.stat()
    data = bytearray(path.read_bytes())
    data[0] ^= 0xFF
    path.write_bytes(bytes(data))
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))


def test_restart_restores_torrents_and_progress(make_engine, tmp_path, payload):
    leech, tid = _download(make_engine, tmp_path, payload)
    leech.shutdown()
    assert (tmp_path / "l" / "session.dat").exists()
    # Полная перепроверка нашла бы испорченный кусок; данным возобновления верят без неё.
    _corrupt_keeping_size_and_mtime(tmp_path / "dl" / "Сериал S01" / "серия 1.bin")

    e = make_engine("l")
    events = e.poll()
    view = _view(e, tid)
    assert (view.state, view.progress) == ("seeding", 1.0)
    assert view.save_path == str(tmp_path / "dl")
    for _ in range(10):
        events += e.poll()
        time.sleep(0.05)
    assert (_view(e, tid).state, _view(e, tid).progress) == ("seeding", 1.0)
    # Торрент восстановлен уже готовым: «Загрузка завершена» при запуске не показывается.
    assert not [ev for ev in events if isinstance(ev, TorrentFinished)]
    assert [p.name for p in (tmp_path / "l" / "torrents").iterdir()] == [f"{tid}.torrent"]


def test_crash_without_shutdown_keeps_last_periodic_save(make_engine, tmp_path, payload):
    leech, tid = _download(make_engine, tmp_path, payload)
    leech.save_dirty()
    wait_until(lambda: not leech._saving, leech)
    # «Снятие задачи»: на диске остаётся только то, что записано до этого момента.
    # Снимок папки данных делается сейчас; закрытие сессии ниже пишет уже в старую папку
    # и лишь освобождает файлы торрента.
    shutil.copytree(tmp_path / "l", tmp_path / "crashed")
    leech.shutdown()

    e = make_engine("crashed")
    e.poll()
    view = _view(e, tid)
    assert (view.state, view.progress) == ("seeding", 1.0)


def test_file_priorities_survive_restart(make_engine, tmp_path, payload):
    e = make_engine("data")
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False,
                             file_priorities=[1, 0])
    e.shutdown()

    e2 = make_engine("data")
    assert [f.priority for f in e2.files(tid)] == [1, 0]


def test_paused_state_survives_restart(make_engine, tmp_path, payload):
    other = make_payload(tmp_path / "p2", "Книги")
    e = make_engine("data")
    paused = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    running = e.add_torrent_file(other.torrent, str(other.parent))
    # Выбор файлов сразу перед выходом: libtorrent применяет его асинхронно.
    e.set_file_priorities(paused, [1, 0])
    e.shutdown()

    e2 = make_engine("data")
    wait_until(lambda: _view(e2, running).state == "seeding", e2)
    assert _view(e2, paused).state == "paused"
    assert _view(e2, paused).save_path == str(tmp_path / "dl")
    assert [f.priority for f in e2.files(paused)] == [1, 0]
    for _ in range(5):
        e2.poll()
        time.sleep(0.1)
    assert _view(e2, paused).state == "paused"
    # Запущенный остаётся под управлением очереди (иначе он не мог бы стать «в очереди»).
    assert e2._handles[running].flags() & lt.torrent_flags.auto_managed


def test_corrupt_resume_is_skipped_and_renamed(make_engine, tmp_path, payload, caplog):
    e = make_engine("data")
    tid = e.add_torrent_file(payload.torrent, str(payload.parent))
    e.shutdown()
    bad = tmp_path / "data" / "resume" / f"{'d' * 40}.resume"
    bad.write_bytes(b"garbage")

    with caplog.at_level(logging.WARNING, logger="torrentclient.engine"):
        e2 = make_engine("data")
    assert [v.tid for v in e2.torrents()] == [tid]
    assert not bad.exists()
    assert (tmp_path / "data" / "resume" / f"{'d' * 40}.resume.bad").read_bytes() == b"garbage"
    assert any("d" * 40 in r.getMessage() for r in caplog.records)


def _unreadable(monkeypatch, *names):
    """Path.read_bytes бросает PermissionError для файлов с этими именами (как занятый файл)."""
    real = Path.read_bytes

    def read_bytes(self):
        if self.name in names:
            raise PermissionError(13, "Отказано в доступе", str(self))
        return real(self)
    monkeypatch.setattr(Path, "read_bytes", read_bytes)


def test_unreadable_resume_and_session_do_not_stop_startup(make_engine, tmp_path, payload,
                                                           monkeypatch, caplog):
    other = make_payload(tmp_path / "p2", "Книги")
    e = make_engine("data")
    locked = e.add_torrent_file(payload.torrent, str(payload.parent))
    good = e.add_torrent_file(other.torrent, str(other.parent))
    e.shutdown()
    assert (tmp_path / "data" / "session.dat").exists()
    _unreadable(monkeypatch, f"{locked}.resume", "session.dat")

    with caplog.at_level(logging.WARNING):
        e2 = make_engine("data")
    assert [v.tid for v in e2.torrents()] == [good]
    # Нечитаемый файл не испорчен: он не переименовывается и прочитается в следующий раз.
    assert (tmp_path / "data" / "resume" / f"{locked}.resume").exists()
    assert not (tmp_path / "data" / "resume" / f"{locked}.resume.bad").exists()
    assert any(locked in r.getMessage() for r in caplog.records)
    assert any("session.dat" in r.getMessage() for r in caplog.records)
    e2.shutdown()

    monkeypatch.undo()
    e3 = make_engine("data")
    assert sorted(v.tid for v in e3.torrents()) == sorted([locked, good])


def test_magnet_without_metadata_survives_restart(make_engine, tmp_path):
    e = make_engine("data")
    tid = e.add_magnet(f"magnet:?xt=urn:btih:{MAGNET_HASH}&dn=x", str(tmp_path / "dl"))
    e.shutdown()

    e2 = make_engine("data")
    e2.poll()
    view = _view(e2, tid)
    assert tid == MAGNET_HASH
    assert view.state == "metadata"
    assert view.save_path == str(tmp_path / "dl")


def test_added_torrent_survives_crash_before_periodic_save(make_engine, tmp_path):
    e = make_engine("data")
    tid = e.add_magnet(f"magnet:?xt=urn:btih:{MAGNET_HASH}&dn=x", str(tmp_path / "dl"))
    # Данные возобновления запрошены сразу при добавлении, не через 60 секунд.
    wait_until(lambda: (tmp_path / "data" / "resume" / f"{tid}.resume").exists(), e, timeout=5)
    shutil.copytree(tmp_path / "data", tmp_path / "crashed")

    e2 = make_engine("crashed")
    assert [v.tid for v in e2.torrents()] == [tid]


def test_removed_while_saving_does_not_come_back(make_engine, tmp_path, payload):
    e = make_engine("data")
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    e.save_dirty()  # данные возобновления запрошены, но ещё не пришли
    e.remove([tid])
    events = []
    wait_until(lambda: TorrentRemoved(tid) in events, e, events=events)
    for _ in range(10):  # запоздавшие save_resume_data_alert
        e.poll()
        time.sleep(0.05)
    e.shutdown()

    e2 = make_engine("data")
    assert e2.torrents() == []
    assert list((tmp_path / "data" / "resume").iterdir()) == []
    assert list((tmp_path / "data" / "torrents").iterdir()) == []


def test_poll_saves_dirty_at_most_once_per_interval(make_engine, monkeypatch):
    monkeypatch.setattr(engine_mod, "SAVE_INTERVAL", 0.3)
    e = make_engine()
    calls = []
    monkeypatch.setattr(e, "save_dirty", lambda: calls.append(time.monotonic()))
    deadline = time.monotonic() + 1.0
    while time.monotonic() < deadline:
        e.poll()
        time.sleep(0.02)
    assert 2 <= len(calls) <= 4
    assert all(b - a >= 0.3 for a, b in zip(calls, calls[1:]))


def test_shutdown_is_idempotent(make_engine):
    e = make_engine()
    e.shutdown()
    e.shutdown()


def test_magnet_metadata_is_kept_after_restart(make_engine, tmp_path, payload):
    seed, leech = make_engine("s"), make_engine("l")
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech.add_magnet(f"magnet:?xt=urn:btih:{tid}", str(tmp_path / "dl"))
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: TorrentFinished(tid, "Сериал S01") in events, leech, seed, events=events)
    assert MetadataReceived(tid) in events
    leech.shutdown()

    # Раздающего нет: метаданные берутся из данных возобновления (save_info_dict).
    e = make_engine("l")
    e.poll()
    assert (_view(e, tid).state, _view(e, tid).progress) == ("seeding", 1.0)
    assert [f.wanted for f in e.files(tid)] == [True, True]


def test_parseable_but_invalid_resume_is_skipped_and_renamed(make_engine, tmp_path, payload):
    other = make_payload(tmp_path / "p2", "Книги")
    e = make_engine("data")
    broken = e.add_torrent_file(payload.torrent, str(payload.parent))
    good = e.add_torrent_file(other.torrent, str(other.parent))
    e.shutdown()
    # Сбой внутри имени ключа: bencode остаётся правильным, но без save_path торрент не добавить.
    path = tmp_path / "data" / "resume" / f"{broken}.resume"
    data = path.read_bytes()
    assert b"9:save_path" in data
    path.write_bytes(data.replace(b"9:save_path", b"9:save_pbth"))

    e2 = make_engine("data")
    assert [v.tid for v in e2.torrents()] == [good]
    assert not path.exists()
    assert (tmp_path / "data" / "resume" / f"{broken}.resume.bad").exists()


def test_readd_replaces_leftover_meta_entry(make_engine, tmp_path, payload):
    # Запись в meta.json, оставшаяся от прежней копии торрента, не применяется к новой.
    e = make_engine("data")
    tid = str(lt.load_torrent_buffer(Path(payload.torrent).read_bytes()).ti.info_hashes().v1)
    e._meta[tid] = {"priority": "high", "subfolder": False}
    assert e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False) == tid
    assert _view(e, tid).priority == "normal"
    assert tid not in Storage(tmp_path / "data").load_meta()

    uri = f"magnet:?xt=urn:btih:{MAGNET_HASH}&dn=x"
    e._meta[MAGNET_HASH] = {"priority": "low", "subfolder": True, "subfolder_applied": True}
    e.add_magnet(uri, str(tmp_path / "dl"), subfolder=False)
    assert Storage(tmp_path / "data").load_meta()[MAGNET_HASH] == {
        "subfolder": False, "subfolder_applied": False, "skip_programs": True}
    assert _view(e, MAGNET_HASH).priority == "normal"


def test_restore_drops_meta_of_torrents_that_did_not_load(make_engine, tmp_path, monkeypatch):
    e = make_engine("data")
    tid = e.add_magnet(f"magnet:?xt=urn:btih:{MAGNET_HASH}&dn=x", str(tmp_path / "dl"),
                       priority="high")
    busy = e.add_magnet(f"magnet:?xt=urn:btih:{'e' * 40}&dn=y", str(tmp_path / "dl"),
                        priority="low")
    bad = e.add_magnet(f"magnet:?xt=urn:btih:{'f' * 40}&dn=z", str(tmp_path / "dl"),
                       priority="high")
    e.shutdown()
    storage = Storage(tmp_path / "data")
    gone = "d" * 40
    storage.save_meta(storage.load_meta() | {gone: {"priority": "low"}})
    (tmp_path / "data" / "resume" / f"{bad}.resume").write_bytes(b"not bencode")
    # `.resume` занят и не прочитался: прочитается в следующий раз, запись нужна.
    load = Storage.load_all_resume
    monkeypatch.setattr(Storage, "load_all_resume",
                        lambda self: [(n, d) for n, d in load(self) if n != busy])

    e2 = make_engine("data")
    assert [v.tid for v in e2.torrents()] == [tid]
    meta = Storage(tmp_path / "data").load_meta()
    assert gone not in meta and bad not in meta
    assert meta[tid]["priority"] == "high"
    assert meta[busy]["priority"] == "low"
