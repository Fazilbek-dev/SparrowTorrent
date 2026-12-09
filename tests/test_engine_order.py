"""Порядок в файлах в движке: категория, перенос файлов, magnet «Определится сама», временная
папка с переносом готовых."""

import os
import time
from pathlib import Path

import libtorrent as lt
from conftest import make_payload, wait_until

from torrentclient.engine import (
    StorageMoved,
    StorageMoveFailed,
    TorrentFinished,
    make_share_torrent,
)
from torrentclient.settings import Settings


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _magnet(torrent):
    return lt.make_magnet_uri(lt.load_torrent_buffer(Path(torrent).read_bytes()).ti)


def _seed(make_engine, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    return seed


def _cats(tmp_path):
    return [{"id": "video", "name": "Фильмы", "path": str(tmp_path / "Фильмы"), "kind": "video"},
            {"id": "other", "name": "Разное", "path": str(tmp_path / "Разное"), "kind": "other"}]


def test_add_with_category(make_engine, tmp_path, payload):
    e = make_engine("data", Settings(categories=_cats(tmp_path)))
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False, category="video")
    assert e.category(tid) == "video"
    wait_until(lambda: _view(e, tid).category == "video", e)


def test_move_finished_torrent(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    dest = tmp_path / "moved"
    events = []
    e.move(tid, str(dest))
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), e, events=events)
    assert (dest / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes
    wait_until(lambda: _view(e, tid).save_path == str(dest) and not _view(e, tid).moving, e)


def test_move_never_overwrites(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    dest = tmp_path / "busy"
    (dest / "Сериал S01").mkdir(parents=True)
    (dest / "Сериал S01" / "серия 1.bin").write_bytes(b"mine")
    events = []
    e.move(tid, str(dest))
    wait_until(lambda: any(isinstance(ev, StorageMoveFailed) for ev in events), e, events=events)
    assert (dest / "Сериал S01" / "серия 1.bin").read_bytes() == b"mine"
    assert _view(e, tid).save_path == str(payload.parent)
    [failed] = [ev for ev in events if isinstance(ev, StorageMoveFailed)]
    assert failed.kind == "exists"


def test_incomplete_folder_then_target(make_engine, tmp_path, payload):
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    target = tmp_path / "Фильмы"
    tid = leech.add_torrent_file(payload.torrent, str(tmp_path / "incomplete"),
                                 target_dir=str(target), incomplete=True)
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events),
               seed, leech, events=events)
    assert any(isinstance(ev, TorrentFinished) for ev in events)
    assert (target / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert not (tmp_path / "incomplete" / "Сериал S01" / "серия 1.bin").exists()


def test_magnet_auto_category_moves_to_category_folder(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("film.mkv", "cover.jpg"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech", Settings(categories=_cats(tmp_path)))
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "dl"), category="auto")
    assert leech.category(tid) is None
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    assert leech.category(tid) == "video"
    assert (tmp_path / "Фильмы" / "Сериал S01" / "film.mkv").exists()


def test_magnet_auto_with_manual_folder_stays(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("film.mkv", "cover.jpg"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech", Settings(categories=_cats(tmp_path)))
    mine = tmp_path / "мои"
    tid = leech.add_magnet(_magnet(payload.torrent), str(mine), category="auto",
                           target_dir=str(mine))
    events = []
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events),
               seed, leech, events=events)
    assert leech.category(tid) == "video"
    assert (mine / "Сериал S01" / "film.mkv").exists()
    assert not (tmp_path / "Фильмы").exists()


def test_set_category_moves_unless_none(make_engine, tmp_path, payload):
    e = make_engine("data", Settings(categories=_cats(tmp_path)))
    tid = e.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    events = []
    e.set_category([tid], "other")
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), e, events=events)
    assert (tmp_path / "Разное" / "Сериал S01").is_dir()
    e.set_category([tid], None)
    assert e.category(tid) is None
    assert (tmp_path / "Разное" / "Сериал S01").is_dir()


def test_own_share_never_moves(make_engine, tmp_path):
    folder = tmp_path / "mine" / "Альбом"
    folder.mkdir(parents=True)
    (folder / "a.jpg").write_bytes(os.urandom(50_000))
    e = make_engine("data", Settings(categories=_cats(tmp_path)))
    tid = e.add_share(make_share_torrent(str(folder)), str(folder.parent))
    e.set_category([tid], "other")
    e.move(tid, str(tmp_path / "elsewhere"))
    assert e.category(tid) == "other"
    assert (folder / "a.jpg").exists() and not (tmp_path / "Разное").exists()


# --- итоговая проверка 0.6.1 ---

def test_finished_in_incomplete_folder_moves_even_if_not_downloaded_now(make_engine, tmp_path,
                                                                         payload):
    """Докачанный во временной папке, но «Готово» не застали (программу закрыли до сброса
    буфера; файлы уже были на месте): перенос в папку назначения всё равно случается."""
    e = make_engine()
    target = tmp_path / "Фильмы"
    tid = e.add_torrent_file(payload.torrent, str(payload.parent), target_dir=str(target),
                             incomplete=True)
    events = []
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), e, events=events)
    assert (target / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_shutdown_waits_for_move(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    dest = tmp_path / "moved"
    e.move(tid, str(dest))
    e.shutdown()
    assert (dest / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes
    again = make_engine()
    wait_until(lambda: [v.save_path for v in again.torrents()] == [str(dest)]
               and _view(again, tid).state == "seeding", again)


def test_move_refuses_relative_path(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(payload.parent))
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    for bad in ("", "Сериалы"):
        e.move(tid, bad)
    events = []
    deadline = time.monotonic() + 2
    wait_until(lambda: time.monotonic() > deadline, e, events=events)
    assert not [ev for ev in events if isinstance(ev, (StorageMoved, StorageMoveFailed))]
    assert _view(e, tid).save_path == str(payload.parent) and not _view(e, tid).moving


def test_deleted_category_means_no_category(make_engine, tmp_path, payload):
    e = make_engine("data", Settings(categories=_cats(tmp_path)))
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False, category="video")
    e.apply_settings(Settings(categories=_cats(tmp_path)[1:]))
    assert e.category(tid) is None
    wait_until(lambda: _view(e, tid).category is None, e)


# --- 0.6.3 ---

def test_magnet_auto_without_category_leaves_temp_folder(make_engine, tmp_path, payload):
    """«Определится сама» во временной папке, категория не нашлась — туда, куда указывало окно."""
    seed = _seed(make_engine, payload)
    only_video = [{"id": "video", "name": "Фильмы", "path": str(tmp_path / "Фильмы"),
                   "kind": "video"}]
    leech = make_engine("leech", Settings(categories=only_video))
    fallback = tmp_path / "Загрузки"
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "incomplete"),
                           category="auto", incomplete=True, fallback_dir=str(fallback))
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), seed, leech,
               events=events, timeout=60)
    assert any(isinstance(ev, TorrentFinished) for ev in events)  # переезд — после докачки
    assert leech.category(tid) is None
    assert (fallback / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_magnet_auto_with_category_ignores_fallback(make_engine, tmp_path):
    payload = make_payload(tmp_path / "p", file_names=("film.mkv", "cover.jpg"))
    seed = _seed(make_engine, payload)
    leech = make_engine("leech", Settings(categories=_cats(tmp_path)))
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "incomplete"),
                           category="auto", incomplete=True,
                           fallback_dir=str(tmp_path / "Загрузки"))
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), seed, leech,
               events=events, timeout=60)
    assert (tmp_path / "Фильмы" / "Сериал S01" / "film.mkv").exists()
    assert not (tmp_path / "Загрузки").exists()


def test_move_to_target_on_request(make_engine, tmp_path, payload):
    blocker = tmp_path / "target"
    blocker.write_bytes(b"not a folder")
    e = make_engine()
    events = []
    tid = e.add_torrent_file(payload.torrent, str(payload.parent), target_dir=str(blocker),
                             incomplete=True)
    wait_until(lambda: any(isinstance(ev, StorageMoveFailed) for ev in events), e,
               events=events)
    wait_until(lambda: e.can_move_to_target(tid), e)
    blocker.unlink()
    e.move_to_target(tid)
    assert not e.can_move_to_target(tid)  # уже переносится
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), e, events=events)
    assert (blocker / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert not e.can_move_to_target(tid)


def test_move_to_target_not_for_unfinished_or_plain(make_engine, tmp_path, payload):
    e = make_engine()
    unfinished = e.add_torrent_file(payload.torrent, str(tmp_path / "empty"),
                                    target_dir=str(tmp_path / "t"), incomplete=True)
    other = make_payload(tmp_path / "o", "Другой")
    plain = e.add_torrent_file(other.torrent, str(other.parent))
    wait_until(lambda: _view(e, plain).state == "seeding", e)
    assert not e.can_move_to_target(unfinished)
    assert not e.can_move_to_target(plain)
    assert not e.can_move_to_target("0" * 40)



def test_magnet_in_temp_folder_moves_only_after_download(make_engine, tmp_path, payload):
    """Пока сведений нет, все файлы magnet-ссылки «пропущены», и libtorrent считает торрент
    готовым: переносить по этому нельзя — файлы ещё не скачаны (ошибка 0.6.1)."""
    seed = _seed(make_engine, payload)
    leech = make_engine("leech")
    target = tmp_path / "Готовое"
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "incomplete"),
                           target_dir=str(target), incomplete=True)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), seed, leech,
               events=events, timeout=60)
    kinds = [type(ev).__name__ for ev in events]
    assert kinds.index("TorrentFinished") < kinds.index("StorageMoved")
    assert (target / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_destination_equal_to_temp_folder_needs_no_move(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(payload.parent),
                             target_dir=str(payload.parent), incomplete=True)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    for _ in range(10):
        e.poll()
    assert not e.can_move_to_target(tid)
    m = e._meta.get(tid, {})
    assert "target_dir" not in m and "incomplete" not in m


def test_no_category_before_metadata_uses_dialog_folder(make_engine, tmp_path, payload):
    """«Определится сама» во временной папке, человек до сведений выбрал «Без категории»:
    готовое уезжает в папку окна добавления, а не остаётся во временной навсегда."""
    seed = _seed(make_engine, payload)
    leech = make_engine("leech", Settings(categories=_cats(tmp_path)))
    fallback = tmp_path / "Загрузки"
    tid = leech.add_magnet(_magnet(payload.torrent), str(tmp_path / "incomplete"),
                           category="auto", incomplete=True, fallback_dir=str(fallback))
    leech.set_category([tid], None)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), seed, leech,
               events=events, timeout=60)
    assert leech.category(tid) is None
    assert (fallback / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_owns_file(make_engine, tmp_path, payload):
    e = make_engine()
    e.add_torrent_file(payload.torrent, str(payload.parent))
    assert e.owns_file(str(payload.parent / "Сериал S01" / "серия 1.bin"))
    assert not e.owns_file(str(payload.parent / "Сериал S01" / "чужой.bin"))
    assert not e.owns_file(str(tmp_path / "x.torrent"))



def test_owns_file_sees_renamed_files(make_engine, tmp_path):
    """Без «отдельной папки» у многофайлового торрента нет корневой папки; одиночный файл с
    «отдельной папкой» лежит в своей папке: owns_file видит настоящие пути на диске."""
    multi = make_payload(tmp_path / "m", "Пачка")
    e = make_engine()
    dest = tmp_path / "dl"
    e.add_torrent_file(multi.torrent, str(dest), subfolder=False)
    assert e.owns_file(str(dest / "серия 1.bin"))
    assert not e.owns_file(str(dest / "Пачка" / "серия 1.bin"))


def test_category_change_of_waiting_torrent_retargets(make_engine, tmp_path, payload):
    """Готовый торрент ждёт во временной папке (перенос не удался), человек выбрал другую
    категорию — повтор ведёт в её папку, а не в прежнюю."""
    cats = [{"id": "b", "name": "Б", "path": str(tmp_path / "Б"), "kind": ""}]
    blocker = tmp_path / "A"
    blocker.write_bytes(b"file, not folder")
    e = make_engine("data", Settings(categories=cats))
    events = []
    tid = e.add_torrent_file(payload.torrent, str(payload.parent), target_dir=str(blocker),
                             incomplete=True)
    wait_until(lambda: any(isinstance(ev, StorageMoveFailed) for ev in events), e,
               events=events)
    (tmp_path / "Б").write_bytes(b"also blocked")
    e.set_category([tid], "b")
    wait_until(lambda: sum(isinstance(ev, StorageMoveFailed) for ev in events) == 2, e,
               events=events)
    assert e._meta[tid]["target_dir"] == str(tmp_path / "Б")
