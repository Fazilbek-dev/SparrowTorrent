"""Категории: набор по умолчанию, проверка и подсказка по содержимому."""

from pathlib import Path

from torrentclient import categories, i18n
from torrentclient.categories import Category, by_id, content_kind, defaults, of, parse, suggest
from torrentclient.settings import Settings

GB = 1024 ** 3


def test_defaults():
    cats = defaults(r"D:\Загрузки")
    assert [c["id"] for c in cats] == ["video", "audio", "programs", "books", "other"]
    assert [c["kind"] for c in cats] == ["video", "audio", "programs", "books", "other"]
    assert cats[0]["name"] == "Фильмы"
    assert cats[0]["path"] == str(Path(r"D:\Загрузки") / "Фильмы")


def test_settings_get_defaults_and_keep_valid_entries():
    s = Settings.from_dict({"download_dir": r"E:\dl"})
    assert s.categories is None  # не меняли — набор по умолчанию на языке интерфейса
    assert [c.id for c in of(s)] == ["video", "audio", "programs", "books", "other"]
    assert of(s)[1].path == str(Path(r"E:\dl") / "Музыка")
    good = {"id": "games", "name": "Игры", "path": r"E:\Игры", "kind": ""}
    s = Settings.from_dict({"categories": [{"id": 5}, "x", good]})
    assert s.categories == [good]
    assert Settings.from_dict({"categories": []}).categories == []
    assert of(Settings.from_dict({"categories": []})) == []
    assert Settings.from_dict({"categories": "bad"}).categories is None


def test_default_names_follow_language():
    from torrentclient import i18n
    s = Settings()
    i18n.set_language("en")
    try:
        assert of(s)[0].name == "Movies"
    finally:
        i18n.set_language("ru")
    assert of(s)[0].name == "Фильмы"


def test_parse_drops_duplicates_and_bad_kind():
    raw = [{"id": "a", "name": "A", "path": "C:/a", "kind": "video"},
           {"id": "a", "name": "A2", "path": "C:/a2", "kind": ""},
           {"id": "b", "name": "B", "path": "C:/b", "kind": "weird"}]
    assert [c.id for c in parse(raw)] == ["a"]


def test_content_kind():
    film = [("Фильм/film.mkv", 2 * GB)] + [(f"Фильм/cover{i}.jpg", 300_000) for i in range(30)]
    assert content_kind(film) == "video"
    assert content_kind([("a/01.flac", 40_000_000), ("a/cover.jpg", 500_000)]) == "audio"
    assert content_kind([("g/setup.exe", 900_000_000), ("g/data.bin", 100_000_000)]) == "programs"
    assert content_kind([("win.iso", 4 * GB)]) == "programs"
    assert content_kind([("book.epub", 2_000_000)]) == "books"
    assert content_kind([("notes.txt", 1000)]) == "other"
    assert content_kind([]) == "other"


def test_suggest_falls_back():
    cats = parse(defaults("C:/dl"))
    assert suggest([("b.epub", 10)], cats) == "books"
    no_books = [c for c in cats if c.id != "books"]
    assert suggest([("b.epub", 10)], no_books) == "other"
    assert suggest([("b.epub", 10)], [c for c in no_books if c.id != "other"]) is None
    assert by_id(cats, "audio").name == "Музыка" and by_id(cats, "zzz") is None
    assert isinstance(by_id(cats, "video"), Category)


# --- перенос из других программ (0.6.2) ---

def test_find_or_add_matches_name_without_case(tmp_path):
    raw = [{"id": "c1", "name": "Сериалы", "path": str(tmp_path / "S"), "kind": ""}]
    out, cid = categories.find_or_add(raw, "сериалы", r"E:\Другое", str(tmp_path))
    assert (out, cid) == (raw, "c1")


def test_find_or_add_new_with_full_path(tmp_path):
    out, cid = categories.find_or_add([], "Movies", r"E:\Movies", str(tmp_path))
    assert out == [{"id": cid, "name": "Movies", "path": r"E:\Movies", "kind": ""}]
    assert len(cid) == 8 and int(cid, 16) >= 0


def test_find_or_add_relative_path_goes_under_downloads(tmp_path):
    raw = [{"id": "c1", "name": "A", "path": str(tmp_path / "A"), "kind": ""}]
    for path in ("", "Movies", "./x"):
        out, cid = categories.find_or_add(raw, "Фильмы", path, str(tmp_path / "Загрузки"))
        assert out[-1]["path"] == "Фильмы"  # подпапка загрузок — следует за ней
        assert out[:-1] == raw  # исходный список не меняется
    assert len(raw) == 1


def test_find_or_add_ids_are_unique(tmp_path):
    raw, a = categories.find_or_add([], "A", "", str(tmp_path))
    raw, b = categories.find_or_add(raw, "B", "", str(tmp_path))
    assert a != b and len(raw) == 2


# --- 0.6.4: названия по умолчанию переводятся, папки закреплены ---

def test_pin_none_freezes_folders_and_leaves_names_to_language():
    raw = categories.pin(None, r"D:\dl")
    assert [c["name"] for c in raw] == [""] * 5
    assert raw[0] == {"id": "video", "name": "", "path": "Фильмы", "kind": "video"}
    s = Settings(download_dir=r"D:\dl", categories=raw)
    assert [c.name for c in of(s)][:2] == ["Фильмы", "Музыка"]
    i18n.set_language("en")
    try:
        assert of(s)[0].name == "Movies"
        assert of(s)[0].path == str(Path(r"D:\dl") / "Фильмы")  # папка не переехала
    finally:
        i18n.set_language("ru")


def test_pin_keeps_renamed_and_unpins_default_names_in_any_language():
    raw = [{"id": "video", "name": "Кино", "path": r"D:\Кино", "kind": "video"},
           {"id": "audio", "name": "Music", "path": r"D:\dl\Music", "kind": "audio"},
           {"id": "books", "name": "Книги", "path": r"D:\dl\Книги", "kind": "books"},
           {"id": "c1", "name": "Movies", "path": r"D:\m", "kind": ""}]
    out = categories.pin(raw, r"D:\dl")
    assert [c["name"] for c in out] == ["Кино", "", "", "Movies"]
    # Подпапки папки загрузок хранятся именем — следуют за ней; остальные — как были.
    assert [c["path"] for c in out] == [r"D:\Кино", "Music", "Книги", r"D:\m"]


def test_default_name_any_language():
    assert categories.default_name_any_language("video", "Movies")
    assert categories.default_name_any_language("video", "Фильмы")
    assert not categories.default_name_any_language("video", "Кино")
    assert not categories.default_name_any_language("c1", "Movies")


def test_empty_name_survives_settings_roundtrip(tmp_path):
    from torrentclient.storage import Storage
    st = Storage(tmp_path)
    st.save_settings(Settings(categories=categories.pin(None, r"D:\dl")))
    assert [c["name"] for c in st.load_settings().categories] == [""] * 5



# --- итоговая проверка 0.6.4 ---

def test_default_folders_follow_download_folder():
    s = Settings(download_dir=r"D:\dl", categories=categories.pin(None, r"D:\dl"))
    assert of(s)[0].path == str(Path(r"D:\dl") / "Фильмы")
    s.download_dir = r"E:\Torrents"
    assert of(s)[0].path == str(Path(r"E:\Torrents") / "Фильмы")


def test_find_or_add_matches_pinned_default_names():
    raw = categories.pin(None, r"D:\dl")
    i18n.set_language("en")
    try:
        out, cid = categories.find_or_add(raw, "Movies", "", r"D:\dl")
    finally:
        i18n.set_language("ru")
    assert cid == "video" and len(out) == 5
    out, cid = categories.find_or_add(raw, "Фильмы", "", r"D:\dl")
    assert cid == "video" and len(out) == 5
