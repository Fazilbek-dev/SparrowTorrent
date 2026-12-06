import ast
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent / "torrentclient"
FORBIDDEN = {"socket", "urllib", "http", "ssl", "requests"}
QTNETWORK_ALLOWED = {"QLocalServer", "QLocalSocket"}


def _sources():
    return sorted(PKG.rglob("*.py"))


def _imports(path):
    """Yield (module, imported_names) for every import statement."""
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, None
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            yield node.module or "", [a.name for a in node.names]


def _violations(module, names):
    parts = module.split(".")
    if parts[0] in FORBIDDEN:
        return [module]
    if parts[0] != "PySide6":
        return []
    if len(parts) > 1 and parts[1].startswith("QtWebEngine"):
        return [module]
    if len(parts) > 1 and parts[1] == "QtNetwork":
        if names is None:
            return [module]
        return [f"{module}.{n}" for n in names if n not in QTNETWORK_ALLOWED]
    if len(parts) == 1 and names:
        return [f"PySide6.{n}" for n in names if n == "QtNetwork" or n.startswith("QtWebEngine")]
    return []


def test_no_forbidden_imports():
    bad = []
    for path in _sources():
        for module, names in _imports(path):
            bad += [f"{path.name}: {v}" for v in _violations(module, names)]
    assert not bad, bad


def test_libtorrent_only_in_engine():
    bad = []
    for path in _sources():
        if path.name == "engine.py" and path.parent == PKG:
            continue
        for module, _ in _imports(path):
            if module.split(".")[0] == "libtorrent":
                bad.append(f"{path.relative_to(PKG)}: {module}")
    assert not bad, bad
