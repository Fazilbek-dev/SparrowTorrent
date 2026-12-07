"""Таблица «Числа» спецификации языков — одна на все тесты.

Источник: `docs/superpowers/specs/2026-12-07-sparrow-torrent-languages-design.md`, раздел
«Числа» (разделитель, байты, скорость, мегабиты — для всех 11 языков), плюс то, что решено
вне таблицы: знак процента («63 %», «63%», в турецком «%63») и время.
Ей равны `NUMBERS` настоящих словарей (`test_i18n_catalogs.py`), из неё же собраны тестовые
словари `test_formatting.py`.
"""
from __future__ import annotations

N = " "  # неразрывный пробел перед единицей

_LATIN = ("B", "KB", "MB", "GB", "TB", "PB")
_CYRILLIC = ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ")
_FRENCH = ("o", "Ko", "Mo", "Go", "To", "Po")
_MBIT = f"≈{N}{{n}}{N}Mbit/s"


def _row(decimal: str, units: tuple[str, ...], speed: str = "{size}/s",
         bits: str = _MBIT) -> dict:
    return {"decimal": decimal, "units": units, "speed": speed, "bits": bits}


# Столбцы таблицы спецификации.
SPEC: dict[str, dict] = {
    "ru": _row(",", _CYRILLIC, "{size}/с", f"≈{N}{{n}}{N}Мбит/с"),
    "uk": _row(",", _CYRILLIC, "{size}/с", f"≈{N}{{n}}{N}Мбіт/с"),
    "en": _row(".", _LATIN),
    **{code: _row(",", _LATIN) for code in ("es", "pt", "de", "tr", "uz")},
    "fr": _row(",", _FRENCH),
    **{code: _row(".", _LATIN) for code in ("zh", "ja")},
}

# Знак процента — по обычаю языка: «63 %» (неразрывный пробел) в русском, украинском,
# испанском, французском и немецком; «63%» в английском, португальском, узбекском, китайском и
# японском; «%63» в турецком.
_PCT = f"{{n}}{N}%"
PERCENT: dict[str, str] = {**dict.fromkeys(("ru", "uk", "es", "fr", "de"), _PCT),
                           **dict.fromkeys(("en", "pt", "uz", "zh", "ja"), "{n}%"),
                           "tr": "%{n}"}

# Время до конца: короткие единицы каждого языка.
ETA: dict[str, dict[str, str]] = {
    "ru": {"s": f"{{s}}{N}с", "ms": f"{{m}}{N}мин {{s:02d}}{N}с",
           "hms": f"{{h}}{N}ч {{m:02d}}{N}мин {{s:02d}}{N}с", "dh": f"{{d}}{N}дн {{h}}{N}ч"},
    "en": {"s": f"{{s}}{N}s", "ms": f"{{m}}{N}min {{s:02d}}{N}s",
           "hms": f"{{h}}{N}h {{m:02d}}{N}min {{s:02d}}{N}s", "dh": f"{{d}}{N}d {{h}}{N}h"},
    # «10 min 23 s», «3 d 4 h».
    **{code: {"s": f"{{s}}{N}s", "ms": f"{{m}}{N}min {{s:02d}}{N}s",
              "hms": f"{{h}}{N}h {{m:02d}}{N}min {{s:02d}}{N}s", "dh": f"{{d}}{N}d {{h}}{N}h"}
       for code in ("es", "pt")},
    # «10 min 23 s», «3 j 4 h» (jours).
    "fr": {"s": f"{{s}}{N}s", "ms": f"{{m}}{N}min {{s:02d}}{N}s",
           "hms": f"{{h}}{N}h {{m:02d}}{N}min {{s:02d}}{N}s", "dh": f"{{d}}{N}j {{h}}{N}h"},
    # «10 Min. 23 Sek.», «2 Std. 41 Min. 05 Sek.», «3 Tg. 4 Std.».
    "de": {"s": f"{{s}}{N}Sek.", "ms": f"{{m}}{N}Min. {{s:02d}}{N}Sek.",
           "hms": f"{{h}}{N}Std. {{m:02d}}{N}Min. {{s:02d}}{N}Sek.",
           "dh": f"{{d}}{N}Tg. {{h}}{N}Std."},
    # «10 dk 23 sn», «2 sa 41 dk 05 sn», «3 gün 4 sa».
    "tr": {"s": f"{{s}}{N}sn", "ms": f"{{m}}{N}dk {{s:02d}}{N}sn",
           "hms": f"{{h}}{N}sa {{m:02d}}{N}dk {{s:02d}}{N}sn", "dh": f"{{d}}{N}gün {{h}}{N}sa"},
    # «10 хв 23 с», «2 год 41 хв 05 с», «3 дн 4 год».
    "uk": {"s": f"{{s}}{N}с", "ms": f"{{m}}{N}хв {{s:02d}}{N}с",
           "hms": f"{{h}}{N}год {{m:02d}}{N}хв {{s:02d}}{N}с", "dh": f"{{d}}{N}дн {{h}}{N}год"},
    # «10 daq 23 s», «2 soat 41 daq 05 s», «3 kun 4 soat».
    "uz": {"s": f"{{s}}{N}s", "ms": f"{{m}}{N}daq {{s:02d}}{N}s",
           "hms": f"{{h}}{N}soat {{m:02d}}{N}daq {{s:02d}}{N}s",
           "dh": f"{{d}}{N}kun {{h}}{N}soat"},
    # «10分23秒», «2小时41分05秒», «3天4小时» (без пробелов).
    "zh": {"s": "{s}秒", "ms": "{m}分{s:02d}秒", "hms": "{h}小时{m:02d}分{s:02d}秒",
           "dh": "{d}天{h}小时"},
    # «10分23秒», «2時間41分05秒», «3日4時間» (без пробелов).
    "ja": {"s": "{s}秒", "ms": "{m}分{s:02d}秒", "hms": "{h}時間{m:02d}分{s:02d}秒",
           "dh": "{d}日{h}時間"},
}


def expected(code: str) -> dict:
    """Части `NUMBERS` языка, которые уже решены: столбцы таблицы, а также проценты и время,
    если они выбраны."""
    out = dict(SPEC[code])
    if code in PERCENT:
        out["percent"] = PERCENT[code]
    if code in ETA:
        out["eta"] = ETA[code]
    return out


def stub_numbers(code: str) -> dict:
    """Полный `NUMBERS` для тестового словаря: решённое — из таблицы, нерешённое — английское
    (заглушка, пока нет настоящего словаря)."""
    return {"percent": _PCT, "eta": ETA["en"], **expected(code)}
