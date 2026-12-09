"""Категории торрентов (0.6.1): имя, папка и тип содержимого для подсказки. Без Qt и libtorrent.

Подсказка — по тому, каких файлов в торренте больше по размеру (не по числу: фильм с десятками
обложек — всё равно фильм). Категория по умолчанию находится по `kind`; удалили её — «Разное»,
удалили и её — без категории.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from torrentclient import i18n, media, safety
from torrentclient.i18n import t

KINDS = ("video", "audio", "programs", "books", "other", "")
DEFAULT_IDS = ("video", "audio", "programs", "books", "other")
AUDIO = frozenset({"mp3", "flac", "wav", "aac", "ogg", "m4a", "opus", "wma", "ape"})
IMAGES = frozenset({"iso", "img"})
BOOKS = frozenset({"pdf", "epub", "fb2", "djvu", "mobi", "azw3", "cbz", "cbr"})


@dataclass(frozen=True)
class Category:
    id: str
    name: str
    path: str
    kind: str = ""


def defaults(download_dir: str) -> list[dict]:
    """Набор по умолчанию: подпапки папки загрузок, имена — на языке интерфейса."""
    out = []
    for cid in DEFAULT_IDS:
        name = t(f"category.default.{cid}")
        out.append({"id": cid, "name": name, "path": str(Path(download_dir) / name),
                    "kind": cid})
    return out


def parse(raw, resolve: bool = True, download_dir: str = "") -> list[Category]:
    """Категории из настроек; неверные записи и повторы id отбрасываются. Пустое имя у категории
    по умолчанию (0.6.4) — её название на языке интерфейса (`resolve`), иначе остаётся пустым."""
    out: list[Category] = []
    seen: set[str] = set()
    if not isinstance(raw, list):
        return out
    for item in raw:
        if not isinstance(item, dict):
            continue
        cid, name, path, kind = (item.get(k) for k in ("id", "name", "path", "kind"))
        kind = "" if kind is None else kind
        if not all(isinstance(v, str) for v in (cid, name, path, kind)):
            continue
        if not name and cid in DEFAULT_IDS:
            name = t(f"category.default.{cid}") if resolve else ""
        elif not name:
            continue
        if not cid or kind not in KINDS or cid in seen:
            continue
        seen.add(cid)
        if resolve and download_dir and path and not Path(path).is_absolute():
            # Подпапка папки загрузок, записанная именем (0.6.4): следует за папкой загрузок.
            path = str(Path(download_dir) / path)
        out.append(Category(cid, name, path, kind))
    return out


def _relative_to_downloads(path: str, download_dir: str) -> str:
    """Подпапка папки загрузок — её именем (тогда она следует за папкой загрузок); иначе как
    есть."""
    if path and download_dir and Path(path).is_absolute():
        try:
            if Path(path).parent.resolve() == Path(download_dir).resolve():
                return Path(path).name
        except OSError:
            return path
    return path


def default_name_any_language(cid: str, name: str) -> bool:
    """`name` — название категории по умолчанию `cid` на одном из языков программы."""
    if cid not in DEFAULT_IDS:
        return False
    return name.strip().casefold() in {
        n.casefold() for n in i18n.all_translations(f"category.default.{cid}")}


def pin(raw, download_dir: str) -> list[dict]:
    """Закрепить набор (0.6.4): папки категорий по умолчанию больше не зависят от языка, а
    названия, совпадающие с названием по умолчанию на любом языке, хранятся пустыми — их
    показывают на текущем языке. Переименованные человеком не трогаются."""
    if raw is None:
        return [dict(item, name="", path=t(f"category.default.{item['id']}"))
                for item in defaults(download_dir)]
    out = []
    for item in raw:
        item = dict(item)
        if default_name_any_language(str(item.get("id", "")), str(item.get("name", ""))):
            item["name"] = ""
        item["path"] = _relative_to_downloads(str(item.get("path", "")), download_dir)
        out.append(item)
    return out


def _ext(path: str) -> str:
    name = re.split(r"[\\/]", path)[-1]
    stem, dot, ext = name.rpartition(".")
    return ext.lower() if dot and stem else ""


def content_kind(files: list[tuple[str, int]]) -> str:
    """Тип содержимого торрента по преобладающим (по размеру) файлам."""
    totals: dict[str, int] = {}
    for path, size in files:
        ext = _ext(path)
        if media.is_video(path):
            kind = "video"
        elif ext in AUDIO:
            kind = "audio"
        elif safety.is_program(path) or ext in IMAGES:
            kind = "programs"
        elif ext in BOOKS:
            kind = "books"
        else:
            kind = "other"
        totals[kind] = totals.get(kind, 0) + max(0, size)
    if not totals or not any(totals.values()):
        return "other"
    return max(totals, key=lambda k: totals[k])


def of(settings) -> list[Category]:
    """Категории из настроек: пока человек их не менял (None) — набор по умолчанию на текущем
    языке и от текущей папки загрузок."""
    raw = settings.categories
    return parse(defaults(settings.download_dir) if raw is None else raw,
                 download_dir=settings.download_dir)


def by_id(categories: list[Category], cid: str | None) -> Category | None:
    return next((c for c in categories if c.id == cid), None)


def suggest(files: list[tuple[str, int]], categories: list[Category]) -> str | None:
    """id подсказанной категории; нет подходящей и нет «Разное» — None."""
    kind = content_kind(files)
    for wanted in (kind, "other"):
        found = next((c for c in categories if c.kind == wanted), None)
        if found is not None:
            return found.id
    return None


def find_or_add(raw: list[dict], name: str, path: str,
                download_dir: str) -> tuple[list[dict], str]:
    """Категория из другой программы (0.6.2): с тем же именем (без учёта регистра) — её id;
    иначе новая с этим именем и папкой (неполный путь — подпапка папки загрузок, как в 0.6.1),
    без подсказки по содержимому. Исходный список не меняется."""
    wanted = name.casefold()
    for item in raw:
        cid_ = str(item.get("id", ""))
        stored = str(item.get("name", ""))
        # Пустое имя — категория по умолчанию (0.6.4): совпадает с её названием на любом языке.
        if (stored.casefold() == wanted
                or (not stored and default_name_any_language(cid_, name))):
            return list(raw), item["id"]
    ids = {item.get("id") for item in raw}
    cid = uuid.uuid4().hex[:8]
    while cid in ids:
        cid = uuid.uuid4().hex[:8]
    # Неполная папка — подпапка загрузок, записанная именем: следует за папкой загрузок.
    folder = path if path and Path(path).is_absolute() else name
    return list(raw) + [{"id": cid, "name": name, "path": folder, "kind": ""}], cid
