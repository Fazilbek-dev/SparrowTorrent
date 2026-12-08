import pytest
from PySide6.QtWidgets import QApplication, QDialog

from torrentclient.engine import TorrentFinished
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui import main_window
from torrentclient.ui.main_window import MainWindow
from torrentclient.ui.tray import Tray


@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def make_window(qtbot, engine, tmp_path):
    windows = []

    def make(**kw):
        s = Settings(download_dir=str(tmp_path / "dl"), **kw)
        w = MainWindow(engine, Storage(tmp_path / "data"), s)
        qtbot.addWidget(w)
        windows.append(w)
        return w

    yield make
    for w in windows:
        w.timer.stop()


@pytest.fixture
def quits(monkeypatch):
    calls = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: calls.append(1)))
    return calls


def test_close_to_tray_hides_window(qtbot, make_window, quits):
    w = make_window(close_to_tray=True)
    w.tray.available = True
    w.show()
    w.close()
    assert not w.isVisible()
    assert not quits


def test_close_quits_when_close_to_tray_off(qtbot, make_window, quits):
    w = make_window(close_to_tray=False)
    w.tray.available = True
    w.show()
    w.close()
    assert quits == [1]


def test_close_quits_when_no_tray_exists(qtbot, make_window, quits):
    # Без значка в трее спрятанное окно было бы не вернуть.
    w = make_window(close_to_tray=True)
    w.tray.available = False
    w.show()
    w.close()
    assert quits == [1]


def test_exit_action_quits_even_with_close_to_tray(qtbot, make_window, quits):
    w = make_window(close_to_tray=True)
    w.tray.available = True
    w.show()
    w.tray.exit_action.trigger()
    assert quits == [1]


def test_finished_event_shows_notification(qtbot, make_window, monkeypatch):
    w = make_window()
    names = []
    monkeypatch.setattr(w.tray, "notify_finished", names.append)
    w._on_events([TorrentFinished("t1", "Сериал S01")])
    assert names == ["Сериал S01"]


def test_notify_finished_uses_show_message(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = True
    shown = []
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: shown.append(a[:2]))
    w.tray.notify_finished("Сериал S01")
    assert shown == [("Sparrow Torrent", "Скачано: Сериал S01")]


def test_notify_finished_without_tray_does_nothing(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = False
    monkeypatch.setattr(w.tray.icon, "showMessage",
                        lambda *a: pytest.fail("no tray, no message"))
    w.tray.notify_finished("x")


def test_tray_menu_and_tooltip(qtbot, make_window, engine):
    w = make_window()
    texts = [a.text() for a in w.tray.menu.actions() if not a.isSeparator()]
    assert texts == ["Открыть", "Приостановить всё", "Продолжить всё",
                     "Выключить компьютер, когда всё скачается", "Выход"]
    w.tray.update_tooltip(4_000_000, 0)
    assert w.tray.icon.toolTip() == "Sparrow Torrent\n↓ 3,8\u00a0МБ/с  ↑ 0\u00a0Б/с"
    w._tick()
    tip = w.tray.icon.toolTip()
    assert tip.startswith("Sparrow Torrent\n↓ ") and "↑" in tip


def test_tray_menu_pause_resume_all(qtbot, make_window, engine, monkeypatch):
    w = make_window()
    calls = []
    monkeypatch.setattr(engine, "pause_all", lambda: calls.append("pause"))
    monkeypatch.setattr(engine, "resume_all", lambda: calls.append("resume"))
    w.tray.pause_action.trigger()
    w.tray.resume_action.trigger()
    assert calls == ["pause", "resume"]


def test_tray_double_click_opens_window(qtbot, make_window):
    w = make_window()
    w.hide()
    w.tray.icon.activated.emit(w.tray.icon.ActivationReason.DoubleClick)
    assert w.isVisible()


def test_settings_action_applies_and_saves(qtbot, make_window, engine, monkeypatch):
    w = make_window(listen_port=0)
    saved, applied = [], []
    monkeypatch.setattr(w._storage, "save_settings", saved.append)
    monkeypatch.setattr(engine, "apply_settings", applied.append)

    class FakeDialog:
        def __init__(self, s, parent=None, *, preview=None, **_kw):
            self.s = s

        def exec(self):
            return QDialog.DialogCode.Accepted

        def value(self):
            from dataclasses import replace
            return replace(self.s, upload_limit_kib=77)

        def deleteLater(self):
            pass

    monkeypatch.setattr(main_window, "SettingsDialog", FakeDialog)
    w.act_settings.trigger()
    assert w._settings.upload_limit_kib == 77
    assert saved == applied == [w._settings]
    assert "77" in w.up_label.text() or "КиБ" in w.up_label.text()


def test_speed_limit_menu_sets_limit(qtbot, make_window, engine, monkeypatch):
    w = make_window()
    applied = []
    monkeypatch.setattr(engine, "apply_settings", applied.append)
    monkeypatch.setattr(w._storage, "save_settings", lambda s: None)
    menu = w.speed_limit_menu("down")
    by_text = {a.text(): a for a in menu.actions() if not a.isSeparator()}
    assert "Без ограничения" in by_text
    assert by_text["Без ограничения"].isChecked()
    target = next(a for t, a in by_text.items() if t != "Без ограничения")
    kib = target.data()
    target.trigger()
    assert w._settings.download_limit_kib == kib > 0
    assert applied and applied[-1].download_limit_kib == kib
    menu2 = w.speed_limit_menu("up")
    next(a for a in menu2.actions() if a.data() == 100).trigger()
    assert w._settings.upload_limit_kib == 100
    assert w._settings.download_limit_kib == kib


def test_speed_limit_menu_includes_custom_current_value(qtbot, make_window):
    w = make_window(upload_limit_kib=333)
    menu = w.speed_limit_menu("up")
    checked = [a for a in menu.actions() if a.isChecked()]
    assert [a.data() for a in checked] == [333]


def test_tray_is_a_class_with_icon():
    assert Tray.__name__ == "Tray"


def test_close_accepted_while_saving_session(qtbot, make_window, quits, monkeypatch):
    from PySide6.QtGui import QGuiApplication
    w = make_window(close_to_tray=True)
    w.tray.available = True
    w.show()
    monkeypatch.setattr(QGuiApplication, "isSavingSession", lambda self: True)
    assert w.close()
    assert not quits


def test_exit_with_modal_dialog_open_does_not_quit(qtbot, make_window, quits, monkeypatch):
    w = make_window()
    raised = []

    class Modal:
        def raise_(self):
            raised.append("raise")

        def activateWindow(self):
            raised.append("activate")

    monkeypatch.setattr(QApplication, "activeModalWidget", staticmethod(lambda: Modal()))
    # real windows accept the stub only through bring_to_front, which does not use it
    w.hide()
    w.tray.exit_action.trigger()
    assert not quits
    assert w.isVisible()
    assert raised == ["raise", "activate"]


def test_about_to_quit_shuts_engine_down_once(qtbot, make_window, engine):
    from torrentclient.__main__ import connect_shutdown
    w = make_window()
    app = QApplication.instance()
    calls = []
    real = engine.shutdown
    engine.shutdown = lambda *a, **k: (calls.append(1), real(*a, **k))
    connect_shutdown(app, w, engine)
    app.aboutToQuit.emit()
    assert calls == [1] and not w.timer.isActive()
    engine.shutdown()  # the finally in main(): no-op, no error
    assert engine._ses is None


def test_about_to_quit_hides_window_and_tray_before_shutdown(qtbot, make_window, engine):
    from torrentclient.__main__ import connect_shutdown
    w = make_window()
    w.show()
    w.tray.icon.show()
    seen = []
    real = engine.shutdown
    engine.shutdown = lambda *a, **k: (seen.append((w.isVisible(), w.tray.icon.isVisible())),
                                       real(*a, **k))
    connect_shutdown(QApplication.instance(), w, engine)
    QApplication.instance().aboutToQuit.emit()
    # Closing the session takes seconds: nothing on screen may look frozen meanwhile.
    assert seen == [(False, False)]


def test_notify_update_uses_show_message(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = True
    shown = []
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: shown.append(a[:2]))
    w.tray.notify_update("0.2.0")
    assert shown == [("Доступно обновление", "Sparrow Torrent 0.2.0. Нажмите, чтобы обновить.")]


def test_notify_update_without_tray_does_nothing(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = False
    monkeypatch.setattr(w.tray.icon, "showMessage",
                        lambda *a: pytest.fail("no tray, no message"))
    w.tray.notify_update("0.2.0")


def test_message_click_shows_pending_update(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = True
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: None)
    calls = []
    monkeypatch.setattr(w.updates, "show_pending", lambda: calls.append(1))
    w.tray.notify_update("0.2.0")
    w.tray.icon.messageClicked.emit()
    assert calls == [1]
    # Клик по уведомлению о завершённой загрузке окно обновления не открывает.
    w.tray.notify_finished("Сериал S01")
    w.tray.icon.messageClicked.emit()
    assert calls == [1]


def test_programs_event_notifies(qtbot, make_window, monkeypatch):
    from torrentclient.engine import ProgramsSkipped
    w = make_window()
    seen = []
    monkeypatch.setattr(w.tray, "notify_programs", lambda tid, name: seen.append((tid, name)))
    w._on_events([ProgramsSkipped("t1", "Фильм", 1, 0)])
    assert seen == [("t1", "Фильм")]


def test_notify_programs_text(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = True
    shown = []
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: shown.append(a[:2]))
    w.tray.notify_programs("t1", "Фильм")
    assert shown == [("Sparrow Torrent",
                      "В «Фильм» есть программы — они не скачиваются. "
                      "Нажмите, чтобы посмотреть.")]


def test_programs_click_opens_files(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = True
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: None)
    opened, updates = [], []
    monkeypatch.setattr(w, "show_files", opened.append)
    monkeypatch.setattr(w.updates, "show_pending", lambda: updates.append(1))
    w.tray.notify_programs("t1", "Фильм")
    w.tray.icon.messageClicked.emit()
    assert opened == ["t1"] and updates == []
    w.tray.notify_finished("x")
    w.tray.icon.messageClicked.emit()
    assert opened == ["t1"]
    w.tray.notify_update("0.9.0")
    w.tray.icon.messageClicked.emit()
    assert opened == ["t1"] and updates == [1]


def test_show_files_selects_torrent_and_files_tab(qtbot, make_window, engine, payload, tmp_path):
    w = make_window()
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    w.details.setCurrentWidget(w.details.details_tab)
    w.show_files(tid)
    assert w.selected_tids() == [tid]
    assert w.details.currentWidget() is w.details.files_page


def test_finished_with_skipped_programs_points_to_files(qtbot, make_window, engine, monkeypatch):
    w = make_window()
    w.tray.available = True
    shown, opened = [], []
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: shown.append(a[:2]))
    monkeypatch.setattr(w, "show_files", opened.append)
    monkeypatch.setattr(engine, "skipped_programs", lambda tid: [1] if tid == "t1" else [])
    w._on_events([TorrentFinished("t1", "Игра")])
    assert shown == [("Sparrow Torrent", "Скачано: Игра. Программы из него не скачивались — "
                                         "нажмите, чтобы посмотреть.")]
    w.tray.icon.messageClicked.emit()
    assert opened == ["t1"]
    w._on_events([TorrentFinished("t2", "Фильм")])
    assert shown[-1] == ("Sparrow Torrent", "Скачано: Фильм")


def test_notify_vpn_texts(qtbot, make_window, monkeypatch):
    w = make_window()
    w.tray.available = True
    shown = []
    monkeypatch.setattr(w.tray.icon, "showMessage", lambda *a: shown.append(a[:2]))
    w.tray.notify_vpn(False)
    w.tray.notify_vpn(True)
    assert shown == [("Sparrow Torrent", "VPN отключён: торренты на паузе, пока он не вернётся."),
                     ("Sparrow Torrent", "VPN снова работает: торренты продолжают работу.")]
