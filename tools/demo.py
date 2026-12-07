"""Снимки окон Sparrow Torrent с данными макета — для сверки с `mockup.html`.

Запуск из корня репозитория: .venv\\Scripts\\python.exe -m tools.demo <папка>

Настоящий движок не нужен: `DemoEngine` отвечает на те же вызовы, что главное окно и его части
делают у `Engine`, и показывает шесть торрентов из макета. Для каждой темы (тёмная, светлая;
акцент бирюзовый) в папку ложатся:
- `main-<тема>.png` — главное окно 1180×720, выделена Ubuntu;
- `add-<тема>.png` — окно «Добавить торрент»;
- `settings-<тема>.png` — настройки на разделе «Внешний вид»;
- `menu-<тема>.png` — меню торрента с раскрытым «Приоритет ▸» поверх окна;
- `cards-<тема>.png` — то же окно со свёрнутой панелью подробностей: видны все шесть карточек;
- `empty-<тема>.png` — окно без торрентов.

Окна на экран не выводятся: по умолчанию платформа Qt — offscreen (экран 1920×1080 из
`tests/offscreen.json`), шрифты — из папки Windows. Настоящие настройки, реестр и сеть не
трогаются: хранилище — во временной папке, проверка обновлений выключена.
"""

from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import replace
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOW_SIZE = (1180, 720)
CARDS_HEIGHT = 790
THEMES = ("dark", "light")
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
from PySide6.QtWidgets import QApplication, QMenu, QWidget  # noqa: E402

from torrentclient import disk  # noqa: E402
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
                  eta=None, ratio=0.0, added=_at(10, 0), save_path=SAVE_DIR, error="")
    values.update(extra)
    return TorrentView(**values)


def mockup_torrents() -> list[TorrentView]:
    """Шесть торрентов макета; порядок «Сначала новые» совпадает с макетом."""
    return [
        _view("ubuntu", UBUNTU, round(5.7 * GIB), 0.63, "downloading",
              down_rate=4 * MIB, up_rate=300 * KIB, seeds=11, peers=4, seeds_total=120,
              peers_total=40, eta=10 * 60 + 23, ratio=0.12, added=_at(10, 42),
              priority="high"),
        _view("series", "Сериал — сезон 1 (1080p)", 18 * GIB, 0.12, "queued",
              added=_at(10, 30), waiting_for=UBUNTU, ratio=0.03),
        _view("blender", "Blender 4.2 LTS", 358 * MIB, 1.0, "seeding",
              up_rate=117 * KIB, peers=3, peers_total=12, ratio=1.4, added=_at(10, 20)),
        _view("film", "Фильм 2001 (1080p).mkv", 10 * GIB, 0.48, "paused", added=_at(10, 10)),
        _view("debian", "Debian 12 netinst", 0, 0.0, "metadata", added=_at(10, 5)),
        _view("old", "Old.Movie.2001.mkv", round(1.4 * GIB), 0.0, "error",
              save_path="D:\\Фильмы", error="Отказано в доступе", error_kind="no_access",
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

    def trackers(self, tid: str) -> list[TrackerView]:
        if tid not in self._views:
            return []
        return [TrackerView("https://torrent.ubuntu.com/announce", "Работает"),
                TrackerView("udp://tracker.example.org:6969/announce", "Не отвечает")]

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

    def pause(self, tids: list[str]) -> None:
        self._set(tids, state="paused", down_rate=0, up_rate=0, eta=None)

    def resume(self, tids: list[str]) -> None:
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

    def add_torrent_file(self, path: str, save_path: str, start: bool = True, **_options) -> str:
        return self._new(Path(path).stem, save_path, start)

    def add_magnet(self, uri: str, save_path: str, start: bool = True, **_options) -> str:
        return self._new("magnet", save_path, start)

    def apply_settings(self, s: Settings) -> None:
        pass

    def shutdown(self, timeout: float = 10.0) -> None:
        pass


# --- Снимки ---

def _settle(app: QApplication, rounds: int = 5) -> None:
    for _ in range(rounds):
        app.processEvents()


def _window(engine: DemoEngine, settings: Settings, storage_dir: Path):
    from torrentclient.ui.main_window import MainWindow

    w = MainWindow(engine, Storage(storage_dir), settings)
    w.resize(*WINDOW_SIZE)
    w.show()
    return w


def _save(pixmap: QPixmap, path: Path, saved: list[Path]) -> None:
    if not pixmap.save(str(path)):
        raise OSError(f"не удалось сохранить {path}")
    saved.append(path)


def _menu_shot(app: QApplication, w) -> QPixmap:
    """Окно с меню «⋯» выделенной карточки и раскрытым «Приоритет ▸» (рисуются поверх снимка
    окна по своим местам на экране)."""
    from torrentclient.ui.wording import menu_label

    tid = "ubuntu"
    view = w.torrent_list
    index = w.proxy.mapFromSource(w.model.index(w.model.row_of(tid), 0))
    card = view.visualRect(index)
    more = view.itemDelegate().button_rects(card, w.model.view_at(w.model.row_of(tid)),
                                            True)["more"]
    w.show_torrent_menu(tid, view.viewport().mapToGlobal(more.bottomLeft()))
    _settle(app)
    menu = app.activePopupWidget()
    if not isinstance(menu, QMenu):
        raise RuntimeError("меню торрента не открылось")
    priority = next(a for a in menu.actions() if a.text() == menu_label("priority"))
    menu.setActiveAction(priority)
    sub = priority.menu()
    sub.popup(menu.mapToGlobal(QPoint(menu.width() - 4, menu.actionGeometry(priority).top())))
    _settle(app)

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
    _settle(app)
    return canvas


def _settings_dialog(w, settings: Settings):
    from torrentclient.ui.settings_dialog import SettingsDialog

    # Реестр не читается и не меняется: связи с файлами подставные.
    dlg = SettingsDialog(settings, w, register=lambda _cmd: None,
                         open_default_apps=lambda: None, info=lambda _text: None,
                         launch=lambda: "TorrentClient.exe", is_default=lambda _cmd: False)
    dlg.nav.setCurrentRow(2)  # «Внешний вид»
    return dlg


def _dialog_shot(app: QApplication, dlg: QWidget) -> QPixmap:
    dlg.show()
    _settle(app)
    pix = dlg.grab()
    dlg.close()
    dlg.deleteLater()
    _settle(app)
    return pix


def shoot_theme(app: QApplication, theme: str, out_dir: Path, work: Path) -> list[Path]:
    from torrentclient.ui.add_dialog import AddTorrentDialog
    from torrentclient.ui.theme import theme_manager

    saved: list[Path] = []
    settings = Settings(download_dir=SAVE_DIR, theme=theme, accent=ACCENT,
                        auto_check_updates=False, close_to_tray=False)
    theme_manager().apply(settings)

    w = _window(DemoEngine(), settings, work / f"{theme}-main")
    w.select_tid("ubuntu")
    _settle(app)
    _save(w.grab(), out_dir / f"main-{theme}.png", saved)
    _save(_menu_shot(app, w), out_dir / f"menu-{theme}.png", saved)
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

    add = AddTorrentDialog(AddRequest("file", f"{SAVE_DIR}\\{UBUNTU_FOLDER}.torrent"), SAVE_DIR,
                           ubuntu_meta(), subfolder=True, parent=w)
    _save(_dialog_shot(app, add), out_dir / f"add-{theme}.png", saved)
    _save(_dialog_shot(app, _settings_dialog(w, settings)), out_dir / f"settings-{theme}.png",
          saved)
    _close(app, w)

    empty = _window(DemoEngine([]), settings, work / f"{theme}-empty")
    _settle(app)
    _save(empty.grab(), out_dir / f"empty-{theme}.png", saved)
    _close(app, empty)
    return saved


def _close(app: QApplication, w) -> None:
    w.timer.stop()
    w.free_timer.stop()
    w.tray.hide()
    w.hide()
    w.deleteLater()
    _settle(app)


def main(out_dir: str | os.PathLike) -> list[Path]:
    """Снимает все окна в обеих темах в `out_dir` и возвращает пути к снимкам."""
    from torrentclient.ui.theme import theme_manager

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    theme_manager()  # создаёт менеджер тем, если его ещё нет
    real_free = disk.free_space
    disk.free_space = lambda _path: FREE_BYTES
    try:
        with tempfile.TemporaryDirectory(prefix="sparrow-torrent-demo-") as tmp:
            saved: list[Path] = []
            for theme in THEMES:
                saved += shoot_theme(app, theme, out, Path(tmp))
            return saved
    finally:
        disk.free_space = real_free


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Запуск: python -m tools.demo <папка для снимков>", file=sys.stderr)
        sys.exit(2)
    for path in main(sys.argv[1]):
        print(path)
