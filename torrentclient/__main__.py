"""Точка входа: python -m torrentclient."""

from __future__ import annotations

import logging
import sys
import traceback
from collections.abc import Callable

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from torrentclient import APP_NAME, DATA_DIR_NAME, INTERNAL_NAME, __version__, i18n
from torrentclient.app_log import setup_logging
from torrentclient.args import parse_args
from torrentclient.engine import Engine
from torrentclient.i18n import t
from torrentclient.settings import Settings
from torrentclient.single_instance import RUNNING_MUTEX, SingleInstance, server_name
from torrentclient.storage import Storage, default_root, last_migration, peek_settings
from torrentclient.ui.main_window import MainWindow
from torrentclient.ui.qt_translations import install_qt_translations
from torrentclient.ui.theme import ThemeManager
from torrentclient.winshell import (
    launch_command,
    register_associations,
    repair_associations,
    unregister_associations,
)

log = logging.getLogger("torrentclient")


def not_responding() -> str:
    """Вторая копия не достучалась до первой: та ещё загружается или не отвечает."""
    return t("app.not_responding", app=APP_NAME)


def read_settings() -> Settings | None:
    """Настройки до окна — только чтение (`peek_settings`): этот путь проходит и вторая копия
    программы, пока основная, может быть, как раз сохраняет файл. None — прочитать не удалось
    (нет APPDATA, файл занят или повреждён): язык тогда — как в Windows."""
    try:
        return peek_settings(default_root())
    except Exception:  # до окна и журнала: программа работает дальше
        return None


def open_primary_storage() -> Storage:
    """Хранилище основной копии. Только она переносит папку данных 0.4.0 и старше
    (`TorrentClient` → `SparrowTorrent` в `%APPDATA%`): в этот момент в папку больше никто не пишет.
    Вызывается до журнала — он лежит в той же папке."""
    return Storage(default_root(migrate=True))


def report_data_migration() -> None:
    """Запись в журнал о переносе папки данных (после `setup_logging`: выбор папки был до него)."""
    migration = last_migration()
    if migration.moved is not None:
        log.info("Папка данных перенесена из %s в %s", migration.moved, DATA_DIR_NAME)
    if migration.kept is not None:
        log.warning("Есть и папка %s, и прежняя %s: используется новая, прежняя не тронута",
                    DATA_DIR_NAME, migration.kept)
    if migration.error is not None:
        log.warning("Папку данных не удалось перенести, работа идёт из прежней (повтор — при "
                    "следующем запуске): %s", migration.error)


def repair_file_associations(classes_key: str = r"Software\Classes") -> None:
    """С 0.4.1 файл программы — SparrowTorrent.exe: если .torrent и magnet открывались прежним
    TorrentClient.exe, ассоциация переводится на новый файл (только наша, см.
    `repair_associations`). Только у собранной программы: из исходников путь — python."""
    if not getattr(sys, "frozen", False):
        return
    try:
        if repair_associations(launch_command(), classes_key):
            log.info("Ассоциации .torrent и magnet переведены на %s", sys.executable)
    except OSError as e:
        log.warning("Не удалось обновить ассоциации .torrent и magnet: %s", e)


def apply_language(settings: Settings | None) -> str:
    """Язык интерфейса из настроек — до любых окон и сообщений. Настроек нет — язык Windows."""
    if settings is None:
        code = i18n.system_language()
        i18n.set_language(code)
        return code
    return i18n.apply_settings_language(settings)


def load_primary_settings(storage: Storage, app: QApplication) -> Settings:
    """Обычная загрузка настроек в основной копии (после журнала: повреждённый файл
    переименовывается и это записывается) и язык по ним — заново: чтение до окна могло не
    удаться или прочитать другое."""
    settings = storage.load_settings()
    apply_language(settings)
    install_qt_translations(app)
    return settings


def run_service_command(argv: list[str], classes_key: str = r"Software\Classes",
                        load_settings: Callable[[], Settings | None] = read_settings,
                        ) -> int | None:
    """Служебные команды установщика: окно не открывают, единственный экземпляр не трогают.
    Видимое имя типа файла записывается на языке из настроек."""
    if "--register-associations" in argv[1:]:
        try:
            settings = load_settings()
        except Exception:
            settings = None
        apply_language(settings)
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
            QMessageBox.critical(None, APP_NAME, t("app.crash", error=exc))
        except Exception:
            pass

    sys.excepthook = hook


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
    # Язык — до любых окон, в том числе сообщений второй копии программы.
    apply_language(read_settings())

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
            QMessageBox.warning(None, APP_NAME, not_responding())
            return 1
        return 0

    storage = open_primary_storage()
    setup_logging(storage.logs_dir)
    _install_excepthook()
    log.info("Запуск %s %s", APP_NAME, __version__)
    report_data_migration()
    repair_file_associations()
    settings = load_primary_settings(storage, app)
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
        # Один раз: перенести торренты из qBittorrent / uTorrent (0.6.2) — когда окно уже видно.
        QTimer.singleShot(0, window.offer_import)
        # Окно, значок и сессию закрывает обработчик aboutToQuit (connect_shutdown).
        return app.exec()
    finally:
        engine.shutdown()
        single.close()
        log.info("%s завершён", APP_NAME)


if __name__ == "__main__":
    sys.exit(main())
