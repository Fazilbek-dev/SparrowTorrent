"""Полнота словарей: у каждого имеющегося словаря те же ключи и подстановки, что в русском,
нет пустых строк и чужого письма, числа — по таблице спецификации, на главном экране нет
жаргона. Словари берутся из `torrentclient/i18n/` сами: новый файл языка проверяется без
правки этого теста."""
import importlib
import importlib.util
import re
import string
from pathlib import Path

import pytest

from torrentclient import APP_NAME, i18n
from torrentclient.i18n import plurals
from torrentclient.engine import TorrentView
from torrentclient.ui import wording

import numbers_table  # общая таблица «Числа» (tests/numbers_table.py)

N = numbers_table.N
CODES = [c for c in i18n.LANGUAGES if importlib.util.find_spec(f"{i18n.__name__}.{c}")]
OTHER = [c for c in CODES if c != "ru"]

# Подписи языков в списке настроек — на самом языке (общие ограничения плана).
NAMES = {"ru": "Русский", "en": "English", "es": "Español", "pt": "Português (Brasil)",
         "fr": "Français", "de": "Deutsch", "tr": "Türkçe", "uk": "Українська",
         "uz": "O‘zbekcha", "zh": "简体中文", "ja": "日本語"}

CYRILLIC_LANGS = {"ru", "uk"}
CYRILLIC = re.compile(r"[\u0400-\u04FF]")
LATIN = re.compile(r"[A-Za-z\u00C0-\u024F]")
# Латиница, разрешённая в русском и украинском (длинные — раньше: «NAT-PMP» до «UPnP»).
LATIN_ALLOWED = ("Sparrow Torrent", "NAT-PMP", "GitHub", "Windows", ".torrent", "magnet",
                 "UPnP", "DHT", "LSD", "VPN", "SOCKS5", "UDP", "DNS", "SmartScreen", "https://",
                 "http://", "qBittorrent", "uTorrent", "BitTorrent")

# «Для опытных» (вкладка «Подробнее», раздел настроек, таблица трекеров) может называть
# трекеры, хеш и DHT своими именами (`wording.expert_texts`). Все остальные тексты — без
# жаргона (список исключений, а не разрешённых разделов: новый раздел проверяется сам).
EXPERT_KEYS = {"details.ratio_hint", "details.advanced_hint", "details.hash",
               "details.trackers", "settings.dht", "settings.dht_hint"}
EXPERT_PREFIXES = ("tracker.", "hide.")
# Языки латиницей: в них запрещены и английские слова (заимствования «Peers», «DHT», «ratio»).
LATIN_SCRIPT = {"en", "es", "pt", "fr", "de", "tr", "uz"}


def _one(n: int) -> int:
    return 0


# Правило форм по числу (общие ограничения плана): эталон для `plural_index` каждого языка.
PLURAL_RULES = {
    **dict.fromkeys(("ru", "uk"), plurals.slavic),  # 1 / 2–4 / 5+ (исключения 11–14)
    **dict.fromkeys(("en", "es", "pt", "de"), lambda n: 0 if n == 1 else 1),  # 1 / иначе
    "fr": lambda n: 0 if n in (0, 1) else 1,  # 0 и 1 / иначе
    **dict.fromkeys(("tr", "uz", "zh", "ja"), _one),  # одна форма
}


def _cat(code: str):
    return importlib.import_module(f"{i18n.__name__}.{code}")


def _fields(template: str) -> set[str]:
    """Имена подстановок шаблона: «{name}», «{s:02d}» → {"name", "s"}."""
    return {name for _, name, _, _ in string.Formatter().parse(template) if name is not None}


def _literal(template: str) -> str:
    """Текст шаблона без подстановок: имена вроде «{ratio}» — не слова интерфейса."""
    return "".join(text for text, _, _, _ in string.Formatter().parse(template))


def _specs(template: str) -> set[tuple[str, str]]:
    """Подстановки с форматом: «{m}{s:02d}» → {("m", ""), ("s", "02d")}."""
    return {(name, spec) for _, name, spec, _ in string.Formatter().parse(template)
            if name is not None}


def _all_strings(cat) -> list[str]:
    """Все видимые строки словаря: подпись, тексты, формы, числа (шаблоны без подстановок)."""
    num = cat.NUMBERS
    out = [cat.NAME, *cat.TEXTS.values(), *(f for forms in cat.PLURALS.values() for f in forms),
           num["decimal"], *num["units"], num["speed"], num["bits"], num["percent"],
           *num["eta"].values()]
    return [_literal(s) for s in out]


@pytest.fixture
def lang():
    """Ставит язык словаря и возвращает русский после теста (язык — общее состояние)."""
    yield i18n.set_language
    i18n.set_language("ru")


def test_catalogs_found():
    """Все файлы-словари в папке — языки из `LANGUAGES`, и они проверяются здесь."""
    folder = Path(i18n.__file__).parent
    files = {p.stem for p in folder.glob("*.py")} - {"__init__", "plurals", "translit"}
    assert files == set(CODES)
    assert CODES == list(i18n.LANGUAGES)  # словарь есть у каждого языка
    assert not hasattr(i18n, "_NAMES")  # подписи — только `NAME` словарей


@pytest.mark.parametrize("code", CODES)
def test_native_name_is_catalog_name(code):
    """Подпись в списке настроек — `NAME` словаря (другой таблицы подписей нет)."""
    assert i18n.native_name(code) == _cat(code).NAME == NAMES[code]


@pytest.mark.parametrize("code", CODES)
def test_name(code):
    assert _cat(code).NAME == NAMES[code]


@pytest.mark.parametrize("code", OTHER)
def test_same_keys_as_russian(code):
    ru, cat = _cat("ru"), _cat(code)
    assert sorted(cat.TEXTS) == sorted(ru.TEXTS)
    assert sorted(cat.PLURALS) == sorted(ru.PLURALS)


@pytest.mark.parametrize("code", OTHER)
def test_same_placeholders_as_russian(code):
    ru, cat = _cat("ru"), _cat(code)
    bad = [k for k, v in cat.TEXTS.items() if k in ru.TEXTS and _fields(v) != _fields(ru.TEXTS[k])]
    assert bad == []
    for key, forms in cat.PLURALS.items():
        want = set().union(*map(_fields, ru.PLURALS[key]))
        assert [f for f in forms if _fields(f) != want] == [], key


@pytest.mark.parametrize("code", CODES)
def test_templates_format(code):
    """Каждый шаблон подставляется без ошибок (нет непарных скобок и лишних полей)."""
    cat = _cat(code)
    for template in [*cat.TEXTS.values(), *(f for forms in cat.PLURALS.values() for f in forms)]:
        assert isinstance(template.format(**dict.fromkeys(_fields(template), 1)), str), template


@pytest.mark.parametrize("code", CODES)
def test_plural_forms_fit_plural_index(code):
    """Форм столько, сколько номеров даёт `plural_index`, и в каждой форме есть «{n}»."""
    cat = _cat(code)
    indexes = {cat.plural_index(n) for n in range(201)}
    assert indexes == set(range(len(indexes)))
    for key, forms in cat.PLURALS.items():
        assert isinstance(forms, tuple) and len(forms) == len(indexes), key
        assert all("n" in _fields(f) for f in forms), key


def test_plural_rules_cover_all_languages():
    assert set(PLURAL_RULES) == set(i18n.LANGUAGES)


@pytest.mark.parametrize("code", CODES)
def test_plural_rule_of_language(code):
    """`plural_index` языка — по правилу из общих ограничений плана."""
    rule, got = PLURAL_RULES[code], _cat(code).plural_index
    assert [got(n) for n in range(201)] == [rule(n) for n in range(201)]


@pytest.mark.parametrize("code", CODES)
def test_no_empty_strings(code):
    cat = _cat(code)
    assert [k for k, v in cat.TEXTS.items() if not v.strip()] == []
    assert [k for k, forms in cat.PLURALS.items() if not all(f.strip() for f in forms)] == []
    assert cat.NAME.strip()


@pytest.mark.parametrize("code", [c for c in CODES if c not in CYRILLIC_LANGS])
def test_no_cyrillic(code):
    """Кроме названия программы: оно на всех языках одно (`APP_NAME`; «Sparrow Torrent» — с
    задачи 7)."""
    cat = _cat(code)
    assert [s for s in _all_strings(cat) if CYRILLIC.search(s.replace(APP_NAME, ""))] == []
    assert [w for w in cat.FORBIDDEN if CYRILLIC.search(w)] == []


@pytest.mark.parametrize("code", [c for c in CODES if c in CYRILLIC_LANGS])
def test_no_latin_except_allowed(code):
    rx = re.compile("|".join(map(re.escape, LATIN_ALLOWED)), re.IGNORECASE)
    assert [s for s in _all_strings(_cat(code)) if LATIN.search(rx.sub("", s))] == []


# Французская типографика: перед « : ; ? ! » и после « — неразрывный пробел (не обычный и не
# пропущенный), перед » — тоже.
# Двоеточие схемы адреса («http://») — часть адреса, а не знак препинания.
FRENCH_NBSP_BEFORE = re.compile(r"(?<! )(?!://)[:;?!»]")
FRENCH_NBSP_AFTER = re.compile(r"«(?! )")


def test_french_typography():
    cat = _cat("fr")
    strings = {k: _literal(v) for k, v in cat.TEXTS.items()}
    strings |= {f"{k}[{i}]": _literal(f) for k, forms in cat.PLURALS.items()
                for i, f in enumerate(forms)}
    bad = {k: s for k, s in strings.items()
           if FRENCH_NBSP_BEFORE.search(s) or FRENCH_NBSP_AFTER.search(s)}
    assert bad == {}
    # Проверка видит нарушение: обычный пробел и пропущенный пробел.
    assert FRENCH_NBSP_BEFORE.search("Erreur : x") and FRENCH_NBSP_BEFORE.search("Erreur: x")
    assert FRENCH_NBSP_AFTER.search("« x »") and FRENCH_NBSP_BEFORE.search("« x »")
    assert not FRENCH_NBSP_BEFORE.search("par http:// ou https://")
    good = "Erreur : « x » ?"
    assert not FRENCH_NBSP_BEFORE.search(good) and not FRENCH_NBSP_AFTER.search(good)


# Узбекская латиница: o‘ и g‘ — с ‘ (U+2018), как в подписи «O‘zbekcha»; знак тутук
# (ma’lumot) — ’ (U+2019). Других апострофов (' ` ʻ ʼ) нет, чтобы одна буква не писалась
# по-разному.
UZBEK_OTHER_APOSTROPHES = re.compile("['`ʻʼ]")
UZBEK_TURNED_COMMA = re.compile("(?<![oOgG])‘")


def test_uzbek_apostrophes_consistent():
    strings = [s.replace(APP_NAME, "") for s in _all_strings(_cat("uz"))]
    assert [s for s in strings if UZBEK_OTHER_APOSTROPHES.search(s)] == []
    assert [s for s in strings if UZBEK_TURNED_COMMA.search(s)] == []  # ‘ только в o‘ и g‘
    assert _cat("uz").NAME == "O‘zbekcha"
    # Проверка видит нарушение.
    assert UZBEK_OTHER_APOSTROPHES.search("O'zbek") and UZBEK_OTHER_APOSTROPHES.search("Oʻzbek")
    assert UZBEK_TURNED_COMMA.search("ma‘lumot") and not UZBEK_TURNED_COMMA.search("g‘oya")


@pytest.mark.parametrize("code", CODES)
def test_numbers_match_spec_table(code):
    num = _cat(code).NUMBERS
    assert set(num) == {"decimal", "units", "speed", "bits", "percent", "eta"}
    # Проценты и время новый словарь обязан записать в общую таблицу (`numbers_table`).
    assert code in numbers_table.PERCENT and code in numbers_table.ETA
    want = numbers_table.expected(code)
    assert {k: num[k] for k in want} == want
    assert len(num["units"]) == 6
    assert _fields(num["speed"]) == {"size"} and _fields(num["bits"]) == {"n"}
    assert _fields(num["percent"]) == {"n"}
    eta = num["eta"]
    assert {k: _fields(v) for k, v in eta.items()} == {
        "s": {"s"}, "ms": {"m", "s"}, "hms": {"h", "m", "s"}, "dh": {"d", "h"}}
    ru_eta = _cat("ru").NUMBERS["eta"]
    assert {k: _specs(v) for k, v in eta.items()} == {k: _specs(v) for k, v in ru_eta.items()}
    assert eta["hms"].format(h=2, m=41, s=5) and eta["dh"].format(d=3, h=4)
    assert N in num["bits"]


def _views():
    """Торрент во всех состояниях и случаях строки состояния карточки."""
    base = dict(tid="t1", name="Film", total_size=6_120_328_396, progress=0.632,
                state="downloading", down_rate=1000, up_rate=0, seeds=3, peers=4,
                seeds_total=10, peers_total=20, eta=60, ratio=0.0, added=0,
                save_path=r"D:\Downloads", error="x", error_kind="", priority="normal",
                waiting_for="")
    for state in wording.STATES:
        for kind in ("", "no_access", "not_found", "disk_full", "other"):
            for seeds in (0, 3):
                for waiting in ("", "Film"):
                    for progress in (0.632, 1.0):
                        yield TorrentView(**{**base, "state": state, "error_kind": kind,
                                             "seeds": seeds, "peers": seeds,
                                             "waiting_for": waiting, "progress": progress})


def _jargon(text: str, words: tuple[str, ...], code: str = "") -> list[str]:
    """Запрещённые слова, с которых начинается какое-нибудь слово `text`, а для китайского и
    японского (`code`) — которые есть где угодно в `text` (как в `wording`: после `casefold`
    убрана точка U+0307 турецкой «İ»)."""
    folded = text.casefold().replace("\u0307", "")
    substring = code in wording.SUBSTRING_LANGUAGES
    return [w for w, rx in wording._forbidden_patterns(words, substring) if rx.search(folded)]


@pytest.mark.parametrize("code", CODES)
def test_main_texts_have_no_forbidden_words(code, lang):
    """Все тексты, кроме «опытных», — без жаргона этого языка (`FORBIDDEN`), а в языках
    латиницей — и без английского. Сюда входят главный экран (состояния, фильтры, строка
    состояния, меню торрента, строка карточки во всех состояниях) и все окна."""
    lang(code)
    cat = _cat(code)
    assert cat.FORBIDDEN and all(w == w.casefold() for w in cat.FORBIDDEN)
    assert i18n.forbidden() == tuple(cat.FORBIDDEN)
    words = tuple(dict.fromkeys([*cat.FORBIDDEN,
                                 *(_cat("en").FORBIDDEN if code in LATIN_SCRIPT else ())]))
    texts = {k: _literal(v) for k, v in cat.TEXTS.items()
             if k not in EXPERT_KEYS and not k.startswith(EXPERT_PREFIXES)}
    texts |= {f"{k}[{i}]": _literal(f) for k, forms in cat.PLURALS.items()
              for i, f in enumerate(forms)}
    for i, v in enumerate(_views()):
        texts[f"size_line {i}"] = wording.size_line(v)
        for stalled in (False, True):
            texts[f"status_line {i} {stalled}"] = wording.status_line(v, stalled)
    assert {k: _jargon(t, words, code) for k, t in texts.items()
            if _jargon(t, words, code)} == {}


def test_turkish_capital_dotted_i_is_caught(lang):
    """`casefold` даёт из «İ» «i» и отдельную точку (U+0307): без её удаления «İZLEYİCİLER»
    не совпало бы с «izleyici»."""
    lang("tr")
    assert "İZLEYİCİLER".casefold() != "izleyiciler"  # точка и правда остаётся
    for text in ("İZLEYİCİLER", "İzleyiciler", "izleyiciler"):
        assert wording.forbidden_words(text) == ["izleyici"], text
        assert _jargon(text, ("izleyici",)) == ["izleyici"], text
    assert wording.forbidden_words("EŞLER") == ["eşler"]


def test_chinese_forbidden_words_found_inside_text(lang):
    """В китайском и японском слова не разделены пробелами: запрещённое слово ищется в любом
    месте текста, а не только в начале слова."""
    lang("zh")
    assert wording.forbidden_words("正在做种") == ["做种"]
    assert wording.forbidden_words("种子哈希值") == ["哈希"]
    assert wording.forbidden_words("私有Tracker") == ["tracker"]
    assert wording.forbidden_words("正在下载种子") == []  # 种子 (торрент) разрешён
    assert _jargon("正在做种", ("做种",), "zh") == ["做种"]
    assert _jargon("正在做种", ("做种",), "ru") == []  # с границей слова — не нашлось бы


def test_japanese_forbidden_words_found_inside_text(lang):
    lang("ja")
    assert wording.forbidden_words("シード中") == ["シード"]
    assert wording.forbidden_words("接続中のピア数") == ["ピア"]
    assert wording.forbidden_words("コピー、スピード") == []  # «ピー» — не «ピア»


# Подписи, которые Qt рисует прописными (`QFont.Capitalization.AllUppercase` в
# `sidebar._caption`). Qt переводит «i» в «I» без учёта языка, а по-турецки нужна «İ».
UPPERCASE_KEYS = ("sidebar.title", "sidebar.speed_now")


def test_turkish_uppercase_captions_have_no_dotted_i():
    texts = {k: _cat("tr").TEXTS[k] for k in UPPERCASE_KEYS}
    assert {k: v for k, v in texts.items() if "i" in v} == {}


@pytest.mark.parametrize("code", CODES)
def test_expert_texts_name_things(code, lang):
    """«Для опытных» называет трекеры, хеш и DHT своими именами: эти строки и правда содержат
    запрещённые слова — значит, список `FORBIDDEN` языка их ловит."""
    lang(code)
    assert all(wording.forbidden_words(text) for text in wording.expert_texts())


# Английский — основа для других переводов и запасной язык.
def test_english_basics(lang):
    lang("en")
    assert i18n.forbidden() == ("seed", "peer", "dht", "hash", "ratio", "tracker")
    assert [i18n.tp("people.count", n) for n in (0, 1, 2, 21)] == [
        "Connected to 0 people", "Connected to 1 person", "Connected to 2 people",
        "Connected to 21 people"]
    assert wording.state_labels()["downloading"] == "Downloading"
    assert wording.state_labels()["seeding"] == "Done"
    assert i18n.t("status.seeding") == "Sharing with others"
    assert i18n.t("status.searching") == "Looking for people to download from…"
    assert i18n.t("status.stalled") == "Waiting for people…"
    assert i18n.t("status.queued_after", name="Film") == "Will continue after “Film”"
    assert i18n.t("status.queued") == "Will start when others finish"
    assert wording.ratio_text(0.1234) == "Uploaded: 0.12× the downloaded amount"
    assert wording.remaining(623) == f"10{N}min 23{N}s left"
    assert wording.files_summary(10, 1) == f"10{N}B (1 file)"
    assert wording.files_summary(10, 0) == f"10{N}B (0 files)"


def test_english_plural_rule():
    """Две формы: 1 / всё остальное (общая с испанским, португальским, немецким)."""
    from torrentclient.i18n import plurals
    assert _cat("en").plural_index is plurals.one_other
    assert [plurals.one_other(n) for n in (0, 1, 2, 5, 11, 21, 101)] == [1, 0, 1, 1, 1, 1, 1]


def test_native_name_of_missing_catalog_is_the_code():
    """Каталога нет — подпись не падает, а равна самому коду."""
    assert i18n.native_name("xx") == "xx"
