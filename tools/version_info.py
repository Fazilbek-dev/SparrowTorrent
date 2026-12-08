"""Свойства SparrowTorrent.exe для PyInstaller (--version-file): описание и продукт
«Sparrow Torrent».

Запуск из корня репозитория: .venv\\Scripts\\python.exe -m tools.version_info [версия]
Пишет build\\version_info.txt; без версии берёт __version__ из torrentclient/__init__.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

from torrentclient import APP_NAME, AUTHOR, EXE_NAME, __version__

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "version_info.txt"


def _numbers(version: str) -> tuple[int, int, int, int]:
    """«0.3.0» → (0, 3, 0, 0): Windows хранит версию файла как четыре числа по 16 бит."""
    texts = version.split(".")
    if not 1 <= len(texts) <= 4 or not all(t.isascii() and t.isdigit() for t in texts):
        raise ValueError(f"Неверная версия {version!r}: нужно от 1 до 4 чисел через точку")
    parts = [int(t) for t in texts]
    if any(p > 0xFFFF for p in parts):
        raise ValueError(f"Неверная версия {version!r}: каждая часть должна быть от 0 до 65535")
    return tuple(parts + [0] * (4 - len(parts)))  # type: ignore[return-value]


def render(version: str) -> str:
    """Текст VSVersionInfo в том виде, в каком его читает PyInstaller (eval)."""
    nums = _numbers(version)
    strings = [
        ("CompanyName", AUTHOR),
        ("FileDescription", APP_NAME),
        ("FileVersion", version),
        ("InternalName", EXE_NAME),
        ("LegalCopyright", f"© 2026 {AUTHOR}"),
        ("OriginalFilename", f"{EXE_NAME}.exe"),
        ("ProductName", APP_NAME),
        ("ProductVersion", version),
    ]
    rows = ",\n".join(f"          StringStruct({k!r}, {v!r})" for k, v in strings)
    return f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={nums},
    prodvers={nums},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        '041904B0',
        [
{rows}
        ])
    ]),
    VarFileInfo([VarStruct('Translation', [1049, 1200])])
  ]
)
"""


def main(argv: list[str] | None = None, out: Path = OUT) -> int:
    args = sys.argv[1:] if argv is None else argv
    version = args[0] if args else __version__
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(version), encoding="utf-8")
    print(f"Свойства exe: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
