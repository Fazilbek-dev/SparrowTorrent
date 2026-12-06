"""Точка входа: python -m torrentclient."""

from __future__ import annotations

import logging
import sys
import traceback

from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from torrentclient.app_log import setup_logging
from torrentclient.args import AddRequest, parse_args
from torrentclient.engine import Engine
from torrentclient.single_instance import SingleInstance, server_name
from torrentclient.storage import Storage, default_root
from torrentclient.winshell import (
    launch_command,
    register_associations,
    unregister_associations,
)

log = logging.getLogger("torrentclient")


def run_service_command(argv: list[str], classes_key: str = r"Software\Classes") -> int | None:
    """Служебные команды установщика: окно не открывают, единственный экземпляр не трогают."""
    if "--register-associations" in argv[1:]:
        register_associations(launch_command(), classes_key)
        return 0
    if "--unregister-associations" in argv[1:]:
        unregister_associations(classes_key)
        return 0
    return None


class _PlaceholderWindow(QMainWindow):
    """ВРЕМЕННО (до задачи 8): пустое окно вместо MainWindow."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("TorrentClient")
        self.resize(900, 500)

    def handle_requests(self, reqs: list[AddRequest]) -> None:
        for r in reqs:
            log.info("Запрос на добавление: %s %s", r.kind, r.value)


def _install_excepthook() -> None:
    def hook(exc_type, exc, tb) -> None:
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        log.error("Необработанное исключение:\n%s", text)
        try:
            QMessageBox.critical(
                None, "TorrentClient",
                f"Произошла непредвиденная ошибка:\n{exc}\n\nПодробности записаны в журнал.",
            )
        except Exception:
            pass

    sys.excepthook = hook


def main() -> int:
    code = run_service_command(sys.argv)
    if code is not None:
        return code

    app = QApplication(sys.argv)
    app.setApplicationName("TorrentClient")
    reqs = parse_args(sys.argv)

    single = SingleInstance(server_name())
    if not single.try_become_primary():
        if single.error:
            QMessageBox.critical(None, "TorrentClient", single.error)
            return 1
        if not single.send_to_primary(reqs):
            QMessageBox.critical(
                None, "TorrentClient",
                "TorrentClient уже запущен, но не отвечает. "
                "Закройте его в диспетчере задач и запустите программу снова.",
            )
            return 1
        return 0

    storage = Storage(default_root())
    setup_logging(storage.logs_dir)
    _install_excepthook()
    log.info("Запуск TorrentClient")
    settings = storage.load_settings()
    engine = Engine(storage, settings)
    try:
        window = _PlaceholderWindow()  # TODO(задача 8): MainWindow(engine, storage, settings)
        single.received.connect(window.handle_requests)
        window.show()
        if reqs:
            window.handle_requests(reqs)
        return app.exec()
    finally:
        engine.shutdown()
        single.close()
        log.info("TorrentClient завершён")


if __name__ == "__main__":
    sys.exit(main())
