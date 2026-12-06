"""Инструмент владельца: ключ выпуска, подписанный манифест, заметки из CHANGELOG.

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

DEFAULT_KEY = Path.home() / ".torrentclient-release" / "release.key"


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


def _cmd_notes(args) -> int:
    text = Path(args.changelog).read_text(encoding="utf-8")
    try:
        section = changelog_section(text, args.version)
    except KeyError:
        print(f"В {args.changelog} нет раздела для версии {args.version}.", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out).write_bytes(section.encode("utf-8"))
    else:
        print(section)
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

    p = sub.add_parser("notes", help="напечатать раздел CHANGELOG")
    p.add_argument("--version", required=True)
    p.add_argument("--changelog", type=Path, default=Path("CHANGELOG.md"))
    p.add_argument("--out", type=Path, help="записать в файл (UTF-8 без BOM) вместо вывода на экран")
    p.set_defaults(func=_cmd_notes)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
