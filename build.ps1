# Сборка TorrentClient: папка программы (PyInstaller) и установщик (Inno Setup).
# Запуск из корня репозитория: powershell -File build.ps1
# Ключ -NoInstaller собирает только папку dist\TorrentClient.
param([switch]$NoInstaller)

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# --- Программа ---
$pyinstaller = '.venv\Scripts\pyinstaller.exe'
if (-not (Test-Path $pyinstaller)) {
    throw 'PyInstaller не найден в .venv. Создайте окружение и поставьте зависимости (см. README.md, раздел «Для разработки»).'
}

& $pyinstaller --noconfirm --onedir --windowed --name TorrentClient `
    --icon torrentclient\ui\icon.ico `
    --collect-binaries libtorrent `
    --add-data 'torrentclient\ui\icon.svg;torrentclient\ui' `
    torrentclient\__main__.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller завершился с ошибкой (код $LASTEXITCODE)." }

$exe = 'dist\TorrentClient\TorrentClient.exe'
if (-not (Test-Path $exe)) { throw "Сборка не создала $exe." }
Write-Host "Папка программы готова: dist\TorrentClient"

if ($NoInstaller) { return }

# --- Установщик ---
$iscc = $null
$found = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if ($found) { $iscc = $found.Source }
if (-not $iscc) {
    $candidates = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'),
        'C:\Program Files (x86)\Inno Setup 6\ISCC.exe',
        'C:\Program Files\Inno Setup 6\ISCC.exe'
    )
    $iscc = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $iscc) {
    throw 'Не найден ISCC.exe (Inno Setup 6). Установите Inno Setup 6 (choco install innosetup или установщик с jrsoftware.org) и повторите сборку. Чтобы собрать только папку программы, запустите: powershell -File build.ps1 -NoInstaller'
}

$match = Select-String -Path 'torrentclient\__init__.py' -Pattern '__version__\s*=\s*"([^"]+)"'
if (-not $match) { throw 'Не удалось прочитать __version__ из torrentclient\__init__.py.' }
$version = $match.Matches[0].Groups[1].Value

& $iscc "/DAppVersion=$version" installer\TorrentClient.iss
if ($LASTEXITCODE -ne 0) { throw "ISCC завершился с ошибкой (код $LASTEXITCODE)." }
Write-Host "Установщик готов: dist\TorrentClient-Setup-$version.exe"
