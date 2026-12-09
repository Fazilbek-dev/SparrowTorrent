"""Перенос торрентов из qBittorrent / uTorrent в движок (0.6.2)."""

import shutil
from pathlib import Path

import pytest
from conftest import make_payload, wait_until

from tests.import_data import places, resume_of, tree, write_qbt, write_ut
from torrentclient.engine import (
    AlreadyAddedError,
    StorageMoved,
    TorrentFinished,
    describe_torrent,
)
from torrentclient.importers import find
from torrentclient.settings import Settings

NAME = "Сериал S01"
SIZE = 500 * 1024


def _view(e, tid):
    return next(v for v in e.torrents() if v.tid == tid)


def _entry(pl, program="qbittorrent"):
    [f] = [f for f in find(pl, describe_torrent) if f.program == program]
    [entry] = f.entries
    return entry


def _ut(path: Path, **over) -> dict:
    values = {"caption": NAME, "path": str(path), "started": 1, "completed_on": 1700000000,
              "downloaded": SIZE, "uploaded": 0, "prio": bytes([8, 8])}
    values.update(over)
    return values


@pytest.fixture
def payload(tmp_path):
    return make_payload(tmp_path / "files", NAME)


def test_qbt_finished_torrent_comes_over_without_check(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    # Тот же размер, другие байты: полная проверка нашла бы испорченную часть.
    f1 = payload.parent / NAME / "серия 1.bin"
    data = bytearray(f1.read_bytes())
    data[0] ^= 0xFF
    f1.write_bytes(bytes(data))
    e = make_engine()
    tid = e.import_entry(_entry(pl), None)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    assert _view(e, tid).progress == 1.0
    assert Path(_view(e, tid).save_path) == payload.parent
    assert f1.read_bytes() == bytes(data)


def test_qbt_stopped_stays_stopped(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    r = resume_of(payload, str(payload.parent))
    r[b"paused"], r[b"auto_managed"] = 1, 0
    write_qbt(pl, payload, r)
    e = make_engine()
    tid = e.import_entry(_entry(pl), None)
    wait_until(lambda: _view(e, tid).state == "paused", e)


def test_qbt_temp_folder_goes_to_target_when_finished(make_engine, tmp_path, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    temp, final = tmp_path / "temp", tmp_path / "final"
    temp.mkdir()
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(temp)), savePath=str(final),
              downloadPath=str(temp))
    leech = make_engine("leech")
    tid = leech.import_entry(_entry(pl), None)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, StorageMoved) for ev in events), leech, seed,
               events=events, timeout=60)
    assert (final / NAME / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_qbt_magnet_without_metadata(make_engine, tmp_path, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(tmp_path / "dl")), torrent_file=False)
    entry = _entry(pl)
    assert entry.magnet
    leech = make_engine("leech")
    tid = leech.import_entry(entry, None)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events), leech, seed,
               events=events, timeout=60)
    assert (tmp_path / "dl" / NAME / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_ut_renamed_folder_finds_its_files(make_engine, tmp_path, payload):
    renamed = payload.parent / "Мой сериал"
    (payload.parent / NAME).rename(renamed)
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(renamed)}, {f"{NAME}.torrent": payload.torrent})
    e = make_engine()
    tid = e.import_entry(_entry(pl, "utorrent"), None)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    assert _view(e, tid).progress == 1.0
    assert not (payload.parent / NAME).exists()  # ничего не скачано заново рядом
    assert (renamed / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_ut_skipped_file_stays_skipped(make_engine, tmp_path, payload):
    (payload.parent / NAME / "серия 2.bin").unlink()
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(payload.parent / NAME, prio=bytes([8, 0]))},
             {f"{NAME}.torrent": payload.torrent})
    e = make_engine()
    tid = e.import_entry(_entry(pl, "utorrent"), None)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    assert [f.priority for f in e.files(tid)][1] == 0
    assert not (payload.parent / NAME / "серия 2.bin").exists()


def test_ut_stopped_is_checked_and_stays_stopped(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(payload.parent / NAME, started=0)},
             {f"{NAME}.torrent": payload.torrent})
    e = make_engine()
    tid = e.import_entry(_entry(pl, "utorrent"), None)
    wait_until(lambda: _view(e, tid).state == "paused" and _view(e, tid).progress == 1.0, e)


def test_import_twice(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    e = make_engine()
    tid = e.import_entry(_entry(pl), None)
    with pytest.raises(AlreadyAddedError) as err:
        e.import_entry(_entry(pl), None)
    assert err.value.tid == tid


def test_category_is_kept_without_moving(make_engine, tmp_path, payload):
    cats = [{"id": "c1", "name": "Сериалы", "path": str(tmp_path / "Сериалы"), "kind": ""}]
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)))
    e = make_engine("data", Settings(categories=cats))
    tid = e.import_entry(_entry(pl), "c1")
    assert e.category(tid) == "c1"
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    assert Path(_view(e, tid).save_path) == payload.parent


def test_seed_limit_counts_from_import(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    r = resume_of(payload, str(payload.parent))
    r[b"total_uploaded"] = 3 * SIZE
    r[b"finished_time"] = 30 * 24 * 3600
    write_qbt(pl, payload, r)
    e = make_engine("data", Settings(seed_limit="ratio1", seed_after="remove"))
    tid = e.import_entry(_entry(pl), None)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    for _ in range(20):
        e.poll()
    assert tid in {v.tid for v in e.torrents()}


def test_other_program_data_is_untouched(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), category="Сериалы")
    other = make_payload(tmp_path / "other", "Другой")
    write_ut(pl.utorrent, {"Другой.torrent": _ut(other.parent / "Другой", caption="Другой")},
             {"Другой.torrent": other.torrent})
    root = tmp_path / "progs"
    before = tree(root)
    e = make_engine()
    for f in find(pl, describe_torrent):
        for entry in f.entries:
            e.import_entry(entry, None)
    wait_until(lambda: all(v.state == "seeding" for v in e.torrents()), e)
    e.shutdown()
    assert tree(root) == before


def test_imported_torrent_survives_restart(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    r = resume_of(payload, str(payload.parent))
    r[b"total_uploaded"] = 3 * SIZE
    write_qbt(pl, payload, r)
    e = make_engine("data")
    tid = e.import_entry(_entry(pl), None)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    e.shutdown()
    again = make_engine("data", Settings(seed_limit="ratio1", seed_after="remove"))
    wait_until(lambda: tid in {v.tid for v in again.torrents()}
               and _view(again, tid).state == "seeding", again)
    for _ in range(20):
        again.poll()
    assert tid in {v.tid for v in again.torrents()}
    assert again.imported_from(tid) == "qbittorrent"


def test_files_of_missing_torrent_are_downloaded_where_they_were(make_engine, tmp_path, payload):
    """Человек сам поставил галочку у торрента без файлов: качается туда же, а не куда-то ещё."""
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    old = tmp_path / "old"
    shutil.copytree(payload.parent, old)
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(old)))
    shutil.rmtree(old / NAME)
    entry = _entry(pl)
    assert entry.files_missing
    leech = make_engine("leech")
    tid = leech.import_entry(entry, None)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events), leech, seed,
               events=events, timeout=60)
    assert (old / NAME / "серия 1.bin").read_bytes() == payload.file1_bytes


# --- после итоговой проверки ---

def test_ut_stopped_unfinished_resumed_finishes(make_engine, tmp_path, payload):
    """Остановленный в uTorrent недокачанный: после проверки — пауза; «Продолжить» — докачан,
    с событием «Скачано» (уведомление, пометка «из интернета», перенос из временной папки)."""
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    part = tmp_path / "part"
    shutil.copytree(payload.parent, part)
    (part / NAME / "серия 2.bin").unlink()
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(part / NAME, started=0, completed_on=0)},
             {f"{NAME}.torrent": payload.torrent})
    leech = make_engine("leech")
    tid = leech.import_entry(_entry(pl, "utorrent"), None)
    wait_until(lambda: _view(leech, tid).state == "paused" and _view(leech, tid).progress > 0,
               leech)
    leech.resume([tid])
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events), leech, seed,
               events=events, timeout=60)


def _claim_first(resume: dict, n: int, total: int) -> None:
    """Данные возобновления libtorrent 2 «скачаны только первые n частей» (упакованные биты)."""
    bits = [i < n for i in range(total)]
    resume[b"pieces"] = bytes(sum(1 << (7 - k) for k in range(8) if i + k < total and bits[i + k])
                              for i in range(0, total, 8))
    resume.pop(b"trees", None)


def test_qbt_sparse_unfinished_file_is_trusted(make_engine, tmp_path, payload):
    """qBittorrent на libtorrent 1.2: недокачанный файл короче полного — не повод проверять."""
    import libtorrent as lt
    pl = places(tmp_path / "progs")
    r = resume_of(payload, str(payload.parent))
    ti = lt.load_torrent_buffer(open(payload.torrent, "rb").read()).ti
    plen = ti.piece_length()
    fs = ti.layout()
    regular = [i for i in range(fs.num_files())
               if not int(fs.file_flags(i)) & int(lt.file_storage.flag_pad_file)]
    first2 = ti.map_file(regular[1], 0, 0).piece  # первая часть второго файла
    _claim_first(r, first2 + 2, ti.num_pieces())
    write_qbt(pl, payload, r)
    f2 = payload.parent / NAME / "серия 2.bin"
    f2.write_bytes(f2.read_bytes()[:2 * plen])  # как разреженный файл старой версии
    f1 = payload.parent / NAME / "серия 1.bin"
    data = bytearray(f1.read_bytes())
    data[0] ^= 0xFF  # проверка нашла бы испорченную первую часть
    f1.write_bytes(bytes(data))
    e = make_engine()
    tid = e.import_entry(_entry(pl), None)
    wait_until(lambda: _view(e, tid).state not in ("checking",) and _view(e, tid).progress > 0, e)
    assert e._handles[tid].status().pieces[0]


def test_qbt_stopped_with_missing_file_is_checked_then_paused(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    r = resume_of(payload, str(payload.parent))
    r[b"paused"], r[b"auto_managed"] = 1, 0
    write_qbt(pl, payload, r)
    (payload.parent / NAME / "серия 2.bin").unlink()
    e = make_engine()
    tid = e.import_entry(_entry(pl), None)
    wait_until(lambda: _view(e, tid).state == "paused" and 0.5 < _view(e, tid).progress < 1, e)


def test_ut_unfinished_suffix_and_renamed_file(make_engine, tmp_path, payload):
    """«.!ut» у недокачанного и файл, переименованный в uTorrent: данные найдены, ничего не
    качается заново; по окончании «.!ut» снимается, переименование остаётся."""
    folder = payload.parent / NAME
    (folder / "серия 2.bin").rename(folder / "серия 2.bin.!ut")
    (folder / "серия 1.bin").rename(folder / "первая.bin")
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(folder, completed_on=0,
                                                  targets=[[0, str(folder / "первая.bin")]])},
             {f"{NAME}.torrent": payload.torrent})
    entry = _entry(pl, "utorrent")
    assert not entry.files_missing
    e = make_engine()
    tid = e.import_entry(entry, None)
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    wait_until(lambda: (folder / "серия 2.bin").exists(), e)
    assert not (folder / "серия 2.bin.!ut").exists()
    assert (folder / "первая.bin").read_bytes() == payload.file1_bytes
    assert not (folder / "серия 1.bin").exists()


def test_qbt_per_torrent_limits_are_not_carried(make_engine, tmp_path, payload):
    import libtorrent as lt
    pl = places(tmp_path / "progs")
    r = resume_of(payload, str(payload.parent))
    r[b"upload_rate_limit"] = 1000
    r[b"download_rate_limit"] = 1000
    r[b"super_seeding"] = 1
    r[b"share_mode"] = 1
    write_qbt(pl, payload, r)
    e = make_engine()
    tid = e.import_entry(_entry(pl), None)
    h = e._handles[tid]
    assert h.upload_limit() <= 0 and h.download_limit() <= 0
    flags = int(h.flags())
    assert not flags & int(lt.torrent_flags.super_seeding)
    assert not flags & int(lt.torrent_flags.share_mode)


# --- 0.6.3 ---

def test_ut_resumed_during_check_is_not_paused_afterwards(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(payload.parent / NAME, started=0)},
             {f"{NAME}.torrent": payload.torrent})
    e = make_engine()
    tid = e.import_entry(_entry(pl, "utorrent"), None)
    e.resume([tid])  # человек нажал «Продолжить», пока идёт проверка
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    for _ in range(10):
        e.poll()
    assert _view(e, tid).state == "seeding"


def test_ut_paused_during_check_stays_paused_and_resumes(make_engine, tmp_path, payload):
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(payload.parent / NAME, started=0)},
             {f"{NAME}.torrent": payload.torrent})
    e = make_engine()
    tid = e.import_entry(_entry(pl, "utorrent"), None)
    e.pause([tid])
    e.resume([tid])
    e.pause([tid])
    wait_until(lambda: _view(e, tid).state == "paused", e)
    e.resume([tid])
    wait_until(lambda: _view(e, tid).state == "seeding", e)
    for _ in range(10):
        e.poll()
    assert _view(e, tid).state == "seeding"


def test_qbt_magnet_respects_separate_folder_choice(make_engine, tmp_path, payload):
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(tmp_path / "dl")), torrent_file=False)
    leech = make_engine("leech")
    tid = leech.import_entry(_entry(pl), None, subfolder=False)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = []
    wait_until(lambda: any(isinstance(ev, TorrentFinished) for ev in events), leech, seed,
               events=events, timeout=60)
    assert (tmp_path / "dl" / "серия 1.bin").read_bytes() == payload.file1_bytes


def test_vpn_blip_during_check_keeps_stopped_torrent_stopped(make_engine, tmp_path, payload):
    """Пропал и вернулся VPN, пока перенесённый остановленным торрент проверялся: решение
    «остановлен» не теряется — после проверки он на паузе (итоговая проверка 0.6.3)."""
    pl = places(tmp_path / "progs")
    write_ut(pl.utorrent, {f"{NAME}.torrent": _ut(payload.parent / NAME, started=0)},
             {f"{NAME}.torrent": payload.torrent})
    e = make_engine("data", Settings(hide_mode="vpn"))
    e.set_vpn_addresses(["127.0.0.1"])
    tid = e.import_entry(_entry(pl, "utorrent"), None)
    e.set_vpn_addresses(None)
    e.set_vpn_addresses(["127.0.0.1"])
    wait_until(lambda: _view(e, tid).state == "paused" and _view(e, tid).progress == 1.0, e)
    for _ in range(10):
        e.poll()
    assert _view(e, tid).state == "paused"
