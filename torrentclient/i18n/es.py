"""Испанский словарь.

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«ты» (как в испанской Windows), без жаргона на главном экране: «Compartiendo», а не
«Sembrando». Термины: torrent, enlace magnet, compartir (раздача), cola, prioridad, personas
(участники), Pausar/Reanudar, Quitar (из списка) и Eliminar (файлы), Papelera de reciclaje.
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import one_other

NBSP = " "

NAME = "Español"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} ya se está ejecutando, pero todavía no responde; puede que "
                           "aún se esté iniciando. Espera un momento y vuelve a intentarlo."),
    "app.crash": "Algo salió mal:\n{error}\n\nLos detalles se guardaron en el registro.",
    "app.mutex_failed": "No se pudo crear el mutex (código {code})",
    "app.pipe_failed": "No se pudo abrir la canalización: {error}",
    "app.about": "{app} {version}\n\nAutor: {author}\nCódigo fuente: {url}",

    # Общие кнопки.
    "button.cancel": "Cancelar",
    "button.browse": "Examinar…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Obteniendo datos",
    "state.checking": "Comprobando",
    "state.downloading": "Descargando",
    "state.seeding": "Completado",
    "state.paused": "En pausa",
    "state.queued": "En cola",
    "state.error": "Error",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Obteniendo los datos del torrent…",
    "status.checking": "Comprobando los archivos descargados…",
    "status.searching": "Buscando de quién descargar…",
    "status.stalled": "Esperando a otras personas…",
    "status.downloading": "Descargando",
    "status.seeding": "Compartiendo con otros",
    "status.paused": "Pausado por ti",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Empezará a compartir cuando le toque",
    "status.queued_after": "Seguirá después de “{name}”",
    "status.queued": "Empezará cuando terminen otros",
    "size.of": "{done} de {total}",
    "status.remaining": "Quedan {eta}",

    # Ошибка торрента.
    "error.no_access": "Sin acceso a la carpeta {path}",
    "error.not_found": "No se encontró la carpeta: {path}",
    "error.disk_full": "El disco está lleno",
    "error.other": "Error: {error}",

    # Строка размера карточки.
    "size.unknown": "Tamaño aún desconocido",
    "size.done": "Completado · {size}",

    # Торрент потерял папку.
    "relocate.note": ("No se puede acceder a los archivos de la carpeta anterior. Elige una "
                      "carpeta nueva: si moviste los archivos allí, se encontrarán; si no, la "
                      "descarga empezará de nuevo."),
    "relocate.button": "Elegir otra carpeta",
    "relocate.choose": "Elegir carpeta…",

    # Кнопки на карточке торрента.
    "action.pause": "Pausar",
    "action.resume": "Reanudar",
    "action.folder": "Abrir carpeta",
    "action.more": "Más",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Descargar primero",
    "menu.priority": "Prioridad",
    "add.category": "Categoría",
    "category.auto": "Decidir automáticamente",
    "category.none": "Sin categoría",
    "sidebar.categories": "Categorías",
    "status.moving": "Moviendo archivos…",
    "move.failed": "No se pudo mover “{name}”: {error}. El torrent se quedó donde estaba.",
    "move.hint.menu": "Puedes volver a intentarlo desde el menú del torrent: “Mover a la carpeta de destino”.",
    "move.hint.category": "Para volver a intentarlo, elige la categoría otra vez.",
    "move.reason.exists": "en la carpeta ya hay archivos con los mismos nombres",
    "move.reason.disk_full": "el disco está lleno",
    "move.reason.no_access": "no hay acceso a la carpeta",
    "move.reason.not_found": "no se encontró la carpeta",
    "menu.category": "Categoría",
    "menu.move_to_target": "Mover a la carpeta de destino",
    "settings.section.categories": "Categorías",
    "settings.incomplete": "Mientras se descarga, mantener los archivos en una carpeta",
    "settings.incomplete_hint": "Al terminar, la aplicación los moverá a la carpeta de la categoría",
    "settings.watch": "Añadir archivos .torrent desde una carpeta",
    "settings.watch_hint": "Un nuevo .torrent en esta carpeta se añadirá solo",
    "categories.hint": "La aplicación sugiere una categoría según el contenido del torrent y guarda los archivos en su carpeta.",
    "categories.add": "Añadir categoría",
    "categories.name": "Nombre",
    "categories.folder": "Carpeta",
    "categories.remove": "Quitar",
    "category.default.video": "Películas",
    "category.default.audio": "Música",
    "category.default.programs": "Programas",
    "category.default.books": "Libros",
    "category.default.other": "Otros",
    "share.action": "Compartir…",
    "share.title": "Compartir con amigos",
    "share.intro": "Elige un archivo o una carpeta: la aplicación crea un torrent con ellos y te da un enlace para un amigo.",
    "share.pick_file": "Elegir archivo…",
    "share.pick_folder": "Elegir carpeta…",
    "share.create": "Crear y compartir",
    "share.preparing": "Preparando para compartir… {percent} %",
    "share.copy": "Copiar",
    "share.close": "Cerrar",
    "share.failed": "No se pudo crear el torrent: {error}",
    "share.hint": "Solo podrá obtener los archivos quien tenga este enlace. Ábrelo en Sparrow Torrent. Mientras el torrent esté en la lista y la aplicación esté en marcha, tu amigo puede descargar. Si tu proveedor cambia tu dirección, copia el enlace de nuevo.",
    "share.no_proxy": "Nadie podrá conectarse contigo a través de un proxy: en el modo “A través de un proxy” no se puede compartir.",
    "share.vpn_hint": "Tu amigo solo podrá conectarse si tu VPN permite conexiones entrantes.",
    "share.address_unknown": "Todavía no se conoce tu dirección — espera un minuto.",
    "share.home_only": "Todavía no se conoce tu dirección de internet: por ahora el enlace solo funcionará para amigos de tu red doméstica.",
    "share.port_open": "Dirección {address}, el puerto {port} está abierto en el router.",
    "share.port_closed": "Dirección {address}. No se pudo abrir el puerto {port} en el router — puede que tu amigo no logre conectarse. Activa UPnP en el router o abre el puerto {port} manualmente.",
    "share.address": "Dirección {address}, puerto {port}.",
    "menu.copy_share_link": "Copiar enlace para un amigo",
    "status.link_only": "Compartido solo por enlace",
    "menu.watch": "Ver",
    "menu.watch_start": "Ver mientras se descarga",
    "status.stream_preparing": "Preparando para ver… {percent}",
    "status.stream_ready": "Listo para ver",
    "watch.failed": "No se pudo abrir el archivo: {error}",
    "menu.seed_limit": "Compartir hasta",
    "seed.title": "Compartir hasta",
    "seed.default": "Como en Configuración",
    "seed.none": "Sin límite",
    "seed.ratio1": "Hasta compartir tanto como pesa",
    "seed.24h": "24 horas",
    "seed.7d": "7 días",
    "seed.after": "Después:",
    "seed.after_pause": "pausar",
    "seed.after_remove": "quitar de la lista (los archivos se quedan)",
    "status.seed_done": "Compartir terminado",
    "menu.copy_magnet": "Copiar enlace magnet",
    "menu.recheck": "Comprobar archivos",
    "menu.remove": "Quitar…",
    "menu.open_folder_failed": "No se pudo abrir la carpeta {path}: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Alta",
    "priority.normal": "Normal",
    "priority.low": "Baja",
    "priority.skip": "No descargar",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Mixta",
    "programs.program_tip": "Programa: se ejecuta con doble clic",
    "programs.disguised_tip": "Este archivo se hace pasar por otro, pero es un programa",
    "programs.found": "Este torrent contiene programas: {names}. No se descargarán.",
    "programs.will_download": "Los programas de este torrent se descargarán.",
    "programs.download": "Descargarlos también",
    "programs.more": "{names} y {count} más",
    "programs.disguised": "Cuidado: hay programas que se hacen pasar por otros archivos: {names}. Solo se pueden marcar a mano.",
    "priority.hint.high": "Alta — empieza enseguida; los demás esperan",
    "priority.hint.normal": "Normal — espera su turno",
    "priority.hint.low": "Baja — empieza cuando termina otro",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Todos",
    "filter.downloading": "Descargando",
    "filter.seeding": "Compartiendo",
    "filter.paused": "En pausa",
    "filter.queued": "En cola",
    "filter.error": "Con errores",
    "sidebar.title": "Torrents",
    "sidebar.speed_now": "Velocidad actual",
    "sidebar.speed_in": "descarga",
    "sidebar.speed_out": "subida",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Añadir torrent…",
    "main.add_magnet": "Añadir por enlace…",
    "main.settings": "Configuración…",
    "main.check_updates": "Buscar actualizaciones…",
    "main.about": "Acerca de",
    "main.exit": "Salir",
    "main.add_button": "Añadir torrent",
    "main.magnet_button": "Por enlace",
    "main.remove_button": "Quitar",
    "main.search": "Buscar por nombre",
    "main.menu": "Configuración y menú",
    "main.sort": "Ordenar:",
    "main.settings_save_failed": "No se pudo guardar la configuración en el disco.",
    "main.open_failed": "No se pudo abrir el torrent: {error}",
    "main.already_added": "Este torrent ya está en la lista",
    "main.file_filter": "Archivos torrent (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Añadir por enlace",
    "magnet.label": "Enlace magnet o dirección .torrent:",
    "link.not_link": "Esto no es un enlace. Pega un enlace magnet o una dirección .torrent que empiece por http:// o https://",
    "link.fetching": "Descargando el torrent…",
    "link.not_torrent": "El enlace no lleva a un torrent. Si el sitio pide iniciar sesión, descarga el archivo en el navegador y ábrelo en Sparrow Torrent.",
    "link.failed": "No se pudo descargar el torrent: {error}",
    "link.vpn_missing": "La VPN no está conectada: Sparrow Torrent no descarga por enlace sin ella.",
    "link.reason.http": "el sitio respondió con el error {code}",
    "link.reason.too_big": "el archivo es demasiado grande",
    "link.reason.timeout": "el sitio no respondió a tiempo",
    "link.reason.redirects": "el sitio redirigió demasiadas veces a otra dirección",
    "link.reason.bad_redirect": "el sitio redirigió a una dirección que Sparrow Torrent no abre",
    "link.reason.proxy_unreachable": "el proxy no responde",
    "link.reason.proxy_login": "el proxy no aceptó el usuario o la contraseña",
    "link.reason.proxy_refused": "el proxy no pudo conectarse con el sitio",
    "link.reason.not_socks5": "no es un proxy SOCKS5",
    "link.reason.cut_short": "la descarga se interrumpió",
    "link.reason.bad_link": "el enlace no es correcto",
    "link.reason.not_found": "no se encontró el sitio — revisa la conexión a internet",
    "link.reason.certificate": "el sitio mostró un certificado en el que no se puede confiar",
    "import.action": "Traer desde otro programa…",
    "import.title": "Traer torrents desde otro programa",
    "import.nothing": "No se encontró qBittorrent, uTorrent ni BitTorrent en este equipo",
    "import.close_program": "Cierra {program} para traer sus torrents",
    "import.sqlite": "Esta versión de {program} guarda los torrents en una base de datos: Sparrow Torrent aún no puede leerla",
    "import.recheck": "Comprobar de nuevo",
    "import.button": "Traer ({count})",
    "import.state.seeding": "compartiendo",
    "import.state.paused": "en pausa",
    "import.state.downloading": "descargando",
    "import.present": "ya está en Sparrow Torrent",
    "import.missing": "archivos no encontrados",
    "import.broken": "no se puede leer",
    "import.done": "Torrents traídos: {count}. Siguen en {program}: quítalos allí cuando compruebes que todo está en su sitio.",
    "import.failed_some": "No se pudieron traer: {count} (los detalles están en el registro).",
    "import.nothing_new": "No se trajo nada: estos torrents ya están en Sparrow Torrent",
    "import.offer": "Se encontraron torrents en {program}: {count}. ¿Quieres traerlos a Sparrow Torrent?",
    "import.offer_yes": "Traer…",
    "import.offer_no": "No, gracias",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Más recientes primero",
    "sort.name": "Por nombre",
    "sort.size": "Por tamaño",
    "sort.progress": "Por progreso",
    "sort.priority": "Por prioridad",

    # Пустой список.
    "empty.title": "Aquí aparecerán tus descargas",
    "empty.hint": "o arrastra un archivo .torrent a la ventana",
    "empty.nothing_found": "No se encontró nada",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Conectando…",
    "connection.online": "Conectado",
    "connection.no_incoming": "Sin conexiones entrantes — las descargas pueden ir más lentas",
    "connection.offline": "Sin conexión",
    "connection.no_incoming_tip": ("La velocidad puede ser menor. Activa UPnP en el router o "
                                   "abre el puerto {port} manualmente."),
    "connection.offline_tip": "No se puede contactar con nadie. Comprueba tu conexión a internet.",
    "limit.tip": "Haz clic para cambiar el límite",
    "quiet.title": "Modo silencioso",
    "quiet.schedule": "Según horario: de",
    "quiet.until": "a",
    "quiet.hint": "La tortuga de la parte inferior de la ventana activa y desactiva el modo silencioso a mano, hasta el siguiente cambio del horario.",
    "quiet.tip_on": "Modo silencioso activado: ↓ {down}, ↑ {up}. Haz clic para desactivarlo.",
    "quiet.tip_off": "Modo silencioso: ↓ {down}, ↑ {up}. Haz clic para activarlo.",
    "limit.none": "Sin límite",
    "limit.current": "(límite {speed})",
    # «412 GB libres en D:»; без буквы диска — «412 GB libres en el disco».
    "space.free_drive": "{size} libres en {drive}",
    "space.free_place": "{size} libres en {place}",
    "space.disk": "el disco",
    "space.enough": "{free} — suficiente",
    "space.short": "No hay espacio suficiente: faltan {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Archivos",
    "details.details": "Detalles",
    "details.column.name": "Nombre",
    "details.column.size": "Tamaño",
    "details.column.done": "Progreso",
    "details.column.priority": "Prioridad",
    "details.location": "Ubicación",
    "details.advanced": "Avanzado",
    "details.copy": "Copiar",
    "details.peers": "Personas",
    "details.column.address": "Dirección",
    "details.column.state": "Estado",
    "details.column.client": "Programa",
    "details.column.have": "Tienen",
    "details.added": "Añadido: {date}",
    "details.added_unknown": "Añadido: —",
    "details.ratio": "Subido: {ratio} de lo descargado",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Solo importa en trackers privados",
    "details.advanced_hint": "hash, trackers, personas",
    "details.hash": "Hash",
    "details.trackers": "Trackers",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Actualizando",
    "tracker.working": "Funciona",
    "tracker.error": "Error: {error}",
    "tracker.error_code": "código {code}",
    "tracker.not_contacted": "Aún sin contactar",

    # Окно «Добавить торрент».
    "add.title": "Añadir torrent",
    "add.magnet_title": "Enlace magnet",  # вместо названия, если в ссылке его нет
    "add.save_to": "Guardar en",
    "add.subfolder": "Poner en una carpeta aparte",
    "add.subfolder_named": "Poner en una carpeta aparte “{name}”",
    "add.subfolder_hint": "Si lo desactivas, los archivos irán directamente a la carpeta elegida",
    "add.select_all": "Seleccionar todo",
    "add.clear_all": "Deseleccionar todo",
    "add.start": "Empezar ya",
    "add.first": "Descargar primero",
    "add.button": "Añadir",
    "add.no_files_yet": ("La lista de archivos aparecerá cuando el programa obtenga los datos "
                         "del torrent"),
    "add.selected": "Seleccionados: {selected} de {total}",

    # Окно «Настройки».
    "settings.title": "Configuración",
    "settings.section.general": "General",
    "settings.section.speed": "Velocidad",
    "settings.section.appearance": "Apariencia",
    "settings.section.expert": "Avanzado",
    "settings.save": "Guardar",
    # «Основные».
    "settings.dir": "Carpeta de descargas",
    "settings.subfolder": "Poner cada torrent en su propia carpeta",
    "settings.subfolder_hint": "Puedes cambiarlo para cada torrent al añadirlo",
    "settings.tray": "El botón Cerrar minimiza al área de notificación",
    "settings.tray_hint": ("Las descargas siguen; para salir, usa el menú del icono junto al "
                           "reloj"),
    "settings.assoc": "Abrir archivos .torrent y enlaces magnet con este programa",
    "settings.updates": "Buscar actualizaciones automáticamente",
    "settings.updates_hint": "Una vez al día; una actualización solo se instala si aceptas",
    "shutdown.action": "Apagar el equipo cuando todo se haya descargado",
    "shutdown.title": "Apagado del equipo",
    "shutdown.countdown": "Todo descargado. El equipo se apagará en {seconds} s.",
    "shutdown.nothing": "Ahora mismo no se está descargando nada.",
    "settings.keep_awake": "No dejar que el equipo se suspenda mientras haya descargas",
    "settings.keep_awake_hint": "Compartir y los torrents en pausa no impiden que se suspenda",
    # «Скорость».
    "settings.limits": "Límites de velocidad",
    "settings.limit_down": "Limitar la descarga a",
    "settings.limit_up": "Limitar la subida a",
    "settings.no_limit": "sin límite",
    "settings.queue": "Cuántos torrents funcionan a la vez",
    "settings.max_down": "Descargar a la vez",
    "settings.max_seed": "Compartir a la vez",
    "settings.max_total": "Activos en total",
    "settings.queue_hint": ("Los demás esperan “En cola” y empiezan solos cuando termina "
                            "otro"),
    # «Внешний вид».
    "settings.language": "Idioma",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Igual que Windows — {name}",
    "theme.dark": "Oscuro",
    "theme.light": "Claro",
    "theme.system": "Igual que Windows",
    "settings.accent": "Color de énfasis",
    "accent.teal": "Verde azulado",
    "accent.blue": "Azul",
    "accent.purple": "Morado",
    "accent.orange": "Naranja",
    "accent.pink": "Rosa",
    "settings.text_size": "Tamaño del texto",
    "text_size.normal": "Normal",
    "text_size.large": "Grande",
    "settings.appearance_hint": ("Los cambios se ven al instante; “Cancelar” devuelve el "
                                 "aspecto anterior"),
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Puerto",
    "settings.port_placeholder": "se elegirá automáticamente",
    "settings.port_hint": "0 — elegir automáticamente",
    "settings.port_error": "Puerto: 0 o un número de {low} a {high}",
    "settings.encryption": "Cifrado",
    "encryption.prefer": "Preferir",
    "encryption.require": "Exigir",
    "settings.encryption_hint": "“Exigir” — solo conexiones cifradas, pero con menos personas",
    "settings.dht": "DHT",
    "settings.dht_hint": "Buscar personas sin tracker",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Buscar personas en tu red doméstica",
    "settings.upnp": "UPnP y NAT-PMP",
    "settings.upnp_hint": "Abrir el puerto en el router automáticamente",
    "hide.title": "Ocultar mi dirección",
    "hide.intro": "Otras personas y los trackers verán la dirección de la VPN o del proxy, no la tuya.",
    "hide.off": "No ocultar",
    "hide.vpn": "A través de VPN",
    "hide.proxy": "A través de un proxy SOCKS5",
    "hide.vpn_label": "Conexión",
    "hide.vpn_missing": "{name} — sin conexión",
    "hide.vpn_none": "Elige la conexión VPN",
    "hide.vpn_hint": "Si la conexión se cae, los torrents se pausan y continúan cuando vuelva. La mayoría de las VPN pasan también el DNS por ellas; si la tuya no lo hace, tu proveedor puede ver los nombres de los trackers.",
    "hide.proxy_host": "Dirección",
    "hide.proxy_port": "Puerto",
    "hide.proxy_user": "Usuario",
    "hide.proxy_password": "Contraseña",
    "hide.proxy_password_again": "No se pudo leer la contraseña guardada: introdúcela de nuevo",
    "hide.proxy_error": "Introduce la dirección del proxy y un puerto del 1 al 65535",
    "hide.check": "Comprobar",
    "hide.checking": "Comprobando…",
    "hide.result.ok": "El proxy funciona",
    "hide.result.no_udp": "Este proxy no admite UDP: los torrents sin tracker no encontrarán personas y los demás pueden encontrar menos. Para la máxima velocidad usa una VPN o “No ocultar”.",
    "hide.result.auth_failed": "Usuario o contraseña incorrectos",
    "hide.result.unreachable": "El proxy no responde: {error}",
    "hide.result.not_socks5": "Esta dirección no es un proxy SOCKS5",
    "hide.after_save": "Los ajustes se han guardado, pero algo falla con el proxy. {result}",
    "hide.mapping_off": "UPnP y la búsqueda en la red doméstica están desactivados mientras tu dirección esté oculta",
    "hide.anonymous": "Modo anónimo: no mostrar el nombre ni la versión de la aplicación",
    "hide.anonymous_hint": "A algunos trackers privados no les gustan los clientes sin nombre",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Listo. Si los archivos .torrent se abren con otro programa, Windows te "
                   "pedirá que elijas uno — elige “{app}”."),
    "assoc.already": ("Listo. Los archivos .torrent se abren con “{app}”. La primera vez que "
                      "hagas clic en un enlace magnet, el navegador pedirá permiso — es "
                      "normal."),
    "assoc.failed": "No se pudo registrar el programa: {error}",
    "assoc.settings_failed": "No se pudo abrir la configuración de Windows: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Archivo torrent ({app})",

    # Удаление торрентов.
    "remove.checkbox": ("Eliminar también los archivos descargados (moverlos a la Papelera de "
                        "reciclaje)"),
    "remove.no_bin": ("Esta unidad no tiene Papelera de reciclaje, así que los archivos se "
                      "eliminarán para siempre. ¿Eliminar?"),
    "remove.button": "Quitar",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Eliminar definitivamente",
    "remove.more": "… y {n} más",
    "remove.recycle_failed": "No se pudo mover a la Papelera de reciclaje",
    "remove.delete_failed": "No se pudo eliminar",
    "remove.shared": ("Otros torrents de la lista necesitan estos archivos, así que se dejaron "
                      "en su sitio:"),
    "remove.left": "{failure} ({error}). Los archivos se quedaron en su sitio:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "No se encontró la ruta: {path}",
    "recycle.no_bin": "{path} no tiene Papelera de reciclaje; eliminación cancelada",
    "recycle.busy": ("Los archivos están en uso; no se pudieron mover a la Papelera de "
                     "reciclaje (código {code})"),
    "recycle.failed_code": "No se pudo mover a la Papelera de reciclaje (código {code})",
    "recycle.aborted": "Se interrumpió el traslado a la Papelera de reciclaje",
    "recycle.failed_path": "No se pudo mover a la Papelera de reciclaje: {path}",

    # Обновление программы.
    "update.no_network": ("No se pudo buscar actualizaciones: no hay conexión con GitHub. "
                          "Inténtalo más tarde."),
    "update.up_to_date": "Tienes la última versión ({version}).",
    "update.not_authentic": ("La actualización no superó la comprobación de autenticidad y no "
                             "se instalará."),
    "update.download_failed": "No se pudo descargar la actualización. Inténtalo más tarde.",
    "update.launch_failed": "No se pudo iniciar el instalador de la actualización.",
    "update.available": "Actualización disponible",
    "update.version": "Ya está disponible la versión {version} (tienes la {current}).",
    "update.now": "Actualizar ahora",
    "update.later": "Más tarde",
    "update.downloading": "Descargando la actualización…",

    # Значок в трее.
    "tray.open": "Abrir",
    "tray.pause_all": "Pausar todo",
    "tray.resume_all": "Reanudar todo",
    "tray.finished": "Descargado: {name}",
    "tray.watch_added": "Añadido desde la carpeta: {names}",
    "privacy.vpn": "A través de VPN",
    "privacy.vpn_down": "VPN desconectada: torrents en pausa",
    "privacy.proxy": "A través del proxy",
    "privacy.proxy_down": "El proxy no responde",
    "tray.vpn_down": "VPN desconectada: los torrents están en pausa hasta que vuelva.",
    "tray.vpn_up": "La VPN volvió: los torrents continúan.",
    "tray.finished_programs": "Descargado: {name}. Sus programas no se descargaron: haga clic para verlos.",
    "tray.programs": "“{name}” contiene programas: no se descargan. Haga clic para verlos.",
    "tray.update": "{app} {version}. Haz clic para actualizar.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Conectado a 1 persona», «Conectado a 5 personas».
    "people.count": ("Conectado a {n} persona", "Conectado a {n} personas"),
    # «5,7 GB (2 archivos)».
    "add.files_summary": ("{size} ({n} archivo)", "{size} ({n} archivos)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("¿Quitar {n} torrent de la lista?", "¿Quitar {n} torrents de la lista?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — {n} archivo de este torrent (no se toca nada más de la "
                        "carpeta)",
                        "{path} — {n} archivos de este torrent (no se toca nada más de la "
                        "carpeta)"),
}


# Две формы: 1 / остальные (и 0).
plural_index = one_other


NUMBERS = {
    "decimal": ",",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": f"{{n}}{NBSP}%",
    # Время до конца: «8 s», «10 min 23 s», «2 h 41 min 05 s», «3 d 4 h».
    "eta": {
        "s": f"{{s}}{NBSP}s",
        "ms": f"{{m}}{NBSP}min {{s:02d}}{NBSP}s",
        "hms": f"{{h}}{NBSP}h {{m:02d}}{NBSP}min {{s:02d}}{NBSP}s",
        "dh": f"{{d}}{NBSP}d {{h}}{NBSP}h",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# semilla(s), sembrar/sembrando, siembra, pares, DHT, hash, proporción, tracker, rastreador.
FORBIDDEN: tuple[str, ...] = ("semilla", "sembra", "siembr", "pares", "dht", "hash",
                              "proporción", "tracker", "rastreador")
