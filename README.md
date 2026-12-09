**English** · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

A simple BitTorrent client for Windows 10/11 (x64), built with Python, libtorrent and PySide6. The app speaks 11 languages. It doesn't need administrator rights and writes only to `%APPDATA%\SparrowTorrent\` and `HKCU`.

Author: Fazilbek (Fazilbek-dev).

**About the name.** Before version 0.4.0 the app was called “Vorobey” (Russian for “sparrow”), and before 0.4.1 its file was `TorrentClient.exe` and its folders were `TorrentClient`. When you update, the app moves to the new folder by itself, and your downloads and settings are kept. Only the installer is still named `TorrentClient-Setup-<version>.exe`: older versions find the update by that name.

What changed in each version: [CHANGELOG](docs/changelog/CHANGELOG.en.md).

## Installing

1. Download `TorrentClient-Setup-<version>.exe` from the [Releases](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) page and run it.
2. If Windows says “Windows protected your PC”, click “More info”, then “Run anyway”. This happens because the installer has no digital signature.
3. The app is installed into `%LOCALAPPDATA%\Programs\Sparrow Torrent`. In the wizard you can keep the “Open .torrent files and magnet links with this app” box checked and add a desktop shortcut.

The installer speaks the language of Windows: English, Russian, Spanish, Brazilian Portuguese, French, German, Turkish, Ukrainian or Japanese. On other Windows languages it is in English.

**Uninstalling.** Windows Settings → “Apps” → “Sparrow Torrent” → “Uninstall”. If the app is running, you'll be asked to close it. The uninstaller asks whether to delete the settings and the list of downloads. Downloaded files are never deleted, whatever you answer.

## Updating

- In the app: gear button → “Check for updates…”. If there is a new version, the app shows a window with what's new. “Update now” downloads the installer, checks the release signature and the installer's checksum, quietly installs the new version and starts the app again. Downloads and settings are kept.
- To check automatically, turn on “Check for updates automatically” in “Settings → General”. It is off by default. When it's on, the first check runs a minute after the app starts, then once a day.
- The app contacts GitHub (`github.com` and `*.githubusercontent.com`, where downloads are redirected; the GitHub API is not used) only when you press that button or when the checkbox is on. Before asking you, it downloads only the manifest, the signature and the list of changes from the release files (a few KB). The installer is not downloaded or installed without your consent.
- “What's new” is shown in the app's language (from 0.4.0 on; version 0.3.x shows it in Russian).
- Version 0.1.0 can't update itself: once, run the new installer over the old version by hand (if the app is running, the installer offers to close it). After that, updates come from the app.
- The first time you install, Windows may show “Windows protected your PC” (SmartScreen) because the installer isn't signed with a publisher certificate. Click “More info”, then “Run anyway”. Updates from the app are checked with a separate release signature; a file the app downloaded itself isn't marked by Windows as “from the internet”, so this window usually doesn't appear when updating.

## Language

Gear button → “Settings…” → “Appearance” → “Language”. There are 11 languages, each written in its own language, and “Same as Windows”: the app takes the language of Windows, or English if it doesn't have that one. The new language applies after “Save”, without a restart.

A new install starts with “Same as Windows”. If you updated from 0.3.x, the app stays in Russian until you choose another language.

Numbers, sizes and time follow the language: “0.12×” in English, “0,12×” in German, “Mo/s” in French, “10分23秒” in Chinese and Japanese.

## How to use

**States.** Each torrent card says in plain words what is happening: downloading, sharing with others, queued, paused, checking, error. If a torrent has stopped, the card says why and what to do.

**Speed and time.** Speed is shown in MB/s (bytes) and, next to it, roughly in Mbit/s (bits): internet providers usually count in bits. Time left includes seconds.

**Torrent priority.** Priority doesn't make anything faster; it decides which torrents download now. A torrent with “High” priority takes a download slot right away. The lowest of the downloading torrents moves to “Queued” and shows “Will continue after ‘…’”. Paused torrents are not affected.

**File priority.** On the “Files” tab every file has “High”, “Normal”, “Low” or “Don't download”. An unchecked box means “Don't download”.

**Share with friends.** “Share…” on the toolbar: choose a file or a folder and copy the link for a friend. The torrent is never announced anywhere, so only someone with the link can get the files (open it in Sparrow Torrent). Your computer must be reachable: the router port is opened by UPnP. If your address changes, copy the link again from the torrent menu. Removing your own share doesn't delete the files.

**Sleep and shutdown.** While something is downloading, the computer doesn't fall asleep (you can turn this off in “General”). “Shut down the computer when everything is downloaded” is in the gear menu and the tray, with a 60-second countdown and “Cancel”.

**Categories.** Movies, music, programs and books each download into their own folder. The app suggests a category in the add window from the torrent's contents; you can change it there or in the torrent menu (downloaded files move). Categories are listed on the left; your own categories and folders are in “Settings → Categories”.

**Folder for unfinished downloads.** “Settings → Categories → While downloading, keep files in a folder”: unfinished files stay apart, finished ones move to the category folder.

**Watched folder.** “Add .torrent files from a folder”: put a .torrent in the chosen folder and it's added by itself; the file is renamed to “.torrent.added”.

**Add by link.** The “By link” button takes a magnet link or a .torrent file address (http:// or https://); you can also drag a link from the browser. The file is downloaded the same way torrents go (with “Hide my address” — through the proxy or only through the VPN). For sites that need you to sign in, download the .torrent in your browser.

**Bringing torrents from qBittorrent and uTorrent.** Gear menu → “Bring in from another program…” (at the first start the app offers this by itself, once). Close the old program and tick the torrents — they come over with their folders, pause, file choices and categories; the files stay where they are. From qBittorrent without a recheck, from uTorrent after the files are checked. Nothing changes in the old program.

**Quiet mode.** The turtle at the bottom of the window turns on quiet speed limits (by default 1 MB/s download, 205 KB/s upload) so torrents don't get in the way when you need the internet. In “Settings → Speed” you can set your own limits and a schedule by time and days of the week.

**Share until.** “Settings → General”: no limit, until I've shared as much, 24 hours or 7 days, and then pause (“Sharing finished”) or remove from the list (the files stay). A torrent can have its own value in its menu.

**Watch while downloading.** In the torrent menu or by right-clicking a video file on the “Files” tab. The file downloads in order; when its start is ready, the “Watch” button opens it in your player. If downloading is slower than playback, the player will wait.

**Hide my address.** “Settings → Advanced”: “Don't hide” (the default), “Through VPN” (torrents work only through the chosen connection; if it drops they pause, when it's back they continue) or “Through a SOCKS5 proxy” (the password is stored encrypted by Windows, there's a “Check” button). If the proxy doesn't pass UDP, torrents without trackers won't find peers: for full speed use a VPN or “Don't hide”.

**Programs in torrents.** Programs (`.exe`, `.msi`, `.bat`, `.lnk` shortcuts and so on) inside a torrent aren't downloaded by default: a bar with a “Download them too” button appears above the file list. Files that pose as something else (for example, `movie.mp4.exe`) are shown in red, and you can only tick them by hand. Every downloaded file gets the “from the internet” mark, as from a browser, so Windows asks before running a program.

**Uploaded: 0.12× the downloaded amount.** This is how much you have given to others compared to what you downloaded: 0.12× means you uploaded 12% of the downloaded amount. It only matters on private trackers that require you to keep this number high enough. On public torrents it doesn't affect anything.

**Separate folder.** By default every torrent goes into its own folder inside the chosen one, even if it has a single file. To turn this off, uncheck “Put in a separate folder” in the add window (the choice is remembered) or “Put each torrent in its own folder” in “Settings → General”.

**Free space** is shown in the add window and in the status bar.

**Folder error.** On an error card, the “Choose another folder” button doesn't move anything: the torrent starts looking in the new folder and checks the files again.

**Appearance.** Gear button → “Settings…” → “Appearance”: the “Dark”, “Light” or “Same as Windows” theme, five accent colors, “Normal” or “Large” text, and the language. The window remembers its size, position and monitor. The gear menu also has “Check for updates…”, “About” and “Exit”.

**Deleting files.** When you remove a torrent, you can also delete its downloaded files: they go to the Recycle Bin. If the drive has no Recycle Bin, the app asks again, and the button says “Delete permanently”.

## Moving downloads from another client

From qBittorrent, uTorrent and BitTorrent it's easiest to bring everything over at once: gear menu → “Bring in from another program…”. From other programs, by hand:

1. Add the same `.torrent` file or magnet link to Sparrow Torrent.
2. In the add window, choose the folder where the downloaded files already are.
3. The app checks those files by itself (the “Checking” state) and downloads only what's missing. For a magnet link, the check starts once the torrent info has arrived.

“Check files” in the torrent menu is only needed if you put the files in the folder after adding the torrent.

## How to make sure the app doesn't use the network more than it should

- The test `tests/test_no_network.py` checks that the code has no forbidden network imports (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` and others). The exceptions are `torrentclient/updater.py`: it may use `urllib`, `ssl` and `http`, and the test checks that all addresses in it lead only to `https://github.com/Fazilbek-dev/SparrowTorrent/`; and `torrentclient/link_fetch.py`: it downloads a .torrent only from a link you pasted or dragged in yourself (“By link”), the same way torrents go.
- In “Through a SOCKS5 proxy” mode the app connects to the proxy you entered to check it (`torrentclient/proxy_check.py` and `torrentclient/link_fetch.py` are the only modules the test allows to use `socket`).
- The `libtorrent` module is imported only in `torrentclient/engine.py`.
- In Windows “Resource Monitor”, on the “Network” tab, you should see only connections to peers, trackers, DHT and your router. The update check shows up there only after you press “Check for updates…” or with automatic checking on, and only to GitHub. There are no statistics.

## Fixing a translation

All texts of one language live in one file, `torrentclient/i18n/<code>.py`. The English texts are in [torrentclient/i18n/en.py](torrentclient/i18n/en.py).

1. Find the text in `TEXTS` (forms that depend on a number are in `PLURALS`) and change it. Keep `{name}`-style placeholders and `{{ }}` as they are.
2. Run the tests: `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. They catch a missing key, a broken placeholder or technical jargon on the main screen.

If you don't want to touch code, open an issue on [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) with the current text, where you saw it, and your fix.

## Development

You need Python 3.13: libtorrent has no builds for 3.14.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Run from source:

```powershell
.venv\Scripts\python -m torrentclient
```

Tests:

```powershell
.venv\Scripts\python -m pytest -q
```

Tests run without windows: `tests/conftest.py` sets `QT_QPA_PLATFORM=offscreen` by default. To get readable text on screenshots in this mode, set `QT_QPA_FONTDIR=C:/Windows/Fonts`. `tools/demo.py` takes screenshots of the windows.

### Code layout

- `torrentclient/i18n/`: translations. `__init__.py` keeps the current language and the lookup functions `t()` (text by key) and `tp()` (form by number); a key missing in a language falls back to English, then Russian. Each `<code>.py` is one language: `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (decimal separator, units, time) and `FORBIDDEN` (jargon that must not appear on the main screen). `plurals.py` has the shared plural rules. The order of `LANGUAGES` is the order of the list in the settings.
- `torrentclient/ui/`: the interface. `theme.py` (themes, accent colors, text size), `icons.py` and `icons/` (line icons recolored for the theme), `wording.py` (state and hint texts in plain words), `formatting.py` (sizes, speed and time in the current language), `qt_translations.py` (standard Qt buttons in the current language), `torrent_list.py` (model, filter and card drawing), `sidebar.py` (filters on the left), `status_bar.py`, `window_geometry.py` (size, position and monitor), `torrent_actions.py` (torrent menu actions), `widgets.py` (shared widgets).
- Outside the interface: `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (free space), `torrentclient/updater.py` (updates). Tools: `tools/make_icon.py` (icon), `tools/version_info.py` (exe properties), `tools/release.py` (release signature and notes).

### Adding a language

1. Copy `torrentclient/i18n/en.py` to `torrentclient/i18n/<code>.py` and translate it: `NAME` (the language's name in itself), `TEXTS`, `PLURALS` with as many forms as the language needs, `plural_index`, `NUMBERS` and `FORBIDDEN`.
2. Add the code to `LANGUAGES` in `torrentclient/i18n/__init__.py`. If Windows reports the language with an unusual tag, check `resolve_system()` there.
3. Tests: add the language to `tests/numbers_table.py` (`SPEC`, `PERCENT`, `ETA`) and to `NAMES`, `PLURAL_RULES` and, for a Latin-script language, `LATIN_SCRIPT` in `tests/test_i18n_catalogs.py`. For a script without spaces between words, add it to `SUBSTRING_LANGUAGES` in `torrentclient/ui/wording.py`.
4. If Inno Setup ships a messages file for the language (`compiler:Languages\<Name>.isl`), add it to `[Languages]` and `[CustomMessages]` in `installer/TorrentClient.iss` and to `INSTALLER_LANGUAGES` in `tests/test_build_files.py`. Otherwise the installer is in English for this language.
5. Write `docs/changelog/CHANGELOG.<code>.md` with a section for the current version and `README.<code>.md`, and add the language to the language bar of every README (and to `README_BAR` in `tests/test_build_files.py`).
6. Run the whole test suite. `build.ps1` bundles every catalog by itself. Standard Qt buttons are translated if PySide6 has `qtbase_<code>.qm`; otherwise they stay in English.

### Building

```powershell
powershell -File build.ps1
```

The script builds the app folder `dist\SparrowTorrent` with PyInstaller (`--onedir` mode), then the installer `dist\TorrentClient-Setup-<version>.exe` with Inno Setup. The version comes from `torrentclient/__init__.py`.

Only the app folder, without the installer:

```powershell
powershell -File build.ps1 -NoInstaller
```

The installer needs Inno Setup 6 (only for building; users don't need it). Install it one of these ways:

- `choco install innosetup` from PowerShell run as administrator;
- the official installer from jrsoftware.org, “Install for me only”.

`build.ps1` looks for `ISCC.exe` in `PATH`, in `%LOCALAPPDATA%\Programs\Inno Setup 6`, in `C:\Program Files (x86)\Inno Setup 6` and in `C:\Program Files\Inno Setup 6`.

The icon `torrentclient/ui/icon.ico` is built from `docs/superpowers/specs/assets/vorobey/icon-source.png` with `.venv\Scripts\python.exe -m tools.make_icon` (sizes 16, 20, 24, 32, 40, 48, 64, 256). `build.ps1` takes the properties of `SparrowTorrent.exe` (description and product “Sparrow Torrent”) from `tools/version_info.py`.

### Releasing a new version

1. Raise `__version__` in `torrentclient/__init__.py`.
2. Add a `## <version>` section with the changes to `CHANGELOG.md` (Russian) and the same section to every translation `docs/changelog/CHANGELOG.<code>.md` (all languages of the app).
3. Commit everything: the working folder must be clean.
4. Push the commit to GitHub: `git push`.
5. Run:

```powershell
powershell -File build.ps1 -Release
```

The GitHub repository must be public: for a private one the app gets a 404 and tells everyone “You have the latest version”. The script refuses to run if the repository isn't public, if git has uncommitted changes, if the current commit isn't pushed to GitHub, if `gh` isn't signed in, if release `v<version>` already exists on GitHub, or if `CHANGELOG.md` or one of the translations `docs/changelog/CHANGELOG.<code>.md` has no section for the version. Then it builds the installer, signs the manifest `dist\update.json` (and `dist\update.json.sig`), writes the change notes `dist\release-notes.md` (Russian, for 0.3.x) and `dist\release-notes.<code>.md` in every language (the app shows the file of its language), the release page text `dist\release-body.md` (English and Russian in full, the other languages in collapsed blocks), and asks whether to publish the release (y/n). Only after `y` does it call `gh release create`. You need the GitHub CLI installed and signed in (`gh auth login`) and the release key.

The first time, create the key with `.venv\Scripts\python -m tools.release keygen`; its public part goes into `torrentclient/update_key.py`.

**Back up `%USERPROFILE%\.torrentclient-release\release.key`.** Without this file you can't release an update: installed apps accept only updates signed with this key. Never commit this file or give it to anyone.
