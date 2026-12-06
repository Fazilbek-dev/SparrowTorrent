from torrentclient.args import AddRequest, parse_args


def test_parse_args_file_and_magnet(tmp_path):
    f = tmp_path / "Фильм 2026.torrent"
    f.write_bytes(b"d4:infod...e")
    reqs = parse_args(["prog", str(f), "MAGNET:?xt=urn:btih:" + "a" * 40])
    assert reqs == [AddRequest("file", str(f)), AddRequest("magnet", "MAGNET:?xt=urn:btih:" + "a" * 40)]


def test_parse_args_ignores_unknown(tmp_path):
    assert parse_args(["prog", str(tmp_path / "missing.torrent"), "--flag", "readme.txt"]) == []
