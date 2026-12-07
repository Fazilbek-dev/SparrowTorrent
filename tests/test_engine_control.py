import shutil
import time
from pathlib import Path

import pytest
from conftest import make_payload, wait_until

from torrentclient.engine import (
    FileView,
    TorrentErrored,
    TorrentFinished,
    TorrentRemoved,
    TrackerView,
)
from torrentclient.settings import Settings
from torrentclient.storage import Storage


def _state(e, tid):
    return next(v.state for v in e.torrents() if v.tid == tid)


def test_pause_stays_paused_then_resume(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    wait_until(lambda: _state(e, tid) == "downloading", e)
    e.pause([tid])
    # auto_managed-торрент на паузе очередь запустила бы сама: проверяем, что этого не происходит.
    for _ in range(5):
        e.poll()
        time.sleep(0.2)
    assert _state(e, tid) == "paused"
    e.resume([tid])
    wait_until(lambda: _state(e, tid) != "paused", e)


def test_pause_all_and_resume_all(make_engine, tmp_path, payload):
    e = make_engine()
    other = make_payload(tmp_path / "p2", "Книги")
    tids = [e.add_torrent_file(p.torrent, str(tmp_path / "dl")) for p in (payload, other)]
    wait_until(lambda: all(_state(e, t) == "downloading" for t in tids), e)
    e.pause_all()
    wait_until(lambda: all(_state(e, t) == "paused" for t in tids), e)
    e.resume_all()
    wait_until(lambda: all(_state(e, t) == "downloading" for t in tids), e)


def test_remove_returns_top_level_paths_and_emits_event(make_engine, tmp_path, payload):
    e = make_engine("data")
    dl = tmp_path / "dl"
    shutil.copytree(payload.parent, dl)
    tid = e.add_torrent_file(payload.torrent, str(dl))
    Storage(tmp_path / "data").save_resume(tid, b"resume")
    wait_until(lambda: _state(e, tid) == "seeding", e)

    assert e.remove([tid]) == {tid: [str(dl / "Сериал S01")]}
    events = []
    wait_until(lambda: TorrentRemoved(tid) in events, e, events=events)
    assert events.count(TorrentRemoved(tid)) == 1
    assert e.torrents() == []
    assert not (tmp_path / "data" / "resume" / f"{tid}.resume").exists()
    assert not (tmp_path / "data" / "torrents" / f"{tid}.torrent").exists()
    assert (dl / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_remove_includes_part_file_of_deselected_files(make_engine, tmp_path):
    # Без pad-файлов кусок на границе принадлежит и ненужному файлу: libtorrent кладёт
    # его часть в `.<хеш>.parts` в папке сохранения.
    payload = make_payload(tmp_path / "p", v1_only=True)
    seed, leech = make_engine("s"), make_engine("l")
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    dl = tmp_path / "dl"
    leech.add_torrent_file(payload.torrent, str(dl), file_priorities=[4, 0])
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: TorrentFinished(tid, "Сериал S01") in events, leech, seed, events=events)
    parts = dl / f".{tid}.parts"
    assert parts.is_file()
    assert leech.remove([tid]) == {tid: [str(dl / "Сериал S01"), str(parts)]}


def test_remove_skips_missing_or_non_file_part_path(make_engine, tmp_path, payload):
    e = make_engine()
    dl = tmp_path / "dl"
    tid = e.add_torrent_file(payload.torrent, str(dl), start=False)
    other = e.add_torrent_file(make_payload(tmp_path / "p2", "Книги").torrent, str(dl),
                               start=False)
    (dl / f".{other}.parts").mkdir(parents=True)  # папка, а не файл: не наша
    assert e.remove([tid, other]) == {tid: [str(dl / "Сериал S01")], other: [str(dl / "Книги")]}


def test_file_error_on_remove_loses_no_torrent_and_no_event(make_engine, tmp_path, payload,
                                                            monkeypatch):
    other = make_payload(tmp_path / "p2", "Книги")
    e = make_engine("data")
    first = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    second = e.add_torrent_file(other.torrent, str(tmp_path / "dl"), start=False)
    real = e._storage.delete_torrent
    failed = []

    def delete_torrent(tid):
        if tid == first:
            failed.append(tid)
            raise PermissionError(13, "Файл занят")
        real(tid)
    monkeypatch.setattr(e._storage, "delete_torrent", delete_torrent)

    assert set(e.remove([first, second])) == {first, second}
    assert e.torrents() == []
    assert not (tmp_path / "data" / "torrents" / f"{second}.torrent").exists()
    events = []
    # Ошибка файла внутри poll() не теряет остальные события той же пачки.
    wait_until(lambda: TorrentRemoved(first) in events and TorrentRemoved(second) in events,
               e, events=events)
    assert len(failed) == 2  # в remove() и повторно в poll()


def test_delete_torrent_tries_every_file(tmp_path, monkeypatch):
    s = Storage(tmp_path / "data")
    s.save_resume("a" * 40, b"r")
    s.save_torrent_file("a" * 40, b"t")
    real = Path.unlink

    def unlink(self, missing_ok=False):
        if self.suffix == ".resume":
            raise PermissionError(13, "Файл занят", str(self))
        real(self, missing_ok=missing_ok)
    monkeypatch.setattr(Path, "unlink", unlink)
    with pytest.raises(PermissionError):  # ошибка доходит до вызывающего
        s.delete_torrent("a" * 40)
    assert not (tmp_path / "data" / "torrents" / f"{'a' * 40}.torrent").exists()


def test_remove_then_readd_keeps_torrent(make_engine, tmp_path, payload):
    e = make_engine("data")
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    e.remove([tid])
    # До torrent_removed_alert тот же торрент добавлен снова: запоздавший alert его не трогает.
    assert e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False) == tid
    events = []
    for _ in range(10):
        events += e.poll()
        time.sleep(0.05)
    assert not [ev for ev in events if isinstance(ev, TorrentRemoved)]
    assert [v.tid for v in e.torrents()] == [tid]
    assert (tmp_path / "data" / "torrents" / f"{tid}.torrent").exists()


def test_magnet_without_metadata_has_no_files_and_paths(make_engine, tmp_path):
    e = make_engine()
    tid = e.add_magnet("magnet:?xt=urn:btih:" + "c" * 40 + "&dn=x", str(tmp_path))
    assert e.files(tid) == []
    assert e.peers(tid) == []
    assert e.remove([tid]) == {tid: []}


def test_set_wanted_after_add(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    folder = Path("Сериал S01")
    # pad-файлы (их создаёт libtorrent 2.x) в списке не появляются, индексы идут подряд.
    assert e.files(tid) == [
        FileView(0, str(folder / "серия 1.bin"), 300 * 1024, 0.0, 4),
        FileView(1, str(folder / "серия 2.bin"), 200 * 1024, 0.0, 4),
    ]
    e.set_file_priorities(tid, [4, 0])
    assert [f.wanted for f in e.files(tid)] == [True, False]
    # files() сразу показывает запрошенное из _pending_prio и убирает его оттуда, когда
    # libtorrent отдаёт те же приоритеты: ждём, пока значение придёт из самого libtorrent.
    wait_until(lambda: not e.files(tid)[1].wanted and tid not in e._pending_prio, e, timeout=5)


def test_file_priorities_apply_and_validate(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    e.set_file_priorities(tid, [7, 1])
    assert [f.priority for f in e.files(tid)] == [7, 1]
    # files() сам убирает _pending_prio, когда libtorrent отдаёт те же приоритеты: вызываем его первым.
    wait_until(lambda: [f.priority for f in e.files(tid)] == [7, 1] and tid not in e._pending_prio,
               e, timeout=5)
    with pytest.raises(ValueError):
        e.set_file_priorities(tid, [5, 4])
    with pytest.raises(ValueError):
        e.set_file_priorities(tid, [4])


def test_recheck_existing_data_completes_without_download(make_engine, tmp_path, payload):
    e = make_engine()
    dl = tmp_path / "dl"
    tid = e.add_torrent_file(payload.torrent, str(dl))
    wait_until(lambda: _state(e, tid) == "downloading", e)
    # Файлы появились в папке уже после проверки при добавлении; пиров нет.
    shutil.copytree(payload.parent, dl, dirs_exist_ok=True)
    e.recheck([tid])
    wait_until(lambda: _state(e, tid) == "seeding", e)
    assert e.torrents()[0].progress == 1.0
    assert [f.progress for f in e.files(tid)] == [1.0, 1.0]


def test_unwritable_save_path_errors_only_that_torrent(make_engine, tmp_path, payload):
    other = make_payload(tmp_path / "p2", "Книги")
    seed, leech = make_engine("s"), make_engine("l")
    bad = seed.add_torrent_file(payload.torrent, str(payload.parent))
    good = seed.add_torrent_file(other.torrent, str(other.parent))
    blocker = tmp_path / "blocker"
    blocker.write_bytes(b"x")  # файл на месте папки: создать save_path нельзя
    leech.add_torrent_file(payload.torrent, str(blocker / "dl"))
    leech.add_torrent_file(other.torrent, str(tmp_path / "dl"))
    for tid in (bad, good):
        leech.connect_peer(tid, "127.0.0.1", seed.listen_port())

    events = []
    wait_until(lambda: any(isinstance(ev, TorrentErrored) for ev in events)
               and _state(leech, bad) == "error" and TorrentFinished(good, "Книги") in events,
               leech, seed, events=events)
    # Каждая неудачная запись даёт свой alert, но событие одно — до «Продолжить».
    errored = [ev for ev in events if isinstance(ev, TorrentErrored)]
    assert len(errored) == 1 and errored[0].tid == bad and errored[0].message
    assert (tmp_path / "dl" / "Книги" / "серия 1.bin").read_bytes() == other.file1_bytes

    # «Продолжить» снимает ошибку: когда путь снова доступен, торрент докачивается.
    blocker.unlink()
    leech.resume([bad])
    leech.connect_peer(bad, "127.0.0.1", seed.listen_port())
    wait_until(lambda: _state(leech, bad) == "seeding", leech, seed)


def test_apply_settings_updates_limits(make_engine, tmp_path):
    e = make_engine("data", Settings(listen_port=50000))
    s = Settings(download_limit_kib=100)  # порт 0 — заменяется случайным и сохраняется
    e.apply_settings(s)
    applied = e._ses.get_settings()
    assert applied["download_rate_limit"] == 102400
    assert applied["alert_queue_size"] == 10000
    assert 49152 <= s.listen_port <= 65000
    assert Storage(tmp_path / "data").load_settings().listen_port == s.listen_port
    # Переопределения (в тестах — только 127.0.0.1, без DHT) не теряются.
    assert applied["listen_interfaces"] == "127.0.0.1:0" and not applied["enable_dht"]


def test_has_incoming_after_peer_connects(make_engine, tmp_path, payload):
    seed, leech = make_engine("s"), make_engine("l")
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    seed.poll()
    assert not seed.has_incoming()
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(seed.has_incoming, leech, seed)
    assert not leech.has_incoming()


def test_peers_show_address_and_client(make_engine, tmp_path, payload):
    # Отдача ограничена (и на локальной сети тоже), чтобы соединение прожило дольше передачи.
    seed = make_engine("s", Settings(upload_limit_kib=20), ignore_limits_on_local_network=False)
    leech = make_engine("l")
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    port = seed.listen_port()
    leech.connect_peer(tid, "127.0.0.1", port)
    # Сразу после соединения клиент и прогресс ещё неизвестны: ждём рукопожатия и bitfield.
    wait_until(lambda: any(p.client and p.progress == 1.0 for p in leech.peers(tid)), leech, seed)
    p = leech.peers(tid)[0]
    assert p.address == f"127.0.0.1:{port}"
    assert p.client.startswith("libtorrent/")
    assert p.down_rate >= 0 and p.up_rate >= 0


def test_trackers_report_status(make_engine, tmp_path):
    url = "http://127.0.0.1:1/announce"  # закрытый порт: объявление завершится ошибкой
    p = make_payload(tmp_path / "t", "Трекер", trackers=(url,))
    e = make_engine()
    tid = e.add_torrent_file(p.torrent, str(p.parent))
    assert [t.url for t in e.trackers(tid)] == [url]
    wait_until(lambda: e.trackers(tid)[0].status.startswith("Ошибка: "), e)
    assert e.trackers(tid)[0] != TrackerView(url, "Ошибка: ")
