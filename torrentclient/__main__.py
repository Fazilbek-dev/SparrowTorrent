"""Точка входа: python -m torrentclient."""

from __future__ import annotations

import logging
import sys
import traceback

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtWidgets import QApplication, QMessageBox

from torrentclient import APP_NAME, INTERNAL_NAME, __version__
from torrentclient.app_log import setup_logging
from torrentclient.args import parse_args
from torrentclient.engine import Engine
from torrentclient.single_instance import RUNNING_MUTEX, SingleInstance, server_name
from torrentclient.storage import Storage, default_root
from torrentclient.ui.main_window import MainWindow
from torrentclient.ui.theme import ThemeManager
from torrentclient.winshell import (
    launch_command,
    register_associations,
    unregister_associations,
)

log = logging.getLogger("torrentclient")

NOT_RESPONDING = (f"{APP_NAME} уже запущен, но пока не отвечает — возможно, он ещё "
                  "загружается. Подождите немного и попробуйте снова.")


def run_service_command(argv: list[str], classes_key: str = r"Software\Classes") -> int | None:
    """Служебные команды установщика: окно не открывают, единственный экземпляр не трогают."""
    if "--register-associations" in argv[1:]:
        register_associations(launch_command(), classes_key)
        return 0
    if "--unregister-associations" in argv[1:]:
        unregister_associations(classes_key)
        return 0
    return None


def _install_excepthook() -> None:
    def hook(exc_type, exc, tb) -> None:
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        log.error("Необработанное исключение:\n%s", text)
        try:
            QMessageBox.critical(
                None, APP_NAME,
                f"Произошла непредвиденная ошибка:\n{exc}\n\nПодробности записаны в журнал.",
            )
        except Exception:
            pass

    sys.excepthook = hook


def install_qt_translations(app: QApplication) -> QTranslator | None:
    """Стандартные надписи Qt — по-русски: кнопки «ОК» / «Отмена» в окнах сообщений, меню
    полей ввода («Копировать», «Вставить»). Нет файла переводов — надписи остаются
    английскими, программа работает."""
    translator = QTranslator(app)
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if translator.load(QLocale(QLocale.Language.Russian), "qtbase", "_", folder):
        app.installTranslator(translator)
        return translator
    translator.deleteLater()
    return None


def connect_shutdown(app, window, engine) -> None:
    """Закрытие сессии и по aboutToQuit: при выходе из Windows процесс могут убить, не дав
    main() дойти до finally. Engine.shutdown повторно ничего не делает.

    Окно и значок в трее убираются до закрытия сессии: оно занимает секунды (данные
    возобновления, ответы трекеров), и программа не должна всё это время выглядеть зависшей."""
    def on_quit() -> None:
        window.timer.stop()
        window.hide()
        window.tray.hide()
        engine.shutdown()

    app.aboutToQuit.connect(on_quit)


def main() -> int:
    code = run_service_command(sys.argv)
    if code is not None:
        return code

    app = QApplication(sys.argv)
    app.setApplicationName(INTERNAL_NAME)
    app.setApplicationDisplayName(APP_NAME)
    # Крестик окна сворачивает в трей; выход — через QApplication.quit() (меню трея и окна).
    app.setQuitOnLastWindowClosed(False)
    install_qt_translations(app)
    # Тема применяется, как только известны настройки, — до создания окна.
    theme = ThemeManager(app)
    reqs = parse_args(sys.argv)

    # Основной экземпляр держит RUNNING_MUTEX до выхода: по нему установщик и программа
    # удаления просят закрыть программу (AppMutex в installer\TorrentClient.iss).
    single = SingleInstance(server_name(), RUNNING_MUTEX)
    if not single.try_become_primary():
        if single.error:
            QMessageBox.critical(None, APP_NAME, single.error)
            return 1
        if not single.send_to_primary(reqs):
            QMessageBox.warning(None, APP_NAME, NOT_RESPONDING)
            return 1
        return 0

    storage = Storage(default_root())
    setup_logging(storage.logs_dir)
    _install_excepthook()
    log.info("Запуск %s %s", APP_NAME, __version__)
    settings = storage.load_settings()
    theme.apply(settings)
    engine = Engine(storage, settings)
    try:
        window = MainWindow(engine, storage, settings, theme=theme)
        # Повторный запуск (с аргументами или без) выводит окно на передний план.
        single.received.connect(window.activate_and_handle)
        connect_shutdown(app, window, engine)
        window.show()
        if reqs:
            window.handle_requests(reqs)
        # Окно, значок и сессию закрывает обработчик aboutToQuit (connect_shutdown).
        return app.exec()
    finally:
        engine.shutdown()
        single.close()
        log.info("%s завершён", APP_NAME)


if __name__ == "__main__":
    sys.exit(main())
