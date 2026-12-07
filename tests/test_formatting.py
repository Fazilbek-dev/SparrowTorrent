import types

import pytest

from torrentclient import i18n
from torrentclient.ui.formatting import (
    format_bits,
    format_eta,
    format_percent,
    format_rate,
    format_ratio,
    format_size,
    format_size_pair,
    format_speed,
)

N = " "


def test_format_size():
    assert format_size(0) == f"0{N}Б"
    assert format_size(1023) == f"1023{N}Б"
    assert format_size(1536) == f"1,5{N}КБ"
    assert format_size(375_390_208) == f"358{N}МБ"
    assert format_size(6_120_328_396) == f"5,7{N}ГБ"
    assert format_size(442_381_631_488) == f"412{N}ГБ"
    assert format_size(1_048_575) == f"1,0{N}МБ"


def test_format_speed_and_bits():
    assert format_speed(0) == "" and format_bits(0) == ""
    assert format_speed(4_194_304) == f"4,0{N}МБ/с"
    assert format_bits(4_000_000) == f"≈{N}32{N}Мбит/с"
    assert format_bits(200_000) == f"≈{N}1,6{N}Мбит/с"
    assert format_bits(119_808) == f"≈{N}1,0{N}Мбит/с"


@pytest.mark.parametrize("sec,text", [
    (None, "—"), (-5, f"0{N}с"), (0, f"0{N}с"), (8, f"8{N}с"), (59, f"59{N}с"),
    (60, f"1{N}мин 00{N}с"), (623, f"10{N}мин 23{N}с"), (3599, f"59{N}мин 59{N}с"),
    (3600, f"1{N}ч 00{N}мин 00{N}с"), (9665, f"2{N}ч 41{N}мин 05{N}с"),
    (86399, f"23{N}ч 59{N}мин 59{N}с"), (86400, f"1{N}дн 0{N}ч"), (273600, f"3{N}дн 4{N}ч"),
])
def test_format_eta(sec, text):
    assert format_eta(sec) == text


def test_ratio_and_percent():
    assert format_ratio(0.1234) == "0,12×"
    assert format_percent(0.63) == f"63{N}%" and format_percent(0.996) == f"99{N}%"
    assert format_percent(0.57) == f"57{N}%" and format_percent(0.29) == f"29{N}%"


def test_format_size_pair():
    nb = " "
    assert format_size_pair(3_865_470_566, 6_120_328_396) == f"3,6 из 5,7{nb}ГБ"
    assert format_size_pair(100 * 1024**2, 200 * 1024**2) == f"100 из 200{nb}МБ"
    assert format_size_pair(0, 500) == f"0 из 500{nb}Б"
    assert format_size_pair(0, round(1.4 * 1024**3)) == f"0 из 1,4{nb}ГБ"
    assert format_size_pair(1, round(1.4 * 1024**3)) == f"0,0 из 1,4{nb}ГБ"


def test_format_rate_shows_zero():
    from torrentclient.ui.formatting import format_rate
    assert format_rate(0) == f"0{N}Б/с"
    assert format_rate(-5) == f"0{N}Б/с"
    assert format_rate(4_194_304) == f"4,0{N}МБ/с"


def _stub(decimal, units, speed, bits, percent, eta, of="{done} of {total}"):
    """Тестовый словарь языка: только `NUMBERS` и «из» (настоящие словари — задачи 4 и 6)."""
    mod = types.ModuleType("stub")
    mod.TEXTS = {"size.of": of}
    mod.PLURALS = {}
    mod.FORBIDDEN = ()
    mod.plural_index = lambda n: 0
    mod.NUMBERS = {"decimal": decimal, "units": units, "speed": speed, "bits": bits,
                   "percent": percent, "eta": eta}
    return mod


_EN_ETA = {"s": f"{{s}}{N}s", "ms": f"{{m}}{N}min {{s:02d}}{N}s",
           "hms": f"{{h}}{N}h {{m:02d}}{N}min {{s:02d}}{N}s", "dh": f"{{d}}{N}d {{h}}{N}h"}
_EN_UNITS = ("B", "KB", "MB", "GB", "TB", "PB")
_STUBS = {
    "en": _stub(".", _EN_UNITS, "{size}/s", f"≈{N}{{n}}{N}Mbit/s", f"{{n}}{N}%", _EN_ETA),
    "fr": _stub(",", ("o", "Ko", "Mo", "Go", "To", "Po"), "{size}/s", f"≈{N}{{n}}{N}Mbit/s",
                f"{{n}}{N}%", _EN_ETA),
    "de": _stub(",", _EN_UNITS, "{size}/s", f"≈{N}{{n}}{N}Mbit/s", f"{{n}}{N}%", _EN_ETA),
    "tr": _stub(",", _EN_UNITS, "{size}/s", f"≈{N}{{n}}{N}Mbit/s", "%{n}", _EN_ETA),
    "uk": _stub(",", ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ"), "{size}/с", f"≈{N}{{n}}{N}Мбіт/с",
                f"{{n}}{N}%", _EN_ETA),
    "ja": _stub(".", _EN_UNITS, "{size}/s", f"≈{N}{{n}}{N}Mbit/s", f"{{n}}{N}%", _EN_ETA),
}


@pytest.fixture
def catalogs(monkeypatch):
    """Подставляет тестовые словари en/fr/de/ja/tr/uk и возвращает язык в «ru» после теста."""
    for code, mod in _STUBS.items():
        monkeypatch.setitem(i18n._loaded, code, mod)
    yield
    i18n.set_language("ru")


@pytest.mark.parametrize("lang,size,speed,bits,eta,pct", [
    ("ru", f"5,7{N}ГБ", f"4,0{N}МБ/с", f"≈{N}32{N}Мбит/с", f"10{N}мин 23{N}с", f"63{N}%"),
    ("en", f"5.7{N}GB", f"4.0{N}MB/s", f"≈{N}32{N}Mbit/s", f"10{N}min 23{N}s", f"63{N}%"),
    ("fr", f"5,7{N}Go", f"4,0{N}Mo/s", f"≈{N}32{N}Mbit/s", None, None),
    ("de", f"5,7{N}GB", f"4,0{N}MB/s", None, None, None),
    ("tr", None, None, None, None, "%63"),
    ("uk", f"5,7{N}ГБ", None, f"≈{N}32{N}Мбіт/с", None, None),
    ("ja", f"5.7{N}GB", f"4.0{N}MB/s", None, None, None)])
def test_numbers_follow_language(lang, size, speed, bits, eta, pct, catalogs):
    i18n.set_language(lang)
    for got, want in [(format_size(6_120_328_396), size), (format_speed(4_194_304), speed),
                      (format_bits(4_000_000), bits), (format_eta(623), eta),
                      (format_percent(0.63), pct)]:
        if want is not None:
            assert got == want


def test_pair_and_ratio_in_english(catalogs):
    i18n.set_language("en")
    assert format_size_pair(3_865_470_566, 6_120_328_396) == f"3.6 of 5.7{N}GB"
    assert format_ratio(0.1234) == "0.12×"
    assert format_bits(200_000) == f"≈{N}1.6{N}Mbit/s"
    assert format_rate(0) == f"0{N}B/s"


def test_language_change_is_picked_up_live(catalogs):
    i18n.set_language("en")
    assert format_size(1536) == f"1.5{N}KB"
    i18n.set_language("ru")
    assert format_size(1536) == f"1,5{N}КБ"
