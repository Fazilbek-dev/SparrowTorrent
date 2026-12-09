"""Английский словарь: основа для других переводов и запасной язык (ключа нет в словаре
текущего языка — берётся отсюда).

Устройство — как в `ru.py`. Переведён смысл русских текстов простыми словами, без жаргона на
главном экране: «Sharing with others», а не «Seeding».
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import one_other

NBSP = " "

NAME = "English"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} is already running but isn't responding yet — it may still "
                           "be starting up. Wait a moment and try again."),
    "app.crash": "Something went wrong:\n{error}\n\nThe details have been saved to the log.",
    "app.mutex_failed": "Couldn't create the mutex (code {code})",
    "app.pipe_failed": "Couldn't open the pipe: {error}",
    "app.about": "{app} {version}\n\nAuthor: {author}\nSource code: {url}",

    # Общие кнопки.
    "button.cancel": "Cancel",
    "button.browse": "Browse…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Getting info",
    "state.checking": "Checking",
    "state.downloading": "Downloading",
    "state.seeding": "Done",
    "state.paused": "Paused",
    "state.queued": "Queued",
    "state.error": "Error",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Getting torrent info…",
    "status.checking": "Checking downloaded files…",
    "status.searching": "Looking for people to download from…",
    "status.stalled": "Waiting for people…",
    "status.downloading": "Downloading",
    "status.seeding": "Sharing with others",
    "status.paused": "Paused by you",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Will start sharing when its turn comes",
    "status.queued_after": "Will continue after “{name}”",
    "status.queued": "Will start when others finish",
    "size.of": "{done} of {total}",
    "status.remaining": "{eta} left",

    # Ошибка торрента.
    "error.no_access": "No access to the folder {path}",
    "error.not_found": "Folder not found: {path}",
    "error.disk_full": "The disk is full",
    "error.other": "Error: {error}",

    # Строка размера карточки.
    "size.unknown": "Size not known yet",
    "size.done": "Done · {size}",

    # Торрент потерял папку.
    "relocate.note": ("The files in the old folder can't be reached. Choose a new folder: if "
                      "you moved the files there, they'll be found; otherwise the download "
                      "starts over."),
    "relocate.button": "Choose another folder",
    "relocate.choose": "Choose folder…",

    # Кнопки на карточке торрента.
    "action.pause": "Pause",
    "action.resume": "Resume",
    "action.folder": "Open folder",
    "action.more": "More",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Download first",
    "menu.priority": "Priority",
    "add.category": "Category",
    "category.auto": "Decide automatically",
    "category.none": "No category",
    "sidebar.categories": "Categories",
    "status.moving": "Moving files…",
    "move.failed": "Couldn't move “{name}”: {error}. The torrent stayed where it was.",
    "move.hint.menu": "You can try again from the torrent's menu: “Move to destination folder”.",
    "move.hint.category": "To try again, choose the category once more.",
    "move.reason.exists": "files with the same names are already in the folder",
    "move.reason.disk_full": "the disk is full",
    "move.reason.no_access": "no access to the folder",
    "move.reason.not_found": "the folder wasn't found",
    "menu.category": "Category",
    "menu.move_to_target": "Move to destination folder",
    "settings.section.categories": "Categories",
    "settings.incomplete": "While downloading, keep files in a folder",
    "settings.incomplete_hint": "When done, the app moves them to the category folder",
    "settings.watch": "Add .torrent files from a folder",
    "settings.watch_hint": "A new .torrent in this folder is added automatically",
    "categories.hint": "The app suggests a category from the torrent's contents and puts the files in its folder.",
    "categories.add": "Add category",
    "categories.name": "Name",
    "categories.folder": "Folder",
    "categories.remove": "Remove",
    "category.default.video": "Movies",
    "category.default.audio": "Music",
    "category.default.programs": "Programs",
    "category.default.books": "Books",
    "category.default.other": "Other",
    "share.action": "Share…",
    "share.title": "Share with friends",
    "share.intro": "Choose a file or a folder: the app makes a torrent from it and gives you a link for a friend.",
    "share.pick_file": "Choose a file…",
    "share.pick_folder": "Choose a folder…",
    "share.create": "Create and share",
    "share.preparing": "Getting ready to share… {percent}%",
    "share.copy": "Copy",
    "share.close": "Close",
    "share.failed": "Couldn't make the torrent: {error}",
    "share.hint": "Only someone with this link can get the files. Open it in Sparrow Torrent. While the torrent is in the list and the app is running, your friend can download. If your provider changes your address, copy the link again.",
    "share.no_proxy": "Nobody can connect to you through a proxy: sharing isn't available in “Through a proxy” mode.",
    "share.vpn_hint": "Your friend can connect only if your VPN allows incoming connections.",
    "share.address_unknown": "Your address isn't known yet — wait a minute.",
    "share.home_only": "Your internet address isn't known yet: for now the link works only for friends on your home network.",
    "share.port_open": "Address {address}, port {port} is open on the router.",
    "share.port_closed": "Address {address}. Port {port} couldn't be opened on the router — your friend may not connect. Turn on UPnP on the router or forward port {port}.",
    "share.address": "Address {address}, port {port}.",
    "menu.copy_share_link": "Copy link for a friend",
    "status.link_only": "Shared by link only",
    "menu.watch": "Watch",
    "menu.watch_start": "Watch while downloading",
    "status.stream_preparing": "Getting ready to watch… {percent}",
    "status.stream_ready": "Ready to watch",
    "watch.failed": "Couldn't open the file: {error}",
    "menu.seed_limit": "Share until",
    "seed.title": "Share until",
    "seed.default": "As in settings",
    "seed.none": "No limit",
    "seed.ratio1": "Until I've shared as much",
    "seed.24h": "24 hours",
    "seed.7d": "7 days",
    "seed.after": "Then:",
    "seed.after_pause": "pause",
    "seed.after_remove": "remove from the list (files stay)",
    "status.seed_done": "Sharing finished",
    "menu.copy_magnet": "Copy magnet link",
    "menu.recheck": "Check files",
    "menu.remove": "Remove…",
    "menu.open_folder_failed": "Couldn't open the folder {path}: {error}",

    # Приоритет торрента и файла.
    "priority.high": "High",
    "priority.normal": "Normal",
    "priority.low": "Low",
    "priority.skip": "Don't download",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Mixed",
    "programs.program_tip": "Program: runs on double-click",
    "programs.disguised_tip": "This file pretends to be something else, but it is a program",
    "programs.found": "This torrent contains programs: {names}. They won’t be downloaded.",
    "programs.will_download": "The programs in this torrent will be downloaded.",
    "programs.download": "Download them too",
    "programs.more": "{names} and {count} more",
    "programs.disguised": "Careful: some programs pose as other files: {names}. You can only tick them by hand.",
    "priority.hint.high": "High — starts right away; the others wait",
    "priority.hint.normal": "Normal — waits its turn",
    "priority.hint.low": "Low — starts when another one finishes",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "All",
    "filter.downloading": "Downloading",
    "filter.seeding": "Sharing",
    "filter.paused": "Paused",
    "filter.queued": "Queued",
    "filter.error": "Errors",
    "sidebar.title": "Torrents",
    "sidebar.speed_now": "Current speed",
    "sidebar.speed_in": "down",
    "sidebar.speed_out": "up",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Add torrent…",
    "main.add_magnet": "Add by link…",
    "main.settings": "Settings…",
    "main.check_updates": "Check for updates…",
    "main.about": "About",
    "main.exit": "Exit",
    "main.add_button": "Add torrent",
    "main.magnet_button": "By link",
    "main.remove_button": "Remove",
    "main.search": "Search by name",
    "main.menu": "Settings and menu",
    "main.sort": "Sort:",
    "main.settings_save_failed": "Couldn't save the settings to disk.",
    "main.open_failed": "Couldn't open the torrent: {error}",
    "main.already_added": "This torrent is already in the list",
    "main.file_filter": "Torrent files (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Add by link",
    "magnet.label": "Magnet link or .torrent address:",
    "link.not_link": "This isn't a link. Paste a magnet link or a .torrent address starting with http:// or https://",
    "link.fetching": "Downloading the torrent…",
    "link.not_torrent": "The link doesn't lead to a torrent. If the site needs you to sign in, download the file in your browser and open it in Sparrow Torrent.",
    "link.failed": "Couldn't download the torrent: {error}",
    "link.vpn_missing": "VPN isn't connected — Sparrow Torrent doesn't download by link without it.",
    "link.reason.http": "the site answered with error {code}",
    "link.reason.too_big": "the file is too big",
    "link.reason.timeout": "the site didn't answer in time",
    "link.reason.redirects": "the site redirected to another address too many times",
    "link.reason.bad_redirect": "the site redirected to an address Sparrow Torrent doesn't open",
    "link.reason.proxy_unreachable": "the proxy doesn't answer",
    "link.reason.proxy_login": "the proxy didn't accept the login or password",
    "link.reason.proxy_refused": "the proxy couldn't connect to the site",
    "link.reason.not_socks5": "this isn't a SOCKS5 proxy",
    "link.reason.cut_short": "the download was cut short",
    "link.reason.bad_link": "the link is wrong",
    "link.reason.not_found": "the site wasn't found — check your internet connection",
    "link.reason.certificate": "the site showed a certificate that can't be trusted",
    "import.action": "Bring in from another program…",
    "import.title": "Bring in torrents from another program",
    "import.nothing": "Didn't find qBittorrent, uTorrent or BitTorrent on this computer",
    "import.close_program": "Close {program} to bring its torrents in",
    "import.sqlite": "This version of {program} keeps torrents in a database — Sparrow Torrent can't read it yet",
    "import.recheck": "Check again",
    "import.button": "Bring in ({count})",
    "import.state.seeding": "sharing",
    "import.state.paused": "paused",
    "import.state.downloading": "downloading",
    "import.present": "already in Sparrow Torrent",
    "import.missing": "files not found",
    "import.broken": "can't be read",
    "import.done": "Torrents brought in: {count}. They're still in {program} — remove them there once you've checked everything is in place.",
    "import.failed_some": "Couldn't bring in: {count} (details are in the log).",
    "import.nothing_new": "Nothing was brought in: these torrents are already in Sparrow Torrent",
    "import.offer": "Found torrents in {program}: {count}. Bring them into Sparrow Torrent?",
    "import.offer_yes": "Bring in…",
    "import.offer_no": "No, thanks",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Newest first",
    "sort.name": "By name",
    "sort.size": "By size",
    "sort.progress": "By progress",
    "sort.priority": "By priority",

    # Пустой список.
    "empty.title": "Your downloads will show up here",
    "empty.hint": "or drag a .torrent file into the window",
    "empty.nothing_found": "Nothing found",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Connecting…",
    "connection.online": "Connected",
    "connection.no_incoming": "No incoming connections — downloads may be slower",
    "connection.offline": "No connection",
    "connection.no_incoming_tip": ("Speed may be lower. Turn on UPnP on your router or "
                                   "forward port {port} manually."),
    "connection.offline_tip": "Can't reach anyone. Check your internet connection.",
    "limit.tip": "Click to change the limit",
    "quiet.title": "Quiet mode",
    "quiet.schedule": "On a schedule: from",
    "quiet.until": "to",
    "quiet.hint": "The turtle at the bottom of the window turns quiet mode on and off by hand — until the next change in the schedule.",
    "quiet.tip_on": "Quiet mode is on: ↓ {down}, ↑ {up}. Click to turn it off.",
    "quiet.tip_off": "Quiet mode: ↓ {down}, ↑ {up}. Click to turn it on.",
    "limit.none": "No limit",
    "limit.current": "(limit {speed})",
    # «412 GB free on D:»; без буквы диска — «412 GB free on the disk».
    "space.free_drive": "{size} free on {drive}",
    "space.free_place": "{size} free on {place}",
    "space.disk": "the disk",
    "space.enough": "{free} — enough",
    "space.short": "Not enough space: {size} more needed",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Files",
    "details.details": "Details",
    "details.column.name": "Name",
    "details.column.size": "Size",
    "details.column.done": "Done",
    "details.column.priority": "Priority",
    "details.location": "Location",
    "details.advanced": "Advanced",
    "details.copy": "Copy",
    "details.peers": "People",
    "details.column.address": "Address",
    "details.column.state": "Status",
    "details.column.client": "App",
    "details.column.have": "They have",
    "details.added": "Added: {date}",
    "details.added_unknown": "Added: —",
    "details.ratio": "Uploaded: {ratio} the downloaded amount",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Only matters on private trackers",
    "details.advanced_hint": "hash, trackers, people",
    "details.hash": "Hash",
    "details.trackers": "Trackers",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Updating",
    "tracker.working": "Working",
    "tracker.error": "Error: {error}",
    "tracker.error_code": "code {code}",
    "tracker.not_contacted": "Not contacted yet",

    # Окно «Добавить торрент».
    "add.title": "Add torrent",
    "add.magnet_title": "Magnet link",  # вместо названия, если в ссылке его нет
    "add.save_to": "Save to",
    "add.subfolder": "Put in a separate folder",
    "add.subfolder_named": "Put in a separate folder “{name}”",
    "add.subfolder_hint": "If off, the files go straight into the chosen folder",
    "add.select_all": "Select all",
    "add.clear_all": "Deselect all",
    "add.start": "Start right away",
    "add.first": "Download first",
    "add.button": "Add",
    "add.no_files_yet": "The file list will appear once the app gets the torrent info",
    "add.selected": "Selected {selected} of {total}",

    # Окно «Настройки».
    "settings.title": "Settings",
    "settings.section.general": "General",
    "settings.section.speed": "Speed",
    "settings.section.appearance": "Appearance",
    "settings.section.expert": "Advanced",
    "settings.save": "Save",
    # «Основные».
    "settings.dir": "Download folder",
    "settings.subfolder": "Put each torrent in its own folder",
    "settings.subfolder_hint": "You can change this for each torrent when adding it",
    "settings.tray": "Close button minimizes to the tray",
    "settings.tray_hint": "Downloads keep going; to quit, use the icon menu next to the clock",
    "settings.assoc": "Open .torrent files and magnet links with this app",
    "settings.updates": "Check for updates automatically",
    "settings.updates_hint": "Once a day; an update is installed only if you agree",
    "shutdown.action": "Shut down the computer when everything is downloaded",
    "shutdown.title": "Shutting down",
    "shutdown.countdown": "Everything is downloaded. The computer will shut down in {seconds} s.",
    "shutdown.nothing": "Nothing is downloading right now.",
    "settings.keep_awake": "Keep the computer awake while downloading",
    "settings.keep_awake_hint": "Sharing and paused torrents don't keep it awake",
    # «Скорость».
    "settings.limits": "Speed limits",
    "settings.limit_down": "Limit downloading to",
    "settings.limit_up": "Limit uploading to",
    "settings.no_limit": "no limit",
    "settings.queue": "How many torrents run at once",
    "settings.max_down": "Download at once",
    "settings.max_seed": "Share at once",
    "settings.max_total": "Active in total",
    "settings.queue_hint": ("The rest wait in “Queued” and start automatically when another "
                            "one finishes"),
    # «Внешний вид».
    "settings.language": "Language",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Same as Windows — {name}",
    "theme.dark": "Dark",
    "theme.light": "Light",
    "theme.system": "Same as Windows",
    "settings.accent": "Accent color",
    "accent.teal": "Teal",
    "accent.blue": "Blue",
    "accent.purple": "Purple",
    "accent.orange": "Orange",
    "accent.pink": "Pink",
    "settings.text_size": "Text size",
    "text_size.normal": "Normal",
    "text_size.large": "Large",
    "settings.appearance_hint": "Changes show right away; “Cancel” brings back the old look",
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Port",
    "settings.port_placeholder": "chosen automatically",
    "settings.port_hint": "0 — choose automatically",
    "settings.port_error": "Port: 0 or a number from {low} to {high}",
    "settings.encryption": "Encryption",
    "encryption.prefer": "Prefer",
    "encryption.require": "Require",
    "settings.encryption_hint": "“Require” — encrypted connections only, but fewer people",
    "settings.dht": "DHT",
    "settings.dht_hint": "Find people without a tracker",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Find people on your home network",
    "settings.upnp": "UPnP and NAT-PMP",
    "settings.upnp_hint": "Open the port on your router automatically",
    "hide.title": "Hide my address",
    "hide.intro": "Other peers and trackers will see the address of the VPN or proxy, not yours.",
    "hide.off": "Don't hide",
    "hide.vpn": "Through VPN",
    "hide.proxy": "Through a SOCKS5 proxy",
    "hide.vpn_label": "Connection",
    "hide.vpn_missing": "{name} — not connected",
    "hide.vpn_none": "Choose the VPN connection",
    "hide.vpn_hint": "If the connection drops, torrents pause and continue when it's back. Most VPNs route DNS through themselves; if yours doesn't, your provider may see tracker names.",
    "hide.proxy_host": "Address",
    "hide.proxy_port": "Port",
    "hide.proxy_user": "Login",
    "hide.proxy_password": "Password",
    "hide.proxy_password_again": "The saved password couldn't be read — enter it again",
    "hide.proxy_error": "Enter the proxy address and a port from 1 to 65535",
    "hide.check": "Check",
    "hide.checking": "Checking…",
    "hide.result.ok": "The proxy works",
    "hide.result.no_udp": "This proxy doesn't pass UDP: torrents without trackers won't find peers, others may find fewer. For full speed use a VPN or “Don't hide”.",
    "hide.result.auth_failed": "Wrong login or password",
    "hide.result.unreachable": "The proxy doesn't respond: {error}",
    "hide.result.not_socks5": "This address isn't a SOCKS5 proxy",
    "hide.after_save": "Settings are saved, but something is wrong with the proxy. {result}",
    "hide.mapping_off": "UPnP and home-network search are off while your address is hidden",
    "hide.anonymous": "Anonymous mode: don't reveal the app's name and version",
    "hide.anonymous_hint": "Some private trackers dislike clients without a name",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Done. If .torrent files open in another app, Windows will ask you to pick "
                   "one — choose “{app}”."),
    "assoc.already": ("Done. .torrent files open with “{app}”. The first time you click a "
                      "magnet link, your browser will ask for permission — that's normal."),
    "assoc.failed": "Couldn't register the app: {error}",
    "assoc.settings_failed": "Couldn't open Windows settings: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Torrent file ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Also delete the downloaded files (move them to the Recycle Bin)",
    "remove.no_bin": "This drive has no Recycle Bin, so the files will be deleted for good. "
                     "Delete?",
    "remove.button": "Remove",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Delete permanently",
    "remove.more": "… and {n} more",
    "remove.recycle_failed": "Couldn't move to the Recycle Bin",
    "remove.delete_failed": "Couldn't delete",
    "remove.shared": "Other torrents in the list need these files, so they were left in place:",
    "remove.left": "{failure} ({error}). The files were left in place:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Path not found: {path}",
    "recycle.no_bin": "{path} has no Recycle Bin, deletion cancelled",
    "recycle.busy": "The files are in use; couldn't move them to the Recycle Bin (code {code})",
    "recycle.failed_code": "Couldn't move to the Recycle Bin (code {code})",
    "recycle.aborted": "Moving to the Recycle Bin was interrupted",
    "recycle.failed_path": "Couldn't move to the Recycle Bin: {path}",

    # Обновление программы.
    "update.no_network": "Couldn't check for updates: can't reach GitHub. Try again later.",
    "update.up_to_date": "You have the latest version ({version}).",
    "update.not_authentic": ("The update failed the authenticity check and won't be "
                             "installed."),
    "update.download_failed": "Couldn't download the update. Try again later.",
    "update.launch_failed": "Couldn't start the update installer.",
    "update.available": "Update available",
    "update.version": "Version {version} is available (you have {current}).",
    "update.now": "Update now",
    "update.later": "Later",
    "update.downloading": "Downloading the update…",

    # Значок в трее.
    "tray.open": "Open",
    "tray.pause_all": "Pause all",
    "tray.resume_all": "Resume all",
    "tray.finished": "Downloaded: {name}",
    "tray.watch_added": "Added from the folder: {names}",
    "privacy.vpn": "Through VPN",
    "privacy.vpn_down": "VPN is off — torrents are paused",
    "privacy.proxy": "Through proxy",
    "privacy.proxy_down": "Proxy isn’t responding",
    "tray.vpn_down": "VPN is off: torrents are paused until it’s back.",
    "tray.vpn_up": "VPN is back: torrents continue.",
    "tray.finished_programs": "Downloaded: {name}. Its programs weren’t downloaded — click to see them.",
    "tray.programs": "“{name}” contains programs — they aren’t being downloaded. Click to see them.",
    "tray.update": "{app} {version}. Click to update.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Connected to 1 person», «Connected to 5 people».
    "people.count": ("Connected to {n} person", "Connected to {n} people"),
    # «5.7 GB (2 files)».
    "add.files_summary": ("{size} ({n} file)", "{size} ({n} files)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("Remove {n} torrent from the list?", "Remove {n} torrents from the list?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — {n} file of this torrent (nothing else in the folder is "
                        "touched)",
                        "{path} — {n} files of this torrent (nothing else in the folder is "
                        "touched)"),
}


# Две формы: 1 / остальные (и 0).
plural_index = one_other


NUMBERS = {
    "decimal": ".",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": "{n}%",
    # Время до конца: «8 s», «10 min 23 s», «2 h 41 min 05 s», «3 d 4 h».
    "eta": {
        "s": f"{{s}}{NBSP}s",
        "ms": f"{{m}}{NBSP}min {{s:02d}}{NBSP}s",
        "hms": f"{{h}}{NBSP}h {{m:02d}}{NBSP}min {{s:02d}}{NBSP}s",
        "dh": f"{{d}}{NBSP}d {{h}}{NBSP}h",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием).
FORBIDDEN: tuple[str, ...] = ("seed", "peer", "dht", "hash", "ratio", "tracker")
