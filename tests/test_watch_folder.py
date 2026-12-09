"""Папка-наблюдатель: какие файлы новые и как они помечаются."""

import pytest

from torrentclient.watch_folder import mark, new_torrents


def test_new_torrents_only_plain_torrent_files(tmp_path):
    (tmp_path / "a.torrent").write_bytes(b"x")
    (tmp_path / "B.TORRENT").write_bytes(b"x")
    (tmp_path / "c.torrent.added").write_bytes(b"x")
    (tmp_path / "d.torrent.bad").write_bytes(b"x")
    (tmp_path / "e.txt").write_bytes(b"x")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "f.torrent").write_bytes(b"x")
    names = sorted(p.rsplit("\\", 1)[-1].rsplit("/", 1)[-1] for p in new_torrents(str(tmp_path)))
    assert names == ["B.TORRENT", "a.torrent"]


def test_missing_folder_is_empty(tmp_path):
    assert new_torrents(str(tmp_path / "нет")) == []


def test_mark(tmp_path):
    f = tmp_path / "a.torrent"
    f.write_bytes(b"x")
    mark(str(f), ".added")
    assert (tmp_path / "a.torrent.added").exists() and not f.exists()
    g = tmp_path / "b.torrent"
    g.write_bytes(b"x")
    (tmp_path / "b.torrent.added").write_bytes(b"old")
    mark(str(g), ".added")  # уже есть такой — не затирать, взять другое имя
    assert not g.exists()
    assert len(list(tmp_path.glob("b.torrent.added*"))) == 2


# --- 0.6.4: файл, который ещё копируется ---

def test_settled_needs_the_same_snapshot_twice(tmp_path):
    from torrentclient.watch_folder import settled, snapshot
    a = tmp_path / "a.torrent"
    a.write_bytes(b"x")
    first = snapshot([str(a)])
    assert settled([str(a)], {}) == []  # раньше не видели
    assert settled([str(a)], first) == [str(a)]
    a.write_bytes(b"xx")  # ещё дописывается
    assert settled([str(a)], first) == []
    gone = tmp_path / "gone.torrent"
    assert snapshot([str(gone)]) == {}
