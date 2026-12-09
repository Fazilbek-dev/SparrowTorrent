"""Поиск и чтение торрентов qBittorrent, uTorrent и BitTorrent (0.6.2). Без окон и сети."""

import json
import shutil
from pathlib import Path

import pytest

from tests.conftest import make_payload
from tests.import_data import info_hash, places, resume_of, tree, write_qbt, write_ut
from torrentclient import importers
from torrentclient.engine import describe_torrent
from torrentclient.importers import Places, find, running

NAME = "Сериал S01"
SIZE = 500 * 1024


@pytest.fixture
def pl(tmp_path) -> Places:
    return places(tmp_path / "progs")


@pytest.fixture
def payload(tmp_path):
    return make_payload(tmp_path / "files", NAME)


def _one(found, program):
    [f] = [f for f in found if f.program == program]
    return f


def test_nothing_installed(pl):
    assert find(pl, describe_torrent) == []


def test_default_places_come_from_environment(monkeypatch, tmp_path):
    monkeypatch.undo()  # без подмены из conftest
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "L"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "R"))
    assert Places.default() == Places(str(tmp_path / "L" / "qBittorrent"),
                                      str(tmp_path / "R" / "qBittorrent"),
                                      str(tmp_path / "R" / "uTorrent"),
                                      str(tmp_path / "R" / "BitTorrent"))


def test_real_places_are_not_read_in_tests():
    """conftest подменяет места программ пустыми временными папками."""
    p = Places.default()
    for x in (p.qbt_data, p.qbt_config, p.utorrent, p.bittorrent):
        assert "no-programs" in Path(x).parts, x


# --- qBittorrent ---

def test_qbt_seeding(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), name=NAME)
    f = _one(find(pl, describe_torrent), "qbittorrent")
    assert f.unsupported is None
    [e] = f.entries
    assert e.tid == info_hash(payload)
    assert (e.name, e.size, e.state) == (NAME, SIZE, "seeding")
    assert Path(e.save_path) == payload.parent
    assert e.resume and e.torrent == Path(payload.torrent).read_bytes()
    assert e.magnet is None and e.target_dir is None and e.category is None
    assert not e.files_missing and not e.broken


def test_qbt_stopped_4x(pl, payload):
    r = resume_of(payload, str(payload.parent))
    r[b"paused"], r[b"auto_managed"] = 1, 0
    write_qbt(pl, payload, r)
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].state == "paused"


def test_qbt_queued_pause_is_not_stopped(pl, payload):
    """Пауза очереди (auto_managed) — не остановка человеком."""
    r = resume_of(payload, str(payload.parent))
    r[b"paused"], r[b"auto_managed"] = 1, 1
    write_qbt(pl, payload, r)
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].state == "seeding"


@pytest.mark.parametrize("key", ["stopped", "paused"])
def test_qbt_stopped_by_own_key(pl, payload, key):
    """qBittorrent 5 («Остановить») и старые версии — собственный ключ поверх флагов."""
    r = resume_of(payload, str(payload.parent))
    r[b"paused"], r[b"auto_managed"] = 0, 1
    write_qbt(pl, payload, r, **{key: 1})
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].state == "paused"


def test_qbt_downloading_in_temp_folder(pl, payload, tmp_path):
    temp = tmp_path / "temp"
    temp.mkdir()
    r = resume_of(payload, str(temp))
    r[b"total_downloaded"] = 0
    write_qbt(pl, payload, r, savePath=str(tmp_path / "final"), downloadPath=str(temp))
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    assert e.state == "downloading"
    assert Path(e.save_path) == temp
    assert Path(e.target_dir) == tmp_path / "final"
    assert not e.files_missing  # ещё ничего не скачано


def test_qbt_finished_torrent_has_no_target(pl, payload, tmp_path):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)),
              savePath=str(tmp_path / "elsewhere"), downloadPath=str(tmp_path / "temp"))
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].target_dir is None


@pytest.mark.parametrize("cats", [{"Сериалы": {"save_path": "E:/Сериалы"}},
                                  {"Сериалы": "E:/Сериалы"}])
def test_qbt_category(pl, payload, cats):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), category="Сериалы")
    Path(pl.qbt_config).mkdir(parents=True)
    Path(pl.qbt_config, "categories.json").write_text(json.dumps(cats), encoding="utf-8")
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    assert e.category == "Сериалы"
    assert Path(e.category_path) == Path("E:/Сериалы")


def test_qbt_category_without_folder(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), category="Разное")
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    assert (e.category, e.category_path) == ("Разное", "")


def test_qbt_magnet_without_metadata(pl, payload, tmp_path):
    r = resume_of(payload, str(tmp_path / "nowhere"))
    write_qbt(pl, payload, r, torrent_file=False, name="Пока без сведений")
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    ih = info_hash(payload)
    assert e.tid == ih
    assert e.torrent is None
    assert e.magnet.startswith(f"magnet:?xt=urn:btih:{ih}")
    assert e.name == "Пока без сведений"
    assert not e.broken


def test_qbt_info_inside_resume(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), torrent_file=False,
              keep_info=True)
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    assert e.tid == info_hash(payload)
    assert e.magnet is None and e.torrent is None and e.resume
    assert (e.name, e.size, e.state) == (NAME, SIZE, "seeding")


def test_qbt_sqlite_is_not_supported(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    Path(pl.qbt_config).mkdir(parents=True)
    Path(pl.qbt_config, "qBittorrent.ini").write_text(
        "[BitTorrent]\nSession\\ResumeDataStorageType=SQLite\n", encoding="utf-8")
    f = _one(find(pl, describe_torrent), "qbittorrent")
    assert (f.unsupported, f.entries) == ("sqlite", [])


def test_qbt_files_missing(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    shutil.rmtree(payload.parent / NAME)
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].files_missing


def test_qbt_broken_record_does_not_hide_others(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    Path(pl.qbt_data, "BT_backup", "0" * 40 + ".fastresume").write_bytes(b"garbage")
    entries = _one(find(pl, describe_torrent), "qbittorrent").entries
    assert [e.broken for e in entries] == [False, True] or [e.broken for e in entries] == [True,
                                                                                         False]
    assert any(e.name == "0" * 40 + ".fastresume" for e in entries if e.broken)


# --- uTorrent / BitTorrent ---

def _ut_values(path: Path, **over) -> dict:
    values = {"caption": NAME, "path": str(path), "started": 1, "completed_on": 1700000000,
              "downloaded": SIZE, "uploaded": 3 * SIZE, "prio": bytes([8, 8])}
    values.update(over)
    return values


def test_ut_multi_file(pl, payload):
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME)},
             {f"{NAME}.torrent": payload.torrent})
    f = _one(find(pl, describe_torrent), "utorrent")
    [e] = f.entries
    assert e.tid == info_hash(payload)
    assert (e.name, e.size, e.state) == (NAME, SIZE, "seeding")
    assert Path(e.save_path) == payload.parent
    assert e.root_name is None and e.resume is None and e.file_priorities is None
    assert e.torrent == Path(payload.torrent).read_bytes()
    assert not e.files_missing and not e.broken


def test_ut_renamed_folder(pl, payload):
    renamed = payload.parent / "Мой сериал"
    (payload.parent / NAME).rename(renamed)
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(renamed)},
             {f"{NAME}.torrent": payload.torrent})
    [e] = _one(find(pl, describe_torrent), "utorrent").entries
    assert (Path(e.save_path), e.root_name) == (payload.parent, "Мой сериал")
    assert not e.files_missing


def test_ut_single_file(pl, tmp_path):
    import libtorrent as lt
    folder = tmp_path / "one"
    folder.mkdir()
    (folder / "фильм.mkv").write_bytes(b"x" * 70000)
    ct = lt.create_torrent(lt.list_files(str(folder / "фильм.mkv")))
    lt.set_piece_hashes(ct, str(folder))
    t = tmp_path / "фильм.torrent"
    t.write_bytes(lt.bencode(ct.generate()))
    write_ut(pl.utorrent, {"фильм.torrent": _ut_values(folder / "фильм.mkv", caption="фильм",
                                                       prio=bytes([8]))},
             {"фильм.torrent": str(t)})
    [e] = _one(find(pl, describe_torrent), "utorrent").entries
    assert (Path(e.save_path), e.root_name, e.size) == (folder, None, 70000)
    assert not e.files_missing


def test_ut_skipped_files_label_and_stopped(pl, payload):
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME, started=0,
                                                         completed_on=0, prio=bytes([8, 128]),
                                                         label="Сериалы")},
             {f"{NAME}.torrent": payload.torrent})
    [e] = _one(find(pl, describe_torrent), "utorrent").entries
    assert e.file_priorities == [4, 0]
    assert e.category == "Сериалы"
    assert e.state == "paused"


def test_ut_downloading_and_labels_list(pl, payload):
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME, completed_on=0,
                                                         labels=[b"Video", b"Other"])},
             {f"{NAME}.torrent": payload.torrent})
    [e] = _one(find(pl, describe_torrent), "utorrent").entries
    assert (e.state, e.category) == ("downloading", "Video")


def test_ut_files_missing(pl, payload, tmp_path):
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(tmp_path / "gone" / NAME)},
             {f"{NAME}.torrent": payload.torrent})
    assert _one(find(pl, describe_torrent), "utorrent").entries[0].files_missing


def test_ut_record_without_torrent_is_broken(pl, payload):
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME),
                           "lost.torrent": _ut_values(payload.parent / NAME, caption="lost")},
             {f"{NAME}.torrent": payload.torrent})
    entries = _one(find(pl, describe_torrent), "utorrent").entries
    assert {(e.name, e.broken) for e in entries} == {(NAME, False), ("lost", True)}


def test_bittorrent_has_the_utorrent_format(pl, payload):
    write_ut(pl.bittorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME)},
             {f"{NAME}.torrent": payload.torrent})
    found = find(pl, describe_torrent)
    assert [f.program for f in found] == ["bittorrent"]
    assert found[0].entries[0].tid == info_hash(payload)


def test_order_of_programs(pl, payload):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    for folder in (pl.bittorrent, pl.utorrent):
        write_ut(folder, {f"{NAME}.torrent": _ut_values(payload.parent / NAME)},
                 {f"{NAME}.torrent": payload.torrent})
    assert [f.program for f in find(pl, describe_torrent)] == ["qbittorrent", "utorrent",
                                                              "bittorrent"]


def test_reading_changes_nothing(pl, payload, tmp_path):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), category="Сериалы")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME)},
             {f"{NAME}.torrent": payload.torrent})
    root = tmp_path / "progs"
    before = tree(root)
    find(pl, describe_torrent)
    assert tree(root) == before


# --- запущена ли программа ---

def test_running():
    names = lambda: {"explorer.exe", "qbittorrent.exe"}  # noqa: E731
    assert running("qbittorrent", names)
    assert not running("utorrent", names)
    assert importers.PROGRAM_NAMES == {"qbittorrent": "qBittorrent", "utorrent": "uTorrent",
                                       "bittorrent": "BitTorrent"}


def test_process_names_sees_this_python():
    assert "python.exe" in importers.process_names()


def test_ut_suffix_and_targets_count_as_present(pl, payload):
    folder = payload.parent / NAME
    (folder / "серия 2.bin").rename(folder / "серия 2.bin.!ut")
    (folder / "серия 1.bin").rename(folder / "первая.bin")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(folder, completed_on=0,
                                                         targets=[[0, str(folder / "первая.bin")]])},
             {f"{NAME}.torrent": payload.torrent})
    [e] = _one(find(pl, describe_torrent), "utorrent").entries
    assert not e.files_missing
    assert e.renames == {0: str(Path(NAME, "первая.bin")), 1: str(Path(NAME, "серия 2.bin.!ut"))}
    assert e.unsuffix == {1: str(Path(NAME, "серия 2.bin"))}



def test_qbt_partial_pieces_are_not_finished(pl, payload):
    """libtorrent 2: упакованные биты; первая часть не скачана — не «раздаётся»."""
    r = resume_of(payload, str(payload.parent))
    r[b"pieces"] = b"\x7f" + r[b"pieces"][1:]
    write_qbt(pl, payload, r)
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].state == "downloading"


def test_qbt_libtorrent_12_format(pl, payload):
    """qBittorrent на libtorrent 1.2: байт на часть."""
    import libtorrent as lt
    n = lt.load_torrent_buffer(Path(payload.torrent).read_bytes()).ti.num_pieces()
    r = resume_of(payload, str(payload.parent))
    r[b"file-version"] = 1
    r[b"pieces"] = b"\x01" * n
    write_qbt(pl, payload, r)
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].state == "seeding"
    r[b"pieces"] = b"\x01" * (n - 1) + b"\x00"
    write_qbt(pl, payload, r)
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].state == "downloading"


# --- 0.6.4 ---

def test_ut_only_zero_means_stopped(pl, payload):
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME, started=2)},
             {f"{NAME}.torrent": payload.torrent})
    assert _one(find(pl, describe_torrent), "utorrent").entries[0].state == "seeding"
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut_values(payload.parent / NAME, started=0)},
             {f"{NAME}.torrent": payload.torrent})
    assert _one(find(pl, describe_torrent), "utorrent").entries[0].state == "paused"


def _ini(pl, text):
    Path(pl.qbt_config).mkdir(parents=True, exist_ok=True)
    Path(pl.qbt_config, "qBittorrent.ini").write_text(text, encoding="utf-8")


def _atm(pl, payload, tmp_path, category=None, cats=None):
    """Недокачанный торрент qBittorrent с автоуправлением во временной папке (без qBt-savePath)."""
    temp = tmp_path / "qtemp"
    temp.mkdir(exist_ok=True)
    (tmp_path / "qdl").mkdir(exist_ok=True)
    r = resume_of(payload, str(temp))
    write_qbt(pl, payload, r, **({"category": category} if category else {}))
    _ini(pl, "[BitTorrent]\nSession\\DefaultSavePath=" + str(tmp_path / "qdl").replace("\\", "/")
         + "\nSession\\TempPath=" + str(temp).replace("\\", "/")
         + "\nSession\\TempPathEnabled=true\n")
    if cats is not None:
        Path(pl.qbt_config, "categories.json").write_text(json.dumps(cats), encoding="utf-8")
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    return e


def test_qbt_atm_without_category_goes_to_default_folder(pl, payload, tmp_path):
    assert Path(_atm(pl, payload, tmp_path).target_dir) == tmp_path / "qdl"


def test_qbt_atm_category_full_path(pl, payload, tmp_path):
    e = _atm(pl, payload, tmp_path, "Сериалы", {"Сериалы": {"save_path": "E:/Сериалы"}})
    assert Path(e.target_dir) == Path("E:/Сериалы")


def test_qbt_atm_category_relative_and_empty(pl, payload, tmp_path):
    e = _atm(pl, payload, tmp_path, "Сериалы", {"Сериалы": {"save_path": "tv"}})
    assert Path(e.target_dir) == tmp_path / "qdl" / "tv"
    e = _atm(pl, payload, tmp_path, "Сериалы", {"Сериалы": {"save_path": ""}})
    assert Path(e.target_dir) == tmp_path / "qdl" / "Сериалы"


def test_qbt_atm_old_ini_keys(pl, payload, tmp_path):
    temp = tmp_path / "qtemp"
    temp.mkdir()
    (tmp_path / "old").mkdir()
    write_qbt(pl, payload, resume_of(payload, str(temp)))
    _ini(pl, "[Preferences]\nDownloads\\SavePath=" + str(tmp_path / "old").replace("\\", "/")
         + "\nDownloads\\TempPath=" + str(temp).replace("\\", "/")
         + "\nDownloads\\TempPathEnabled=true\n")
    [e] = _one(find(pl, describe_torrent), "qbittorrent").entries
    assert Path(e.target_dir) == tmp_path / "old"


def test_qbt_atm_finished_or_outside_temp_has_no_target(pl, payload, tmp_path):
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    _ini(pl, "[BitTorrent]\nSession\\DefaultSavePath=D:/qdl\nSession\\TempPath="
         + str(payload.parent).replace("\\", "/") + "\nSession\\TempPathEnabled=true\n")
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].target_dir is None



def test_qbt_ini_non_ascii_and_missing_default(pl, payload, tmp_path):
    """Qt без кодировки пишет не-ASCII как \\xHHHH; путь, которого нет, назначением не
    становится (итоговая проверка 0.6.4)."""
    from torrentclient.importers import _ini_path
    assert _ini_path("C:/Users/\\x418\\x432\\x430\\x43d/Downloads") == str(
        Path("C:/Users/Иван/Downloads"))
    assert _ini_path("C:\\\\xampp\\\\dl") == str(Path("C:/xampp/dl"))
    temp = tmp_path / "qtemp"
    temp.mkdir()
    write_qbt(pl, payload, resume_of(payload, str(temp)))
    Path(pl.qbt_config).mkdir(parents=True, exist_ok=True)
    Path(pl.qbt_config, "qBittorrent.ini").write_text(
        "[BitTorrent]\nSession\\DefaultSavePath=" + str(tmp_path / "нет такой").replace("\\", "/")
        + "\nSession\\TempPath=" + str(temp).replace("\\", "/")
        + "\nSession\\TempPathEnabled=true\n", encoding="utf-8")
    assert _one(find(pl, describe_torrent), "qbittorrent").entries[0].target_dir is None
