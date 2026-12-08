import json

from torrentclient import storage as storage_mod
from torrentclient.storage import Storage, atomic_write, data_root, default_root


def test_resume_roundtrip_and_delete(tmp_path):
    st = Storage(tmp_path)
    st.save_resume("ab" * 20, b"x")
    st.save_torrent_file("ab" * 20, b"t")
    assert st.load_all_resume() == [("ab" * 20, b"x")]
    st.delete_torrent("ab" * 20)
    assert st.load_all_resume() == []
    assert not (tmp_path / "torrents" / ("ab" * 20 + ".torrent")).exists()


def test_atomic_write_leaves_no_temp_files(tmp_path):
    atomic_write(tmp_path / "a.json", b"1")
    atomic_write(tmp_path / "a.json", b"2")
    assert [p.name for p in tmp_path.iterdir()] == ["a.json"]
    assert (tmp_path / "a.json").read_bytes() == b"2"


def test_session_roundtrip(tmp_path):
    st = Storage(tmp_path)
    assert st.load_session() is None
    st.save_session(b"state")
    assert st.load_session() == b"state"


def test_logs_dir_is_created(tmp_path):
    assert Storage(tmp_path).logs_dir == tmp_path / "logs"
    assert (tmp_path / "logs").is_dir()


def test_delete_unknown_torrent_is_noop(tmp_path):
    Storage(tmp_path).delete_torrent("cd" * 20)


def test_default_root_uses_appdata(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert default_root() == tmp_path / "SparrowTorrent"


def test_meta_roundtrip_missing_and_corrupt(tmp_path):
    st = Storage(tmp_path)
    assert st.load_meta() == {}
    st.save_meta({"ab": {"priority": "high", "subfolder": True}})
    assert Storage(tmp_path).load_meta() == {"ab": {"priority": "high", "subfolder": True}}
    (tmp_path / "meta.json").write_text("[1]", encoding="utf-8")
    assert st.load_meta() == {} and (tmp_path / "meta.json.bad").exists()


def test_meta_non_object_values_are_corrupt(tmp_path):
    st = Storage(tmp_path)
    (tmp_path / "meta.json").write_text('{"ab": 5}', encoding="utf-8")
    assert st.load_meta() == {} and (tmp_path / "meta.json.bad").exists()


def test_default_root_name(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert default_root() == tmp_path / "SparrowTorrent"
    assert not (tmp_path / "SparrowTorrent").exists()  # только путь, до Storage ничего не создаётся


# --- Перенос папки данных из %APPDATA%\TorrentClient (0.4.0 и старше) ---

def _old_data(appdata):
    """Папка данных старой версии: настройки, данные возобновления, meta.json."""
    old = appdata / "TorrentClient"
    st = Storage(old)
    st.save_settings(st.load_settings())
    st.save_resume("ab" * 20, b"resume")
    st.save_meta({"ab" * 20: {"priority": "high"}})
    return old


def test_migrate_moves_old_folder(tmp_path):
    old = _old_data(tmp_path)
    root = data_root(tmp_path, migrate=True)
    assert root == tmp_path / "SparrowTorrent"
    assert not old.exists()
    assert (root / "settings.json").is_file()
    assert (root / "resume" / ("ab" * 20 + ".resume")).read_bytes() == b"resume"
    assert json.loads((root / "meta.json").read_text(encoding="utf-8")) == {
        "ab" * 20: {"priority": "high"}}
    assert Storage(root).load_all_resume() == [("ab" * 20, b"resume")]  # программа их видит


def test_without_migrate_old_folder_is_used_as_is(tmp_path):
    old = _old_data(tmp_path)
    assert data_root(tmp_path, migrate=False) == old
    assert old.is_dir() and not (tmp_path / "SparrowTorrent").exists()


def test_both_folders_new_wins_old_untouched(tmp_path):
    old = _old_data(tmp_path)
    new = tmp_path / "SparrowTorrent"
    new.mkdir()
    before = sorted(p.relative_to(old) for p in old.rglob("*"))
    assert data_root(tmp_path, migrate=True) == new
    assert sorted(p.relative_to(old) for p in old.rglob("*")) == before


def test_no_folders_new_path_not_created(tmp_path):
    assert data_root(tmp_path, migrate=True) == tmp_path / "SparrowTorrent"
    assert list(tmp_path.iterdir()) == []


def test_locked_old_folder_falls_back_and_retries_later(tmp_path, monkeypatch):
    old = _old_data(tmp_path)

    def locked(src, dst):
        raise PermissionError(32, "файл занят", str(src))

    monkeypatch.setattr(storage_mod.os, "rename", locked)
    assert data_root(tmp_path, migrate=True) == old
    assert storage_mod.last_migration_error() is not None
    assert Storage(old).load_all_resume() == [("ab" * 20, b"resume")]
    monkeypatch.undo()  # при следующем запуске файл свободен — перенос
    assert data_root(tmp_path, migrate=True) == tmp_path / "SparrowTorrent"
    assert storage_mod.last_migration_error() is None
    assert not old.exists()
