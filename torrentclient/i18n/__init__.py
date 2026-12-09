"""Переводы интерфейса: текущий язык, тексты по ключу, формы по числу, числа языка.

Словарь языка — модуль `torrentclient.i18n.<код>` (устройство описано в `ru.py`). Новый язык —
это новый файл-словарь и его код в `LANGUAGES`.

Текст берётся в момент показа (`t`, `tp`), поэтому смена языка действует сразу. Ключа нет в
словаре текущего языка — берётся английский, потом русский (исходный). Нет и там — `KeyError`:
это ошибка программиста, её ловит тест полноты словарей.
"""
from __future__ import annotations

import importlib
from collections.abc import Mapping
from types import MappingProxyType, ModuleType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from torrentclient.settings import Settings

# Коды языков в порядке списка в настройках.
LANGUAGES: tuple[str, ...] = ("ru", "en", "es", "pt", "fr", "de", "tr", "uk", "uz", "zh", "ja")
_SOURCE = "ru"  # исходный словарь: в нём есть все ключи
_FALLBACK = "en"  # следующий после текущего языка

# Китайский традиционным письмом (словаря для него нет) — английский; остальной китайский
# («zh-Hans», «zh-CN», «zh-SG», просто «zh») — `zh`.
_ZH_TRADITIONAL = {"hant", "tw", "hk", "mo"}

_current = _SOURCE
_loaded: dict[str, ModuleType | None] = {}


def _catalog(code: str) -> ModuleType | None:
    """Словарь языка или None, если его файла нет (например, не попал в сборку): тогда тексты
    берутся по цепочке, английские и русские."""
    if code not in _loaded:
        name = f"{__name__}.{code}"
        try:
            _loaded[code] = importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name != name:  # словарь есть, но сам что-то не нашёл — это ошибка
                raise
            _loaded[code] = None
    return _loaded[code]


def _chain() -> list[ModuleType]:
    """Словари по порядку поиска: текущий язык, английский, русский (без повторов и пропусков)."""
    codes = dict.fromkeys((_current, _FALLBACK, _SOURCE))
    return [cat for cat in map(_catalog, codes) if cat is not None]


def current() -> str:
    """Код текущего языка."""
    return _current


def set_language(code: str) -> None:
    """Сделать язык текущим; неизвестный код — `ValueError`."""
    global _current
    if code not in LANGUAGES:
        raise ValueError(f"unknown language: {code!r}")
    _current = code


def native_name(code: str) -> str:
    """Подпись языка в списке настроек — на самом языке («English», «日本語»): `NAME` его
    словаря (словарь есть у каждого языка из `LANGUAGES`)."""
    cat = _catalog(code)
    return cat.NAME if cat is not None else code  # словаря нет: сам код, а не падение окна


def raw(key: str) -> str:
    """Шаблон по ключу на текущем языке как есть, без подстановки (`{имя}` и `{{ }}` остаются).
    Пустая строка в словаре — перевода нет: ищется дальше (английский, русский)."""
    for cat in _chain():
        text = cat.TEXTS.get(key)
        if text:
            return text
    raise KeyError(key)


def all_translations(key: str) -> list[str]:
    """Текст ключа на каждом из языков, где он есть (без подстановок)."""
    out = []
    for code in LANGUAGES:
        cat = _catalog(code)
        value = getattr(cat, "TEXTS", {}).get(key) if cat is not None else None
        if isinstance(value, str):
            out.append(value)
    return out


def t(key: str, **kwargs: object) -> str:
    """Текст по ключу на текущем языке с подстановкой `{имя}`. Подстановка — всегда: шаблон,
    которому не передали значение, даёт `KeyError`; фигурные скобки в тексте — `{{ }}`."""
    return raw(key).format(**kwargs)


def tp(key: str, n: int, **kwargs: object) -> str:
    """Форма по числу n («Подключено 5 человек») с подстановкой `{n}` и `kwargs`. Пустые формы —
    перевода нет: ищется дальше."""
    for cat in _chain():
        forms = cat.PLURALS.get(key)
        if forms and all(forms):
            return forms[cat.plural_index(n)].format(n=n, **kwargs)
    raise KeyError(key)


def numbers() -> Mapping:
    """Разделитель, единицы и шаблоны чисел текущего языка (`NUMBERS` словаря) — только для
    чтения: изменить словарь через результат нельзя."""
    num = _chain()[0].NUMBERS
    return MappingProxyType({**num, "units": tuple(num["units"]),
                             "eta": MappingProxyType(dict(num["eta"]))})


def forbidden() -> tuple[str, ...]:
    """Слова, которых не должно быть на главном экране, на текущем языке."""
    return tuple(_chain()[0].FORBIDDEN)


def resolve_system(ui_languages: list[str]) -> str:
    """Язык для «Как в Windows»: первый распознанный из языков интерфейса Windows
    (`QLocale.system().uiLanguages()`, например «ru-RU», «zh-Hans-CN»). Ничего — английский."""
    for tag in ui_languages:
        parts = tag.casefold().replace("_", "-").split("-")
        lang, rest = parts[0], set(parts[1:])
        if lang == "zh":
            # Письмо важнее региона («zh-Hans-HK» — упрощённое). Традиционное — английский,
            # дальше не ищем.
            if "hans" not in rest and rest & _ZH_TRADITIONAL:
                return _FALLBACK
            return "zh"
        if lang in LANGUAGES:
            return lang
    return _FALLBACK


def system_ui_languages() -> list[str]:
    """Языки интерфейса Windows по порядку («ru-RU», «en-US»)."""
    from PySide6.QtCore import QLocale  # Qt нужен только здесь; без QApplication тоже работает

    return list(QLocale.system().uiLanguages())


def system_language() -> str:
    """Язык, который сейчас значит «Как в Windows»."""
    return resolve_system(system_ui_languages())


def apply_settings_language(settings: Settings) -> str:
    """Делает текущим язык из настроек («system» — язык Windows) и возвращает его код."""
    code = settings.language if settings.language in LANGUAGES else system_language()
    set_language(code)
    return code
