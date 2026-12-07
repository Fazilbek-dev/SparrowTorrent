"""Ядро переводов: текущий язык, тексты, формы по числу, «Как в Windows»."""
import types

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


def test_missing_language_module_falls_back(monkeypatch):
    """Словаря языка нет: тексты и числа — английские (потом русские)."""
    monkeypatch.setitem(i18n._loaded, "de", None)  # как будто файла `de.py` нет
    i18n.set_language("de")
    assert i18n.numbers()["decimal"] == "."  # английский, не русский «,»
    assert i18n.t("state.error") == "Error"
    assert i18n.forbidden() == i18n._catalog("en").FORBIDDEN
    for code in i18n.LANGUAGES:
        i18n.set_language(code)
        assert i18n.t("app.title") == APP_NAME
        assert i18n.tp("people.count", 1)
        assert i18n.numbers()["units"]
        assert i18n.forbidden()


def test_t_always_formats(monkeypatch):
    """Шаблон с подстановкой без значений — ошибка, а не «{name}» на экране; `{{ }}` — фигурные
    скобки в любом вызове."""
    texts = i18n._catalog("ru").TEXTS
    monkeypatch.setitem(texts, "test.needs", "Папка {path}")
    monkeypatch.setitem(texts, "test.braces", "{{x}}")
    with pytest.raises(KeyError):
        i18n.t("test.needs")
    assert i18n.t("test.needs", path="D:\\") == "Папка D:\\"
    assert i18n.t("test.braces") == "{x}"
    assert i18n.t("test.braces", y=1) == "{x}"


def test_raw_returns_template(monkeypatch):
    monkeypatch.setitem(i18n._catalog("ru").TEXTS, "test.needs", "Папка {path}")
    assert i18n.raw("test.needs") == "Папка {path}"
    with pytest.raises(KeyError):
        i18n.raw("no.such.key")


def test_empty_entry_falls_back(monkeypatch):
    """Пустой текст в словаре языка — как отсутствующий: берётся английский, потом русский."""
    fake = types.SimpleNamespace(TEXTS={"app.title": "", "test.k": ""},
                                 PLURALS={"people.count": ()}, plural_index=lambda n: 0)
    monkeypatch.setitem(i18n._loaded, "de", fake)
    monkeypatch.setitem(i18n._catalog("ru").TEXTS, "test.k", "русский")
    i18n.set_language("de")
    assert i18n.t("app.title") == APP_NAME
    assert i18n.raw("test.k") == "русский"
    assert i18n.tp("people.count", 2) == "Connected to 2 people"  # английский есть


def test_numbers_and_forbidden_are_read_only():
    num = i18n.numbers()
    with pytest.raises(TypeError):
        num["decimal"] = "."
    with pytest.raises(TypeError):
        num["eta"]["s"] = "x"
    assert i18n._catalog("ru").NUMBERS["decimal"] == ","
    assert isinstance(i18n.forbidden(), tuple)


def test_slavic_plural_shared():
    from torrentclient.i18n import plurals
    assert i18n._catalog("ru").plural_index is plurals.slavic
    got = [plurals.slavic(n) for n in (0, 1, 2, 4, 5, 11, 12, 14, 21, 22, 25, 101, 111, 112)]
    assert got == [2, 0, 1, 1, 2, 2, 2, 2, 0, 1, 2, 0, 2, 2]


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


# Сверка с нынешними `wording`/`formatting` — пока они не берут тексты из i18n. После задач 2–3
# сравнение станет круговым, и его можно убрать; буквальные ожидаемые строки остаются.
@pytest.mark.parametrize("n,text", [
    (0, "Подключено 0 человек"), (1, "Подключён 1 человек"), (2, "Подключено 2 человека"),
    (3, "Подключено 3 человека"), (4, "Подключено 4 человека"), (5, "Подключено 5 человек"),
    (11, "Подключено 11 человек"), (12, "Подключено 12 человек"), (14, "Подключено 14 человек"),
    (21, "Подключён 21 человек"), (22, "Подключено 22 человека"), (25, "Подключено 25 человек"),
    (101, "Подключён 101 человек"), (111, "Подключено 111 человек"),
    (112, "Подключено 112 человек"), (121, "Подключён 121 человек"),
    (1000, "Подключено 1000 человек")])
def test_ru_people_matches_wording(n, text):
    assert i18n.tp("people.count", n) == text
    assert text == wording.people(n)  # задачи 2–3 могут убрать эту сверку


@pytest.mark.parametrize("n,index", [
    (0, 2), (1, 0), (2, 1), (4, 1), (5, 2), (11, 2), (12, 2), (14, 2), (15, 2), (21, 0), (22, 1),
    (24, 1), (25, 2), (111, 2), (1001, 0)])
def test_ru_plural_index(n, index):
    assert i18n._catalog("ru").plural_index(n) == index


def test_tp_substitutes_extra_values(monkeypatch):
    monkeypatch.setitem(i18n._catalog("ru").PLURALS, "test.files",
                        ("{n} файл в {where}", "{n} файла в {where}", "{n} файлов в {where}"))
    assert i18n.tp("test.files", 2, where="папке") == "2 файла в папке"


def test_ru_numbers_match_formatting():
    """`NUMBERS` русского словаря дают ровно то, что сейчас выводит `formatting`. Буквальные
    строки — главное; сверку с `formatting` задача 3 может убрать (она станет круговой)."""
    num = i18n.numbers()
    assert num["decimal"] == ","
    assert tuple(num["units"]) == ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ")
    assert num["speed"].format(size=f"4,0{N}МБ") == formatting.format_speed(4_194_304) == f"4,0{N}МБ/с"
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
    assert i18n.forbidden() == ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")
    assert wording.forbidden_words("Сиды") == ["сид"]  # `wording` берёт слова из словаря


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
