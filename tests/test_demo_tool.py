"""tools/demo.py: подставной движок и снимки окон для сверки с макетом."""

import ast
import inspect
from pathlib import Path

from PySide6.QtGui import QImage

from torrentclient import disk
from torrentclient.engine import Engine
from tools import demo
from tools.demo import DemoEngine

UI = Path(__file__).resolve().parent.parent / "torrentclient" / "ui"


def _engine_calls() -> set[str]:
    """Методы движка, которыми пользуется интерфейс: и вызовы (`self._engine.x(…)`,
    `engine.x(…)`, `e.x(…)` в меню торрента), и ссылки без вызова (`map(self._engine.x, …)`)."""
    names = set()
    for path in UI.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Attribute) or node.attr.startswith("_"):
                continue
            owner = node.value
            if isinstance(owner, ast.Name) and owner.id == "e" and not hasattr(Engine, node.attr):
                continue  # `e` бывает и исключением (`e.tid` у AlreadyAddedError)
            if (isinstance(owner, ast.Attribute) and owner.attr == "_engine") or (
                    isinstance(owner, ast.Name) and owner.id in ("engine", "e")):
                names.add(node.attr)
    return names


def test_engine_references_without_calls_are_found():
    assert "magnet_uri" in _engine_calls()  # torrent_actions: map(self._engine.magnet_uri, …)


def test_demo_engine_answers_every_call_the_ui_makes():
    calls = _engine_calls()
    assert {"torrents", "poll", "totals", "files", "set_priority", "relocate"} <= calls
    for name in calls:
        assert hasattr(Engine, name), name  # разбор нашёл настоящие методы движка
        assert callable(getattr(DemoEngine, name, None)), name
        # Подставной метод принимает всё, что принимает настоящий.
        real = [p for p in inspect.signature(getattr(Engine, name)).parameters.values()
                if p.name != "self"]
        required = [p.name for p in real if p.default is p.empty]
        optional = {p.name: None for p in real if p.default is not p.empty}
        inspect.signature(getattr(DemoEngine, name)).bind(None, *required, **optional)


def test_demo_engine_has_the_six_mockup_torrents():
    views = {v.tid: v for v in DemoEngine().torrents()}
    assert len(views) == 6
    assert views["ubuntu"].priority == "high" and round(views["ubuntu"].progress, 2) == 0.63
    assert views["series"].state == "queued" and views["series"].waiting_for == views["ubuntu"].name
    assert views["blender"].state == "seeding"
    assert views["film"].state == "paused" and views["film"].progress == 0.48
    assert views["debian"].state == "metadata"
    assert views["old"].state == "error" and views["old"].error_kind == "no_access"
    assert DemoEngine([]).torrents() == []


def test_demo_shoots_every_window_in_both_themes(clean_app, tmp_path):
    saved = demo.main(tmp_path)
    names = {p.name for p in saved}
    for theme in ("dark", "light"):
        for kind in ("main", "cards", "menu", "add", "settings", "empty"):
            assert f"{kind}-{theme}.png" in names
    main = QImage(str(tmp_path / "main-dark.png"))
    assert (main.width(), main.height()) == demo.WINDOW_SIZE
    assert disk.free_space is not None and disk.free_space.__module__ == "torrentclient.disk"
