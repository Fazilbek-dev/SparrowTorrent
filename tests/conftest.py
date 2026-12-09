import os

# Окна тестов не должны появляться на экране; при необходимости можно переопределить
# переменной окружения QT_QPA_PLATFORM. Задаётся до импорта PySide6/Qt.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _offscreen_with_screen() -> str:
    """Платформа offscreen с экраном 1920×1080 (`offscreen.json`) вместо 800×800 по умолчанию:
    на маленьком экране Qt ужимает окно 1180×720 и сохранённое положение окна.

    Путь — относительный: аргументы платформы делятся двоеточием, и «D:» в пути их ломает.
    Поэтому QApplication создаётся сразу (`pytest_configure`), пока текущая папка та же. Если
    файла не найти (другой диск), остаётся обычный offscreen: несуществующий configfile
    роняет Qt."""
    config = os.path.join(os.path.dirname(os.path.abspath(__file__)), "offscreen.json")
    try:
        rel = os.path.relpath(config)
    except ValueError:  # текущая папка на другом диске
        return "offscreen"
    if ":" in rel or not os.path.isfile(rel):
        return "offscreen"
    return "offscreen:configfile=" + rel.replace("\\", "/")


if os.environ["QT_QPA_PLATFORM"] == "offscreen":
    os.environ["QT_QPA_PLATFORM"] = _offscreen_with_screen()
    # Без шрифтов offscreen рисует квадратики, и размеры подписей не похожи на настоящие.
    _fonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    if os.path.isdir(_fonts):
        os.environ.setdefault("QT_QPA_FONTDIR", _fonts)

import faulthandler
import time
from dataclasses import dataclass
from pathlib import Path

import libtorrent as lt
import pytest

from torrentclient import importers
from torrentclient.engine import Engine
from torrentclient.settings import Settings
from torrentclient.storage import Storage

_app = None


def pytest_configure(config):
    """QApplication — сразу, пока текущая папка та, от которой считался путь к offscreen.json
    (pytest-qt берёт уже созданное приложение)."""
    global _app
    from PySide6.QtWidgets import QApplication

    if QApplication.instance() is None:
        _app = QApplication([])
        _app.setApplicationName(config.getini("qt_qapp_name") or "pytest-qt-qapp")
    _add_cjk_fonts()


# Китайский и японский шрифты Windows — сборники .ttc, а offscreen из QT_QPA_FONTDIR читает только
# .ttf/.otf: без них часть иероглифов — квадратики, и ширина подписей не настоящая.
_CJK_FONTS = ("msyh.ttc", "msyhbd.ttc", "YuGothR.ttc", "YuGothB.ttc")  # обычный и жирный


def _add_cjk_fonts() -> None:
    from PySide6.QtGui import QFontDatabase

    folder = os.environ.get("QT_QPA_FONTDIR", "")
    if not os.environ["QT_QPA_PLATFORM"].startswith("offscreen") or not folder:
        return
    for name in _CJK_FONTS:
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            QFontDatabase.addApplicationFont(path)


# Переопределения настроек сессии для тестов: только 127.0.0.1, без DHT/LSD/UPnP/NAT-PMP.
LOCAL = {
    "listen_interfaces": "127.0.0.1:0",
    "enable_dht": False,
    "enable_lsd": False,
    "enable_upnp": False,
    "enable_natpmp": False,
    "allow_multiple_connections_per_ip": True,
    # Только TCP: uTP-соединения закрываются медленно, и закрытие сессии ждёт их секунды.
    "enable_outgoing_utp": False,
    "enable_incoming_utp": False,
}


# Предел на один тест, с. Зависший тест (например, взаимная блокировка GUI-потока и фонового)
# не вешает весь прогон: faulthandler печатает стеки всех потоков и завершает процесс.
HANG_SECONDS = 180


@pytest.fixture(autouse=True)
def no_real_programs(monkeypatch, tmp_path_factory):
    """Настоящие папки qBittorrent/uTorrent человека тесты не читают (0.6.2)."""
    root = tmp_path_factory.getbasetemp() / "no-programs"
    fake = importers.Places(str(root / "qbt-data"), str(root / "qbt-config"),
                            str(root / "utorrent"), str(root / "bittorrent"))
    monkeypatch.setattr(importers.Places, "default", staticmethod(lambda: fake))


@pytest.fixture(autouse=True)
def hang_guard():
    faulthandler.dump_traceback_later(HANG_SECONDS, exit=True)
    yield
    faulthandler.cancel_dump_traceback_later()


@dataclass
class Payload:
    torrent: str
    parent: Path
    file1_bytes: bytes


def make_payload(root: Path, name: str = "Сериал S01", trackers: tuple[str, ...] = (),
                 v1_only: bool = False,
                 file_names: tuple[str, str] = ("серия 1.bin", "серия 2.bin")) -> Payload:
    """Папка `root/src/<name>` с двумя файлами (300 и 200 КиБ) и `root/<name>.torrent` для неё.

    `v1_only`: без pad-файлов, поэтому кусок на границе файлов принадлежит обоим.
    """
    parent = root / "src"
    folder = parent / name
    folder.mkdir(parents=True)
    file1 = os.urandom(300 * 1024)
    (folder / file_names[0]).write_bytes(file1)
    (folder / file_names[1]).write_bytes(os.urandom(200 * 1024))
    fs = lt.list_files(str(folder))
    ct = lt.create_torrent(fs, 0, lt.create_torrent.v1_only) if v1_only else lt.create_torrent(fs)
    for url in trackers:
        ct.add_tracker(url)
    lt.set_piece_hashes(ct, str(parent))
    torrent = root / f"{name}.torrent"
    torrent.write_bytes(lt.bencode(ct.generate()))
    return Payload(str(torrent), parent, file1)


@pytest.fixture
def payload(tmp_path) -> Payload:
    return make_payload(tmp_path)


@pytest.fixture
def make_engine(tmp_path):
    """Фабрика движков на LOCAL с хранилищем в `tmp_path/<name>`.

    После теста все движки закрываются: иначе на Windows файлы торрентов остаются занятыми.
    `extra` дополняет LOCAL.
    """
    engines: list[Engine] = []

    def make(name: str = "data", settings: Settings | None = None, **extra) -> Engine:
        e = Engine(Storage(tmp_path / name), settings or Settings(), LOCAL | extra)
        engines.append(e)
        return e

    yield make
    for e in engines:
        e.shutdown()


def wait_until(pred, *engines, timeout=30, events=None):
    """Вызывает poll() у каждого движка, пока pred() не станет истиной. Возвращает все события.

    События копятся в `events` (если передан), так что pred может их проверять.
    """
    events = [] if events is None else events
    deadline = time.monotonic() + timeout
    while True:
        for e in engines:
            events += e.poll()
        if pred():
            return events
        if time.monotonic() > deadline:
            raise AssertionError(f"условие не выполнено за {timeout} с; события: {events}")
        time.sleep(0.05)


@pytest.fixture
def clean_app(qapp):
    """QApplication, к которому можно применять тему: после теста стиль, QSS, палитра, шрифт и
    цветовая схема возвращаются, а все созданные ThemeManager отключаются."""
    from PySide6.QtGui import QFont, QPalette

    from torrentclient.ui import theme

    style = qapp.style().name()
    sheet, palette, font = qapp.styleSheet(), QPalette(qapp.palette()), QFont(qapp.font())
    managers: list = []
    real_init = theme.ThemeManager.__init__

    def tracking_init(self, app):
        real_init(self, app)
        managers.append(self)

    theme.ThemeManager.__init__ = tracking_init
    try:
        yield qapp
    finally:
        theme.ThemeManager.__init__ = real_init
        for m in managers:
            m.dispose()
        qapp.styleHints().unsetColorScheme()
        qapp.setStyleSheet(sheet)
        if style:
            qapp.setStyle(style)
        qapp.setPalette(palette)
        qapp.setFont(font)
