# Сборка Sparrow Torrent (внутреннее имя TorrentClient): папка программы (PyInstaller) и установщик (Inno Setup).
# Запуск из корня репозитория: powershell -File build.ps1
# Ключ -NoInstaller собирает только папку dist\TorrentClient.
# Ключ -Release после сборки подписывает манифест и (после вашего «y») публикует выпуск на GitHub.
param([switch]$NoInstaller, [switch]$Release)

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$python = '.venv\Scripts\python.exe'

# --- Проверки перед выпуском (до сборки) ---
if ($Release) {
    if ($NoInstaller) { throw 'Ключи -Release и -NoInstaller несовместимы: для выпуска нужен установщик.' }
    if (-not (Test-Path $python)) { throw 'Не найден .venv\Scripts\python.exe. Создайте окружение (см. README.ru.md, раздел «Для разработки»).' }
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'Не найден gh (GitHub CLI). Установите его и выполните gh auth login.' }

    $dirty = git status --porcelain
    if ($LASTEXITCODE -ne 0) { throw "git status завершился с ошибкой (код $LASTEXITCODE)." }
    if ($dirty) { throw 'В рабочей папке есть незакоммиченные изменения. Закоммитьте их и повторите выпуск.' }

    $headSha = (git rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось определить текущий коммит (git rev-parse HEAD).' }
    $ErrorActionPreference = 'Continue'  # git пишет в stderr, если нет удалённой ветки
    $upstreamSha = (git rev-parse '@{u}' 2>$null)
    $upstreamCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($upstreamCode -ne 0 -or -not $upstreamSha) { throw 'У текущей ветки нет удалённой ветки. Сначала отправьте коммит на GitHub (git push -u origin <ветка>).' }
    if ($headSha -ne $upstreamSha.Trim()) { throw 'Сначала отправьте коммит на GitHub (git push): текущий коммит не совпадает с удалённым.' }

    $relMatch = Select-String -Path 'torrentclient\__init__.py' -Pattern '__version__\s*=\s*"([^"]+)"'
    if (-not $relMatch) { throw 'Не удалось прочитать __version__ из torrentclient\__init__.py.' }
    $relVersion = $relMatch.Matches[0].Groups[1].Value

    $ErrorActionPreference = 'Continue'  # gh пишет в stderr, если выпуска нет
    gh auth status *> $null
    $authorized = ($LASTEXITCODE -eq 0)
    gh release view "v$relVersion" *> $null
    $exists = ($LASTEXITCODE -eq 0)
    $visibility = (gh repo view --json visibility -q .visibility)
    $visCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if (-not $authorized) { throw 'gh не авторизован или нет сети. Выполните gh auth login и повторите выпуск.' }
    if ($visCode -ne 0 -or "$visibility".Trim() -ne 'PUBLIC') { throw 'Репозиторий на GitHub не публичный (или не удалось это узнать). Закрытый репозиторий отвечает 404, и программа решит, что обновлений нет. Сделайте репозиторий публичным и повторите выпуск.' }
    if ($exists) { throw "Выпуск v$relVersion уже существует на GitHub. Поднимите версию в torrentclient\__init__.py." }

    $changelogText = Get-Content -Raw -Encoding UTF8 'CHANGELOG.md'
    if ($changelogText -notmatch "(?m)^## $([regex]::Escape($relVersion))\s*$") {
        throw "В CHANGELOG.md нет раздела «## $relVersion». Допишите его и закоммитьте."
    }
    # Описание изменений нужно на всех языках программы (docs\changelog\CHANGELOG.<код>.md):
    # каких языков не хватает, tools.release пишет выше.
    & $python -m tools.release notes --version $relVersion --check
    if ($LASTEXITCODE -ne 0) { throw "Раздела «## $relVersion» нет в журнале изменений на некоторых языках (список выше). Допишите разделы и закоммитьте." }
}

# --- Программа ---
$pyinstaller = '.venv\Scripts\pyinstaller.exe'
if (-not (Test-Path $pyinstaller)) {
    throw 'PyInstaller не найден в .venv. Создайте окружение и поставьте зависимости (см. README.ru.md, раздел «Для разработки»).'
}

# Свойства exe (описание и продукт «Sparrow Torrent», версия) — из torrentclient\__init__.py.
& $python -m tools.version_info
if ($LASTEXITCODE -ne 0) { throw "Не удалось записать build\version_info.txt (код $LASTEXITCODE)." }

# Словари языков программа загружает через importlib, сам PyInstaller их не находит: каждый
# модуль torrentclient\i18n\*.py передаём через --hidden-import. (--collect-submodules здесь
# не срабатывает: пакет не установлен в .venv, и PyInstaller молча собирает пустой список.)
$catalogs = Get-ChildItem 'torrentclient\i18n\*.py' |
    Where-Object { $_.BaseName -ne '__init__' } |
    ForEach-Object { 'torrentclient.i18n.' + $_.BaseName }
$hiddenImports = $catalogs | ForEach-Object { '--hidden-import'; $_ }
# Для каждого языка из i18n.LANGUAGES нужен свой словарь: пустой или неполный список не проходит.
$codes = & $python -c "from torrentclient.i18n import LANGUAGES; print(' '.join(LANGUAGES))"
if ($LASTEXITCODE -ne 0 -or -not "$codes".Trim()) { throw 'Не удалось прочитать список языков (torrentclient.i18n.LANGUAGES).' }
foreach ($code in "$codes".Trim().Split(' ')) {
    if ($catalogs -notcontains "torrentclient.i18n.$code") { throw "Нет словаря языка $code (torrentclient\i18n\$code.py)." }
}

& $pyinstaller --noconfirm --onedir --windowed --name TorrentClient `
    --icon torrentclient\ui\icon.ico `
    --version-file build\version_info.txt `
    --collect-binaries libtorrent `
    $hiddenImports `
    --add-data 'torrentclient\ui\icon.ico;torrentclient\ui' `
    --add-data 'torrentclient\ui\icons;torrentclient\ui\icons' `
    torrentclient\__main__.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller завершился с ошибкой (код $LASTEXITCODE)." }

$exe = 'dist\TorrentClient\TorrentClient.exe'
if (-not (Test-Path $exe)) { throw "Сборка не создала $exe." }

# Без словарей собранная программа падает на первом тексте, а без qtbase_*.qm стандартные
# кнопки и меню полей ввода остаются по-английски. Проверяем, что всё попало в сборку.
$pyz = Get-Content -Raw -Encoding UTF8 'build\TorrentClient\PYZ-00.toc'
foreach ($module in $catalogs) {
    if (-not $pyz.Contains("'$module'")) { throw "В сборку не попал модуль $module (словарь языка)." }
}
if (-not (Test-Path 'dist\TorrentClient\_internal\PySide6\translations\qtbase_ru.qm')) {
    throw 'В сборку не попали переводы Qt (PySide6\translations\qtbase_*.qm).'
}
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

# --- Выпуск ---
if (-not $Release) { return }

$setup = "dist\TorrentClient-Setup-$version.exe"
if (-not (Test-Path $setup)) { throw "Не найден $setup." }

& $python -m tools.release manifest --setup $setup --version $version --out dist
if ($LASTEXITCODE -ne 0) { throw "Не удалось создать манифест обновления (код $LASTEXITCODE)." }

# Описание изменений на всех языках: release-notes.md (русский, его читают 0.3.x),
# release-notes.<код>.md (программа берёт файл своего языка) и release-body.md (страница выпуска).
& $python -m tools.release notes --version $version --root . --out-dir dist
if ($LASTEXITCODE -ne 0) { throw "Не удалось получить описание изменений (код $LASTEXITCODE)." }
$notesCount = @(Resolve-Path 'dist\release-notes.*.md').Count
if ($notesCount -ne "$codes".Trim().Split(' ').Count) { throw "В dist лишние или не все файлы release-notes.<код>.md ($notesCount). Удалите лишние и повторите выпуск." }
Write-Host "Описание изменений: dist\release-notes*.md, страница выпуска: dist\release-body.md"

$answer = Read-Host "Опубликовать выпуск v$version на GitHub? (y/n)"
if ($answer -ne 'y') {
    Write-Host 'Публикация отменена. Файлы выпуска остались в папке dist.'
    return
}

# PowerShell не раскрывает * для внешних программ: файлы языков перечисляет Resolve-Path.
gh release create "v$version" --target $headSha $setup dist\update.json dist\update.json.sig dist\release-notes.md (Resolve-Path 'dist\release-notes.*.md' -Relative) --title "Sparrow Torrent $version" --notes-file dist\release-body.md
if ($LASTEXITCODE -ne 0) { throw "gh release create завершился с ошибкой (код $LASTEXITCODE)." }
Write-Host "Выпуск v$version опубликован."
