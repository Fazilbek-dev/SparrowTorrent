import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QPlainTextEdit,
    QProgressDialog,
    QPushButton,
    QWidget,
)

from torrentclient import __version__, i18n, updater
from torrentclient.settings import Settings
from torrentclient.update_check import IntegrityError, Manifest, NetworkError
from torrentclient.ui import update_flow
from torrentclient.ui.update_flow import UpdateController, UpdateDialog
from torrentclient.updater import Update

UPDATE = Update("0.2.0", "Исправления <b>не HTML</b>",
                Manifest("0.2.0", "TorrentClient-Setup-0.2.0.exe", "0" * 64, 10),
                "https://github.com/Fazilbek-dev/SparrowTorrent/releases/download/v0.2.0/x.exe")
NOW = 2_000_000.7
INSTALLER = Path("C:/tmp/TorrentClient-Setup-0.2.0.exe")


class FakeTray:
    def __init__(self):
        self.notified = []

    def notify_update(self, version):
        self.notified.append(version)


class FakeWindow(QWidget):
    """Окно для контроллера: quit_app записывает, был ли открыт модальный диалог."""

    def __init__(self, log):
        super().__init__()
        self.tray = FakeTray()
        self._log = log

    def quit_app(self):
        self._log.append(("quit", QApplication.activeModalWidget()))


class Harness:
    def __init__(self, qtbot, settings=None, *, check=None, download=None, launch=None,
                 answer=False, ask=None):
        self.log = []
        self.window = FakeWindow(self.log)
        qtbot.addWidget(self.window)
        self.settings = settings or Settings()
        self.saved = []
        self.messages = []
        self.asked = []
        self.answer = answer
        self.checks = []
        self.languages = []
        self._check = check or (lambda current: None)
        self.ctl = UpdateController(
            self.window,
            get_settings=lambda: self.settings,
            save_settings=self._save,
            check=self._count_check,
            download=download or (lambda update, dest, **kw: INSTALLER),
            launch=launch or (lambda path: self.log.append(("launch", path))),
            ask=ask or self._ask,
            info=self.messages.append,
            now=lambda: NOW,
        )
        self.qtbot = qtbot

    def _count_check(self, current, *, language):
        self.checks.append(current)
        self.languages.append(language)
        return self._check(current)

    def _save(self, s):
        self.settings = s
        self.saved.append(s)

    def _ask(self, update):
        self.asked.append(update)
        return self.answer

    def wait_idle(self):
        self.qtbot.waitUntil(lambda: not self.ctl.busy, timeout=3000)


def _raise(exc):
    def f(*args, **kwargs):
        raise exc
    return f


# --- ручная проверка ---

def test_manual_check_up_to_date(qtbot):
    h = Harness(qtbot)
    h.ctl.check_now()
    h.wait_idle()
    assert h.checks == [__version__]
    assert h.messages == [i18n.t("update.up_to_date", version=__version__)]
    assert not h.asked


def test_network_error_log_includes_cause(caplog):
    cause = OSError("certificate verify failed")
    error = NetworkError("Нет связи с сервером")
    error.__cause__ = cause
    with caplog.at_level("WARNING", logger=update_flow.log.name):
        update_flow._log_check_error(error)
    assert "certificate verify failed" in caplog.text


def test_manual_check_network_error(qtbot):
    h = Harness(qtbot, check=_raise(NetworkError("нет сети")))
    states = []
    h.ctl.busy_changed.connect(states.append)
    h.ctl.check_now()
    assert h.ctl.busy
    h.wait_idle()
    assert h.messages == [i18n.t("update.no_network")]
    assert states == [True, False]
    assert not h.ctl.busy


def test_manual_check_integrity_error(qtbot):
    h = Harness(qtbot, check=_raise(IntegrityError("подпись")))
    h.ctl.check_now()
    h.wait_idle()
    assert h.messages == [i18n.t("update.not_authentic")]
    assert not h.asked


def test_manual_check_offers_even_skipped_version(qtbot):
    h = Harness(qtbot, Settings(skipped_version="0.2.0"), check=lambda current: UPDATE)
    h.ctl.check_now()
    h.wait_idle()
    assert h.asked == [UPDATE]


def test_later_sets_skipped_version(qtbot):
    h = Harness(qtbot, Settings(download_limit_kib=7), check=lambda current: UPDATE,
                answer=False)
    h.ctl.check_now()
    h.wait_idle()
    assert h.asked == [UPDATE]
    assert h.settings.skipped_version == "0.2.0"
    assert h.settings.download_limit_kib == 7  # остальные настройки не тронуты
    assert not h.messages
    assert not h.log


# --- «Обновить сейчас» ---

def test_update_now_downloads_launches_quits(qtbot):
    calls = []

    def download(update, dest, *, progress, cancelled):
        calls.append((update, dest))
        progress(5, 10)
        assert not cancelled()
        return INSTALLER

    h = Harness(qtbot, check=lambda current: UPDATE, download=download, answer=True)
    h.ctl.check_now()
    h.wait_idle()
    assert calls == [(UPDATE, updater.update_dir())]
    # Диалог хода закрыт до запуска установщика, иначе quit_app отказался бы выходить.
    assert h.log == [("launch", INSTALLER), ("quit", None)]
    assert not h.messages
    qtbot.waitUntil(lambda: not h.window.findChildren(QProgressDialog), timeout=3000)


def test_update_now_shows_progress_dialog(qtbot):
    release = threading.Event()

    def download(update, dest, *, progress, cancelled):
        progress(5, 10)
        release.wait(5)
        return INSTALLER

    h = Harness(qtbot, check=lambda current: UPDATE, download=download, answer=True)
    h.ctl.check_now()
    qtbot.waitUntil(lambda: any(d.isVisible() and d.value() == 50
                                for d in h.window.findChildren(QProgressDialog)),
                    timeout=3000)
    [dialog] = h.window.findChildren(QProgressDialog)
    assert dialog.labelText() == "Скачивание обновления…"
    assert [b.text() for b in dialog.findChildren(QPushButton)] == ["Отмена"]
    release.set()
    h.wait_idle()
    assert h.log[0] == ("launch", INSTALLER)


def test_cancel_download_is_silent(qtbot):
    started = threading.Event()

    def download(update, dest, *, progress, cancelled):
        started.set()
        while not cancelled():
            threading.Event().wait(0.01)
        raise update_flow.UpdateCancelled("отмена")

    h = Harness(qtbot, check=lambda current: UPDATE, download=download, answer=True)
    h.ctl.check_now()
    qtbot.waitUntil(started.is_set, timeout=3000)
    qtbot.waitUntil(lambda: bool(h.window.findChildren(QProgressDialog)), timeout=3000)
    [dialog] = h.window.findChildren(QProgressDialog)
    [button] = dialog.findChildren(QPushButton)
    button.click()
    h.wait_idle()
    assert not h.messages
    assert not h.log


def test_late_progress_after_cancel_does_not_reshow_dialog(qtbot):
    started = threading.Event()

    def download(update, dest, *, progress, cancelled):
        started.set()
        while not cancelled():
            threading.Event().wait(0.01)
        raise update_flow.UpdateCancelled("отмена")

    h = Harness(qtbot, check=lambda current: UPDATE, download=download, answer=True)
    h.ctl.check_now()
    qtbot.waitUntil(started.is_set, timeout=3000)
    qtbot.waitUntil(lambda: bool(h.window.findChildren(QProgressDialog)), timeout=3000)
    [dialog] = h.window.findChildren(QProgressDialog)
    [button] = dialog.findChildren(QPushButton)
    button.click()
    h.ctl._on_progressed(50, 100)  # запоздавший сигнал из потока загрузки
    assert not dialog.isVisible()
    assert dialog.value() != 50
    h.wait_idle()


def test_cancel_after_last_chunk_does_not_launch(qtbot):
    # «Отмена» после последнего куска, пока идёт проверка SHA-256: загрузка вернула путь,
    # но установщик не запускается и программа не выходит.
    def download(update, dest, *, progress, cancelled):
        progress(10, 10)
        deadline = time.monotonic() + 5
        while not cancelled() and time.monotonic() < deadline:
            time.sleep(0.01)
        return INSTALLER

    h = Harness(qtbot, check=lambda current: UPDATE, download=download, answer=True)
    h.ctl.check_now()
    qtbot.waitUntil(lambda: any(d.isVisible() and d.value() == 100
                                for d in h.window.findChildren(QProgressDialog)),
                    timeout=3000)
    [dialog] = h.window.findChildren(QProgressDialog)
    [button] = dialog.findChildren(QPushButton)
    button.click()
    h.wait_idle()
    assert not h.log
    assert not h.messages


def test_modal_opened_during_download_delays_launch(qtbot):
    # Диалог, открытый программой во время скачивания (вторая копия прислала торрент):
    # пока он открыт, установщик не запускается — quit_app под ним не вышел бы.
    release = threading.Event()

    def download(update, dest, *, progress, cancelled):
        release.wait(5)
        return INSTALLER

    h = Harness(qtbot, check=lambda current: UPDATE, download=download, answer=True)
    h.ctl.check_now()
    qtbot.waitUntil(lambda: bool(h.window.findChildren(QProgressDialog)), timeout=3000)
    other = QDialog(h.window)
    other.setModal(True)
    other.show()
    release.set()
    qtbot.waitUntil(lambda: not any(d.isVisible()
                                    for d in h.window.findChildren(QProgressDialog)),
                    timeout=3000)
    qtbot.wait(300)
    assert not h.log and h.ctl.busy
    other.close()
    qtbot.waitUntil(lambda: bool(h.log), timeout=3000)
    h.wait_idle()
    assert h.log == [("launch", INSTALLER), ("quit", None)]


def test_unexpected_error_resets_busy(qtbot):
    states = []
    h = Harness(qtbot, check=lambda current: UPDATE, ask=_raise(RuntimeError("сбой")))
    h.ctl.busy_changed.connect(states.append)
    h.ctl.check_now()
    h.wait_idle()
    assert states == [True, False]
    assert not h.log


def test_launch_unexpected_error_reports_and_resets_busy(qtbot):
    h = Harness(qtbot, check=lambda current: UPDATE, answer=True,
                launch=_raise(ValueError("плохой аргумент")))
    h.ctl.check_now()
    h.wait_idle()
    assert h.messages == [i18n.t("update.launch_failed")]
    assert not h.log


def test_update_now_bad_download_no_launch(qtbot):
    h = Harness(qtbot, check=lambda current: UPDATE,
                download=_raise(IntegrityError("хеш")), answer=True)
    h.ctl.check_now()
    h.wait_idle()
    assert h.messages == [i18n.t("update.not_authentic")]
    assert not h.log


def test_update_now_network_failure(qtbot):
    h = Harness(qtbot, check=lambda current: UPDATE,
                download=_raise(NetworkError("обрыв")), answer=True)
    h.ctl.check_now()
    h.wait_idle()
    assert h.messages == [i18n.t("update.download_failed")]
    assert not h.log


def test_launch_failure_does_not_quit(qtbot):
    h = Harness(qtbot, check=lambda current: UPDATE, answer=True,
                launch=_raise(OSError("нет файла")))
    h.ctl.check_now()
    h.wait_idle()
    assert h.messages == [i18n.t("update.launch_failed")]
    assert not any(kind == "quit" for kind, _ in h.log)


# --- автоматическая проверка ---

def test_auto_check_respects_setting_and_interval(qtbot):
    h = Harness(qtbot, Settings(auto_check_updates=False))
    h.ctl.auto_check_if_due()
    assert not h.ctl.busy
    assert h.checks == [] and h.saved == []

    h.settings = Settings(auto_check_updates=True, last_update_check=int(NOW) - 100)
    h.ctl.auto_check_if_due()
    assert not h.ctl.busy
    assert h.checks == []

    h.settings = Settings(auto_check_updates=True, last_update_check=0)
    h.ctl.auto_check_if_due()
    h.wait_idle()
    assert h.checks == [__version__]
    assert h.settings.last_update_check == int(NOW)
    assert not h.messages  # «последняя версия» автопроверка не сообщает


def test_auto_check_errors_are_silent(qtbot):
    h = Harness(qtbot, Settings(auto_check_updates=True), check=_raise(NetworkError("нет")))
    h.ctl.auto_check_if_due()
    h.wait_idle()
    assert not h.messages
    assert h.settings.last_update_check == int(NOW)


def test_auto_check_integrity_error_is_silent(qtbot):
    h = Harness(qtbot, Settings(auto_check_updates=True), check=_raise(IntegrityError("x")))
    h.ctl.auto_check_if_due()
    h.wait_idle()
    assert not h.messages and not h.asked
    assert h.settings.last_update_check == int(NOW)


def test_auto_check_skips_skipped_version(qtbot):
    h = Harness(qtbot, Settings(auto_check_updates=True, skipped_version="0.2.0"),
                check=lambda current: UPDATE)
    h.window.show()
    h.ctl.auto_check_if_due()
    h.wait_idle()
    assert not h.asked and not h.window.tray.notified
    assert h.settings.last_update_check == int(NOW)
    h.ctl.show_pending()
    assert not h.asked


def test_auto_check_visible_window_asks(qtbot):
    h = Harness(qtbot, Settings(auto_check_updates=True, skipped_version="0.1.5"),
                check=lambda current: UPDATE)
    h.window.show()
    h.ctl.auto_check_if_due()
    h.wait_idle()
    assert h.asked == [UPDATE]
    assert not h.window.tray.notified
    # «Позже» сохраняет и отказ, и время проверки.
    assert h.settings.skipped_version == "0.2.0"
    assert h.settings.last_update_check == int(NOW)


def test_auto_check_hidden_window_notifies_tray(qtbot):
    h = Harness(qtbot, Settings(auto_check_updates=True), check=lambda current: UPDATE)
    assert not h.window.isVisible()
    h.ctl.auto_check_if_due()
    h.wait_idle()
    assert h.window.tray.notified == ["0.2.0"]
    assert not h.asked
    h.ctl.show_pending()
    h.wait_idle()
    assert h.asked == [UPDATE]
    # Ожидающее обновление показывается один раз.
    h.ctl.show_pending()
    assert h.asked == [UPDATE]


def test_offer_waits_until_other_modal_dialog_closes(qtbot):
    # Окно «Обновить сейчас» поверх другого диалога закончилось бы отказом quit_app выйти.
    h = Harness(qtbot, check=lambda current: UPDATE, answer=True)
    other = QDialog(h.window)
    other.setModal(True)
    other.show()
    h.ctl.check_now()
    qtbot.waitUntil(lambda: h.checks == [__version__], timeout=3000)
    qtbot.wait(300)
    assert not h.asked and h.ctl.busy
    other.close()
    qtbot.waitUntil(lambda: h.asked == [UPDATE], timeout=3000)
    h.wait_idle()
    assert h.log == [("launch", INSTALLER), ("quit", None)]


def test_show_pending_without_update_does_nothing(qtbot):
    h = Harness(qtbot)
    h.ctl.show_pending()
    assert not h.asked and not h.ctl.busy


def test_start_auto_schedules_first_check_and_hourly_timer(qtbot, monkeypatch):
    shots = []
    monkeypatch.setattr(update_flow.QTimer, "singleShot",
                        staticmethod(lambda ms, *a: shots.append((ms, a[-1]))))
    h = Harness(qtbot)
    h.ctl.start_auto()
    assert [ms for ms, _ in shots] == [update_flow.FIRST_CHECK_DELAY_MS]
    assert h.ctl._timer.isActive() and h.ctl._timer.interval() == 3_600_000
    # Оба таймера ведут к auto_check_if_due, а он при выключенной галочке ничего не делает.
    shots[0][1]()
    h.ctl._timer.timeout.emit()
    assert h.checks == []


def test_busy_ignores_second_check(qtbot):
    release = threading.Event()
    threads = []

    def check(current):
        threads.append(threading.current_thread())
        release.wait(5)
        return None

    h = Harness(qtbot, check=check)
    h.ctl.check_now()
    qtbot.waitUntil(lambda: len(threads) == 1, timeout=3000)
    assert h.ctl.busy
    h.ctl.check_now()
    h.ctl.show_pending()
    h.settings = Settings(auto_check_updates=True)
    h.ctl.auto_check_if_due()
    assert threads[0] is not threading.main_thread()
    assert threads[0].daemon
    release.set()
    h.wait_idle()
    assert len(threads) == 1
    assert h.messages == [i18n.t("update.up_to_date", version=__version__)]


@pytest.mark.parametrize("manual", [True, False])
def test_check_gets_language_taken_when_check_starts(qtbot, monkeypatch, manual):
    """Язык описания изменений — текущий язык программы. Берётся в потоке GUI в момент
    запуска проверки, а не в фоновом потоке: смена языка в это время его не путает."""
    targets = []

    class DeferredThread:  # поток «запускается» вручную, после смены языка
        def __init__(self, target, name, daemon):
            targets.append(target)

        def start(self):
            pass

    monkeypatch.setattr(update_flow, "threading",
                        SimpleNamespace(Thread=DeferredThread, Event=threading.Event))
    monkeypatch.setattr(i18n, "_current", "de")
    h = Harness(qtbot, Settings(auto_check_updates=True))
    if manual:
        h.ctl.check_now()
    else:
        h.ctl.auto_check_if_due()
    [target] = targets
    monkeypatch.setattr(i18n, "_current", "ja")
    target()
    h.wait_idle()
    assert h.languages == ["de"]


# --- окно «Доступно обновление» ---

def test_update_dialog_texts(qtbot):
    d = UpdateDialog(UPDATE, "0.1.0")
    qtbot.addWidget(d)
    assert d.windowTitle() == "Доступно обновление"
    assert d.message.text() == "Доступна версия 0.2.0 (у вас 0.1.0)."
    [notes] = d.findChildren(QPlainTextEdit)
    assert notes.isReadOnly()
    assert notes.toPlainText() == UPDATE.notes
    buttons = {b.text(): b for b in d.findChildren(QPushButton)}
    assert set(buttons) == {"Обновить сейчас", "Позже"}
    buttons["Обновить сейчас"].click()
    assert d.result() == UpdateDialog.DialogCode.Accepted
    d2 = UpdateDialog(UPDATE, "0.1.0")
    qtbot.addWidget(d2)
    {b.text(): b for b in d2.findChildren(QPushButton)}["Позже"].click()
    assert d2.result() == UpdateDialog.DialogCode.Rejected


def test_launch_installer_switches(monkeypatch):
    calls = []
    monkeypatch.setattr(update_flow.subprocess, "Popen",
                        lambda *a, **kw: calls.append((a, kw)))
    update_flow.launch_installer(INSTALLER)
    [(args, kw)] = calls
    assert args == ([str(INSTALLER), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                     "/UPDATE"],)
    sp = update_flow.subprocess
    flags = sp.DETACHED_PROCESS | sp.CREATE_NEW_PROCESS_GROUP
    env = kw.pop("env")
    assert env["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    assert kw == {"creationflags": flags, "close_fds": True}


def test_update_dialog_later_left_primary_right(qtbot, clean_app):
    # Порядок кнопок программы (как в макете): «Позже» слева, главная справа.
    from torrentclient.ui.theme import ThemeManager

    ThemeManager(clean_app).apply(Settings())
    d = UpdateDialog(UPDATE, "0.1.0")
    qtbot.addWidget(d)
    d.show()
    qtbot.waitExposed(d)
    assert d.update_button.property("primary") is True
    assert not d.later_button.property("primary")
    assert d.later_button.x() < d.update_button.x()
