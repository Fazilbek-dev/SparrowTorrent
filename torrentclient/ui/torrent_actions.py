"""Действия над торрентами: меню торрента (правая кнопка и «⋯»), быстрые кнопки карточки,
двойной щелчок по готовому и «Выбрать другую папку» — по разделам «Карточка торрента» и «Меню
торрента» спецификации."""

from __future__ import annotations

import os
from collections.abc import Callable

from PySide6.QtCore import QObject, Qt
from PySide6.QtGui import QActionGroup, QGuiApplication
from PySide6.QtWidgets import QFileDialog, QMenu, QMessageBox, QPushButton, QWidget

from torrentclient import media
from torrentclient.engine import Engine, TorrentView
from torrentclient.i18n import t
from torrentclient.ui import icons
from torrentclient.ui.theme import theme_manager
from torrentclient.ui.wording import (
    PRIORITIES,
    action_label,
    display_state,
    menu_label,
    priority_hint,
    priority_label,
    SEED_LIMIT_KEYS,
    seed_limit_label,
)

MENU_ICON_PX = 16


def is_finished(v: TorrentView) -> bool:
    """Готов: раздаётся (или ждёт в очереди, чтобы раздавать) либо скачан целиком и
    остановлен."""
    return display_state(v) == "seeding" or (v.state == "paused" and v.total_size > 0
                                              and v.progress >= 1)


def wants_resume(views: list[TorrentView]) -> bool:
    """«Продолжить» вместо «Пауза»: все торренты на паузе или с ошибкой."""
    return bool(views) and all(v.state in ("paused", "error") for v in views)


def existing_parent(path: str) -> str:
    """Ближайшая существующая папка: сам `path` или выше. Пустая строка — таких нет."""
    p = os.path.abspath(path)
    while not os.path.isdir(p):
        parent = os.path.dirname(p)
        if parent == p:
            return ""
        p = parent
    return p


def relocate_box(parent: QWidget | None) -> tuple[QMessageBox, QPushButton]:
    """Пояснение перед выбором новой папки и его кнопка «Выбрать папку…»."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Information)
    box.setWindowTitle(t("relocate.button"))
    box.setText(t("relocate.note"))
    choose = box.addButton(t("relocate.choose"), QMessageBox.ButtonRole.AcceptRole)
    box.addButton(t("button.cancel"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(choose)
    return box, choose


class TorrentActions(QObject):
    """Что делают меню торрента и кнопки карточки.

    `view_of(tid)` — карточка торрента, какой её видит пользователь (None — её нет);
    `remove(tids)` — удаление с вопросом; `warn(text)` — предупреждение."""

    def __init__(self, parent: QWidget, engine: Engine,
                 view_of: Callable[[str], TorrentView | None],
                 remove: Callable[[list[str]], None], warn: Callable[[str], None],
                 open_file: Callable[[str], None] = os.startfile,
                 share_addresses: Callable[[], list[str]] = lambda: [],
                 categories: Callable[[], list] = lambda: []) -> None:
        super().__init__(parent)
        self._categories = categories
        self._open_file = open_file
        self._share_addresses = share_addresses
        self._parent = parent
        self._engine = engine
        self._view_of = view_of
        self._remove = remove
        self._warn = warn

    def _views(self, tids: list[str]) -> list[TorrentView]:
        return [v for v in map(self._view_of, tids) if v is not None]

    # --- меню ---

    def menu(self, tids: list[str]) -> QMenu:
        """Меню торрента для `tids` (первый — тот, над которым его открыли). Пустой список —
        все пункты неактивны."""
        tids = list(tids)
        e = self._engine
        menu = QMenu(self._parent)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        if wants_resume(self._views(tids)):
            menu.addAction(action_label("resume")).triggered.connect(lambda: e.resume(tids))
        else:
            menu.addAction(action_label("pause")).triggered.connect(lambda: e.pause(tids))
        menu.addAction(menu_label("move_top")).triggered.connect(lambda: e.move_to_top(tids))
        menu.addMenu(self._priority_menu(menu, tids))
        menu.addMenu(self._seed_menu(menu, tids))
        menu.addMenu(self._category_menu(menu, tids))
        # Перенос из временной папки не удался (0.6.3): повторить.
        if tids and all(e.can_move_to_target(tid) for tid in tids):
            menu.addAction(menu_label("move_to_target")).triggered.connect(
                lambda: [e.move_to_target(tid) for tid in tids])
        self._add_watch_items(menu, tids)
        menu.addAction(action_label("folder")).triggered.connect(
            lambda: self.open_folder(tids[0]))
        menu.addAction(menu_label("copy_magnet")).triggered.connect(
            lambda: self.copy_magnet(tids))
        if tids and self._engine.is_private_share(tids[0]):
            menu.addAction(menu_label("copy_share_link")).triggered.connect(
                lambda: self.copy_magnet(tids[:1]))
        menu.addSeparator()
        menu.addAction(menu_label("recheck")).triggered.connect(lambda: e.recheck(tids))
        menu.addSeparator()
        # Один красный пункт таблица стилей не раскрасит — красный у него значок.
        trash = icons.icon("trash", theme_manager().palette().bad, MENU_ICON_PX)
        menu.addAction(trash, menu_label("remove")).triggered.connect(
            lambda: self._remove(tids))
        if not tids:
            for a in menu.actions():
                a.setEnabled(False)
        return menu

    def _priority_menu(self, parent: QMenu, tids: list[str]) -> QMenu:
        """«Приоритет ▸ Высокий / Обычный / Низкий» с галочкой у текущего (если он у всех
        один) и подсказками."""
        sub = QMenu(menu_label("priority"), parent)
        sub.setToolTipsVisible(True)
        group = QActionGroup(sub)
        group.setExclusive(True)
        current = {v.priority for v in self._views(tids)}
        for key in PRIORITIES:
            a = sub.addAction(priority_label(key))
            a.setCheckable(True)
            a.setToolTip(priority_hint(key))
            group.addAction(a)
            a.setChecked(current == {key})
            a.triggered.connect(lambda _=False, k=key: self._engine.set_priority(tids, k))
        return sub

    def _add_watch_items(self, menu: QMenu, tids: list[str]) -> None:
        """«Смотреть, пока качается» (есть видео, торрент не докачан) и «Смотреть» (начало
        готово) — для торрента, над которым открыто меню."""
        if not tids:
            return
        tid = tids[0]
        v = self._view_of(tid)
        if v is None:
            return
        if v.stream == "ready":
            menu.addAction(menu_label("watch")).triggered.connect(lambda: self.watch(tid))
        if v.progress < 1 and media.largest_video(self._engine.files(tid)) is not None:
            menu.addAction(menu_label("watch_start")).triggered.connect(
                lambda: self.start_watch(tid))

    def start_watch(self, tid: str, index: int | None = None) -> None:
        """Просмотр самого большого видеофайла (или файла `index`)."""
        if index is None:
            index = media.largest_video(self._engine.files(tid))
        if index is not None:
            self._engine.start_stream(tid, index)

    def watch(self, tid: str) -> None:
        """Открыть выбранный для просмотра файл программой, назначенной Windows."""
        index = self._engine.stream_file(tid)
        paths = self._engine.file_paths(tid)
        if index is None or not 0 <= index < len(paths):
            return
        try:
            self._open_file(paths[index])
        except OSError as e:
            self._warn(t("watch.failed", error=e.strerror or e))

    def _category_menu(self, parent: QMenu, tids: list[str]) -> QMenu:
        """«Категория ▸ Без категории / …» с галочкой у общей категории выбранных."""
        sub = QMenu(menu_label("category"), parent)
        group = QActionGroup(sub)
        group.setExclusive(True)
        current = {self._engine.category(tid) for tid in tids}
        for cid, name in [(None, t("category.none"))] + [(c.id, c.name)
                                                         for c in self._categories()]:
            a = sub.addAction(name)
            a.setCheckable(True)
            group.addAction(a)
            a.setChecked(bool(tids) and current == {cid})
            a.triggered.connect(lambda _=False, c=cid: self._engine.set_category(tids, c))
        return sub

    def _seed_menu(self, parent: QMenu, tids: list[str]) -> QMenu:
        """«Раздавать до ▸ Как в настройках / Без ограничения / …» с галочкой у общего значения."""
        sub = QMenu(menu_label("seed_limit"), parent)
        group = QActionGroup(sub)
        group.setExclusive(True)
        current = {self._engine.seed_limit(tid) for tid in tids}
        for key in (None, *SEED_LIMIT_KEYS):
            a = sub.addAction(seed_limit_label(key))
            a.setCheckable(True)
            group.addAction(a)
            a.setChecked(bool(tids) and current == {key})
            a.triggered.connect(lambda _=False, k=key: self._engine.set_seed_limit(tids, k))
        return sub

    # --- отдельные действия ---

    def toggle(self, tid: str) -> None:
        """Кнопка карточки «Пауза»/«Продолжить»."""
        v = self._view_of(tid)
        if v is None:
            return
        if wants_resume([v]):
            self._engine.resume([tid])
        else:
            self._engine.pause([tid])

    def activate(self, tid: str) -> None:
        """Двойной щелчок по карточке: у готового открывает папку с файлами."""
        v = self._view_of(tid)
        if v is not None and is_finished(v):
            self.open_folder(tid)

    def open_folder(self, tid: str) -> None:
        """Папка торрента в Проводнике. Пока её нет (торрент не начинал качаться) — папка
        сохранения, если она есть."""
        path = self._engine.content_path(tid)
        if path is None:
            return
        v = self._view_of(tid)
        # Не папка (её ещё нет или на её месте файл) — папка сохранения: файл не запускается.
        if (v is not None and path != v.save_path and not os.path.isdir(path)
                and os.path.isdir(v.save_path)):
            path = v.save_path
        try:
            os.startfile(path)
        except OSError as e:
            self._warn(t("menu.open_folder_failed", path=path, error=e))

    def _link(self, tid: str) -> str:
        """Торрент «только по ссылке» — ссылка для друга (с адресом и пометкой), чтобы не выдать
        «голую» ссылку; остальные — обычная magnet-ссылка."""
        if self._engine.is_private_share(tid):
            return self._engine.share_link(tid, self._share_addresses())
        return self._engine.magnet_uri(tid)

    def copy_magnet(self, tids: list[str]) -> None:
        links = [link for link in map(self._link, tids) if link]
        if links:
            self.set_clipboard_text("\n".join(links))

    def set_clipboard_text(self, text: str) -> None:
        QGuiApplication.clipboard().setText(text)

    # --- «Выбрать другую папку» ---

    def relocate(self, tid: str) -> None:
        """Пояснение, выбор папки, затем торрент ищет свои данные в ней (см. Engine.relocate)."""
        v = self._view_of(tid)
        if v is None or not self.confirm_relocate():
            return
        folder = QFileDialog.getExistingDirectory(self._parent, t("relocate.button"),
                                                  existing_parent(v.save_path))
        if folder:
            self._engine.relocate(tid, os.path.normpath(folder))

    def confirm_relocate(self) -> bool:
        box, choose = relocate_box(self._parent)
        try:
            box.exec()
            return box.clickedButton() is choose
        finally:
            box.deleteLater()
