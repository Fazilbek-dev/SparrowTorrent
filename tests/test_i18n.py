"""Ядро переводов: текущий язык, тексты, формы по числу, «Как в Windows»."""
import pytest

from torrentclient import APP_NAME, i18n
from torrentclient.ui import formatting, wording

N = formatting.NBSP


@pytest.fixture(autouse=True)
def _russian():
    """Каждый тест начинается и заканчивается на русском: язык — общее состояние модуля."""
    i18n.set_language("ru")
    yield
    i18n.set_language("ru")


def test_languages_in_order():
    assert i18n.LANGUAGES == ("ru", "en", "es", "pt", "fr", "de", "tr", "uk", "uz", "zh", "ja")


def test_ru_catalog_shape():
    ru = i18n._catalog("ru")
    assert ru.NAME == "Русский"
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in ru.TEXTS.items())
    assert all(isinstance(f, tuple) for f in ru.PLURALS.values())
    assert set(ru.NUMBERS) == {"decimal", "units", "speed", "bits", "percent", "eta"}
    assert set(ru.NUMBERS["eta"]) == {"s", "ms", "hms", "dh"}


def test_t_formats_and_falls_back(monkeypatch):
    i18n.set_language("ru")
    assert i18n.t("app.title") == APP_NAME
    monkeypatch.setitem(i18n._catalog("ru").TEXTS, "test.only_ru", "только {x}")
    i18n.set_language("ru")
    assert i18n.t("test.only_ru", x="ру") == "только ру"


def test_missing_key_falls_back_to_russian(monkeypatch):
    """Ключа нет в словаре выбранного языка (и в английском) — берётся русский текст."""
    monkeypatch.setitem(i18n._catalog("ru").TEXTS, "test.only_ru", "только {x}")
    i18n.set_language("de")
    assert i18n.current() == "de"
    assert i18n.t("test.only_ru", x="ру") == "только ру"
    assert i18n.t("app.title") == APP_NAME


def test_missing_language_module_falls_back_to_russian():
    """Словаря языка ещё нет (переводы — в задачах 4 и 6): тексты и числа — русские."""
    for code in i18n.LANGUAGES:
        i18n.set_language(code)
        assert i18n.t("app.title") == APP_NAME
        assert i18n.tp("people.count", 1)
        assert i18n.numbers()["units"]
        assert i18n.forbidden()


def test_unknown_key_raises():
    with pytest.raises(KeyError):
        i18n.t("no.such.key")
    with pytest.raises(KeyError):
        i18n.tp("no.such.key", 1)


def test_unknown_language_raises():
    with pytest.raises(ValueError):
        i18n.set_language("xx")
    assert i18n.current() == "ru"


def test_ru_plural_forms():
    i18n.set_language("ru")
    got = [i18n.tp("people.count", n) for n in (0, 1, 2, 5, 11, 21, 22, 25, 111)]
    assert got == ["Подключено 0 человек", "Подключён 1 человек", "Подключено 2 человека",
                   "Подключено 5 человек", "Подключено 11 человек", "Подключён 21 человек",
                   "Подключено 22 человека", "Подключено 25 человек", "Подключено 111 человек"]


@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 11, 12, 14, 21, 22, 25, 101, 111, 112, 121, 1000])
def test_ru_people_matches_wording(n):
    assert i18n.tp("people.count", n) == wording.people(n)


@pytest.mark.parametrize("n", [0, 1, 2, 4, 5, 11, 12, 14, 15, 21, 22, 24, 25, 111, 1001])
def test_ru_plural_index_matches_formatting(n):
    ru = i18n._catalog("ru")
    assert ru.plural_index(n) == ("1", "2", "5").index(formatting.plural(n, "1", "2", "5"))


def test_tp_substitutes_extra_values(monkeypatch):
    monkeypatch.setitem(i18n._catalog("ru").PLURALS, "test.files",
                        ("{n} файл в {where}", "{n} файла в {where}", "{n} файлов в {where}"))
    assert i18n.tp("test.files", 2, where="папке") == "2 файла в папке"


def test_ru_numbers_match_formatting():
    """`NUMBERS` русского словаря дают ровно то, что сейчас выводит `formatting`."""
    num = i18n.numbers()
    assert num["decimal"] == ","
    assert tuple(num["units"]) == formatting._UNITS == ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ")
    size = formatting.format_size(4_194_304)
    assert num["speed"].format(size=size) == formatting.format_speed(4_194_304)
    assert num["bits"].format(n="32") == formatting.format_bits(4_000_000) == f"≈{N}32{N}Мбит/с"
    assert num["percent"].format(n=63) == formatting.format_percent(0.63) == f"63{N}%"
    eta = num["eta"]
    assert eta["s"].format(s=8) == formatting.format_eta(8) == f"8{N}с"
    assert eta["ms"].format(m=10, s=23) == formatting.format_eta(623) == f"10{N}мин 23{N}с"
    assert (eta["hms"].format(h=2, m=41, s=5) == formatting.format_eta(2 * 3600 + 41 * 60 + 5)
            == f"2{N}ч 41{N}мин 05{N}с")
    assert (eta["dh"].format(d=3, h=4) == formatting.format_eta(3 * 86400 + 4 * 3600 + 59)
            == f"3{N}дн 4{N}ч")


def test_ru_forbidden_matches_wording():
    assert i18n.forbidden() == wording.FORBIDDEN


@pytest.mark.parametrize("ui,code", [
    (["ru-RU", "en-US"], "ru"), (["de-DE"], "de"), (["pt-PT"], "pt"), (["zh-Hans-CN"], "zh"),
    (["zh-TW", "ja-JP"], "en"), (["uz-Latn-UZ"], "uz"), (["ko-KR", "fr-FR"], "fr"),
    (["ko-KR"], "en"), ([], "en")])
def test_resolve_system(ui, code):
    assert i18n.resolve_system(ui) == code


@pytest.mark.parametrize("ui,code", [
    (["zh-CN"], "zh"), (["zh-SG"], "zh"), (["zh-Hans"], "zh"), (["zh"], "zh"),
    (["zh-Hant-TW"], "en"), (["zh-HK", "ru-RU"], "en"), (["zh-MO"], "en"), (["zh-Hant"], "en"),
    (["pt-BR"], "pt"), (["uz-Cyrl-UZ"], "uz"), (["en-GB"], "en"), (["uk-UA"], "uk"),
    (["es-419"], "es"), (["tr"], "tr"), (["ja"], "ja"), (["FR_ca"], "fr"), (["", "de"], "de")])
def test_resolve_system_more(ui, code):
    assert i18n.resolve_system(ui) == code
