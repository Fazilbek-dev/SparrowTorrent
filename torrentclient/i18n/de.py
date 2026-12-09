"""Немецкий словарь.

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«Sie» (как в немецкой Windows), без жаргона на главном экране: «Wird mit anderen geteilt», а не
«Seeden». Термины: Torrent, Magnet-Link, teilen (раздача), Warteschlange («Wartet»),
Priorität, Teilnehmer (участники), Pause/Fortsetzen, Entfernen (из списка) и Löschen (файлы),
Papierkorb, Einstellungen, Infobereich (трей). Кавычки „…“. Немецкий длиннее других языков:
для кнопок, фильтров, меток и заголовков колонок выбраны короткие слова.
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import one_other

NBSP = " "

NAME = "Deutsch"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} läuft bereits, reagiert aber noch nicht – vielleicht startet "
                           "es gerade. Warten Sie kurz und versuchen Sie es erneut."),
    "app.crash": ("Ein unerwarteter Fehler ist aufgetreten:\n{error}\n\nDie Details wurden im "
                  "Protokoll gespeichert."),
    "app.mutex_failed": "Mutex konnte nicht erstellt werden (Code {code})",
    "app.pipe_failed": "Kanal konnte nicht geöffnet werden: {error}",
    "app.about": "{app} {version}\n\nAutor: {author}\nQuellcode: {url}",

    # Общие кнопки.
    "button.cancel": "Abbrechen",
    "button.browse": "Durchsuchen…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Vorbereitung",
    "state.checking": "Prüfung",
    "state.downloading": "Lädt herunter",
    "state.seeding": "Fertig",
    "state.paused": "Pausiert",
    "state.queued": "Wartet",
    "state.error": "Fehler",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Torrent-Infos werden geladen…",
    "status.checking": "Heruntergeladene Dateien werden geprüft…",
    "status.searching": "Suche nach Teilnehmern zum Herunterladen…",
    "status.stalled": "Warten auf Teilnehmer…",
    "status.downloading": "Wird heruntergeladen",
    "status.seeding": "Wird mit anderen geteilt",
    "status.paused": "Von Ihnen pausiert",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Wird geteilt, sobald er an der Reihe ist",
    "status.queued_after": "Geht nach „{name}“ weiter",
    "status.queued": "Startet, wenn andere fertig sind",
    "size.of": "{done} von {total}",
    "status.remaining": "Noch {eta}",

    # Ошибка торрента.
    "error.no_access": "Kein Zugriff auf den Ordner {path}",
    "error.not_found": "Ordner nicht gefunden: {path}",
    "error.disk_full": "Der Datenträger ist voll",
    "error.other": "Fehler: {error}",

    # Строка размера карточки.
    "size.unknown": "Größe noch unbekannt",
    "size.done": "Fertig · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Die Dateien im alten Ordner sind nicht erreichbar. Wählen Sie einen "
                      "neuen Ordner: Wenn Sie die Dateien dorthin verschoben haben, werden sie "
                      "gefunden, sonst beginnt der Download von vorn."),
    "relocate.button": "Anderen Ordner wählen",
    "relocate.choose": "Ordner wählen…",

    # Кнопки на карточке торрента.
    "action.pause": "Pause",
    "action.resume": "Fortsetzen",
    "action.folder": "Ordner öffnen",
    "action.more": "Mehr",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Zuerst herunterladen",
    "menu.priority": "Priorität",
    "add.category": "Kategorie",
    "category.auto": "Automatisch bestimmen",
    "category.none": "Ohne Kategorie",
    "sidebar.categories": "Kategorien",
    "status.moving": "Dateien werden verschoben…",
    "move.failed": "„{name}“ konnte nicht verschoben werden: {error}. Der Torrent ist am alten Ort geblieben.",
    "move.hint.menu": "Sie können es im Menü des Torrents erneut versuchen: „In den Zielordner verschieben“.",
    "move.hint.category": "Zum erneuten Versuch wählen Sie die Kategorie noch einmal aus.",
    "move.reason.exists": "im Ordner liegen bereits Dateien mit denselben Namen",
    "move.reason.disk_full": "der Datenträger ist voll",
    "move.reason.no_access": "kein Zugriff auf den Ordner",
    "move.reason.not_found": "der Ordner wurde nicht gefunden",
    "menu.category": "Kategorie",
    "menu.move_to_target": "In den Zielordner verschieben",
    "settings.section.categories": "Kategorien",
    "settings.incomplete": "Während des Downloads Dateien in einem Ordner halten",
    "settings.incomplete_hint": "Nach dem Fertigstellen verschiebt die App sie in den Kategorieordner",
    "settings.watch": ".torrent-Dateien aus einem Ordner hinzufügen",
    "settings.watch_hint": "Eine neue .torrent-Datei in diesem Ordner wird automatisch hinzugefügt",
    "categories.hint": "Die App schlägt anhand des Torrent-Inhalts eine Kategorie vor und legt die Dateien in deren Ordner ab.",
    "categories.add": "Kategorie hinzufügen",
    "categories.name": "Name",
    "categories.folder": "Ordner",
    "categories.remove": "Entfernen",
    "category.default.video": "Filme",
    "category.default.audio": "Musik",
    "category.default.programs": "Programme",
    "category.default.books": "Bücher",
    "category.default.other": "Sonstiges",
    "share.action": "Teilen…",
    "share.title": "Mit Freunden teilen",
    "share.intro": "Wählen Sie eine Datei oder einen Ordner: Die App erstellt daraus einen Torrent und gibt Ihnen einen Link für einen Freund.",
    "share.pick_file": "Datei wählen…",
    "share.pick_folder": "Ordner wählen…",
    "share.create": "Erstellen und teilen",
    "share.preparing": "Wird zum Teilen vorbereitet… {percent} %",
    "share.copy": "Kopieren",
    "share.close": "Schließen",
    "share.failed": "Der Torrent konnte nicht erstellt werden: {error}",
    "share.hint": "Die Dateien erhält nur, wer diesen Link hat. Öffnen Sie ihn in Sparrow Torrent. Solange der Torrent in der Liste steht und das Programm läuft, kann Ihr Freund herunterladen. Wenn Ihr Anbieter Ihre Adresse ändert, kopieren Sie den Link erneut.",
    "share.no_proxy": "Über einen Proxy kann sich niemand mit Ihnen verbinden: Im Modus „Über einen Proxy“ ist Teilen nicht möglich.",
    "share.vpn_hint": "Ihr Freund kann sich nur verbinden, wenn Ihr VPN eingehende Verbindungen zulässt.",
    "share.address_unknown": "Ihre Adresse ist noch nicht bekannt — bitte warten Sie eine Minute.",
    "share.home_only": "Ihre Internetadresse ist noch nicht bekannt: Vorerst funktioniert der Link nur bei Freunden in Ihrem Heimnetz.",
    "share.port_open": "Adresse {address}, Port {port} ist am Router geöffnet.",
    "share.port_closed": "Adresse {address}. Port {port} konnte am Router nicht geöffnet werden — Ihr Freund kann sich eventuell nicht verbinden. Aktivieren Sie UPnP am Router oder leiten Sie Port {port} weiter.",
    "share.address": "Adresse {address}, Port {port}.",
    "menu.copy_share_link": "Link für einen Freund kopieren",
    "status.link_only": "Nur per Link geteilt",
    "menu.watch": "Ansehen",
    "menu.watch_start": "Ansehen, während es lädt",
    "status.stream_preparing": "Wird zum Ansehen vorbereitet… {percent}",
    "status.stream_ready": "Bereit zum Ansehen",
    "watch.failed": "Die Datei konnte nicht geöffnet werden: {error}",
    "menu.seed_limit": "Teilen bis",
    "seed.title": "Teilen bis",
    "seed.default": "Wie in den Einstellungen",
    "seed.none": "Ohne Begrenzung",
    "seed.ratio1": "Bis ich ebenso viel geteilt habe",
    "seed.24h": "24 Stunden",
    "seed.7d": "7 Tage",
    "seed.after": "Danach:",
    "seed.after_pause": "pausieren",
    "seed.after_remove": "aus der Liste entfernen (Dateien bleiben)",
    "status.seed_done": "Teilen beendet",
    "menu.copy_magnet": "Magnet-Link kopieren",
    "menu.recheck": "Dateien prüfen",
    "menu.remove": "Entfernen…",
    "menu.open_folder_failed": "Der Ordner {path} konnte nicht geöffnet werden: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Hoch",
    "priority.normal": "Normal",
    "priority.low": "Niedrig",
    "priority.skip": "Nicht herunterladen",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Gemischt",
    "programs.program_tip": "Programm: startet per Doppelklick",
    "programs.disguised_tip": "Diese Datei gibt sich als etwas anderes aus, ist aber ein Programm",
    "programs.found": "Dieser Torrent enthält Programme: {names}. Sie werden nicht heruntergeladen.",
    "programs.will_download": "Die Programme aus diesem Torrent werden heruntergeladen.",
    "programs.download": "Auch diese laden",
    "programs.more": "{names} und {count} weitere",
    "programs.disguised": "Vorsicht: Einige Programme tarnen sich als andere Dateien: {names}. Sie lassen sich nur einzeln von Hand auswählen.",
    "priority.hint.high": "Hoch – startet sofort, die anderen warten",
    "priority.hint.normal": "Normal – wartet, bis er an der Reihe ist",
    "priority.hint.low": "Niedrig – startet, wenn ein anderer fertig ist",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`): все — причастия/прилагательные о
    # торрентах («какие»), от тех же глаголов, что метка и строка состояния.
    "filter.all": "Alle",
    "filter.downloading": "Lädt herunter",
    "filter.seeding": "Teilt",
    "filter.paused": "Pausiert",
    "filter.queued": "Wartet",
    "filter.error": "Fehler",
    "sidebar.title": "Torrents",
    "sidebar.speed_now": "Aktuelles Tempo",
    "sidebar.speed_in": "empfangen",
    "sidebar.speed_out": "senden",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Torrent hinzufügen…",
    "main.add_magnet": "Per Link hinzufügen…",
    "main.settings": "Einstellungen…",
    "main.check_updates": "Nach Updates suchen…",
    "main.about": "Info",
    "main.exit": "Beenden",
    "main.add_button": "Torrent hinzufügen",
    "main.magnet_button": "Per Link",
    "main.remove_button": "Entfernen",
    "main.search": "Nach Namen suchen",
    "main.menu": "Einstellungen und Menü",
    "main.sort": "Sortieren:",
    "main.settings_save_failed": "Die Einstellungen konnten nicht gespeichert werden.",
    "main.open_failed": "Der Torrent konnte nicht geöffnet werden: {error}",
    "main.already_added": "Dieser Torrent ist schon in der Liste",
    "main.file_filter": "Torrent-Dateien (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Per Link hinzufügen",
    "magnet.label": "Magnet-Link oder .torrent-Adresse:",
    "link.not_link": "Das ist kein Link. Fügen Sie einen Magnet-Link oder eine .torrent-Adresse ein, die mit http:// oder https:// beginnt.",
    "link.fetching": "Torrent wird heruntergeladen…",
    "link.not_torrent": "Der Link führt nicht zu einem Torrent. Wenn die Seite eine Anmeldung verlangt, laden Sie die Datei im Browser herunter und öffnen Sie sie in Sparrow Torrent.",
    "link.failed": "Der Torrent konnte nicht heruntergeladen werden: {error}",
    "link.vpn_missing": "VPN ist nicht verbunden – Sparrow Torrent lädt ohne VPN nicht per Link herunter.",
    "link.reason.http": "die Seite hat mit Fehler {code} geantwortet",
    "link.reason.too_big": "die Datei ist zu groß",
    "link.reason.timeout": "die Seite hat nicht rechtzeitig geantwortet",
    "link.reason.redirects": "die Seite hat zu oft auf eine andere Adresse weitergeleitet",
    "link.reason.bad_redirect": "die Seite hat auf eine Adresse weitergeleitet, die Sparrow Torrent nicht öffnet",
    "link.reason.proxy_unreachable": "der Proxy antwortet nicht",
    "link.reason.proxy_login": "der Proxy hat Benutzername oder Passwort nicht akzeptiert",
    "link.reason.proxy_refused": "der Proxy konnte keine Verbindung zur Seite herstellen",
    "link.reason.not_socks5": "das ist kein SOCKS5-Proxy",
    "link.reason.cut_short": "der Download wurde abgebrochen",
    "link.reason.bad_link": "der Link ist falsch",
    "link.reason.not_found": "die Seite wurde nicht gefunden – prüfen Sie die Internetverbindung",
    "link.reason.certificate": "die Seite hat ein Zertifikat vorgelegt, dem man nicht vertrauen kann",
    "import.action": "Aus anderem Programm übernehmen…",
    "import.title": "Torrents aus einem anderen Programm übernehmen",
    "import.nothing": "qBittorrent, uTorrent oder BitTorrent wurde auf diesem Computer nicht gefunden",
    "import.close_program": "Schließen Sie {program}, um die Torrents zu übernehmen",
    "import.sqlite": "Diese Version von {program} speichert Torrents in einer Datenbank – Sparrow Torrent kann sie noch nicht lesen",
    "import.recheck": "Erneut prüfen",
    "import.button": "Übernehmen ({count})",
    "import.state.seeding": "teilt",
    "import.state.paused": "pausiert",
    "import.state.downloading": "lädt",
    "import.present": "bereits in Sparrow Torrent",
    "import.missing": "Dateien nicht gefunden",
    "import.broken": "nicht lesbar",
    "import.done": "Übernommene Torrents: {count}. In {program} sind sie noch vorhanden – entfernen Sie sie dort, sobald Sie sich vergewissert haben, dass alles an Ort und Stelle ist.",
    "import.failed_some": "Nicht übernommen werden konnten: {count} (Einzelheiten im Protokoll).",
    "import.nothing_new": "Nichts übernommen: Diese Torrents sind bereits in Sparrow Torrent",
    "import.offer": "In {program} wurden Torrents gefunden: {count}. In Sparrow Torrent übernehmen?",
    "import.offer_yes": "Übernehmen…",
    "import.offer_no": "Nein, danke",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Neueste zuerst",
    "sort.name": "Nach Name",
    "sort.size": "Nach Größe",
    "sort.progress": "Nach Fortschritt",
    "sort.priority": "Nach Priorität",

    # Пустой список.
    "empty.title": "Hier erscheinen Ihre Downloads",
    "empty.hint": "oder ziehen Sie eine .torrent-Datei ins Fenster",
    "empty.nothing_found": "Nichts gefunden",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Verbinden…",
    "connection.online": "Verbunden",
    "connection.no_incoming": "Keine eingehenden Verbindungen – Downloads können langsamer sein",
    "connection.offline": "Keine Verbindung",
    "connection.no_incoming_tip": ("Die Geschwindigkeit kann geringer sein. Aktivieren Sie "
                                   "UPnP am Router oder leiten Sie Port {port} manuell weiter."),
    "connection.offline_tip": "Niemand erreichbar. Prüfen Sie Ihre Internetverbindung.",
    "limit.tip": "Klicken, um das Limit zu ändern",
    "quiet.title": "Ruhemodus",
    "quiet.schedule": "Nach Zeitplan: von",
    "quiet.until": "bis",
    "quiet.hint": "Die Schildkröte unten im Fenster schaltet den Ruhemodus von Hand ein und aus – bis zur nächsten Änderung im Zeitplan.",
    "quiet.tip_on": "Ruhemodus ist an: ↓ {down}, ↑ {up}. Klicken, um ihn auszuschalten.",
    "quiet.tip_off": "Ruhemodus: ↓ {down}, ↑ {up}. Klicken, um ihn einzuschalten.",
    "limit.none": "Kein Limit",
    "limit.current": "(Limit {speed})",
    # «412 GB frei auf D:»; без буквы диска — «412 GB frei auf dem Datenträger».
    "space.free_drive": "{size} frei auf {drive}",
    "space.free_place": "{size} frei auf {place}",
    "space.disk": "dem Datenträger",
    "space.enough": "{free} – reicht",
    "space.short": "Zu wenig Platz: Es fehlen {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Dateien",
    "details.details": "Details",
    "details.column.name": "Name",
    "details.column.size": "Größe",
    "details.column.done": "Fortschritt",
    "details.column.priority": "Priorität",
    "details.location": "Speicherort",
    "details.advanced": "Erweitert",
    "details.copy": "Kopieren",
    "details.peers": "Teilnehmer",
    "details.column.address": "Adresse",
    "details.column.state": "Status",
    "details.column.client": "Programm",
    "details.column.have": "Vorhanden",
    "details.added": "Hinzugefügt: {date}",
    "details.added_unknown": "Hinzugefügt: —",
    "details.ratio": "Hochgeladen: {ratio} der heruntergeladenen Menge",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Nur bei privaten Trackern wichtig",
    "details.advanced_hint": "Hash, Tracker, Teilnehmer",
    "details.hash": "Hash",
    "details.trackers": "Tracker",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Wird aktualisiert",
    "tracker.working": "Funktioniert",
    "tracker.error": "Fehler: {error}",
    "tracker.error_code": "Code {code}",
    "tracker.not_contacted": "Noch nicht abgefragt",

    # Окно «Добавить торрент».
    "add.title": "Torrent hinzufügen",
    "add.magnet_title": "Magnet-Link",  # вместо названия, если в ссылке его нет
    "add.save_to": "Speichern in",
    "add.subfolder": "In eigenen Ordner legen",
    "add.subfolder_named": "In eigenen Ordner „{name}“ legen",
    "add.subfolder_hint": "Wenn deaktiviert, landen die Dateien direkt im gewählten Ordner",
    "add.select_all": "Alle auswählen",
    "add.clear_all": "Auswahl aufheben",
    "add.start": "Sofort starten",
    "add.first": "Zuerst herunterladen",
    "add.button": "Hinzufügen",
    "add.no_files_yet": "Die Dateiliste erscheint, sobald die Torrent-Infos geladen sind",
    "add.selected": "Ausgewählt: {selected} von {total}",

    # Окно «Настройки».
    "settings.title": "Einstellungen",
    "settings.section.general": "Allgemein",
    "settings.section.speed": "Geschwindigkeit",
    "settings.section.appearance": "Darstellung",
    "settings.section.expert": "Erweitert",
    "settings.save": "Speichern",
    # «Основные».
    "settings.dir": "Download-Ordner",
    "settings.subfolder": "Jeden Torrent in einen eigenen Ordner legen",
    "settings.subfolder_hint": "Lässt sich beim Hinzufügen für jeden Torrent ändern",
    "settings.tray": "Beim Schließen in den Infobereich minimieren",
    "settings.tray_hint": ("Downloads laufen weiter; zum Beenden das Symbolmenü neben der Uhr "
                          "verwenden"),
    "settings.assoc": ".torrent-Dateien und Magnet-Links mit diesem Programm öffnen",
    "settings.updates": "Automatisch nach Updates suchen",
    "settings.updates_hint": "Einmal täglich; ein Update wird nur mit Ihrer Zustimmung installiert",
    "shutdown.action": "Computer herunterfahren, wenn alles heruntergeladen ist",
    "shutdown.title": "Computer wird heruntergefahren",
    "shutdown.countdown": "Alles heruntergeladen. Der Computer wird in {seconds} s heruntergefahren.",
    "shutdown.nothing": "Im Moment wird nichts heruntergeladen.",
    "settings.keep_awake": "Computer während des Downloads nicht in den Ruhezustand wechseln lassen",
    "settings.keep_awake_hint": "Das Teilen und pausierte Torrents halten den Computer nicht wach",
    # «Скорость».
    "settings.limits": "Geschwindigkeitslimits",
    "settings.limit_down": "Download begrenzen auf",
    "settings.limit_up": "Upload begrenzen auf",
    "settings.no_limit": "kein Limit",
    "settings.queue": "Wie viele Torrents gleichzeitig laufen",
    "settings.max_down": "Gleichzeitig laden",
    "settings.max_seed": "Gleichzeitig teilen",
    "settings.max_total": "Insgesamt aktiv",
    "settings.queue_hint": ("Die übrigen warten („Wartet“) und starten von selbst, sobald ein "
                            "anderer fertig ist"),
    # «Внешний вид».
    "settings.language": "Sprache",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Wie Windows — {name}",
    "theme.dark": "Dunkel",
    "theme.light": "Hell",
    "theme.system": "Wie Windows",
    "settings.accent": "Akzentfarbe",
    "accent.teal": "Türkis",
    "accent.blue": "Blau",
    "accent.purple": "Lila",
    "accent.orange": "Orange",
    "accent.pink": "Rosa",
    "settings.text_size": "Textgröße",
    "text_size.normal": "Normal",
    "text_size.large": "Groß",
    "settings.appearance_hint": ("Änderungen sind sofort sichtbar; „Abbrechen“ stellt das alte "
                                 "Aussehen wieder her"),
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Port",
    "settings.port_placeholder": "wird automatisch gewählt",
    "settings.port_hint": "0 – automatisch wählen",
    "settings.port_error": "Port: 0 oder eine Zahl von {low} bis {high}",
    "settings.encryption": "Verschlüsselung",
    "encryption.prefer": "Bevorzugen",
    "encryption.require": "Erzwingen",
    "settings.encryption_hint": "„Erzwingen“ – nur verschlüsselt, aber weniger Teilnehmer",
    "settings.dht": "DHT",
    "settings.dht_hint": "Teilnehmer ohne Tracker finden",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Teilnehmer im Heimnetz finden",
    "settings.upnp": "UPnP und NAT-PMP",
    "settings.upnp_hint": "Port am Router automatisch öffnen",
    "hide.title": "Meine Adresse verbergen",
    "hide.intro": "Andere Teilnehmer und Tracker sehen die Adresse des VPN oder Proxys, nicht Ihre.",
    "hide.off": "Nicht verbergen",
    "hide.vpn": "Über VPN",
    "hide.proxy": "Über einen SOCKS5-Proxy",
    "hide.vpn_label": "Verbindung",
    "hide.vpn_missing": "{name} — nicht verbunden",
    "hide.vpn_none": "VPN-Verbindung wählen",
    "hide.vpn_hint": "Wenn die Verbindung abbricht, werden die Torrents pausiert und laufen weiter, sobald sie wieder da ist. Die meisten VPNs leiten auch DNS über sich selbst; wenn Ihres das nicht tut, sieht Ihr Anbieter eventuell die Tracker-Namen.",
    "hide.proxy_host": "Adresse",
    "hide.proxy_port": "Port",
    "hide.proxy_user": "Benutzername",
    "hide.proxy_password": "Passwort",
    "hide.proxy_password_again": "Das gespeicherte Passwort konnte nicht gelesen werden – bitte erneut eingeben",
    "hide.proxy_error": "Geben Sie die Proxy-Adresse und einen Port von 1 bis 65535 ein",
    "hide.check": "Prüfen",
    "hide.checking": "Wird geprüft…",
    "hide.result.ok": "Der Proxy funktioniert",
    "hide.result.no_udp": "Dieser Proxy leitet kein UDP weiter: Torrents ohne Tracker finden keine Teilnehmer, andere eventuell weniger. Für volle Geschwindigkeit nutzen Sie ein VPN oder „Nicht verbergen“.",
    "hide.result.auth_failed": "Falscher Benutzername oder falsches Passwort",
    "hide.result.unreachable": "Der Proxy antwortet nicht: {error}",
    "hide.result.not_socks5": "Diese Adresse ist kein SOCKS5-Proxy",
    "hide.after_save": "Die Einstellungen sind gespeichert, aber mit dem Proxy stimmt etwas nicht. {result}",
    "hide.mapping_off": "UPnP und die Suche im Heimnetz sind aus, solange Ihre Adresse verborgen ist",
    "hide.anonymous": "Anonymer Modus: Name und Version der App nicht preisgeben",
    "hide.anonymous_hint": "Manche private Tracker mögen keine Clients ohne Namen",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Fertig. Wenn sich .torrent-Dateien mit einem anderen Programm öffnen, "
                   "fragt Windows nach einer App – wählen Sie „{app}“."),
    "assoc.already": ("Fertig. .torrent-Dateien werden mit „{app}“ geöffnet. Beim ersten Klick "
                      "auf einen Magnet-Link fragt der Browser um Erlaubnis – das ist normal."),
    "assoc.failed": "Das Programm konnte nicht registriert werden: {error}",
    "assoc.settings_failed": "Die Windows-Einstellungen konnten nicht geöffnet werden: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Torrent-Datei ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Heruntergeladene Dateien auch löschen (in den Papierkorb)",
    "remove.no_bin": ("Dieses Laufwerk hat keinen Papierkorb, die Dateien werden endgültig "
                      "gelöscht. Löschen?"),
    "remove.button": "Entfernen",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Endgültig löschen",
    "remove.more": "… und {n} weitere",
    "remove.recycle_failed": "Verschieben in den Papierkorb fehlgeschlagen",
    "remove.delete_failed": "Löschen fehlgeschlagen",
    "remove.shared": "Andere Torrents in der Liste brauchen diese Dateien, sie bleiben erhalten:",
    "remove.left": "{failure} ({error}). Die Dateien sind noch da:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Pfad nicht gefunden: {path}",
    "recycle.no_bin": "{path} hat keinen Papierkorb, Löschen abgebrochen",
    "recycle.busy": ("Die Dateien werden verwendet; Verschieben in den Papierkorb nicht möglich "
                     "(Code {code})"),
    "recycle.failed_code": "Verschieben in den Papierkorb fehlgeschlagen (Code {code})",
    "recycle.aborted": "Verschieben in den Papierkorb wurde abgebrochen",
    "recycle.failed_path": "Verschieben in den Papierkorb fehlgeschlagen: {path}",

    # Обновление программы.
    "update.no_network": ("Suche nach Updates fehlgeschlagen: GitHub ist nicht erreichbar. "
                          "Versuchen Sie es später erneut."),
    "update.up_to_date": "Sie haben die neueste Version ({version}).",
    "update.not_authentic": ("Das Update hat die Echtheitsprüfung nicht bestanden und wird nicht "
                             "installiert."),
    "update.download_failed": ("Das Update konnte nicht heruntergeladen werden. Versuchen Sie es "
                               "später erneut."),
    "update.launch_failed": "Das Update-Installationsprogramm konnte nicht gestartet werden.",
    "update.available": "Update verfügbar",
    "update.version": "Version {version} ist verfügbar (Sie haben {current}).",
    "update.now": "Jetzt aktualisieren",
    "update.later": "Später",
    "update.downloading": "Update wird heruntergeladen…",

    # Значок в трее.
    "tray.open": "Öffnen",
    "tray.pause_all": "Alle pausieren",
    "tray.resume_all": "Alle fortsetzen",
    "tray.finished": "Heruntergeladen: {name}",
    "tray.watch_added": "Aus dem Ordner hinzugefügt: {names}",
    "privacy.vpn": "Über VPN",
    "privacy.vpn_down": "VPN getrennt – Torrents pausiert",
    "privacy.proxy": "Über Proxy",
    "privacy.proxy_down": "Proxy antwortet nicht",
    "tray.vpn_down": "VPN getrennt: Die Torrents sind pausiert, bis es wieder da ist.",
    "tray.vpn_up": "VPN ist wieder da: Die Torrents laufen weiter.",
    "tray.finished_programs": "Heruntergeladen: {name}. Die Programme daraus wurden nicht geladen – klicken Sie, um sie anzusehen.",
    "tray.programs": "„{name}“ enthält Programme – sie werden nicht heruntergeladen. Klicken Sie, um sie anzusehen.",
    "tray.update": "{app} {version}. Zum Aktualisieren klicken.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Mit 1 Teilnehmer verbunden», «Mit 5 Teilnehmern verbunden».
    "people.count": ("Mit {n} Teilnehmer verbunden", "Mit {n} Teilnehmern verbunden"),
    # «5,7 GB (2 Dateien)».
    "add.files_summary": ("{size} ({n} Datei)", "{size} ({n} Dateien)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("{n} Torrent aus der Liste entfernen?",
                       "{n} Torrents aus der Liste entfernen?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} – {n} Datei dieses Torrents (sonst bleibt der Ordner "
                        "unverändert)",
                        "{path} – {n} Dateien dieses Torrents (sonst bleibt der Ordner "
                        "unverändert)"),
}


# Две формы: 1 / остальные (и 0).
plural_index = one_other


NUMBERS = {
    "decimal": ",",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": f"{{n}}{NBSP}%",
    # Время до конца: «8 Sek.», «10 Min. 23 Sek.», «2 Std. 41 Min. 05 Sek.», «3 Tg. 4 Std.».
    "eta": {
        "s": f"{{s}}{NBSP}Sek.",
        "ms": f"{{m}}{NBSP}Min. {{s:02d}}{NBSP}Sek.",
        "hms": f"{{h}}{NBSP}Std. {{m:02d}}{NBSP}Min. {{s:02d}}{NBSP}Sek.",
        "dh": f"{{d}}{NBSP}Tg. {{h}}{NBSP}Std.",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# Seed(s), Peer(s), DHT, Hash, Tracker, Verhältnis / Teilungsverhältnis (ratio), Gegenstelle(n)
# (так немецкие клиенты зовут участников), Prüfsumme (хеш).
FORBIDDEN: tuple[str, ...] = ("seed", "peer", "dht", "hash", "tracker", "verhältnis",
                              "teilungsverhältnis", "gegenstelle", "prüfsumme")
