"""Видимое имя — «Sparrow Torrent», внутренние имена — прежние «TorrentClient»; значок программы."""

import ast
import re
import struct
from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon, QImage

from torrentclient import APP_NAME, update_check

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "torrentclient"
ICON = PACKAGE / "ui" / "icon.ico"

# Внутренние имена, которые нельзя менять: от них зависят обновление с 0.2.1, данные и реестр.
ALLOWED = {
    "TorrentClientRunning",  # мьютекс, его ждёт установщик (AppMutex)
    "TorrentClient-",  # имя канала единственного экземпляра
    "TorrentClient.torrent",  # ProgID ассоциации
    "TorrentClient-updater",  # User-Agent
    update_check._FILE_RE.pattern,  # имя файла установщика в манифесте
}
REPO_URL = "https://github.com/Fazilbek-dev/SparrowTorrent"


def _docstring_ids(tree: ast.AST) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                ids.add(id(body[0].value))
    return ids


def _offending_strings(package: Path = PACKAGE) -> list[str]:
    found = []
    for path in sorted(package.rglob("*.py")):
        if path == package / "__init__.py":  # INTERNAL_NAME; подпакеты проверяются
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        docstrings = _docstring_ids(tree)
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                continue
            if id(node) in docstrings or "TorrentClient" not in node.value:
                continue
            if node.value in ALLOWED or node.value.startswith(REPO_URL):
                continue
            found.append(f"{path.relative_to(package).as_posix()}:{node.lineno}: {node.value!r}")
    return found


def test_visible_strings_use_app_name():
    assert _offending_strings() == []


OLD_NAME = re.compile(r"Вороб|Vorobe?y", re.IGNORECASE)


def test_app_name_is_sparrow_torrent():
    assert APP_NAME == "Sparrow Torrent"


def _old_name_strings(package: Path = PACKAGE) -> list[str]:
    """Строки со старым именем «Воробей» вне словарей (`i18n/`) и докстрингов."""
    found = []
    for path in sorted(package.rglob("*.py")):
        if "i18n" in path.relative_to(package).parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        docstrings = _docstring_ids(tree)
        found += [f"{path.relative_to(package).as_posix()}:{node.lineno}: {node.value!r}"
                  for node in ast.walk(tree)
                  if isinstance(node, ast.Constant) and isinstance(node.value, str)
                  and id(node) not in docstrings and OLD_NAME.search(node.value)]
    return found


def test_no_old_name_in_program():
    assert _old_name_strings() == []


def test_old_name_scan_sees_string_constants(tmp_path):
    (tmp_path / "x.py").write_text(
        '"""«Воробей» в докстринге можно."""\n'
        'A = "Воробей"\n'
        'B = "vorobey.log"\n', encoding="utf-8")
    (tmp_path / "i18n").mkdir()
    (tmp_path / "i18n" / "ru.py").write_text('X = "Воробей"\n', encoding="utf-8")
    assert _old_name_strings(tmp_path) == ["x.py:2: 'Воробей'", "x.py:3: 'vorobey.log'"]


def test_branding_scan_sees_string_constants(tmp_path):
    """Проверка не пустая: строка с именем находится, докстринг и разрешённые — нет."""
    (tmp_path / "x.py").write_text(
        '"""TorrentClient docstring."""\n'
        'TITLE = "TorrentClient"\n'
        'MUTEX = "TorrentClientRunning"\n'
        'URL = "https://github.com/Fazilbek-dev/SparrowTorrent/releases"\n',
        encoding="utf-8")
    (tmp_path / "__init__.py").write_text('INTERNAL_NAME = "TorrentClient"\n', encoding="utf-8")
    # Пропускается только __init__.py самого пакета (там INTERNAL_NAME), а не подпакетов.
    (tmp_path / "ui").mkdir()
    (tmp_path / "ui" / "__init__.py").write_text('NAME = "TorrentClient"\n', encoding="utf-8")
    assert _offending_strings(tmp_path) == ["ui/__init__.py:1: 'TorrentClient'",
                                            "x.py:2: 'TorrentClient'"]


def _ico_sizes(data: bytes) -> list[int]:
    reserved, kind, count = struct.unpack_from("<HHH", data, 0)
    assert (reserved, kind) == (0, 1)
    sizes = []
    for i in range(count):
        w, h, colors, _, planes, bits, length, offset = struct.unpack_from(
            "<BBBBHHII", data, 6 + 16 * i)
        assert w == h and bits == 32
        assert data[offset:offset + 8] == b"\x89PNG\r\n\x1a\n"
        assert offset + length <= len(data)
        sizes.append(256 if w == 0 else w)
    return sizes


def test_icon_has_all_sizes():
    sizes = _ico_sizes(ICON.read_bytes())
    assert sorted(sizes) == [16, 20, 24, 32, 40, 48, 64, 256]


def test_icon_loads_in_qt(qapp):
    pixmap = QIcon(str(ICON)).pixmap(QSize(16, 16))
    assert not pixmap.isNull() and pixmap.width() == 16


def test_icon_corners_transparent_center_opaque(qapp):
    data = ICON.read_bytes()
    count = struct.unpack_from("<H", data, 4)[0]
    image = None
    for i in range(count):
        w, _, _, _, _, _, length, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
        if w == 0:
            image = QImage.fromData(data[offset:offset + length], "PNG")
            break
    assert image is not None, "в icon.ico нет записи 256×256 (ширина 0)"
    assert image.width() == 256
    assert image.pixelColor(0, 0).alpha() == 0
    assert image.pixelColor(255, 255).alpha() == 0
    assert image.pixelColor(128, 128).alpha() == 255


def test_app_icon_is_the_ico(qapp):
    from torrentclient.ui.tray import app_icon
    assert not app_icon().pixmap(QSize(32, 32)).isNull()
    assert not (PACKAGE / "ui" / "icon.svg").exists()
