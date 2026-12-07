"""Стандартные надписи Qt на языке интерфейса: кнопки «ОК» / «Отмена» в окнах сообщений, меню
полей ввода («Копировать», «Вставить»). Переводы — файлы `qtbase_<язык>.qm` из PySide6."""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QLibraryInfo, QLocale, QTranslator

from torrentclient import i18n

# Переводчик, который сейчас стоит у приложения (по одному на приложение).
_installed: dict[int, QTranslator] = {}


def has_qt_translations(app: QCoreApplication) -> bool:
    """Стоит ли у приложения переводчик Qt, поставленный `install_qt_translations`."""
    return id(app) in _installed


def remove_qt_translations(app: QCoreApplication) -> None:
    """Снимает поставленный переводчик: надписи Qt — снова английские (как в самом Qt)."""
    translator = _installed.pop(id(app), None)
    if translator is not None:
        app.removeTranslator(translator)
        translator.deleteLater()


def install_qt_translations(app: QCoreApplication, code: str | None = None
                            ) -> QTranslator | None:
    """Ставит переводы Qt для языка `code` (по умолчанию — текущего), сняв прежние. Нет файла
    (например, узбекского) — надписи остаются английскими, программа работает."""
    remove_qt_translations(app)
    translator = QTranslator(app)
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if translator.load(QLocale(code or i18n.current()), "qtbase", "_", folder):
        app.installTranslator(translator)
        _installed[id(app)] = translator
        return translator
    translator.deleteLater()
    return None
