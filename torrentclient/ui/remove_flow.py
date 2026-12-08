"""Удаление торрентов из списка и, по желанию, их файлов.

Файлы удаляются только в Корзину и только после `TorrentRemoved` (пока торрент в сессии,
libtorrent держит файлы открытыми). Если в Корзину переместить не удалось, файлы остаются
на месте и показывается предупреждение со списком — безвозвратного удаления «вместо» нет.
Безвозвратно (`delete_permanently`) удаляются только файлы на диске без Корзины и только
после второго, отдельного подтверждения.

Удаляются только файлы самого торрента. Папка верхнего уровня уходит целиком, только если
в ней нет ничего, кроме файлов торрента и пустых папок; иначе удаляются файлы торрента по
одному, затем опустевшие папки торрента. Чужие файлы не трогаются никогда.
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

from torrentclient import APP_NAME, winshell
from torrentclient.engine import Engine, Event, TorrentRemoved
from torrentclient.i18n import t, tp

log = logging.getLogger(__name__)

# Через сколько повторить, если файлы ещё заняты (libtorrent закрывает их не мгновенно), мс.
RETRY_MS = 1000
_MAX_LISTED = 10

# ask(text, details, checkbox, safe_default, confirm) -> (нажата кнопка действия, флажок включён);
# confirm — надпись кнопки действия (None — «Удалить» из списка, `remove.button`).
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
                 checkbox: str | None = None, safe_default: bool = False,
                 confirm: str | None = None):
    """Окно подтверждения с кнопками действия / «Отмена» и необязательным флажком. Кнопка
    действия — `confirm`, по умолчанию «Удалить» (`remove.button`)."""
    icon = QMessageBox.Icon.Warning if safe_default else QMessageBox.Icon.Question
    box = QMessageBox(icon, APP_NAME, text, QMessageBox.StandardButton.NoButton, parent)
    if details:
        box.setInformativeText(details)
    yes = box.addButton(confirm or t("remove.button"), QMessageBox.ButtonRole.AcceptRole)
    no = box.addButton(t("button.cancel"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(no if safe_default else yes)
    box.setEscapeButton(no)
    if checkbox is not None:
        # С родителем: иначе Python удалит флажок вместе с временной обёрткой,
        # и окно останется с висячим указателем.
        box.setCheckBox(QCheckBox(checkbox, box))
    return box, yes


def _dialog_ask(parent: QWidget) -> Ask:
    def ask(text: str, details: str = "", checkbox: str | None = None,
            safe_default: bool = False, confirm: str | None = None) -> tuple[bool, bool]:
        box, yes = question_box(parent, text, details, checkbox, safe_default, confirm)
        box.exec()
        check = box.checkBox()
        return box.clickedButton() is yes, check is not None and check.isChecked()
    return ask


def _dialog_warn(parent: QWidget) -> Callable[[str], None]:
    # Немодально (open, а не exec): предупреждение приходит из таймера опроса движка,
    # вложенный цикл событий здесь не нужен.
    def warn(text: str) -> None:
        box = QMessageBox(QMessageBox.Icon.Warning, APP_NAME, text,
                          QMessageBox.StandardButton.Ok, parent)
        box.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        box.open()
    return warn


def _listing(paths: list[str]) -> str:
    shown = paths[:_MAX_LISTED]
    text = "\n".join(shown)
    if len(paths) > len(shown):
        text += "\n" + t("remove.more", n=len(paths) - len(shown))
    return text


def _norm(p: str) -> str:
    return os.path.normcase(os.path.normpath(p))


def _inside(path: str, folder: str) -> bool:
    """`path` совпадает с `folder` или лежит внутри (оба нормализованы)."""
    try:
        return os.path.commonpath([path, folder]) == folder
    except ValueError:  # разные диски
        return False


def _is_link(p: str) -> bool:
    return os.path.islink(p) or os.path.isjunction(p)


def _behind_link(path: str, top: str) -> bool:
    """Есть ли ссылка между `top` и `path` (сам `path` и папки над ним, не считая `top`).
    Через ссылку удаление попало бы в чужую папку."""
    ntop = _norm(top)
    cur = path
    while _norm(cur) != ntop:
        if _is_link(cur):
            return True
        parent = os.path.dirname(cur)
        if parent == cur or not _inside(_norm(parent), ntop):
            return True  # вне `top`: не удалять
        cur = parent
    return False


def _only_own(top: str, own: dict[str, str]) -> bool:
    """В папке нет ничего, кроме файлов торрента и пустых папок (и нет ссылок)."""
    errors: list[OSError] = []
    for root, dirs, files in os.walk(top, onerror=errors.append):
        if any(_is_link(os.path.join(root, d)) for d in dirs):
            return False
        if any(_norm(os.path.join(root, f)) not in own for f in files):
            return False
    return not errors  # не удалось прочитать часть папки — считаем, что там чужое


def _targets(top: str, own: dict[str, str]) -> tuple[list[str], bool]:
    """Что удалять для пути верхнего уровня `top`. Файл, ссылку или папку только с файлами
    торрента — целиком: ([top], False). Иначе — файлы торрента внутри, которые на диске
    действительно обычные файлы (не папки и не ссылки) и не лежат за ссылками: (файлы, True)."""
    if _is_link(top) or not os.path.isdir(top):
        return [top], False
    if _only_own(top, own):
        return [top], False
    ntop = _norm(top)
    # Только обычные файлы: папка (или ссылка) на месте файла торрента — чужая, её не трогаем.
    files = [orig for n, orig in own.items()
             if n != ntop and _inside(n, ntop) and os.path.isfile(orig)
             and not _is_link(orig) and not _behind_link(orig, top)]
    return files, True


def _prune(tops: list[str], own: dict[str, str]) -> None:
    """Удаляет опустевшие папки торрента внутри `tops` (глубокие первыми, вместе с `top`).
    Только пустые (os.rmdir) и не за ссылками; чужие пустые папки не трогаются."""
    for top in tops:
        ntop = _norm(top)
        dirs: set[str] = set()
        for n, orig in own.items():
            if n == ntop or not _inside(n, ntop):
                continue
            cur = os.path.dirname(orig)
            while _inside(_norm(cur), ntop):
                dirs.add(cur)
                if _norm(cur) == ntop:
                    break
                cur = os.path.dirname(cur)
        for d in sorted(dirs, key=lambda d: len(_norm(d)), reverse=True):
            if not os.path.isdir(d) or _behind_link(d, top):
                continue
            try:
                os.rmdir(d)
            except OSError:
                pass  # не пуста: в ней что-то не из торрента


def _describe(top: str, own: dict[str, str]) -> str | None:
    """Строка для второго подтверждения: что именно будет удалено в `top` (None — ничего)."""
    targets, narrowed = _targets(top, own)
    if not narrowed:
        return top
    if not targets:
        return None
    return tp("remove.files_of", len(targets), path=top)


def _deletable(p: str) -> bool:
    """Защита от ошибки: корень диска или путь без имени не удаляется никогда."""
    path = Path(p)
    return path.is_absolute() and path.name not in ("", ".", "..")


@dataclass
class _Job:
    own: dict[str, str]  # файлы торрента: нормализованный путь -> путь
    recycle: list[str] = field(default_factory=list)  # пути верхнего уровня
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
        # Свои раздачи «Поделиться»: их файлы — ваши оригиналы, их не удаляем никогда.
        shares = {tid for tid in tids if self._engine.is_own_share(tid)}
        checkbox = None if shares == set(tids) else t("remove.checkbox")
        ok, with_files = self._ask(tp("remove.confirm", n), checkbox=checkbox)
        if not ok:
            return
        # До remove(): после него движок о файлах торрента уже не знает.
        own = {tid: {_norm(p): p for p in self._engine.file_paths(tid)}
               for tid in tids if tid not in shares} if with_files else {}
        removed = self._engine.remove(tids)
        for tid in shares:
            removed.pop(tid, None)
        for tid in removed:
            # Прежнее задание для этого tid (торрент удалили и добавили снова до TorrentRemoved)
            # больше не действует: его файлы теперь принадлежат новому торренту.
            self._jobs.pop(tid, None)
        if not with_files:
            return

        jobs = {tid: _Job(own.get(tid, {})) for tid in removed}
        # Задания регистрируются до второго вопроса: пока открыто окно, таймер опроса
        # может доставить TorrentRemoved.
        self._jobs.update(jobs)
        no_bin: list[tuple[str, str]] = []  # (tid, путь верхнего уровня)
        lines: list[str] = []
        for tid, paths in removed.items():
            for p in paths:
                if not _deletable(p):
                    log.warning("Путь %r не удаляется", p)
                elif not os.path.lexists(p):
                    continue
                elif self._has_recycle_bin(p):
                    jobs[tid].recycle.append(p)
                else:
                    line = _describe(p, jobs[tid].own)
                    if line is not None:
                        no_bin.append((tid, p))
                        lines.append(line)
        if no_bin:
            # Кнопка говорит, что удаление безвозвратное («Удалить навсегда»), а не «Удалить».
            confirmed, _ = self._ask(t("remove.no_bin"), details=_listing(lines),
                                     safe_default=True, confirm=t("remove.delete_permanently"))
            if confirmed:
                for tid, p in no_bin:
                    jobs[tid].permanent.append(p)
            else:
                log.info("Безвозвратное удаление отклонено, файлы оставлены: %s", lines)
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
        if self._readded(tid):
            return
        for tops, action, failure in (
                (job.recycle, self._move_to_recycle_bin, t("remove.recycle_failed")),
                (job.permanent, self._delete_permanently, t("remove.delete_failed"))):
            # Решение «целиком или по файлам» — в момент удаления, по тому, что лежит на диске.
            paths: list[str] = []
            narrowed: list[str] = []
            for top in tops:
                targets, partial = _targets(top, job.own)
                paths += targets
                if partial:
                    narrowed.append(top)
            if paths:
                self._attempt(tid, action, paths, failure, narrowed, job.own)

    def _readded(self, tid: str) -> bool:
        if any(v.tid == tid for v in self._engine.torrents()):
            # Торрент снова в списке: файлы принадлежат ему.
            log.warning("Торрент %s добавлен снова, его файлы не удаляются", tid)
            return True
        return False

    def _attempt(self, tid: str, action: Callable[[list[str]], None], paths: list[str],
                 failure: str, narrowed: list[str], own: dict[str, str],
                 retry: bool = True) -> None:
        # Повторно и здесь: к повтору (через RETRY_MS) торрент мог быть добавлен снова.
        if self._readded(tid):
            return
        paths = [p for p in paths if os.path.lexists(p)]
        shared = self._shared(paths)
        if shared:
            log.warning("Файлы нужны другим торрентам, не удаляются: %s", shared)
            self._warn(t("remove.shared") + "\n" + _listing(shared))
            paths = [p for p in paths if p not in shared]
        if not paths:
            return
        try:
            action(paths)
        except PermissionError as e:
            if retry:
                log.info("Файлы заняты (%s), повтор через %d мс", e, RETRY_MS)
                QTimer.singleShot(RETRY_MS, self._parent,
                                  lambda: self._attempt(tid, action, paths, failure, narrowed,
                                                        own, retry=False))
                return
            self._report(paths, failure, e)
        except OSError as e:
            # Без повторов и без безвозвратного удаления «вместо»: файлы остаются на месте.
            self._report(paths, failure, e)
        else:
            _prune(narrowed, own)

    def _shared(self, paths: list[str]) -> list[str]:
        """Пути, которые нужны торрентам, оставшимся в списке: совпадают с их файлами или
        содержат их файлы либо папку сохранения."""
        used: list[str] = []  # файлы и папки сохранения оставшихся торрентов
        for v in self._engine.torrents():
            used.append(_norm(v.save_path))
            used += [_norm(f) for f in self._engine.file_paths(v.tid)]
        return [p for p in paths if any(_inside(u, _norm(p)) for u in used)]

    def _report(self, paths: list[str], failure: str, error: OSError) -> None:
        log.warning("%s: %s (%s)", failure, paths, error)
        left = [p for p in paths if os.path.lexists(p)]
        if left:
            self._warn(t("remove.left", failure=failure, error=error) + "\n" + _listing(left))
