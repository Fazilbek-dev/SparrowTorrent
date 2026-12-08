"""Отдельная папка торрента, настоящие пути файлов (с переименованиями), перенос, вид ошибки."""

import os
import shutil
from pathlib import Path

import libtorrent as lt
import pytest
from conftest import wait_until

from torrentclient.engine import MetadataReceived, TorrentFinished, error_kind, read_torrent
from torrentclient.storage import Storage


def _single_file_torrent(root: Path, name: str) -> tuple[str, Path, bytes]:
    """`.torrent` из одного файла `root/src/<name>`: (путь к .torrent, папка раздачи, данные)."""
    src = root / "src"
    src.mkdir(parents=True)
    data = os.urandom(200 * 1024)
    (src / name).write_bytes(data)
    ct = lt.create_torrent(lt.list_files(str(src / name)))
    lt.set_piece_hashes(ct, str(src))
    torrent = root / f"{name}.torrent"
    torrent.write_bytes(lt.bencode(ct.generate()))
    return str(torrent), src, data


def _magnet(torrent: str) -> str:
    return lt.make_magnet_uri(lt.load_torrent_buffer(Path(torrent).read_bytes()).ti)


def _slash(p: str) -> str:
    return p.replace(os.sep, "/")


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _download(seed, leech, tid, events=None):
    """Докачивает торрент у раздающего. TorrentFinished — после сброса буфера записи:
    по одному progress == 1.0 файл на диске ещё может быть недописан."""
    events = [] if events is None else events
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: any(isinstance(ev, TorrentFinished) and ev.tid == tid for ev in events),
               seed, leech, events=events)
    return events


def test_read_torrent_gives_name_and_files(payload):
    meta = read_torrent(payload.torrent)
    assert meta.name == "Сериал S01"
    assert [(_slash(p), size) for p, size in meta.files] == [
        ("Сериал S01/серия 1.bin", 300 * 1024), ("Сериал S01/серия 2.bin", 200 * 1024)]


def test_multi_file_without_subfolder_lands_in_save_dir(make_engine, tmp_path, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    dl = tmp_path / "dl"
    dl.mkdir()
    (dl / "чужой.txt").write_text("x")
    leech = make_engine("leech")
    tid = leech.add_torrent_file(payload.torrent, str(dl), subfolder=False)
    _download(seed, leech, tid)
    assert (dl / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert not (dl / "Сериал S01").exists()
    assert [f.path for f in leech.files(tid)] == ["серия 1.bin", "серия 2.bin"]
    assert leech.file_paths(tid) == [str(dl / "серия 1.bin"), str(dl / "серия 2.bin")]
    assert leech.content_path(tid) == str(dl)
    tops = leech.remove([tid])[tid]
    # Папка загрузки и чужой файл в ней — не торрента: в Корзину не попадают.
    assert str(dl) not in tops and str(dl / "чужой.txt") not in tops
    assert sorted(Path(p).name for p in tops) == ["серия 1.bin", "серия 2.bin"]
    assert all(Path(p).parent == dl for p in tops)


@pytest.mark.parametrize("name,expected", [("Movie.2001.mkv", "Movie.2001/Movie.2001.mkv"),
                                           ("README", "README/README")])
def test_single_file_with_subfolder(make_engine, tmp_path, name, expected):
    torrent, src, data = _single_file_torrent(tmp_path / "p", name)
    seed = make_engine("seed")
    seed.add_torrent_file(torrent, str(src), subfolder=False)  # данные лежат прямо в src
    dl = tmp_path / "dl"
    leech = make_engine("leech")
    tid = leech.add_torrent_file(torrent, str(dl))  # отдельная папка по умолчанию включена
    assert _slash(leech.files(tid)[0].path) == expected
    _download(seed, leech, tid)
    assert (dl / expected).read_bytes() == data
    assert leech.content_path(tid) == str(dl / expected.split("/")[0])
    assert leech.remove([tid])[tid] == [str(dl / expected.split("/")[0])]


def test_single_file_without_subfolder_stays_in_save_dir(make_engine, tmp_path):
    torrent, _src, _data = _single_file_torrent(tmp_path / "p", "Movie.2001.mkv")
    e = make_engine()
    dl = tmp_path / "dl"
    tid = e.add_torrent_file(torrent, str(dl), start=False, subfolder=False)
    assert [f.path for f in e.files(tid)] == ["Movie.2001.mkv"]
    assert e.content_path(tid) == str(dl)
    assert e.remove([tid])[tid] == [str(dl / "Movie.2001.mkv")]


def test_magnet_single_file_subfolder_applied_on_metadata(make_engine, tmp_path):
    torrent, src, data = _single_file_torrent(tmp_path / "p", "Movie.2001.mkv")
    seed = make_engine("seed")
    seed.add_torrent_file(torrent, str(src), subfolder=False)  # данные лежат прямо в src
    dl = tmp_path / "dl"
    leech = make_engine("leech")
    tid = leech.add_magnet(_magnet(torrent), str(dl))
    assert Storage(tmp_path / "leech").load_meta()[tid]["subfolder"] is True
    events = _download(seed, leech, tid)
    assert MetadataReceived(tid) in events
    assert (dl / "Movie.2001" / "Movie.2001.mkv").read_bytes() == data
    assert [_slash(f.path) for f in leech.files(tid)] == ["Movie.2001/Movie.2001.mkv"]


def _magnet_without_metadata(make_engine, tmp_path, payload, dl):
    """Magnet-ссылка с выключенной отдельной папкой добавлена, сведений нет, программа закрыта."""
    first = make_engine("leech")
    tid = first.add_magnet(_magnet(payload.torrent), str(dl), subfolder=False)
    assert first.files(tid) == []  # сведений ещё нет
    first.shutdown()
    return tid


def test_magnet_subfolder_applied_after_restart(make_engine, tmp_path, payload):
    dl = tmp_path / "dl"
    tid = _magnet_without_metadata(make_engine, tmp_path, payload, dl)
    assert Storage(tmp_path / "leech").load_meta()[tid] == {
        "subfolder": False, "subfolder_applied": False, "skip_programs": True}
    old = dl / "Сериал S01"
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech = make_engine("leech")
    apply = leech._apply_subfolder

    def apply_then_write(t):
        # Корневая папка торрента, будто в неё успели записаться куски до переименования.
        apply(t)
        (old / "пустая").mkdir(parents=True, exist_ok=True)

    leech._apply_subfolder = apply_then_write
    events = _download(seed, leech, tid)
    assert MetadataReceived(tid) in events
    assert (dl / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert [f.path for f in leech.files(tid)] == ["серия 1.bin", "серия 2.bin"]
    # После переименования всех файлов пустая прежняя корневая папка убрана.
    wait_until(lambda: not old.exists(), leech)
    assert Storage(tmp_path / "leech").load_meta()[tid] == {
        "subfolder": False, "subfolder_applied": True,
        "skip_programs": True, "skip_programs_applied": True}

    # Перезапуск со сведениями: правило уже применено и больше не применяется.
    leech.shutdown()
    again = make_engine("leech")
    assert again._renaming == {}  # rename_file не вызывался
    assert [f.path for f in again.files(tid)] == ["серия 1.bin", "серия 2.bin"]
    assert Storage(tmp_path / "leech").load_meta()[tid] == {
        "subfolder": False, "subfolder_applied": True,
        "skip_programs": True, "skip_programs_applied": True}
    again.remove([tid])
    assert tid not in Storage(tmp_path / "leech").load_meta()


def test_former_root_with_foreign_file_is_kept(make_engine, tmp_path, payload):
    dl = tmp_path / "dl"
    tid = _magnet_without_metadata(make_engine, tmp_path, payload, dl)
    old = dl / "Сериал S01"
    old.mkdir(parents=True)
    (old / "чужой.txt").write_text("x")
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech = make_engine("leech")
    _download(seed, leech, tid)
    wait_until(lambda: leech._renaming == {}, leech)
    assert (dl / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert (old / "чужой.txt").read_text() == "x"


@pytest.mark.parametrize("restart", [False, True])
def test_own_folder_named_like_torrent_root_is_kept(make_engine, tmp_path, payload, restart):
    # Пустые папки, которые были у пользователя до прихода сведений, программа не трогает.
    dl = tmp_path / "dl"
    old = dl / "Сериал S01"
    (old / "пустая").mkdir(parents=True)
    if restart:
        tid = _magnet_without_metadata(make_engine, tmp_path, payload, dl)
        leech = make_engine("leech")
    else:
        leech = make_engine("leech")
        tid = leech.add_magnet(_magnet(payload.torrent), str(dl), subfolder=False)
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    _download(seed, leech, tid)
    wait_until(lambda: leech._renaming == {}, leech)
    assert (dl / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert (old / "пустая").is_dir()


def test_subfolder_reapplied_when_metadata_was_not_saved(make_engine, tmp_path, payload):
    # Выбор отмечен применённым, но сведения не попали в данные возобновления (программа
    # закрылась сразу после их прихода): при новом приходе сведений правило применяется снова.
    dl = tmp_path / "dl"
    tid = _magnet_without_metadata(make_engine, tmp_path, payload, dl)
    Storage(tmp_path / "leech").save_meta({tid: {"subfolder": False, "subfolder_applied": True,
                                                 "skip_programs": True,
                                                 "skip_programs_applied": True}})
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    leech = make_engine("leech")
    assert Storage(tmp_path / "leech").load_meta()[tid]["subfolder_applied"] is False
    assert Storage(tmp_path / "leech").load_meta()[tid]["skip_programs_applied"] is False
    _download(seed, leech, tid)
    assert (dl / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert [f.path for f in leech.files(tid)] == ["серия 1.bin", "серия 2.bin"]
    assert Storage(tmp_path / "leech").load_meta()[tid]["subfolder_applied"] is True


def test_renames_survive_restart(make_engine, tmp_path, payload):
    dl = tmp_path / "dl"
    shutil.copytree(payload.parent / "Сериал S01", dl)  # файлы прямо в папке загрузки
    e = make_engine("data")
    tid = e.add_torrent_file(payload.torrent, str(dl), subfolder=False)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    e.shutdown()
    again = make_engine("data")
    assert [f.path for f in again.files(tid)] == ["серия 1.bin", "серия 2.bin"]
    wait_until(lambda: _view(again, tid).progress == 1.0, again)


def test_relocate_points_to_new_folder_and_rechecks(make_engine, tmp_path, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    dl1, dl2, dl3 = tmp_path / "dl1", tmp_path / "dl2", tmp_path / "dl3"
    leech = make_engine("leech")
    tid = leech.add_torrent_file(payload.torrent, str(dl1))
    _download(seed, leech, tid)
    seed.shutdown()  # раздающего нет: докачать заново неоткуда
    shutil.copytree(dl1, dl2)

    leech.relocate(tid, str(dl2))
    wait_until(lambda: _view(leech, tid).save_path == str(dl2)
               and _view(leech, tid).state == "seeding", leech)
    assert _view(leech, tid).progress == 1.0
    assert leech.file_paths(tid)[0] == str(dl2 / "Сериал S01" / "серия 1.bin")

    # Проверка действительно читает новую папку: в пустой папке ничего нет.
    dl3.mkdir()
    leech.relocate(tid, str(dl3))
    wait_until(lambda: _view(leech, tid).save_path == str(dl3)
               and _view(leech, tid).state not in ("checking", "seeding"), leech)
    assert _view(leech, tid).progress == 0.0
    assert (dl1 / "Сериал S01" / "серия 1.bin").read_bytes() == payload.file1_bytes  # не переносили


def test_folder_not_found_error_kind_and_relocate_clears_it(make_engine, tmp_path, payload):
    # Вместо папки сохранения лежит файл: на Windows libtorrent даёт system 267 (ERROR_DIRECTORY).
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    blocker = tmp_path / "blocker"
    blocker.write_text("x")
    leech = make_engine("leech")
    tid = leech.add_torrent_file(payload.torrent, str(blocker / "dl"))
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: _view(leech, tid).state == "error", seed, leech)
    assert _view(leech, tid).error_kind == "not_found"
    seed.shutdown()

    dl = tmp_path / "dl"
    shutil.copytree(payload.parent, dl)
    leech.relocate(tid, str(dl))
    wait_until(lambda: _view(leech, tid).state == "seeding", leech)
    assert _view(leech, tid).error_kind == "" and _view(leech, tid).error == ""


def test_error_kind_table():
    assert error_kind(0, "system") == ""
    assert error_kind(5, "system") == "no_access" and error_kind(13, "generic") == "no_access"
    assert error_kind(2, "system") == "not_found" and error_kind(3, "system") == "not_found"
    assert error_kind(267, "system") == "not_found"
    assert error_kind(2, "generic") == "not_found"
    assert error_kind(112, "system") == "disk_full" and error_kind(39, "system") == "disk_full"
    assert error_kind(28, "generic") == "disk_full"
    assert error_kind(999, "libtorrent") == "other"
    assert error_kind(5, "libtorrent") == "other"


def test_content_path_and_magnet_uri(make_engine, tmp_path, payload):
    e = make_engine()
    dl = tmp_path / "dl"
    tid = e.add_torrent_file(payload.torrent, str(dl), start=False)
    assert e.content_path(tid) == str(dl / "Сериал S01")
    assert e.magnet_uri(tid).startswith("magnet:?xt=")
    assert tid in e.magnet_uri(tid)
    magnet = e.add_magnet("magnet:?xt=urn:btih:" + "ab" * 20, str(dl), start=False)
    assert e.content_path(magnet) == str(dl)  # сведений нет — папка сохранения
    assert e.content_path("0" * 40) is None
    assert e.magnet_uri("0" * 40) == ""


def test_folder_listing_skipped_on_network_paths(monkeypatch):
    from torrentclient import engine

    def must_not_list(path):
        raise AssertionError("сетевую папку нельзя читать в потоке окна")

    monkeypatch.setattr(engine.os, "listdir", must_not_list)
    monkeypatch.setattr(engine.winshell, "is_network_path", lambda path: True)
    assert engine._dir_names(r"\server\share\dl") is None


def test_same_folder_ignores_case_and_separators():
    from torrentclient.engine import _same_folder

    assert _same_folder("D:/Загрузки/", r"d:\загрузки")
    assert not _same_folder(r"D:\Загрузки", r"D:\Другое")
    assert not _same_folder(None, r"D:\Загрузки")
