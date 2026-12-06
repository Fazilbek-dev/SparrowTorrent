"""Удаление торрентов из списка и, по желанию, их файлов.

Файлы удаляются только в Корзину и только после `TorrentRemoved` (пока торрент в сессии,
libtorrent держит файлы открытыми). Если в Корзину переместить не удалось, файлы остаются
на месте и показывается предупреждение со списком — безвозвратного удаления «вместо» нет.
Безвозвратно (`delete_permanently`) удаляются только файлы на диске без Корзины и только
после второго, отдельного подтверждения.
"""

from __future__ import annotations

import logging
import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QCheckBox, QMessageBox, QWidget

from torrentclient import winshell
from torrentclient.engine import Engine, Event, TorrentRemoved
from torrentclient.ui.formatting import plural

log = logging.getLogger(__name__)

CHECKBOX_TEXT = "Удалить скачанные файлы (в Корзину)"
NO_RECYCLE_BIN_TEXT = "На этом диске нет Корзины, файлы будут удалены навсегда. Удалить?"
# Через сколько повторить, если файлы ещё заняты (libtorrent закрывает их не мгновенно), мс.
RETRY_MS = 1000
_MAX_LISTED = 10

# ask(text, details, checkbox, safe_default) -> (нажато «Удалить», флажок включён)
Ask = Callable[..., tuple[bool, bool]]


def delete_permanently(paths: list[str]) -> None:
    """Безвозвратно удаляет файлы и папки. Единственное такое место в программе: вызывается
    только для диска без Корзины после второго подтверждения пользователя."""
    for p in paths:
        if os.path.islink(p) or os.path.isjunction(p):
            os.remove(p)  # только сама ссылка, не то, на что она указывает
        elif os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)


def question_box(parent: QWidget | None, text: str, details: str = "",
                 checkbox: str | None = None, safe_default: bool = False):
    """Окно подтверждения с кнопками «Удалить» / «Отмена» и необязательным флажком."""
    icon = QMessageBox.Icon.Warning if safe_default else QMessageBox.Icon.Question
    box = QMessageBox(icon, "TorrentClient", text, QMessageBox.StandardButton.NoButton, parent)
    if details:
        box.setInformativeText(details)
    yes = box.addButton("Удалить", QMessageBox.ButtonRole.AcceptRole)
    no = box.addButton("Отмена", QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(no if safe_default else yes)
    box.setEscapeButton(no)
    if checkbox is not None:
        # С родителем: иначе Python удалит флажок вместе с временной обёрткой,
        # и окно останется с висячим указателем.
        box.setCheckBox(QCheckBox(checkbox, box))
    return box, yes


def _dialog_ask(parent: QWidget) -> Ask:
    def ask(text: str, details: str = "", checkbox: str | None = None,
            safe_default: bool = False) -> tuple[bool, bool]:
        box, yes = question_box(parent, text, details, checkbox, safe_default)
        box.exec()
        check = box.checkBox()
        return box.clickedButton() is yes, check is not None and check.isChecked()
    return ask


def _dialog_warn(parent: QWidget) -> Callable[[str], None]:
    # Немодально (open, а не exec): предупреждение приходит из таймера опроса движка,
    # вложенный цикл событий здесь не нужен.
    def warn(text: str) -> None:
        box = QMessageBox(QMessageBox.Icon.Warning, "TorrentClient", text,
                          QMessageBox.StandardButton.Ok, parent)
        box.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        box.open()
    return warn


def _listing(paths: list[str]) -> str:
    shown = paths[:_MAX_LISTED]
    text = "\n".join(shown)
    if len(paths) > len(shown):
        text += f"\n… и ещё {len(paths) - len(shown)}"
    return text


def _norm(p: str) -> str:
    return os.path.normcase(os.path.normpath(p))


def _inside(path: str, folder: str) -> bool:
    """`path` совпадает с `folder` или лежит внутри (оба нормализованы)."""
    try:
        return os.path.commonpath([path, folder]) == folder
    except ValueError:  # разные диски
        return False


def _deletable(p: str) -> bool:
    """Защита от ошибки: корень диска или путь без имени не удаляется никогда."""
    path = Path(p)
    return path.is_absolute() and path.name not in ("", ".", "..")


@dataclass
class _Job:
    recycle: list[str] = field(default_factory=list)
    permanent: list[str] = field(default_factory=list)
    ready: bool = False  # пользователь ответил на все вопросы
    removed: bool = False  # пришёл TorrentRemoved


class RemoveFlow:
    def __init__(self, engine: Engine, parent_widget: QWidget, ask: Ask | None = None,
                 warn: Callable[[str], None] | None = None,
                 has_recycle_bin: Callable[[str], bool] = winshell.has_recycle_bin,
                 move_to_recycle_bin: Callable[[list[str]], None] = winshell.move_to_recycle_bin,
                 delete_permanently: Callable[[list[str]], None] = delete_permanently) -> None:
        self._engine = engine
        self._parent = parent_widget
        self._ask = ask if ask is not None else _dialog_ask(parent_widget)
        self._warn = warn if warn is not None else _dialog_warn(parent_widget)
        self._has_recycle_bin = has_recycle_bin
        self._move_to_recycle_bin = move_to_recycle_bin
        self._delete_permanently = delete_permanently
        self._jobs: dict[str, _Job] = {}

    def start(self, tids: list[str]) -> None:
        if not tids:
            return
        n = len(tids)
        ok, with_files = self._ask(
            f"Удалить {n} {plural(n, 'торрент', 'торрента', 'торрентов')} из списка?",
            checkbox=CHECKBOX_TEXT)
        if not ok:
            return
        removed = self._engine.remove(tids)
        for tid in removed:
            # Прежнее задание для этого tid (торрент удалили и добавили снова до TorrentRemoved)
            # больше не действует: его файлы теперь принадлежат новому торренту.
            self._jobs.pop(tid, None)
        if not with_files:
            return

        jobs = {tid: _Job() for tid in removed}
        # Задания регистрируются до второго вопроса: пока открыто окно, таймер опроса
        # может доставить TorrentRemoved.
        self._jobs.update(jobs)
        no_bin: list[str] = []
        for tid, paths in removed.items():
            for p in paths:
                if not _deletable(p):
                    log.warning("Путь %r не удаляется", p)
                elif not os.path.lexists(p):
                    continue
                elif self._has_recycle_bin(p):
                    jobs[tid].recycle.append(p)
                else:
                    no_bin.append(p)
        if no_bin:
            confirmed, _ = self._ask(NO_RECYCLE_BIN_TEXT, details=_listing(no_bin),
                                     safe_default=True)
            if confirmed:
                for tid, paths in removed.items():
                    jobs[tid].permanent = [p for p in paths if p in no_bin]
            else:
                log.info("Безвозвратное удаление отклонено, файлы оставлены: %s", no_bin)
        for tid, job in jobs.items():
            job.ready = True
            if job.removed:
                self._run(tid)

    def on_event(self, ev: Event) -> None:
        if not isinstance(ev, TorrentRemoved):
            return
        job = self._jobs.get(ev.tid)
        if job is None:
            return
        job.removed = True
        if job.ready:
            self._run(ev.tid)

    def _run(self, tid: str) -> None:
        job = self._jobs.pop(tid, None)
        if job is None:
            return
        if any(v.tid == tid for v in self._engine.torrents()):
            # Торрент снова в списке: файлы принадлежат ему.
            log.warning("Торрент %s добавлен снова, его файлы не удаляются", tid)
            return
        if job.recycle:
            self._attempt(self._move_to_recycle_bin, job.recycle,
                          "Не удалось переместить в Корзину")
        if job.permanent:
            self._attempt(self._delete_permanently, job.permanent, "Не удалось удалить")

    def _attempt(self, action: Callable[[list[str]], None], paths: list[str], failure: str,
                 retry: bool = True) -> None:
        paths = [p for p in paths if os.path.lexists(p)]
        shared = self._shared(paths)
        if shared:
            log.warning("Файлы нужны другим торрентам, не удаляются: %s", shared)
            self._warn("Эти файлы нужны другим торрентам из списка и оставлены на месте:\n"
                       + _listing(shared))
            paths = [p for p in paths if p not in shared]
        if not paths:
            return
        try:
            action(paths)
        except PermissionError as e:
            if retry:
                log.info("Файлы заняты (%s), повтор через %d мс", e, RETRY_MS)
                QTimer.singleShot(RETRY_MS, self._parent,
                                  lambda: self._attempt(action, paths, failure, retry=False))
                return
            self._report(paths, failure, e)
        except OSError as e:
            # Без повторов и без безвозвратного удаления «вместо»: файлы остаются на месте.
            self._report(paths, failure, e)

    def _shared(self, paths: list[str]) -> list[str]:
        """Пути, которые нужны торрентам, оставшимся в списке: совпадают с их файлами или
        папками верхнего уровня либо содержат их папку сохранения."""
        used: list[str] = []  # пути верхнего уровня и папки сохранения оставшихся торрентов
        for v in self._engine.torrents():
            used.append(_norm(v.save_path))
            for f in self._engine.files(v.tid):
                used.append(_norm(os.path.join(v.save_path, Path(f.path).parts[0])))
        return [p for p in paths if any(_inside(u, _norm(p)) for u in used)]

    def _report(self, paths: list[str], failure: str, error: OSError) -> None:
        log.warning("%s: %s (%s)", failure, paths, error)
        left = [p for p in paths if os.path.lexists(p)]
        if left:
            self._warn(f"{failure} ({error}). Файлы остались на месте:\n{_listing(left)}")
