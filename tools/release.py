"""Инструмент владельца: ключ выпуска, подписанный манифест, описание изменений на всех
языках из CHANGELOG.md и docs/changelog/CHANGELOG.<код>.md.

Запуск из корня репозитория: .venv\\Scripts\\python -m tools.release <команда>
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from torrentclient import ed25519, update_check, update_key
from torrentclient.i18n import LANGUAGES, native_name

DEFAULT_KEY = Path.home() / ".torrentclient-release" / "release.key"
SOURCE_LANGUAGE = "ru"  # CHANGELOG.md — исходный, русский
OPEN_LANGUAGES = ("en", "ru")  # на странице выпуска целиком, остальные — свёрнуты


def keygen(path: Path) -> bytes:
    """Создаёт seed и пишет его hex. Существующий файл не трогает. Возвращает открытый ключ."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    seed = os.urandom(32)
    with open(path, "x", encoding="ascii") as f:
        f.write(seed.hex())
    return ed25519.public_key(seed)


def load_seed(path: Path) -> bytes:
    seed = bytes.fromhex(Path(path).read_text(encoding="ascii").strip())
    if len(seed) != 32:
        raise ValueError("seed must be 32 bytes")
    return seed


def make_manifest(setup: Path, version: str) -> bytes:
    setup = Path(setup)
    data = setup.read_bytes()
    manifest = {
        "version": version,
        "file": setup.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
    }
    return json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")


def changelog_section(text: str, version: str) -> str:
    """Текст под заголовком '## <version>' до следующего '## ', без краёв."""
    lines = text.splitlines()
    heading = f"## {version}"
    for i, line in enumerate(lines):
        if line.strip() == heading:
            body = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    break
                body.append(nxt)
            return "\n".join(body).strip()
    raise KeyError(version)


def _cmd_keygen(args) -> int:
    try:
        public = keygen(args.key)
    except FileExistsError:
        print(f"Файл ключа уже существует: {args.key}. Он не перезаписан.", file=sys.stderr)
        return 1
    print(public.hex())
    print(f"Сохраните копию файла ключа {args.key} в надёжном месте: "
          "без него выпустить обновление нельзя.")
    return 0


def _cmd_manifest(args) -> int:
    try:
        seed = load_seed(args.key)
    except (OSError, ValueError):
        print(f"Не удалось прочитать ключ выпуска {args.key}: файла нет или он повреждён "
              "(нужны 64 hex-символа). Файлы не записаны.", file=sys.stderr)
        return 1
    data = make_manifest(args.setup, args.version)
    signature = ed25519.sign(seed, data)
    # Та же проверка, что сделает установленная программа: подпись, формат, имя файла.
    try:
        manifest = update_check.verify_manifest(data, signature, update_key.PUBLIC_KEY)
    except update_check.IntegrityError:
        print("Ключ не тот: подпись не сходится с открытым ключом из "
              "torrentclient/update_key.py. Файлы не записаны.", file=sys.stderr)
        return 1
    if manifest.file != f"TorrentClient-Setup-{args.version}.exe":
        print(f"Имя установщика {manifest.file} не соответствует версии {args.version}: "
              f"ожидалось TorrentClient-Setup-{args.version}.exe. Файлы не записаны.",
              file=sys.stderr)
        return 1
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "update.json").write_bytes(data)
    (out / "update.json.sig").write_bytes(signature)
    print(f"Записано: {out / 'update.json'}, {out / 'update.json.sig'}")
    return 0


def changelog_path(root: Path, code: str) -> Path:
    """Журнал изменений языка: русский (исходный) — CHANGELOG.md, переводы — в docs/changelog."""
    if code == SOURCE_LANGUAGE:
        return Path(root) / "CHANGELOG.md"
    return Path(root) / "docs" / "changelog" / f"CHANGELOG.{code}.md"


def release_notes(root: Path, version: str) -> tuple[dict[str, str], list[str]]:
    """Раздел версии на каждом языке и коды языков, где его нет (нет файла, раздела, раздел
    пуст или файл не в UTF-8)."""
    notes: dict[str, str] = {}
    missing: list[str] = []
    for code in LANGUAGES:
        try:
            section = changelog_section(
                changelog_path(root, code).read_text(encoding="utf-8"), version)
        except (OSError, KeyError, UnicodeDecodeError):
            section = ""
        if section:
            notes[code] = section
        else:
            missing.append(code)
    return notes, missing


def release_body(notes: dict[str, str]) -> str:
    """Текст страницы выпуска на GitHub (одна страница для всех): английский и русский
    целиком, остальные языки — свёрнутыми блоками с названием языка. Пустые строки вокруг
    текста в <details> нужны, чтобы GitHub разобрал внутри Markdown."""
    parts = [f"## {native_name(code)}\n\n{notes[code]}\n" for code in OPEN_LANGUAGES]
    parts += [f"<details><summary>{native_name(code)}</summary>\n\n{notes[code]}\n\n</details>\n"
              for code in LANGUAGES if code not in OPEN_LANGUAGES]
    return "\n".join(parts)


def _write(path: Path, text: str) -> None:
    path.write_bytes(text.encode("utf-8"))  # UTF-8 без BOM, переводы строк как есть


def _cmd_notes(args) -> int:
    notes, missing = release_notes(args.root, args.version)
    if missing:
        files = ", ".join(str(changelog_path(args.root, code)) for code in missing)
        print(f"Нет раздела «## {args.version}» в журнале изменений на языках: "
              f"{', '.join(missing)} ({files}). Допишите разделы (файлы — в UTF-8). "
              "Файлы не записаны.",
              file=sys.stderr)
        return 1
    if args.check:
        print(f"Раздел «## {args.version}» есть на всех языках ({len(notes)}).")
        return 0
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    # release-notes.md — русский: его читают уже установленные 0.3.x.
    _write(out / "release-notes.md", notes[SOURCE_LANGUAGE])
    for code, section in notes.items():
        _write(out / f"release-notes.{code}.md", section)
    _write(out / "release-body.md", release_body(notes))
    print(f"Записано в {out}: release-notes.md, release-notes.<код>.md ({len(notes)}), "
          "release-body.md")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools.release")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("keygen", help="создать ключ выпуска")
    p.add_argument("--key", type=Path, default=DEFAULT_KEY)
    p.set_defaults(func=_cmd_keygen)

    p = sub.add_parser("manifest", help="создать и подписать update.json")
    p.add_argument("--setup", type=Path, required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--key", type=Path, default=DEFAULT_KEY)
    p.set_defaults(func=_cmd_manifest)

    p = sub.add_parser("notes", help="описание изменений выпуска на всех языках")
    p.add_argument("--version", required=True)
    p.add_argument("--root", type=Path, default=Path("."), help="корень репозитория")
    what = p.add_mutually_exclusive_group(required=True)
    what.add_argument("--out-dir", type=Path,
                      help="папка для release-notes*.md и release-body.md (UTF-8 без BOM)")
    what.add_argument("--check", action="store_true",
                      help="только проверить, что раздел версии есть на всех языках")
    p.set_defaults(func=_cmd_notes)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
