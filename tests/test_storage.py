from torrentclient.storage import Storage, atomic_write, default_root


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
    assert default_root() == tmp_path / "TorrentClient"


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
    assert default_root() == tmp_path / "TorrentClient"
