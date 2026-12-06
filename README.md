# TorrentClient

Простой BitTorrent-клиент для Windows 10/11 (x64) на Python, libtorrent и PySide6. Интерфейс на русском. Права администратора не нужны. Программа пишет только в `%APPDATA%\TorrentClient\` и в `HKCU`.

## Установка

1. Запустите `TorrentClient-Setup-<версия>.exe`.
2. Если появится «Система Windows защитила ваш компьютер», нажмите «Подробнее», затем «Выполнить в любом случае». Так бывает, потому что установщик не подписан цифровой подписью.
3. Программа ставится в `%LOCALAPPDATA%\Programs\TorrentClient`. В мастере можно оставить флажок «Открывать .torrent и magnet-ссылки этой программой» и добавить ярлык на рабочий стол.

**Обновление.** Запустите новый установщик поверх старой версии. Если программа работает, установщик предложит её закрыть. Загрузки и настройки сохраняются.

**Удаление.** «Параметры» → «Приложения» → TorrentClient → «Удалить». Установщик спросит, удалять ли настройки и список загрузок. Скачанные файлы не удаляются ни при каком ответе.

## Перенос загрузок из другого клиента

1. Добавьте тот же `.torrent` файл или magnet-ссылку в TorrentClient.
2. В диалоге добавления укажите папку, где уже лежат скачанные файлы.
3. Выберите в меню торрента «Проверить файлы». Программа сверит данные и продолжит с того места, где остановился прежний клиент.

## Как убедиться, что программа не ходит в сеть сверх нужного

- Тест `tests/test_no_network.py` проверяет, что в коде нет запрещённых сетевых импортов (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` и других).
- Модуль `libtorrent` импортируется только в `torrentclient/engine.py`.
- В «Мониторе ресурсов» Windows на вкладке «Сеть» должны быть видны только соединения с пирами, трекерами, DHT и роутером. Ни проверок обновлений, ни статистики нет.

## Для разработки

Нужен Python 3.13: под 3.14 у libtorrent нет сборок.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Запуск из исходников:

```powershell
.venv\Scripts\python -m torrentclient
```

Тесты:

```powershell
.venv\Scripts\python -m pytest -v
```

### Сборка

```powershell
powershell -File build.ps1
```

Скрипт собирает папку программы `dist\TorrentClient` через PyInstaller (режим `--onedir`), затем собирает установщик `dist\TorrentClient-Setup-<версия>.exe` через Inno Setup. Версия берётся из `torrentclient/__init__.py`.

Только папка программы, без установщика:

```powershell
powershell -File build.ps1 -NoInstaller
```

Для установщика нужен Inno Setup 6 (только для сборки, пользователям он не нужен). Поставьте его одним из способов:

- `choco install innosetup` из PowerShell, запущенного от администратора;
- официальный установщик с jrsoftware.org, вариант «Install for me only».

`build.ps1` ищет `ISCC.exe` в `PATH`, в `%LOCALAPPDATA%\Programs\Inno Setup 6`, в `C:\Program Files (x86)\Inno Setup 6` и в `C:\Program Files\Inno Setup 6`.

Значок `torrentclient/ui/icon.ico` получен из `torrentclient/ui/icon.svg` (размеры 16, 24, 32, 48, 64, 256).
