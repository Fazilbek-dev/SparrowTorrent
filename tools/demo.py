"""Снимки окон Sparrow Torrent с данными макета — для сверки с `mockup.html`.

Запуск из корня репозитория: .venv\\Scripts\\python.exe -m tools.demo <папка> [--lang <код>|all]

Настоящий движок не нужен: `DemoEngine` отвечает на те же вызовы, что главное окно и его части
делают у `Engine`, и показывает шесть торрентов из макета. Для каждой темы (тёмная, светлая;
акцент бирюзовый) в папку ложатся:
- `main-<тема>.png` — главное окно 1180×720, выделена Ubuntu;
- `add-<тема>.png` — окно «Добавить торрент»;
- `settings-<тема>.png` — настройки на разделе «Внешний вид»;
- `settings-expert-<тема>.png` — настройки на разделе «Для опытных»;
- `menu-<тема>.png` — меню торрента с раскрытым «Приоритет ▸» поверх окна;
- `cards-<тема>.png` — то же окно со свёрнутой панелью подробностей: видны все шесть карточек;
- `empty-<тема>.png` — окно без торрентов.

Без `--lang` — на текущем языке (русском), в обеих темах. С `--lang <код>` или `--lang all` —
каждый язык в свою папку `<папка>/<код>/`: тёмная тема, а у `de`, `fr`, `ja` (длинные подписи и
иероглифы) — ещё и светлая.

Окна на экран не выводятся: у каждого окна и меню стоит `WA_DontShowOnScreen`, значок в трее не
создаётся. По умолчанию платформа Qt — offscreen (экран 1920×1080 из `tests/offscreen.json`),
шрифты — из папки Windows. Жирные иероглифы offscreen иногда рисует квадратиками; настоящие
шрифты даёт `QT_QPA_PLATFORM=windows` — окна и тогда не появляются на экране (это проверяется).
Настоящие настройки, реестр и сеть не трогаются: хранилище — во временной папке, проверка
обновлений выключена.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from collections.abc import Sequence, Set
from dataclasses import replace
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOW_SIZE = (1180, 720)
CARDS_HEIGHT = 790
THEMES = ("dark", "light")
LIGHT_TOO = ("de", "fr", "ja")  # с `--lang`: эти языки снимаются и в светлой теме
ACCENT = "teal"
SAVE_DIR = "D:\\Загрузки"
FREE_BYTES = 412 * 1024**3  # «Свободно на D: 412 ГБ», как в макете

GIB = 1024**3
MIB = 1024**2
KIB = 1024


def _offscreen_env() -> None:
    """Offscreen с экраном 1920×1080 и шрифтами Windows, если платформа не задана явно.

    Путь к настройкам экрана — относительный: «D:» в пути ломает аргументы платформы."""
    if os.environ.get("QT_QPA_PLATFORM", "offscreen") != "offscreen":
        return
    platform = "offscreen"
    config = ROOT / "tests" / "offscreen.json"
    try:
        rel = os.path.relpath(config)
    except ValueError:  # текущая папка на другом диске
        rel = ""
    if rel and ":" not in rel and os.path.isfile(rel):
        platform += ":configfile=" + rel.replace("\\", "/")
    os.environ["QT_QPA_PLATFORM"] = platform
    fonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    if os.path.isdir(fonts):
        os.environ.setdefault("QT_QPA_FONTDIR", fonts)


if __name__ == "__main__":
    _offscreen_env()

from PySide6.QtCore import QPoint, QRect, Qt  # noqa: E402
from PySide6.QtGui import QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget  # noqa: E402

from torrentclient import disk, i18n  # noqa: E402
from torrentclient.args import AddRequest  # noqa: E402
from torrentclient.engine import (  # noqa: E402
    Event,
    FileView,
    PeerView,
    Priority,
    TorrentMeta,
    TorrentView,
    TrackerView,
)
from torrentclient.settings import Settings  # noqa: E402
from torrentclient.storage import Storage  # noqa: E402

UBUNTU = "Ubuntu 24.04.1 Desktop (64-bit)"
UBUNTU_FOLDER = "Ubuntu 24.04.1 Desktop"


def _at(hour: int, minute: int) -> int:
    return int(datetime(2026, 12, 7, hour, minute).timestamp())


def _view(tid: str, name: str, size: int, progress: float, state, **extra) -> TorrentView:
    values = dict(tid=tid, name=name, total_size=size, progress=progress, state=state,
                  down_rate=0, up_rate=0, seeds=0, peers=0, seeds_total=0, peers_total=0,
                  eta=None, ratio=0.0, added=_at(10, 0), save_path=demo_text()["save_dir"],
                  error="")
    values.update(extra)
    return TorrentView(**values)


# Данные макета, которые зависят от языка: на русском — как в макете, на остальных — английские
# (так выглядели бы папки и имена у пользователя не из России).
_DEMO_TEXT = {
    "ru": dict(save_dir=SAVE_DIR, movies="D:\\Фильмы", series="Сериал — сезон 1 (1080p)",
               film="Фильм 2001 (1080p).mkv", denied="Отказано в доступе"),
    "en": dict(save_dir="D:\\Downloads", movies="D:\\Movies", series="Series — Season 1 (1080p)",
               film="Film 2001 (1080p).mkv", denied="Access is denied"),
}


def demo_text() -> dict[str, str]:
    """Папки и имена макета для текущего языка."""
    return _DEMO_TEXT.get(i18n.current(), _DEMO_TEXT["en"])


def mockup_torrents() -> list[TorrentView]:
    """Шесть торрентов макета; порядок «Сначала новые» совпадает с макетом."""
    text = demo_text()
    return [
        _view("ubuntu", UBUNTU, round(5.7 * GIB), 0.63, "downloading",
              down_rate=4 * MIB, up_rate=300 * KIB, seeds=11, peers=4, seeds_total=120,
              peers_total=40, eta=10 * 60 + 23, ratio=0.12, added=_at(10, 42),
              priority="high"),
        _view("series", text["series"], 18 * GIB, 0.12, "queued",
              added=_at(10, 30), waiting_for=UBUNTU, ratio=0.03),
        _view("blender", "Blender 4.2 LTS", 358 * MIB, 1.0, "seeding",
              up_rate=117 * KIB, peers=3, peers_total=12, ratio=1.4, added=_at(10, 20)),
        _view("film", text["film"], 10 * GIB, 0.48, "paused", added=_at(10, 10)),
        _view("debian", "Debian 12 netinst", 0, 0.0, "metadata", added=_at(10, 5)),
        _view("old", "Old.Movie.2001.mkv", round(1.4 * GIB), 0.0, "error",
              save_path=text["movies"], error=text["denied"], error_kind="no_access",
              added=_at(10, 0)),
    ]


def _ubuntu_files() -> list[FileView]:
    iso = round(5.7 * GIB) - 9 * KIB
    return [
        FileView(0, f"{UBUNTU_FOLDER}/ubuntu-24.04.1-desktop-amd64.iso", iso, 0.63, 7),
        FileView(1, f"{UBUNTU_FOLDER}/checksum.txt", 1 * KIB, 1.0, 4),
        FileView(2, f"{UBUNTU_FOLDER}/README.md", 8 * KIB, 1.0, 1),
    ]


def ubuntu_meta() -> TorrentMeta:
    """Сведения для окна «Добавить торрент», как в макете: два файла, 5,7 ГБ."""
    return TorrentMeta(UBUNTU_FOLDER, [
        (f"{UBUNTU_FOLDER}/ubuntu-24.04.1-desktop-amd64.iso", round(5.7 * GIB) - KIB),
        (f"{UBUNTU_FOLDER}/checksum.txt", KIB),
    ])


class DemoEngine:
    """Подставной движок: те же методы, что главное окно, меню, подробности, удаление и трей
    вызывают у `Engine`. Данные — в памяти; действия меняют их так, чтобы окно вело себя
    правдоподобно, но ничего не скачивается и в сеть не уходит."""

    def __init__(self, views: list[TorrentView] | None = None) -> None:
        self._views = {v.tid: v for v in (mockup_torrents() if views is None else views)}
        self._files: dict[str, list[FileView]] = {}
        for v in self._views.values():
            if v.tid == "ubuntu":
                self._files[v.tid] = _ubuntu_files()
            elif v.total_size:
                self._files[v.tid] = [FileView(0, v.name, v.total_size, v.progress, 4)]
        self._added = 0

    # --- состояние ---

    def torrents(self) -> list[TorrentView]:
        return list(self._views.values())

    def poll(self) -> list[Event]:
        return []

    def totals(self) -> tuple[int, int]:
        if not self._views:
            return 0, 0
        return round(4.2 * MIB), round(0.4 * MIB)  # «↓ 4,2 МБ/с ↑ 0,4 МБ/с»

    def dht_nodes(self) -> int:
        return 120 if self._views else 0

    def has_incoming(self) -> bool:
        return True

    def listen_port(self) -> int:
        return 6881

    def files(self, tid: str) -> list[FileView]:
        return list(self._files.get(tid, []))

    def file_paths(self, tid: str) -> list[str]:
        v = self._views.get(tid)
        if v is None:
            return []
        return [os.path.join(v.save_path, *f.path.split("/")) for f in self._files.get(tid, [])]

    def content_path(self, tid: str) -> str | None:
        v = self._views.get(tid)
        if v is None:
            return None
        return os.path.join(v.save_path, UBUNTU_FOLDER) if tid == "ubuntu" else v.save_path

    def magnet_uri(self, tid: str) -> str:
        return f"magnet:?xt=urn:btih:{tid}" if tid in self._views else ""

    def save_dirty(self) -> None:
        pass  # в демонстрации сохранять нечего

    def programs_paused(self) -> list[str]:
        return []

    def vpn_paused(self) -> list[str]:
        return []

    def is_private_share(self, tid: str) -> bool:
        return False

    def is_own_share(self, tid: str) -> bool:
        return False

    def category(self, tid: str) -> str | None:
        return None

    def set_category(self, tids: list[str], cid: str | None, move: bool = True) -> None:
        pass

    def move(self, tid: str, path: str) -> None:
        pass

    def import_entry(self, entry, category: str | None, subfolder: bool = True) -> str:
        raise RuntimeError("demo: перенос из других программ недоступен")

    def imported_from(self, tid: str) -> str | None:
        return None

    def owns_file(self, path: str) -> bool:
        return False

    def can_move_to_target(self, tid: str) -> bool:
        return False

    def move_to_target(self, tid: str) -> None:
        pass

    def share_link(self, tid: str, addresses: list[str]) -> str:
        return ""

    def network_reach(self) -> tuple[str, bool | None]:
        return "", None

    def vpn_addresses(self) -> list[str]:
        return []

    def add_share(self, torrent: bytes, save_path: str) -> str:
        return ""

    def stream_file(self, tid: str) -> int | None:
        return None  # в демонстрации ничего не смотрят

    def start_stream(self, tid: str, file_index: int) -> None:
        pass

    def seed_limit(self, tid: str) -> str | None:
        return None  # «как в настройках»

    def set_seed_limit(self, tids: list[str], limit: str | None) -> None:
        pass

    def set_quiet(self, on: bool) -> None:
        pass  # тихий режим в демонстрации скорости не меняет

    def skipped_programs(self, tid: str) -> list[int]:
        return []  # в демонстрации программ в торрентах нет

    def download_programs(self, tid: str) -> None:
        pass

    def trackers(self, tid: str) -> list[TrackerView]:
        if tid not in self._views:
            return []
        timeout = i18n.t("tracker.error", error=demo_text()["denied"])
        return [TrackerView("https://torrent.ubuntu.com/announce", i18n.t("tracker.working")),
                TrackerView("udp://tracker.example.org:6969/announce", timeout)]

    def peers(self, tid: str) -> list[PeerView]:
        if tid != "ubuntu":
            return []
        return [PeerView("192.0.2.14:51413", "qBittorrent 4.6.5", 1_900_000, 20_000, 1.0),
                PeerView("198.51.100.7:6881", "Transmission 4.0", 1_200_000, 0, 0.84),
                PeerView("203.0.113.40:50321", "libtorrent 2.0", 900_000, 80_000, 1.0)]

    # --- действия ---

    def _set(self, tids: list[str], **changes) -> None:
        for tid in tids:
            if tid in self._views:
                self._views[tid] = replace(self._views[tid], **changes)

    def pause(self, tids: list[str], by_person: bool = True) -> None:
        self._set(tids, state="paused", down_rate=0, up_rate=0, eta=None)

    def resume(self, tids: list[str], by_person: bool = True) -> None:
        for tid in tids:
            v = self._views.get(tid)
            if v is not None and v.state == "paused":
                self._set([tid], state="seeding" if v.progress >= 1 else "downloading")

    def pause_all(self) -> None:
        self.pause(list(self._views))

    def resume_all(self) -> None:
        self.resume(list(self._views))

    def set_priority(self, tids: list[str], priority: Priority) -> None:
        self._set(tids, priority=priority)

    def move_to_top(self, tids: list[str]) -> None:
        self.set_priority(tids, "high")

    def recheck(self, tids: list[str]) -> None:
        pass

    def relocate(self, tid: str, save_path: str) -> None:
        self._set([tid], save_path=save_path, state="downloading", error="", error_kind="")

    def set_file_priorities(self, tid: str, priorities: list[int]) -> None:
        files = self._files.get(tid, [])
        self._files[tid] = [replace(f, priority=p) for f, p in zip(files, priorities)]

    def remove(self, tids: list[str]) -> dict[str, list[str]]:
        removed = {}
        for tid in tids:
            if tid in self._views:
                removed[tid] = []
                del self._views[tid]
        return removed

    def _new(self, name: str, save_path: str, start: bool) -> str:
        self._added += 1
        tid = f"added-{self._added}"
        self._views[tid] = _view(tid, name, 0, 0.0, "metadata" if start else "paused",
                                 save_path=save_path, added=_at(11, self._added % 60))
        return tid

    def add_torrent_file(self, path: str, save_path: str, start: bool = True, *_args,
                         **_options) -> str:
        return self._new(Path(path).stem, save_path, start)

    def add_magnet(self, uri: str, save_path: str, start: bool = True, *_args,
                   **_options) -> str:
        return self._new("magnet", save_path, start)

    def apply_settings(self, s: Settings) -> None:
        pass

    def shutdown(self, timeout: float = 10.0) -> None:
        pass


# --- Снимки ---

_OFF_SCREEN = Qt.WidgetAttribute.WA_DontShowOnScreen


def _settle(app: QApplication, rounds: int = 5) -> None:
    for _ in range(rounds):
        app.processEvents()


def _keep_off_screen(widget: QWidget) -> None:
    """Окно считается показанным (раскладка, отрисовка, `grab()`), но на экран не выводится."""
    widget.setAttribute(_OFF_SCREEN)


def _check_off_screen(app: QApplication, before: Set[int]) -> None:
    """Ни одно окно, открытое снимками, не видно на экране; иначе окно прячется, снимки
    прекращаются. `before` — окна, которые были до снимков (`id`)."""
    for top in app.topLevelWidgets():
        if id(top) in before or not top.isVisible():
            continue
        if top.testAttribute(_OFF_SCREEN) and not _on_windows_screen(top):
            continue
        top.hide()
        raise RuntimeError(f"окно {type(top).__name__} попало на экран")


def _on_windows_screen(widget: QWidget) -> bool:
    """На настоящей платформе Windows: видно ли окно на рабочем столе (по самой Windows)."""
    if QApplication.platformName() != "windows" or sys.platform != "win32":
        return False
    import ctypes

    return bool(ctypes.windll.user32.IsWindowVisible(int(widget.winId())))


class _NoTray(QSystemTrayIcon):
    """Значок в трее для снимков: трея «нет», и значок не появляется у владельца."""

    @staticmethod
    def isSystemTrayAvailable() -> bool:
        return False


def _window(app: QApplication, engine: DemoEngine, settings: Settings, storage_dir: Path,
            before: Set[int]):
    from torrentclient.ui.main_window import MainWindow

    w = MainWindow(engine, Storage(storage_dir), settings)
    _keep_off_screen(w)
    w.resize(*WINDOW_SIZE)
    w.show()
    try:
        _check_off_screen(app, before)
    except RuntimeError:
        _close(app, w)
        raise
    return w


def _save(pixmap: QPixmap, path: Path, saved: list[Path]) -> None:
    if not pixmap.save(str(path)):
        raise OSError(f"не удалось сохранить {path}")
    saved.append(path)


def _open_torrent_menu(w, tid: str, pos: QPoint) -> QMenu:
    """Открывает меню торрента так же, как «⋯» на карточке, но вне экрана; возвращает его."""
    from torrentclient.ui import torrent_actions

    created: list[QMenu] = []

    class OffScreenMenu(QMenu):
        def __init__(self, *args) -> None:
            super().__init__(*args)
            _keep_off_screen(self)
            created.append(self)

    real = torrent_actions.QMenu
    torrent_actions.QMenu = OffScreenMenu
    try:
        w.show_torrent_menu(tid, pos)
    finally:
        torrent_actions.QMenu = real
    menu = next((m for m in created if m.isVisible()), None)
    if menu is None:
        raise RuntimeError("меню торрента не открылось")
    return menu


def _menu_shot(app: QApplication, w, before: Set[int]) -> QPixmap:
    """Окно с меню «⋯» выделенной карточки и раскрытым «Приоритет ▸» (рисуются поверх снимка
    окна по своим местам на экране)."""
    from torrentclient.ui.wording import menu_label

    tid = "ubuntu"
    view = w.torrent_list
    index = w.proxy.mapFromSource(w.model.index(w.model.row_of(tid), 0))
    card = view.visualRect(index)
    more = view.itemDelegate().button_rects(card, w.model.view_at(w.model.row_of(tid)),
                                            True)["more"]
    menu = _open_torrent_menu(w, tid, view.viewport().mapToGlobal(more.bottomLeft()))
    _settle(app)
    priority = next(a for a in menu.actions() if a.text() == menu_label("priority"))
    menu.setActiveAction(priority)
    sub = priority.menu()
    _keep_off_screen(sub)
    sub.popup(menu.mapToGlobal(QPoint(menu.width() - 4, menu.actionGeometry(priority).top())))
    _settle(app)
    _check_off_screen(app, before)

    origin = w.mapToGlobal(QPoint(0, 0))
    base = w.grab()
    parts = [(menu.grab(), menu.mapToGlobal(QPoint(0, 0)) - origin),
             (sub.grab(), sub.mapToGlobal(QPoint(0, 0)) - origin)]
    bounds = QRect(QPoint(0, 0), base.size())
    for pix, pos in parts:
        bounds = bounds.united(QRect(pos, pix.size()))
    canvas = QPixmap(bounds.size())
    canvas.fill(Qt.GlobalColor.transparent)  # вне окна (подменю справа) — прозрачно
    painter = QPainter(canvas)
    shift = -bounds.topLeft()
    painter.drawPixmap(shift, base)
    for pix, pos in parts:
        painter.drawPixmap(pos + shift, pix)
    painter.end()
    sub.close()
    menu.close()
    menu.deleteLater()
    _settle(app)
    return canvas


SETTINGS_PAGES = (("settings", 2), ("settings-expert", 3))  # «Внешний вид», «Для опытных»


def _settings_dialog(w, settings: Settings, row: int):
    from torrentclient.ui.settings_dialog import SettingsDialog

    # Реестр не читается и не меняется: связи с файлами подставные.
    dlg = SettingsDialog(settings, w, register=lambda _cmd: None,
                         open_default_apps=lambda: None, info=lambda _text: None,
                         launch=lambda: "SparrowTorrent.exe", is_default=lambda _cmd: False)
    dlg.nav.setCurrentRow(row)
    return dlg


def _dialog_shot(app: QApplication, dlg: QWidget, before: Set[int]) -> QPixmap:
    _keep_off_screen(dlg)
    dlg.show()
    _settle(app)
    _check_off_screen(app, before)
    pix = dlg.grab()
    dlg.close()
    dlg.deleteLater()
    _settle(app)
    return pix


def _shoot_main(app: QApplication, w, settings: Settings, out_dir: Path, theme: str,
                before: Set[int]) -> list[Path]:
    """Снимки главного окна с торрентами и окон поверх него (меню, добавление, настройки)."""
    from torrentclient.ui.add_dialog import AddTorrentDialog

    saved: list[Path] = []
    save_dir = settings.download_dir
    w.select_tid("ubuntu")
    _settle(app)
    _save(w.grab(), out_dir / f"main-{theme}.png", saved)
    _save(_menu_shot(app, w, before), out_dir / f"menu-{theme}.png", saved)
    # Все шесть карточек, как в макете: панель подробностей свёрнута, окно выше (как окно
    # макета без строки заголовка).
    sizes = w.splitter.sizes()
    w.resize(WINDOW_SIZE[0], CARDS_HEIGHT)
    w.splitter.setSizes([CARDS_HEIGHT, 0])
    _settle(app)
    _save(w.grab(), out_dir / f"cards-{theme}.png", saved)
    w.resize(*WINDOW_SIZE)
    w.splitter.setSizes(sizes)
    _settle(app)

    add = AddTorrentDialog(AddRequest("file", f"{save_dir}\\{UBUNTU_FOLDER}.torrent"), save_dir,
                           ubuntu_meta(), subfolder=True, parent=w)
    _save(_dialog_shot(app, add, before), out_dir / f"add-{theme}.png", saved)
    for name, row in SETTINGS_PAGES:
        _save(_dialog_shot(app, _settings_dialog(w, settings, row), before),
              out_dir / f"{name}-{theme}.png", saved)
    return saved


def shoot_theme(app: QApplication, theme: str, out_dir: Path, work: Path,
                before: Set[int] = frozenset()) -> list[Path]:
    from torrentclient.ui.theme import theme_manager

    saved: list[Path] = []
    settings = Settings(download_dir=demo_text()["save_dir"], theme=theme, accent=ACCENT,
                        auto_check_updates=False, close_to_tray=False)
    theme_manager().apply(settings)

    w = _window(app, DemoEngine(), settings, work / f"{theme}-main", before)
    try:
        saved += _shoot_main(app, w, settings, out_dir, theme, before)
    finally:  # и когда снимки прервались: таймеры и окно не остаются жить
        _close(app, w)

    empty = _window(app, DemoEngine([]), settings, work / f"{theme}-empty", before)
    try:
        _settle(app)
        _save(empty.grab(), out_dir / f"empty-{theme}.png", saved)
    finally:
        _close(app, empty)
    return saved


def shoot_language(app: QApplication, code: str, out_dir: Path, work: Path,
                   before: Set[int] = frozenset()) -> list[Path]:
    """Все окна на языке `code` в `out_dir/<код>/`: тёмная тема, у `LIGHT_TOO` — и светлая."""
    from torrentclient.ui.qt_translations import install_qt_translations

    i18n.set_language(code)
    install_qt_translations(app, code)
    folder = out_dir / code
    folder.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for theme in THEMES if code in LIGHT_TOO else THEMES[:1]:
        saved += shoot_theme(app, theme, folder, work / code, before)
    return saved


def _close(app: QApplication, w) -> None:
    w.timer.stop()
    w.free_timer.stop()
    w.tray.hide()
    w.hide()
    w.deleteLater()
    _settle(app)


def main(out_dir: str | os.PathLike, languages: Sequence[str] | None = None) -> list[Path]:
    """Снимает окна в `out_dir` и возвращает пути к снимкам. Без `languages` — на текущем
    языке в обеих темах; с ними — каждый язык в свою папку (`shoot_language`). Язык
    интерфейса и переводы Qt после снимков — прежние."""
    from torrentclient.ui import qt_translations, tray
    from torrentclient.ui.theme import theme_manager

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    theme_manager()  # создаёт менеджер тем, если его ещё нет
    before = {id(top) for top in app.topLevelWidgets()}
    language = i18n.current()
    had_qt_translations = qt_translations.has_qt_translations(app)
    real_free, real_tray = disk.free_space, tray.QSystemTrayIcon
    disk.free_space = lambda _path: FREE_BYTES
    tray.QSystemTrayIcon = _NoTray
    try:
        with tempfile.TemporaryDirectory(prefix="sparrow-torrent-demo-") as tmp:
            saved: list[Path] = []
            if languages is None:
                for theme in THEMES:
                    saved += shoot_theme(app, theme, out, Path(tmp), before)
            for code in languages or ():
                saved += shoot_language(app, code, out, Path(tmp), before)
            return saved
    finally:
        disk.free_space, tray.QSystemTrayIcon = real_free, real_tray
        if languages is not None:
            i18n.set_language(language)
            if had_qt_translations:
                qt_translations.install_qt_translations(app, language)
            else:
                qt_translations.remove_qt_translations(app)


def parse_args(argv: Sequence[str]) -> tuple[Path, list[str] | None]:
    """Папка для снимков и языки (`--lang <код>` или `--lang all`; без него — None)."""
    parser = argparse.ArgumentParser(prog="python -m tools.demo",
                                     description="Снимки окон Sparrow Torrent с данными макета.")
    parser.add_argument("out_dir", type=Path, help="папка для снимков")
    parser.add_argument("--lang", choices=(*i18n.LANGUAGES, "all"),
                        help="язык интерфейса или all — все языки, каждый в свою папку")
    args = parser.parse_args(list(argv))
    if args.lang is None:
        return args.out_dir, None
    return args.out_dir, list(i18n.LANGUAGES) if args.lang == "all" else [args.lang]


if __name__ == "__main__":
    for path in main(*parse_args(sys.argv[1:])):
        print(path)
