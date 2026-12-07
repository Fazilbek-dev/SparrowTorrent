"""Все видимые тексты — из словаря: кириллицы в строках программы вне `torrentclient/i18n/` нет.

Разрешены только докстринги и аргументы вызовов журнала (`log.*`, `logging.*`): журнал остаётся
на русском. Комментарии — не строки, их тест не видит.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "torrentclient"
CYRILLIC = re.compile(r"[Ѐ-ӿ]")
LOGGERS = {"log", "logging"}

# Временные исключения: файл → разрешённые строки (None — весь файл).
TEMPORARY: dict[str, frozenset[str] | None] = {
    # Единицы и числа `formatting.py` переходят на `i18n.numbers()` в задаче 3.
    # Task 3 removes this.
    "ui/formatting.py": None,
    # Имя программы: `APP_NAME` переименовывается в «Sparrow Torrent» в задаче 7 (до неё — как
    # было). Task 7 removes this.
    "__init__.py": frozenset({"Воробей"}),
}


def _allowed_nodes(tree: ast.AST) -> set[int]:
    """id узлов, где кириллица разрешена: докстринги и всё внутри аргументов `log.*(...)`."""
    allowed: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                allowed.add(id(body[0].value))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
              and isinstance(node.func.value, ast.Name) and node.func.value.id in LOGGERS):
            for arg in [*node.args, *(kw.value for kw in node.keywords)]:
                allowed.update(id(sub) for sub in ast.walk(arg))
    return allowed


def _offenders(path: Path, root: Path = ROOT) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    allowed = _allowed_nodes(tree)
    rel = path.relative_to(root).as_posix()
    exempt = TEMPORARY.get(rel, frozenset())
    if exempt is None:
        return []
    return [f"torrentclient/{rel}:{node.lineno}: {node.value[:60]!r}"
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
            and CYRILLIC.search(node.value) and id(node) not in allowed
            and node.value not in exempt]


def _sources() -> list[Path]:
    return [p for p in sorted(ROOT.rglob("*.py")) if "i18n" not in p.relative_to(ROOT).parts]


def test_no_cyrillic_outside_catalog():
    found = [line for path in _sources() for line in _offenders(path)]
    assert not found, "Тексты не из словаря:\n" + "\n".join(found)


def test_checker_sees_texts(tmp_path):
    """Проверка ловит строку и f-строку, но не докстринг и не запись в журнал."""
    src = tmp_path / "torrentclient"
    src.mkdir()
    (src / "m.py").write_text(
        '"""Модуль."""\n'
        'import logging\n'
        'log = logging.getLogger(__name__)\n'
        'def f(x):\n'
        '    """Функция."""\n'
        '    log.warning("Журнал %s", x)\n'
        '    log.info(f"Журнал {x}")\n'
        '    a = "Текст"\n'
        '    return f"Ещё {x}"\n', encoding="utf-8")
    lines = _offenders(src / "m.py", src)
    assert [line.split(":")[1] for line in lines] == ["8", "9"]


def test_temporary_exceptions_exist():
    """Исключения указывают на настоящие файлы (опечатка не должна тихо отключать проверку)."""
    assert all((ROOT / rel).is_file() for rel in TEMPORARY)
