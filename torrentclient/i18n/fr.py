"""Французский словарь.

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«vous» (как во французской Windows), без жаргона на главном экране: «En partage», а не
«Seed». Термины: torrent, lien magnet, partager (раздача), file d’attente («En attente»),
priorité, personnes (участники), Pause/Reprendre, Retirer (из списка) и Supprimer (файлы),
Corbeille, Paramètres.

Типографика: неразрывный пробел перед « : ; ? ! » и внутри кавычек « » (проверяет
`test_i18n_catalogs.test_french_typography`). В текстах он записан явно, как `\\u00a0`,
чтобы был виден в исходнике; `NBSP` ниже — тот же символ, для шаблонов чисел.
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import zero_one_other

NBSP = " "

NAME = "Français"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} est déjà lancé, mais ne répond pas encore — il est peut-être "
                           "en train de démarrer. Patientez un instant et réessayez."),
    "app.crash": ("Une erreur inattendue s’est produite :\n{error}\n\nLes détails ont été "
                  "enregistrés dans le journal."),
    "app.mutex_failed": "Impossible de créer le mutex (code {code})",
    "app.pipe_failed": "Impossible d’ouvrir le canal : {error}",
    "app.about": "{app} {version}\n\nAuteur : {author}\nCode source : {url}",

    # Общие кнопки.
    "button.cancel": "Annuler",
    "button.browse": "Parcourir…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Préparation",
    "state.checking": "Vérification",
    "state.downloading": "Téléchargement",
    "state.seeding": "Terminé",
    "state.paused": "En pause",
    "state.queued": "En attente",
    "state.error": "Erreur",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Récupération des infos du torrent…",
    "status.checking": "Vérification des fichiers téléchargés…",
    "status.searching": "Recherche de personnes chez qui télécharger…",
    "status.stalled": "En attente d’autres personnes…",
    "status.downloading": "Téléchargement",
    "status.seeding": "En partage avec d’autres",
    "status.paused": "Mis en pause par vous",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Le partage commencera quand viendra son tour",
    "status.queued_after": "Reprendra après « {name} »",
    "status.queued": "Commencera quand les autres auront fini",
    "size.of": "{done} sur {total}",
    "status.remaining": "Reste {eta}",

    # Ошибка торрента.
    "error.no_access": "Pas d’accès au dossier {path}",
    "error.not_found": "Dossier introuvable : {path}",
    "error.disk_full": "Le disque est plein",
    "error.other": "Erreur : {error}",

    # Строка размера карточки.
    "size.unknown": "Taille encore inconnue",
    "size.done": "Terminé · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Les fichiers de l’ancien dossier sont inaccessibles. Choisissez un "
                      "nouveau dossier : si vous y avez déplacé les fichiers, ils seront "
                      "retrouvés ; sinon, le téléchargement reprendra de zéro."),
    "relocate.button": "Choisir un autre dossier",
    "relocate.choose": "Choisir un dossier…",

    # Кнопки на карточке торрента.
    "action.pause": "Pause",
    "action.resume": "Reprendre",
    "action.folder": "Ouvrir le dossier",
    "action.more": "Plus",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Télécharger en premier",
    "menu.priority": "Priorité",
    "add.category": "Catégorie",
    "category.auto": "Décider automatiquement",
    "category.none": "Sans catégorie",
    "sidebar.categories": "Catégories",
    "status.moving": "Déplacement des fichiers…",
    "move.failed": "Impossible de déplacer « {name} » : {error}. Le torrent est resté où il était.",
    "move.hint.menu": "Vous pouvez réessayer depuis le menu du torrent : « Déplacer vers le dossier de destination ».",
    "move.hint.category": "Pour réessayer, choisissez à nouveau la catégorie.",
    "move.reason.exists": "le dossier contient déjà des fichiers portant les mêmes noms",
    "move.reason.disk_full": "le disque est plein",
    "move.reason.no_access": "pas d’accès au dossier",
    "move.reason.not_found": "le dossier est introuvable",
    "menu.category": "Catégorie",
    "menu.move_to_target": "Déplacer vers le dossier de destination",
    "settings.section.categories": "Catégories",
    "settings.incomplete": "Pendant le téléchargement, garder les fichiers dans un dossier",
    "settings.incomplete_hint": "Une fois terminé, l’application les déplace dans le dossier de la catégorie",
    "settings.watch": "Ajouter les fichiers .torrent d’un dossier",
    "settings.watch_hint": "Un nouveau .torrent dans ce dossier est ajouté automatiquement",
    "categories.hint": "L’application suggère une catégorie d’après le contenu du torrent et place les fichiers dans son dossier.",
    "categories.add": "Ajouter une catégorie",
    "categories.name": "Nom",
    "categories.folder": "Dossier",
    "categories.remove": "Supprimer",
    "category.default.video": "Films",
    "category.default.audio": "Musique",
    "category.default.programs": "Programmes",
    "category.default.books": "Livres",
    "category.default.other": "Divers",
    "share.action": "Partager…",
    "share.title": "Partager avec des amis",
    "share.intro": "Choisissez un fichier ou un dossier : l’application en fait un torrent et vous donne un lien pour un ami.",
    "share.pick_file": "Choisir un fichier…",
    "share.pick_folder": "Choisir un dossier…",
    "share.create": "Créer et partager",
    "share.preparing": "Préparation du partage… {percent} %",
    "share.copy": "Copier",
    "share.close": "Fermer",
    "share.failed": "Impossible de créer le torrent : {error}",
    "share.hint": "Seule une personne qui a ce lien peut obtenir les fichiers. Ouvrez-le dans Sparrow Torrent. Tant que le torrent est dans la liste et que l’application tourne, votre ami peut télécharger. Si votre fournisseur change votre adresse, copiez de nouveau le lien.",
    "share.no_proxy": "Personne ne peut se connecter à vous via un proxy : le partage est impossible en mode « Via un proxy ».",
    "share.vpn_hint": "Votre ami ne pourra se connecter que si votre VPN autorise les connexions entrantes.",
    "share.address_unknown": "Votre adresse n’est pas encore connue — patientez une minute.",
    "share.home_only": "Votre adresse Internet n’est pas encore connue : pour l’instant, le lien ne fonctionne que pour les amis sur votre réseau domestique.",
    "share.port_open": "Adresse {address}, le port {port} est ouvert sur le routeur.",
    "share.port_closed": "Adresse {address}. Le port {port} n’a pas pu être ouvert sur le routeur — votre ami risque de ne pas pouvoir se connecter. Activez l’UPnP sur le routeur ou redirigez le port {port}.",
    "share.address": "Adresse {address}, port {port}.",
    "menu.copy_share_link": "Copier le lien pour un ami",
    "status.link_only": "Partagé par lien uniquement",
    "menu.watch": "Regarder",
    "menu.watch_start": "Regarder pendant le téléchargement",
    "status.stream_preparing": "Préparation de la lecture… {percent}",
    "status.stream_ready": "Prêt à regarder",
    "watch.failed": "Impossible d’ouvrir le fichier : {error}",
    "menu.seed_limit": "Partager jusqu’à",
    "seed.title": "Partager jusqu’à",
    "seed.default": "Comme dans les paramètres",
    "seed.none": "Sans limite",
    "seed.ratio1": "Jusqu’à avoir partagé autant",
    "seed.24h": "24 heures",
    "seed.7d": "7 jours",
    "seed.after": "Ensuite :",
    "seed.after_pause": "mettre en pause",
    "seed.after_remove": "retirer de la liste (les fichiers restent)",
    "status.seed_done": "Partage terminé",
    "menu.copy_magnet": "Copier le lien magnet",
    "menu.recheck": "Vérifier les fichiers",
    "menu.remove": "Retirer…",
    "menu.open_folder_failed": "Impossible d’ouvrir le dossier {path} : {error}",

    # Приоритет торрента и файла.
    "priority.high": "Haute",
    "priority.normal": "Normale",
    "priority.low": "Basse",
    "priority.skip": "Ne pas télécharger",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Mixte",
    "programs.program_tip": "Programme : se lance par double-clic",
    "programs.disguised_tip": "Ce fichier se fait passer pour un autre, mais c’est un programme",
    "programs.found": "Ce torrent contient des programmes : {names}. Ils ne seront pas téléchargés.",
    "programs.will_download": "Les programmes de ce torrent seront téléchargés.",
    "programs.download": "Les télécharger aussi",
    "programs.more": "{names} et {count} autres",
    "programs.disguised": "Attention : des programmes se font passer pour d’autres fichiers : {names}. Vous ne pouvez les cocher qu’à la main.",
    "priority.hint.high": "Haute — démarre tout de suite, les autres attendent",
    "priority.hint.normal": "Normale — attend son tour",
    "priority.hint.low": "Basse — démarre quand un autre se termine",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Tous",
    "filter.downloading": "En téléchargement",
    "filter.seeding": "En partage",
    "filter.paused": "En pause",
    "filter.queued": "En attente",
    "filter.error": "Erreurs",
    "sidebar.title": "Torrents",
    "sidebar.speed_now": "Vitesse actuelle",
    "sidebar.speed_in": "réception",
    "sidebar.speed_out": "envoi",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Ajouter un torrent…",
    "main.add_magnet": "Ajouter par lien…",
    "main.settings": "Paramètres…",
    "main.check_updates": "Rechercher des mises à jour…",
    "main.about": "À propos",
    "main.exit": "Quitter",
    "main.add_button": "Ajouter un torrent",
    "main.magnet_button": "Par lien",
    "main.remove_button": "Retirer",
    "main.search": "Rechercher par nom",
    "main.menu": "Paramètres et menu",
    "main.sort": "Trier :",
    "main.settings_save_failed": "Impossible d’enregistrer les paramètres sur le disque.",
    "main.open_failed": "Impossible d’ouvrir le torrent : {error}",
    "main.already_added": "Ce torrent est déjà dans la liste",
    "main.file_filter": "Fichiers torrent (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Ajouter par lien",
    "magnet.label": "Lien magnet ou adresse .torrent :",
    "link.not_link": "Ce n’est pas un lien. Collez un lien magnet ou une adresse .torrent commençant par http:// ou https://",
    "link.fetching": "Téléchargement du torrent…",
    "link.not_torrent": "Le lien ne mène pas à un torrent. Si le site demande une connexion, téléchargez le fichier dans votre navigateur et ouvrez-le dans Sparrow Torrent.",
    "link.failed": "Impossible de télécharger le torrent : {error}",
    "link.vpn_missing": "Le VPN n’est pas connecté — Sparrow Torrent ne télécharge pas par lien sans lui.",
    "link.reason.http": "le site a répondu par l’erreur {code}",
    "link.reason.too_big": "le fichier est trop volumineux",
    "link.reason.timeout": "le site n’a pas répondu à temps",
    "link.reason.redirects": "le site a redirigé trop de fois vers une autre adresse",
    "link.reason.bad_redirect": "le site a redirigé vers une adresse que Sparrow Torrent n’ouvre pas",
    "link.reason.proxy_unreachable": "le proxy ne répond pas",
    "link.reason.proxy_login": "le proxy n’a pas accepté l’identifiant ou le mot de passe",
    "link.reason.proxy_refused": "le proxy n’a pas pu se connecter au site",
    "link.reason.not_socks5": "ce n’est pas un proxy SOCKS5",
    "link.reason.cut_short": "le téléchargement a été interrompu",
    "link.reason.bad_link": "le lien est incorrect",
    "link.reason.not_found": "le site est introuvable — vérifiez la connexion à Internet",
    "link.reason.certificate": "le site a présenté un certificat auquel on ne peut pas se fier",
    "import.action": "Importer depuis un autre programme…",
    "import.title": "Importer des torrents depuis un autre programme",
    "import.nothing": "Aucun programme qBittorrent, uTorrent ou BitTorrent trouvé sur cet ordinateur",
    "import.close_program": "Fermez {program} pour importer ses torrents",
    "import.sqlite": "Cette version de {program} stocke les torrents dans une base de données — Sparrow Torrent ne sait pas encore la lire",
    "import.recheck": "Vérifier à nouveau",
    "import.button": "Importer ({count})",
    "import.state.seeding": "en partage",
    "import.state.paused": "en pause",
    "import.state.downloading": "en téléchargement",
    "import.present": "déjà dans Sparrow Torrent",
    "import.missing": "fichiers introuvables",
    "import.broken": "illisible",
    "import.done": "Torrents importés : {count}. Ils sont toujours dans {program} — supprimez-les là-bas une fois sûr que tout est en place.",
    "import.failed_some": "Impossible d’importer : {count} (détails dans le journal).",
    "import.nothing_new": "Rien n’a été importé : ces torrents sont déjà dans Sparrow Torrent",
    "import.offer": "Torrents trouvés dans {program} : {count}. Les importer dans Sparrow Torrent ?",
    "import.offer_yes": "Importer…",
    "import.offer_no": "Non, merci",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Plus récents d’abord",
    "sort.name": "Par nom",
    "sort.size": "Par taille",
    "sort.progress": "Par progression",
    "sort.priority": "Par priorité",

    # Пустой список.
    "empty.title": "Vos téléchargements apparaîtront ici",
    "empty.hint": "ou faites glisser un fichier .torrent dans la fenêtre",
    "empty.nothing_found": "Aucun résultat",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Connexion…",
    "connection.online": "Connecté",
    "connection.no_incoming": ("Aucune connexion entrante — les téléchargements peuvent être "
                               "plus lents"),
    "connection.offline": "Pas de connexion",
    "connection.no_incoming_tip": ("La vitesse peut être plus faible. Activez l’UPnP sur votre "
                                   "routeur ou redirigez le port {port} manuellement."),
    "connection.offline_tip": ("Impossible de joindre qui que ce soit. Vérifiez votre connexion "
                               "Internet."),
    "limit.tip": "Cliquez pour changer la limite",
    "quiet.title": "Mode discret",
    "quiet.schedule": "Selon un horaire : de",
    "quiet.until": "à",
    "quiet.hint": "La tortue en bas de la fenêtre active et désactive le mode discret à la main, jusqu’au prochain changement de l’horaire.",
    "quiet.tip_on": "Mode discret activé : ↓ {down}, ↑ {up}. Cliquez pour le désactiver.",
    "quiet.tip_off": "Mode discret : ↓ {down}, ↑ {up}. Cliquez pour l’activer.",
    "limit.none": "Sans limite",
    "limit.current": "(limite {speed})",
    # «412 Go libres sur D:»; без буквы диска — «412 Go libres sur le disque».
    "space.free_drive": "{size} libres sur {drive}",
    "space.free_place": "{size} libres sur {place}",
    "space.disk": "le disque",
    "space.enough": "{free} — suffisant",
    "space.short": "Pas assez d’espace : il manque {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Fichiers",
    "details.details": "Détails",
    "details.column.name": "Nom",
    "details.column.size": "Taille",
    "details.column.done": "Progression",
    "details.column.priority": "Priorité",
    "details.location": "Emplacement",
    "details.advanced": "Avancé",
    "details.copy": "Copier",
    "details.peers": "Personnes",
    "details.column.address": "Adresse",
    "details.column.state": "État",
    "details.column.client": "Logiciel",
    "details.column.have": "Ils ont",
    "details.added": "Ajouté : {date}",
    "details.added_unknown": "Ajouté : —",
    "details.ratio": "Envoyé : {ratio} du volume téléchargé",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Ne compte que pour les trackers privés",
    "details.advanced_hint": "hachage, trackers, personnes",
    "details.hash": "Hachage",
    "details.trackers": "Trackers",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Actualisation",
    "tracker.working": "Fonctionne",
    "tracker.error": "Erreur : {error}",
    "tracker.error_code": "code {code}",
    "tracker.not_contacted": "Pas encore contacté",

    # Окно «Добавить торрент».
    "add.title": "Ajouter un torrent",
    "add.magnet_title": "Lien magnet",  # вместо названия, если в ссылке его нет
    "add.save_to": "Enregistrer dans",
    "add.subfolder": "Mettre dans un dossier à part",
    "add.subfolder_named": "Mettre dans un dossier à part « {name} »",
    "add.subfolder_hint": "Si désactivé, les fichiers vont directement dans le dossier choisi",
    "add.select_all": "Tout sélectionner",
    "add.clear_all": "Tout désélectionner",
    "add.start": "Démarrer tout de suite",
    "add.first": "Télécharger en premier",
    "add.button": "Ajouter",
    "add.no_files_yet": ("La liste des fichiers apparaîtra quand l’application aura les infos "
                         "du torrent"),
    "add.selected": "Sélection : {selected} sur {total}",

    # Окно «Настройки».
    "settings.title": "Paramètres",
    "settings.section.general": "Général",
    "settings.section.speed": "Vitesse",
    "settings.section.appearance": "Apparence",
    "settings.section.expert": "Avancé",
    "settings.save": "Enregistrer",
    # «Основные».
    "settings.dir": "Dossier de téléchargement",
    "settings.subfolder": "Mettre chaque torrent dans son propre dossier",
    "settings.subfolder_hint": "Modifiable pour chaque torrent au moment de l’ajout",
    "settings.tray": "Réduire dans la zone de notification à la fermeture",
    "settings.tray_hint": ("Les téléchargements continuent ; pour quitter, utilisez le "
                           "menu de l’icône près de l’horloge"),
    "settings.assoc": "Ouvrir les fichiers .torrent et les liens magnet avec cette application",
    "settings.updates": "Rechercher les mises à jour automatiquement",
    "settings.updates_hint": ("Une fois par jour ; une mise à jour n’est installée "
                              "qu’avec votre accord"),
    "shutdown.action": "Éteindre l’ordinateur quand tout est téléchargé",
    "shutdown.title": "Arrêt de l’ordinateur",
    "shutdown.countdown": "Tout est téléchargé. L’ordinateur s’éteindra dans {seconds} s.",
    "shutdown.nothing": "Aucun téléchargement en cours.",
    "settings.keep_awake": "Empêcher la mise en veille de l’ordinateur pendant les téléchargements",
    "settings.keep_awake_hint": "Le partage et les torrents en pause n’empêchent pas la mise en veille",
    # «Скорость».
    "settings.limits": "Limites de vitesse",
    "settings.limit_down": "Limiter le téléchargement à",
    "settings.limit_up": "Limiter l’envoi à",
    "settings.no_limit": "sans limite",
    "settings.queue": "Nombre de torrents actifs en même temps",
    "settings.max_down": "Télécharger en même temps",
    "settings.max_seed": "Partager en même temps",
    "settings.max_total": "Actifs au total",
    "settings.queue_hint": ("Les autres restent « En attente » et démarrent d’eux-mêmes "
                            "quand un autre se termine"),
    # «Внешний вид».
    "settings.language": "Langue",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Comme Windows — {name}",
    "theme.dark": "Sombre",
    "theme.light": "Clair",
    "theme.system": "Comme Windows",
    "settings.accent": "Couleur d’accentuation",
    "accent.teal": "Bleu canard",
    "accent.blue": "Bleu",
    "accent.purple": "Violet",
    "accent.orange": "Orange",
    "accent.pink": "Rose",
    "settings.text_size": "Taille du texte",
    "text_size.normal": "Normale",
    "text_size.large": "Grande",
    "settings.appearance_hint": ("Les changements s’appliquent tout de suite ; "
                                 "« Annuler » rétablit l’ancien aspect"),
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Port",
    "settings.port_placeholder": "choisi automatiquement",
    "settings.port_hint": "0 — choisir automatiquement",
    "settings.port_error": "Port : 0 ou un nombre de {low} à {high}",
    "settings.encryption": "Chiffrement",
    "encryption.prefer": "Préférer",
    "encryption.require": "Exiger",
    "settings.encryption_hint": ("« Exiger » — connexions chiffrées uniquement, mais "
                                 "moins de personnes"),
    "settings.dht": "DHT",
    "settings.dht_hint": "Trouver des personnes sans tracker",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Trouver des personnes sur votre réseau local",
    "settings.upnp": "UPnP et NAT-PMP",
    "settings.upnp_hint": "Ouvrir le port sur le routeur automatiquement",
    "hide.title": "Masquer mon adresse",
    "hide.intro": "Les autres personnes et les trackers verront l’adresse du VPN ou du proxy, pas la vôtre.",
    "hide.off": "Ne pas masquer",
    "hide.vpn": "Via le VPN",
    "hide.proxy": "Via un proxy SOCKS5",
    "hide.vpn_label": "Connexion",
    "hide.vpn_missing": "{name} — non connecté",
    "hide.vpn_none": "Choisissez la connexion VPN",
    "hide.vpn_hint": "Si la connexion tombe, les torrents sont mis en pause et reprennent à son retour. La plupart des VPN font aussi passer le DNS par eux ; si le vôtre ne le fait pas, votre fournisseur peut voir les noms des trackers.",
    "hide.proxy_host": "Adresse",
    "hide.proxy_port": "Port",
    "hide.proxy_user": "Identifiant",
    "hide.proxy_password": "Mot de passe",
    "hide.proxy_password_again": "Le mot de passe enregistré n’a pas pu être lu — saisissez-le de nouveau",
    "hide.proxy_error": "Saisissez l’adresse du proxy et un port de 1 à 65535",
    "hide.check": "Vérifier",
    "hide.checking": "Vérification…",
    "hide.result.ok": "Le proxy fonctionne",
    "hide.result.no_udp": "Ce proxy ne transmet pas l’UDP : les torrents sans tracker ne trouveront pas de personnes, les autres en trouveront peut-être moins. Pour une vitesse maximale, utilisez un VPN ou « Ne pas masquer ».",
    "hide.result.auth_failed": "Identifiant ou mot de passe incorrect",
    "hide.result.unreachable": "Le proxy ne répond pas : {error}",
    "hide.result.not_socks5": "Cette adresse n’est pas un proxy SOCKS5",
    "hide.after_save": "Les réglages sont enregistrés, mais le proxy pose problème. {result}",
    "hide.mapping_off": "UPnP et la recherche sur le réseau local sont désactivés tant que votre adresse est masquée",
    "hide.anonymous": "Mode anonyme : ne pas révéler le nom et la version de l’application",
    "hide.anonymous_hint": "Certains trackers privés n’aiment pas les clients sans nom",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("C’est fait. Si les fichiers .torrent s’ouvrent avec une autre application, "
                   "Windows vous demandera d’en choisir une — choisissez « {app} »."),
    "assoc.already": ("C’est fait. Les fichiers .torrent s’ouvrent avec « {app} ». "
                      "La première fois que vous cliquerez sur un lien magnet, le navigateur "
                      "demandera l’autorisation — c’est normal."),
    "assoc.failed": "Impossible d’enregistrer l’application : {error}",
    "assoc.settings_failed": "Impossible d’ouvrir les paramètres de Windows : {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Fichier torrent ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Supprimer aussi les fichiers téléchargés (vers la Corbeille)",
    "remove.no_bin": ("Ce lecteur n’a pas de Corbeille : les fichiers seront supprimés "
                      "définitivement. Supprimer ?"),
    "remove.button": "Retirer",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Supprimer définitivement",
    "remove.more": "… et {n} autres",
    "remove.recycle_failed": "Impossible de déplacer vers la Corbeille",
    "remove.delete_failed": "Impossible de supprimer",
    "remove.shared": ("D’autres torrents de la liste ont besoin de ces fichiers, ils ont donc "
                      "été laissés en place :"),
    "remove.left": "{failure} ({error}). Les fichiers sont restés en place :",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Chemin introuvable : {path}",
    "recycle.no_bin": "{path} n’a pas de Corbeille, suppression annulée",
    "recycle.busy": ("Les fichiers sont en cours d’utilisation ; impossible de les "
                     "déplacer vers la Corbeille (code {code})"),
    "recycle.failed_code": "Impossible de déplacer vers la Corbeille (code {code})",
    "recycle.aborted": "Le déplacement vers la Corbeille a été interrompu",
    "recycle.failed_path": "Impossible de déplacer vers la Corbeille : {path}",

    # Обновление программы.
    "update.no_network": ("Impossible de rechercher les mises à jour : GitHub est "
                          "injoignable. Réessayez plus tard."),
    "update.up_to_date": "Vous avez la dernière version ({version}).",
    "update.not_authentic": ("La mise à jour a échoué au contrôle d’authenticité et ne sera "
                             "pas installée."),
    "update.download_failed": "Impossible de télécharger la mise à jour. Réessayez plus tard.",
    "update.launch_failed": "Impossible de lancer l’installation de la mise à jour.",
    "update.available": "Mise à jour disponible",
    "update.version": "La version {version} est disponible (vous avez la {current}).",
    "update.now": "Mettre à jour",
    "update.later": "Plus tard",
    "update.downloading": "Téléchargement de la mise à jour…",

    # Значок в трее.
    "tray.open": "Ouvrir",
    "tray.pause_all": "Tout mettre en pause",
    "tray.resume_all": "Tout reprendre",
    "tray.finished": "Téléchargé : {name}",
    "tray.watch_added": "Ajouté depuis le dossier : {names}",
    "privacy.vpn": "Via le VPN",
    "privacy.vpn_down": "VPN déconnecté — torrents en pause",
    "privacy.proxy": "Via le proxy",
    "privacy.proxy_down": "Le proxy ne répond pas",
    "tray.vpn_down": "VPN déconnecté : les torrents sont en pause jusqu’à son retour.",
    "tray.vpn_up": "Le VPN est revenu : les torrents reprennent.",
    "tray.finished_programs": "Téléchargé : {name}. Ses programmes n’ont pas été téléchargés. Cliquez pour les voir.",
    "tray.programs": "« {name} » contient des programmes, qui ne sont pas téléchargés. Cliquez pour les voir.",
    "tray.update": "{app} {version}. Cliquez pour mettre à jour.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Connecté à 0 personne», «Connecté à 1 personne», «Connecté à 5 personnes».
    "people.count": ("Connecté à {n} personne", "Connecté à {n} personnes"),
    # «5,7 Go (2 fichiers)».
    "add.files_summary": ("{size} ({n} fichier)", "{size} ({n} fichiers)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("Retirer {n} torrent de la liste ?",
                       "Retirer {n} torrents de la liste ?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — {n} fichier de ce torrent (rien d’autre n’est touché dans le "
                        "dossier)",
                        "{path} — {n} fichiers de ce torrent (rien d’autre n’est touché dans le "
                        "dossier)"),
}


# Две формы: 0 и 1 / остальные.
plural_index = zero_one_other


NUMBERS = {
    "decimal": ",",
    "units": ("o", "Ko", "Mo", "Go", "To", "Po"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": f"{{n}}{NBSP}%",
    # Время до конца: «8 s», «10 min 23 s», «2 h 41 min 05 s», «3 j 4 h».
    "eta": {
        "s": f"{{s}}{NBSP}s",
        "ms": f"{{m}}{NBSP}min {{s:02d}}{NBSP}s",
        "hms": f"{{h}}{NBSP}h {{m:02d}}{NBSP}min {{s:02d}}{NBSP}s",
        "dh": f"{{d}}{NBSP}j {{h}}{NBSP}h",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# seed(s), semeur(s), pair(s), DHT, hachage, hash, ratio, tracker, traqueur.
FORBIDDEN: tuple[str, ...] = ("seed", "semeur", "pair", "dht", "hachage", "hash", "ratio",
                              "tracker", "traqueur")
