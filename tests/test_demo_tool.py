"""tools/demo.py: подставной движок и снимки окон для сверки с макетом."""

import ast
import inspect
from pathlib import Path

import pytest
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from torrentclient import disk, i18n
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
        for kind in ("main", "cards", "menu", "add", "settings", "settings-expert", "empty"):
            assert f"{kind}-{theme}.png" in names
    main = QImage(str(tmp_path / "main-dark.png"))
    assert (main.width(), main.height()) == demo.WINDOW_SIZE
    assert disk.free_space is not None and disk.free_space.__module__ == "torrentclient.disk"


def test_demo_language_option_parses_one_language_or_all(tmp_path):
    assert demo.parse_args([str(tmp_path)]) == (tmp_path, None)
    assert demo.parse_args([str(tmp_path), "--lang", "de"]) == (tmp_path, ["de"])
    assert demo.parse_args([str(tmp_path), "--lang", "all"]) == (tmp_path, list(i18n.LANGUAGES))
    with pytest.raises(SystemExit):
        demo.parse_args([str(tmp_path), "--lang", "xx"])


@pytest.mark.parametrize(("code", "themes"), [("es", ("dark",)), ("ja", ("dark", "light"))])
def test_demo_shoots_each_language_into_its_folder(clean_app, tmp_path, code, themes):
    from torrentclient.ui import qt_translations, tray

    saved = demo.main(tmp_path, [code])
    names = {p.relative_to(tmp_path).as_posix() for p in saved}
    kinds = ("main", "cards", "menu", "add", "settings", "settings-expert", "empty")
    assert names == {f"{code}/{kind}-{theme}.png" for kind in kinds for theme in themes}
    # Язык, переводы Qt и значок в трее — как до снимков.
    assert i18n.current() == "ru"
    assert not qt_translations.has_qt_translations(QApplication.instance())
    assert tray.QSystemTrayIcon is not demo._NoTray


def test_demo_data_follows_the_language():
    try:
        i18n.set_language("fr")
        views = {v.tid: v for v in DemoEngine().torrents()}
        assert views["ubuntu"].save_path == r"D:\Downloads"
        assert views["film"].name == "Film 2001 (1080p).mkv"
        assert DemoEngine().trackers("ubuntu")[0].status == i18n.t("tracker.working")
    finally:
        i18n.set_language("ru")
    assert DemoEngine().torrents()[0].save_path == demo.SAVE_DIR


def test_demo_closes_the_window_when_a_shot_fails(clean_app, tmp_path, monkeypatch):
    """Снимок прервался (например, окно попало на экран) — главное окно закрыто, язык прежний."""
    from torrentclient.ui.main_window import MainWindow

    def fail(*_args):
        raise RuntimeError("окно попало на экран")

    monkeypatch.setattr(demo, "_menu_shot", fail)
    with pytest.raises(RuntimeError):
        demo.main(tmp_path, ["en"])
    assert [w for w in QApplication.topLevelWidgets()
            if isinstance(w, MainWindow) and w.isVisible()] == []
    assert i18n.current() == "ru"
