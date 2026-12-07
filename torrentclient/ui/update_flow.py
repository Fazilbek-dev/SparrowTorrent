"""Самообновление в интерфейсе: проверка, окно «Доступно обновление», скачивание с ходом,
запуск установщика и выход. Сеть — только через updater (в фоновых потоках)."""

from __future__ import annotations

import functools
import logging
import os
import subprocess
import threading
import time
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, Signal, Slot
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QProgressDialog,
    QVBoxLayout,
    QWidget,
)

from torrentclient import APP_NAME, __version__, i18n, updater
from torrentclient.i18n import t
from torrentclient.settings import Settings
from torrentclient.update_check import (
    FIRST_CHECK_DELAY_MS,
    IntegrityError,
    NetworkError,
    UpdateCancelled,
    check_due,
)
from torrentclient.updater import Update

log = logging.getLogger(__name__)

# Сообщения-ошибки (окно с предупреждением, а не со сведениями); тексты — из словаря.
_ERROR_KEYS = ("update.no_network", "update.not_authentic", "update.download_failed",
               "update.launch_failed")

# Как часто таймер спрашивает check_due (сама проверка — не чаще раза в сутки), мс.
AUTO_TIMER_MS = 3_600_000
# Пока открыт другой модальный диалог, окно обновления ждёт, мс.
_MODAL_RETRY_MS = 500
INSTALLER_SWITCHES = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/UPDATE"]


def launch_installer(path: Path) -> None:
    """Запускает установщик отдельно от программы: он дождётся её выхода."""
    flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    # Старая программа — PyInstaller: без сброса её _PYI_* унаследует перезапущенная новая.
    env = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}
    subprocess.Popen([str(path), *INSTALLER_SWITCHES], creationflags=flags, close_fds=True,
                     env=env)


def _resets_busy_on_error(method):
    """Непредвиденная ошибка в обработчике не оставляет контроллер навсегда занятым
    (пункт меню выключен, автопроверка стоит до перезапуска): пишется в журнал, диалог хода
    закрывается, busy снимается."""
    @functools.wraps(method)
    def wrapper(self, *args):
        try:
            return method(self, *args)
        except Exception:
            log.exception("Сбой при обновлении программы")
            self._close_progress()
            self._set_busy(False)
    return wrapper


class UpdateDialog(QDialog):
    """«Доступно обновление»: версия, список изменений, «Обновить сейчас» / «Позже»."""

    def __init__(self, update: Update, current: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("update.available"))
        self.message = QLabel(t("update.version", version=update.version, current=current))
        self.message.setTextFormat(Qt.TextFormat.PlainText)
        # Описание выпуска приходит из сети: только обычный текст, без HTML и ссылок.
        self.notes = QPlainTextEdit()
        self.notes.setReadOnly(True)
        self.notes.setPlainText(update.notes)
        # Порядок — по теме: «Позже» слева, главная «Обновить сейчас» справа.
        buttons = QDialogButtonBox()
        self.update_button = buttons.addButton(t("update.now"),
                                               QDialogButtonBox.ButtonRole.AcceptRole)
        self.update_button.setProperty("primary", True)
        self.later_button = buttons.addButton(t("update.later"),
                                              QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(self.message)
        layout.addWidget(self.notes)
        layout.addWidget(buttons)
        self.resize(520, 360)


class UpdateController(QObject):
    """Проверка и установка обновления.

    Сеть (check, download) — в фоновых потоках; виджетов они не трогают, а результат
    возвращают сигналом этого объекта, который живёт в потоке GUI (соединение
    через очередь). Пока идёт проверка, вопрос пользователю или скачивание — busy,
    и повторный запуск ничего не делает.

    Сигналы соединены только со слотами (@Slot) этого объекта и никогда не
    отсоединяются: disconnect() у сигнала, соединённого с произвольной функцией Python,
    в PySide6 мог намертво встать, пока фоновый поток завершался (зависание GUI).
    """

    busy_changed = Signal(bool)
    _checked = Signal(bool, object)       # (ручная ли проверка, Update | None | Exception)
    _progressed = Signal(object, object)  # (скачано, всего): байты бывают больше 2**31
    _downloaded = Signal(object)          # Path | Exception

    def __init__(self, window, *,
                 get_settings: Callable[[], Settings],
                 save_settings: Callable[[Settings], None],
                 check=updater.check_for_update,
                 download=updater.download_update,
                 launch=launch_installer,
                 ask: Callable[[Update], bool] | None = None,
                 info: Callable[[str], None] | None = None,
                 now=time.time) -> None:
        super().__init__(window)
        self._window = window
        self._get_settings = get_settings
        self._save_settings = save_settings
        self._check = check
        self._download = download
        self._launch = launch
        self._ask = ask or self._ask_dialog
        self._info = info or self._message_box
        self._now = now
        self._busy = False
        self._pending: Update | None = None
        self._progress: QProgressDialog | None = None
        # Флаг отмены текущего скачивания; None — диалога хода нет.
        self._cancel: threading.Event | None = None
        self._timer = QTimer(self)
        self._timer.setInterval(AUTO_TIMER_MS)
        self._timer.timeout.connect(self.auto_check_if_due)
        self._checked.connect(self._on_checked)
        self._progressed.connect(self._on_progressed)
        self._downloaded.connect(self._on_downloaded)

    @property
    def busy(self) -> bool:
        return self._busy

    def _set_busy(self, busy: bool) -> None:
        if busy != self._busy:
            self._busy = busy
            self.busy_changed.emit(busy)

    def _run(self, work: Callable[[], object], done: Signal, *head) -> None:
        """Выполняет work в фоновом потоке и отдаёт результат (или исключение) сигналом done."""
        def target() -> None:  # фоновый поток: только Python и emit, никаких виджетов
            try:
                result = work()
            except Exception as e:
                result = e
            try:
                done.emit(*head, result)
            except RuntimeError:
                pass  # контроллер уже удалён: программа закрывается
        # daemon: поток, ждущий сеть, не задерживает выход из программы.
        threading.Thread(target=target, name="updater", daemon=True).start()

    # --- проверка ---

    def check_now(self) -> None:
        """Ручная проверка: о результате сообщает всегда."""
        self._start_check(manual=True)

    def start_auto(self) -> None:
        QTimer.singleShot(FIRST_CHECK_DELAY_MS, self, self.auto_check_if_due)
        self._timer.start()

    @Slot()
    def auto_check_if_due(self) -> None:
        s = self._get_settings()
        if self._busy or not check_due(s.auto_check_updates, s.last_update_check,
                                       int(self._now())):
            return
        self._start_check(manual=False)

    def _start_check(self, manual: bool) -> None:
        if self._busy:
            return
        self._set_busy(True)
        # Язык описания изменений берётся здесь, в потоке GUI: фоновый поток не читает
        # текущий язык, пока его могут переключать.
        language = i18n.current()
        self._run(lambda: self._check(__version__, language=language), self._checked, manual)

    @Slot(bool, object)
    @_resets_busy_on_error
    def _on_checked(self, manual: bool, result: object) -> None:
        if manual:
            self._on_manual_result(result)
        else:
            self._on_auto_result(result)

    def _on_manual_result(self, result: object) -> None:
        if isinstance(result, Update):
            self._offer(result)
            return
        if result is None:
            text = t("update.up_to_date", version=__version__)
        else:
            _log_check_error(result)
            text = t("update.not_authentic" if isinstance(result, IntegrityError)
                     else "update.no_network")
        self._set_busy(False)
        self._info(text)

    def _on_auto_result(self, result: object) -> None:
        self._save_settings(replace(self._get_settings(), last_update_check=int(self._now())))
        if not isinstance(result, Update):
            if isinstance(result, Exception):
                _log_check_error(result)
            self._set_busy(False)
            return
        if result.version == self._get_settings().skipped_version:
            log.info("Обновление %s пропущено по выбору пользователя", result.version)
            self._set_busy(False)
            return
        if self._window.isVisible():
            self._offer(result)
            return
        # Окно спрятано в трей: уведомление, а окно обновления — по клику на него.
        self._pending = result
        self._window.tray.notify_update(result.version)
        self._set_busy(False)

    def show_pending(self) -> None:
        """Показывает обновление, найденное автопроверкой при спрятанном окне."""
        if self._pending is None or self._busy:
            return
        update, self._pending = self._pending, None
        self._set_busy(True)
        self._offer(update)

    # --- вопрос и скачивание ---

    @_resets_busy_on_error
    def _offer(self, update: Update) -> None:
        """Спрашивает «Обновить сейчас / Позже». busy уже взведён."""
        self._pending = None
        if QApplication.activeModalWidget() is not None:
            # Поверх чужого диалога нельзя: после скачивания quit_app отказался бы выходить,
            # пока тот открыт, а установщик не дождался бы закрытия программы.
            QTimer.singleShot(_MODAL_RETRY_MS, self, lambda: self._offer(update))
            return
        if not self._ask(update):
            self._save_settings(replace(self._get_settings(), skipped_version=update.version))
            self._set_busy(False)
            return
        cancel = self._cancel = threading.Event()
        progress = QProgressDialog(t("update.downloading"), t("button.cancel"), 0, 0,
                                   self._window)
        progress.setWindowTitle(APP_NAME)
        progress.setWindowModality(Qt.WindowModality.ApplicationModal)
        progress.setMinimumDuration(0)
        progress.setAutoClose(False)
        progress.setAutoReset(False)
        progress.canceled.connect(self._on_cancel_requested)
        progress.show()
        self._progress = progress

        def report(done: int, total: int) -> None:
            self._progressed.emit(done, total)

        def work() -> Path:
            return self._download(update, updater.update_dir(),
                                  progress=report, cancelled=cancel.is_set)

        self._run(work, self._downloaded)

    @Slot()
    def _on_cancel_requested(self) -> None:
        if self._cancel is not None:
            self._cancel.set()

    @Slot(object, object)
    def _on_progressed(self, done: int, total: int) -> None:
        progress = self._progress
        cancel = self._cancel
        # После «Отмены» запоздавший сигнал не должен заново показать диалог.
        if progress is None or total <= 0 or cancel is None or cancel.is_set():
            return
        if progress.maximum() != 100:
            progress.setRange(0, 100)
        percent = min(100, done * 100 // total)
        if progress.value() != percent:
            progress.setValue(percent)

    def _close_progress(self) -> None:
        progress, self._progress = self._progress, None
        # close() тоже шлёт canceled: без флага он уже ничего не отменит.
        self._cancel = None
        if progress is None:
            return
        progress.close()
        progress.deleteLater()

    @Slot(object)
    @_resets_busy_on_error
    def _on_downloaded(self, result: object) -> None:
        # «Отмена» могла прийти уже после последнего куска (пока шла проверка SHA-256):
        # тогда и готовый файл не запускается.
        cancelled = self._cancel is not None and self._cancel.is_set()
        # Сначала убрать диалог хода: с открытым модальным окном quit_app не выходит.
        self._close_progress()
        if cancelled or isinstance(result, UpdateCancelled):
            log.info("Скачивание обновления отменено")
            self._set_busy(False)
            return
        if isinstance(result, Exception):
            if isinstance(result, IntegrityError):
                log.warning("Скачанное обновление не прошло проверку: %s", result)
                text = t("update.not_authentic")
            else:
                log.warning("Не удалось скачать обновление", exc_info=result)
                text = t("update.download_failed")
            self._set_busy(False)
            self._info(text)
            return
        self._install(result)

    @_resets_busy_on_error
    def _install(self, path: Path) -> None:
        """Запускает установщик и выходит. Пока открыт другой модальный диалог (например,
        добавление торрента из второй копии программы), ждёт: quit_app под ним не выйдет,
        а установщик, не дождавшись закрытия программы, тихо отменится."""
        if QApplication.activeModalWidget() is not None:
            QTimer.singleShot(_MODAL_RETRY_MS, self, lambda: self._install(path))
            return
        try:
            self._launch(path)
        except Exception:
            log.exception("Не удалось запустить установщик %s", path)
            self._set_busy(False)
            self._info(t("update.launch_failed"))
            return
        log.info("Запущен установщик %s, программа закрывается", path)
        self._window.quit_app()
        self._set_busy(False)

    # --- окна по умолчанию ---

    def _ask_dialog(self, update: Update) -> bool:
        dialog = UpdateDialog(update, __version__, self._window)
        try:
            return dialog.exec() == QDialog.DialogCode.Accepted
        finally:
            dialog.deleteLater()

    def _message_box(self, text: str) -> None:
        errors = {t(key) for key in _ERROR_KEYS}
        show = QMessageBox.warning if text in errors else QMessageBox.information
        show(self._window, APP_NAME, text)


def _log_check_error(error: Exception) -> None:
    if isinstance(error, NetworkError):
        log.warning("Нет связи для проверки обновлений: %s (%r)", error, error.__cause__)
    elif isinstance(error, IntegrityError):
        log.warning("Обновление не прошло проверку подлинности: %s", error)
    else:
        log.error("Проверка обновлений не удалась", exc_info=error)
