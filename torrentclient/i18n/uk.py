"""Украинский словарь.

Устройство — как в `ru.py`. Переведён смысл русских текстов простыми словами, без жаргона на
главном экране: «Роздається іншим», а не «Сідується». Термины: торент, magnet-посилання,
роздача, черга, пріоритет, учасники, Пауза/Продовжити, Видалити, Кошик, Параметри (как
в украинской Windows), Огляд…, Скасувати, Зберегти, область сповіщень (трей). Кавычки «…»,
апостроф — ’.
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import slavic

NBSP = " "

NAME = "Українська"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("Програма {app} уже запущена, але поки не відповідає — можливо, вона "
                           "ще запускається. Зачекайте трохи й спробуйте знову."),
    "app.crash": "Сталася непередбачена помилка:\n{error}\n\nПодробиці записано в журнал.",
    "app.mutex_failed": "Не вдалося створити м’ютекс (код {code})",
    "app.pipe_failed": "Не вдалося відкрити канал: {error}",
    "app.about": "{app} {version}\n\nАвтор: {author}\nВихідний код: {url}",

    # Общие кнопки.
    "button.cancel": "Скасувати",
    "button.browse": "Огляд…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Відомості",
    "state.checking": "Перевірка",
    "state.downloading": "Завантажується",
    "state.seeding": "Готово",
    "state.paused": "На паузі",
    "state.queued": "У черзі",
    "state.error": "Помилка",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Отримуємо відомості про торент…",
    "status.checking": "Перевіряємо завантажені файли…",
    "status.searching": "Шукаємо, у кого завантажити…",
    "status.stalled": "Чекаємо на учасників…",
    "status.downloading": "Завантажується",
    "status.seeding": "Роздається іншим",
    "status.paused": "Зупинено вручну",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Роздача почнеться, коли дійде черга",
    "status.queued_after": "Продовжить після «{name}»",
    "status.queued": "Почнеться, коли завершаться інші",
    "size.of": "{done} з {total}",
    "status.remaining": "Залишилося {eta}",

    # Ошибка торрента.
    "error.no_access": "Немає доступу до папки {path}",
    "error.not_found": "Папку не знайдено: {path}",
    "error.disk_full": "На диску закінчилося місце",
    "error.other": "Помилка: {error}",

    # Строка размера карточки.
    "size.unknown": "Розмір поки невідомий",
    "size.done": "Готово · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Завантажене в старій папці недоступне. Виберіть нову папку: якщо ви "
                      "перенесли туди файли, їх буде знайдено, інакше завантаження почнеться "
                      "заново."),
    "relocate.button": "Вибрати іншу папку",
    "relocate.choose": "Вибрати папку…",

    # Кнопки на карточке торрента.
    "action.pause": "Пауза",
    "action.resume": "Продовжити",
    "action.folder": "Відкрити папку",
    "action.more": "Ще",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Завантажувати першим",
    "menu.priority": "Пріоритет",
    "add.category": "Категорія",
    "category.auto": "Визначиться сама",
    "category.none": "Без категорії",
    "sidebar.categories": "Категорії",
    "status.moving": "Переносимо файли…",
    "move.failed": "Не вдалося перенести «{name}»: {error}. Торент залишився на попередньому місці.",
    "move.hint.menu": "Повторити можна в меню торента: «Перенести до папки призначення».",
    "move.hint.category": "Щоб повторити, виберіть категорію ще раз.",
    "move.reason.exists": "у папці вже є файли з такими іменами",
    "move.reason.disk_full": "на диску закінчилося місце",
    "move.reason.no_access": "немає доступу до папки",
    "move.reason.not_found": "папку не знайдено",
    "menu.category": "Категорія",
    "menu.move_to_target": "Перенести до папки призначення",
    "settings.section.categories": "Категорії",
    "settings.incomplete": "Поки завантажується — тримати файли в папці",
    "settings.incomplete_hint": "Готове програма сама перенесе до папки категорії",
    "settings.watch": "Додавати .torrent з папки",
    "settings.watch_hint": "Новий .torrent у цій папці додасться сам",
    "categories.hint": "Програма підказує категорію за вмістом торента, а файли кладе до її папки.",
    "categories.add": "Додати категорію",
    "categories.name": "Назва",
    "categories.folder": "Папка",
    "categories.remove": "Видалити",
    "category.default.video": "Фільми",
    "category.default.audio": "Музика",
    "category.default.programs": "Програми",
    "category.default.books": "Книги",
    "category.default.other": "Різне",
    "share.action": "Поділитися…",
    "share.title": "Поділитися з друзями",
    "share.intro": "Виберіть файл або папку: програма зробить із них торрент і дасть посилання для друга.",
    "share.pick_file": "Вибрати файл…",
    "share.pick_folder": "Вибрати папку…",
    "share.create": "Створити й роздати",
    "share.preparing": "Готуємо до роздачі… {percent} %",
    "share.copy": "Скопіювати",
    "share.close": "Закрити",
    "share.failed": "Не вдалося створити торрент: {error}",
    "share.hint": "Файли отримає лише той, хто має це посилання. Відкривайте його в Sparrow Torrent. Поки торрент у списку й програма працює, друг може завантажувати. Якщо провайдер змінить вашу адресу, посилання потрібно скопіювати знову.",
    "share.no_proxy": "Через проксі до вас ніхто не зможе підключитися: у режимі «Через проксі» поділитися не можна.",
    "share.vpn_hint": "Друг підключиться, лише якщо ваш VPN пропускає вхідні підключення.",
    "share.address_unknown": "Адреса ще не відома — зачекайте хвилину.",
    "share.home_only": "Адреса в інтернеті ще не відома: поки що посилання спрацює лише в друзів у вашій домашній мережі.",
    "share.port_open": "Адреса {address}, порт {port} відкрито на роутері.",
    "share.port_closed": "Адреса {address}. Порт {port} на роутері відкрити не вдалося — друг може не підключитися. Увімкніть UPnP на роутері або перенаправте порт {port}.",
    "share.address": "Адреса {address}, порт {port}.",
    "menu.copy_share_link": "Скопіювати посилання для друга",
    "status.link_only": "Роздається лише за посиланням",
    "menu.watch": "Дивитися",
    "menu.watch_start": "Дивитися під час завантаження",
    "status.stream_preparing": "Готуємо до перегляду… {percent}",
    "status.stream_ready": "Можна дивитися",
    "watch.failed": "Не вдалося відкрити файл: {error}",
    "menu.seed_limit": "Роздавати до",
    "seed.title": "Роздавати до",
    "seed.default": "Як у параметрах",
    "seed.none": "Без обмежень",
    "seed.ratio1": "Поки не віддам стільки ж",
    "seed.24h": "24 години",
    "seed.7d": "7 днів",
    "seed.after": "Потім:",
    "seed.after_pause": "поставити на паузу",
    "seed.after_remove": "прибрати зі списку (файли залишаються)",
    "status.seed_done": "Роздачу завершено",
    "menu.copy_magnet": "Копіювати magnet-посилання",
    "menu.recheck": "Перевірити файли",
    "menu.remove": "Видалити…",
    "menu.open_folder_failed": "Не вдалося відкрити папку {path}: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Високий",
    "priority.normal": "Звичайний",
    "priority.low": "Низький",
    "priority.skip": "Не завантажувати",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Змішаний",
    "programs.program_tip": "Програма: запускається подвійним клацанням",
    "programs.disguised_tip": "Файл видає себе за інший, а насправді це програма",
    "programs.found": "У торренті є програми: {names}. Їх не буде завантажено.",
    "programs.will_download": "Програми з торрента буде завантажено.",
    "programs.download": "Завантажити і їх",
    "programs.more": "{names} і ще {count}",
    "programs.disguised": "Обережно, є програми під виглядом інших файлів: {names}. Позначити їх можна лише вручну.",
    "priority.hint.high": "Високий — почне завантажуватися одразу, решта зачекає",
    "priority.hint.normal": "Звичайний — у порядку черги",
    "priority.hint.low": "Низький — почне, коли завершиться інше завантаження",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Усі",
    "filter.downloading": "Завантажуються",
    "filter.seeding": "Роздаються",
    "filter.paused": "На паузі",
    "filter.queued": "У черзі",
    "filter.error": "З помилкою",
    "sidebar.title": "Торенти",
    "sidebar.speed_now": "Швидкість зараз",
    "sidebar.speed_in": "вхід",
    "sidebar.speed_out": "вихід",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Додати торент…",
    "main.add_magnet": "Додати за посиланням…",
    "main.settings": "Параметри…",
    "main.check_updates": "Перевірити оновлення…",
    "main.about": "Про програму",
    "main.exit": "Вихід",
    "main.add_button": "Додати торент",
    "main.magnet_button": "За посиланням",
    "main.remove_button": "Видалити",
    "main.search": "Пошук за назвою",
    "main.menu": "Параметри та меню",
    "main.sort": "Сортування:",
    "main.settings_save_failed": "Не вдалося зберегти параметри на диск.",
    "main.open_failed": "Не вдалося відкрити торент: {error}",
    "main.already_added": "Цей торент уже є в списку",
    "main.file_filter": "Файли торентів (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Додати за посиланням",
    "magnet.label": "Magnet-посилання або адреса .torrent:",
    "link.not_link": "Це не посилання. Вставте magnet-посилання або адресу .torrent, що починається з http:// або https://",
    "link.fetching": "Завантажуємо торрент…",
    "link.not_torrent": "За цим посиланням немає торрента. Якщо сайт вимагає входу, завантажте файл у браузері й відкрийте його в Sparrow Torrent.",
    "link.failed": "Не вдалося завантажити торрент: {error}",
    "link.vpn_missing": "VPN не підключено — Sparrow Torrent не завантажує за посиланням без нього.",
    "link.reason.http": "сайт відповів помилкою {code}",
    "link.reason.too_big": "файл завеликий",
    "link.reason.timeout": "сайт не відповів вчасно",
    "link.reason.redirects": "сайт забагато разів переспрямував на іншу адресу",
    "link.reason.bad_redirect": "сайт переспрямував на адресу, яку Sparrow Torrent не відкриває",
    "link.reason.proxy_unreachable": "проксі не відповідає",
    "link.reason.proxy_login": "проксі не прийняв логін або пароль",
    "link.reason.proxy_refused": "проксі не зміг з’єднатися із сайтом",
    "link.reason.not_socks5": "це не проксі SOCKS5",
    "link.reason.cut_short": "завантаження обірвалося",
    "link.reason.bad_link": "посилання неправильне",
    "link.reason.not_found": "сайт не знайдено — перевірте підключення до інтернету",
    "link.reason.certificate": "сайт показав сертифікат, якому не можна довіряти",
    "import.action": "Перенести з іншої програми…",
    "import.title": "Перенести торренти з іншої програми",
    "import.nothing": "Не знайшов qBittorrent, uTorrent чи BitTorrent на цьому комп’ютері",
    "import.close_program": "Закрийте {program}, щоб перенести торренти",
    "import.sqlite": "Ця версія {program} зберігає торренти в базі даних — Sparrow Torrent поки що її не читає",
    "import.recheck": "Перевірити знову",
    "import.button": "Перенести ({count})",
    "import.state.seeding": "роздається",
    "import.state.paused": "на паузі",
    "import.state.downloading": "завантажується",
    "import.present": "уже в Sparrow Torrent",
    "import.missing": "файли не знайдено",
    "import.broken": "не читається",
    "import.done": "Перенесено торрентів: {count}. У {program} вони залишилися — приберіть їх там, коли переконаєтеся, що все на місці.",
    "import.failed_some": "Не вдалося перенести: {count} (подробиці — у журналі).",
    "import.nothing_new": "Нічого не перенесено: ці торенти вже є в Sparrow Torrent",
    "import.offer": "Знайшов торрентів у {program}: {count}. Перенести їх у Sparrow Torrent?",
    "import.offer_yes": "Перенести…",
    "import.offer_no": "Не потрібно",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Спочатку нові",
    "sort.name": "За назвою",
    "sort.size": "За розміром",
    "sort.progress": "За готовністю",
    "sort.priority": "За пріоритетом",

    # Пустой список.
    "empty.title": "Тут з’являться ваші завантаження",
    "empty.hint": "або перетягніть .torrent-файл у вікно",
    "empty.nothing_found": "Нічого не знайдено",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Підключаємося…",
    "connection.online": "Підключено до мережі",
    "connection.no_incoming": "Немає вхідних підключень — завантаження може бути повільнішим",
    "connection.offline": "Немає мережі",
    "connection.no_incoming_tip": ("Швидкість може бути нижчою. Увімкніть UPnP на роутері або "
                                   "перенаправте порт {port} вручну."),
    "connection.offline_tip": ("Не вдається зв’язатися ні з ким. Перевірте підключення до "
                               "інтернету."),
    "limit.tip": "Натисніть, щоб змінити ліміт",
    "quiet.title": "Тихий режим",
    "quiet.schedule": "За розкладом: з",
    "quiet.until": "до",
    "quiet.hint": "Черепаха внизу вікна вмикає й вимикає тихий режим вручну — до найближчої зміни за розкладом.",
    "quiet.tip_on": "Тихий режим увімкнено: ↓ {down}, ↑ {up}. Клацніть, щоб вимкнути.",
    "quiet.tip_off": "Тихий режим: ↓ {down}, ↑ {up}. Клацніть, щоб увімкнути.",
    "limit.none": "Без обмеження",
    "limit.current": "(ліміт {speed})",
    # «Вільно на D: 412 ГБ»; без буквы диска — «Вільно на диску: 412 ГБ».
    "space.free_drive": "Вільно на {drive} {size}",
    "space.free_place": "Вільно на {place}: {size}",
    "space.disk": "диску",
    "space.enough": "{free} — вистачить",
    "space.short": "Не вистачить місця: потрібно ще {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Файли",
    "details.details": "Докладніше",
    "details.column.name": "Ім’я",
    "details.column.size": "Розмір",
    "details.column.done": "Готово",
    "details.column.priority": "Пріоритет",
    "details.location": "Розташування",
    "details.advanced": "Додатково",
    "details.copy": "Копіювати",
    "details.peers": "Учасники",
    "details.column.address": "Адреса",
    "details.column.state": "Стан",
    "details.column.client": "Програма",
    "details.column.have": "Є в них",
    "details.added": "Додано: {date}",
    "details.added_unknown": "Додано: —",
    "details.ratio": "Віддано: {ratio} від завантаженого",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Важливо лише на закритих трекерах",
    "details.advanced_hint": "хеш, трекери, учасники",
    "details.hash": "Хеш",
    "details.trackers": "Трекери",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Оновлюється",
    "tracker.working": "Працює",
    "tracker.error": "Помилка: {error}",
    "tracker.error_code": "код {code}",
    "tracker.not_contacted": "Ще не опитувався",

    # Окно «Добавить торрент».
    "add.title": "Додати торент",
    "add.magnet_title": "Magnet-посилання",  # вместо названия, если в ссылке его нет
    "add.save_to": "Зберегти в",
    "add.subfolder": "Скласти в окрему папку",
    "add.subfolder_named": "Скласти в окрему папку «{name}»",
    "add.subfolder_hint": "Якщо вимкнути, файли опиняться просто у вибраній папці",
    "add.select_all": "Вибрати всі",
    "add.clear_all": "Зняти всі",
    "add.start": "Почати одразу",
    "add.first": "Завантажувати першим",
    "add.button": "Додати",
    "add.no_files_yet": "Список файлів з’явиться, коли програма отримає відомості про торент",
    "add.selected": "Вибрано {selected} з {total}",

    # Окно «Настройки».
    "settings.title": "Параметри",
    "settings.section.general": "Основні",
    "settings.section.speed": "Швидкість",
    "settings.section.appearance": "Вигляд",
    "settings.section.expert": "Додатково",
    "settings.save": "Зберегти",
    # «Основные».
    "settings.dir": "Папка для завантажень",
    "settings.subfolder": "Складати кожен торент в окрему папку",
    "settings.subfolder_hint": "Можна змінити для кожного торента під час додавання",
    "settings.tray": "Хрестик згортає в область сповіщень",
    "settings.tray_hint": "Завантаження триватимуть; вийти можна з меню значка біля годинника",
    "settings.assoc": "Відкривати .torrent і magnet цією програмою",
    "settings.updates": "Перевіряти оновлення автоматично",
    "settings.updates_hint": "Раз на день; оновлення встановлюється лише з вашої згоди",
    "shutdown.action": "Вимкнути комп’ютер, коли все завантажиться",
    "shutdown.title": "Вимкнення комп’ютера",
    "shutdown.countdown": "Усе завантажено. Комп’ютер вимкнеться за {seconds} с.",
    "shutdown.nothing": "Зараз нічого не завантажується.",
    "settings.keep_awake": "Не давати комп’ютеру заснути, поки триває завантаження",
    "settings.keep_awake_hint": "Роздача й призупинені торенти не заважають комп’ютеру спати",
    # «Скорость».
    "settings.limits": "Обмеження швидкості",
    "settings.limit_down": "Обмежити завантаження до",
    "settings.limit_up": "Обмежити віддачу до",
    "settings.no_limit": "без обмеження",
    "settings.queue": "Скільки торентів працює одночасно",
    "settings.max_down": "Одночасно завантажувати",
    "settings.max_seed": "Одночасно роздавати",
    "settings.max_total": "Усього активних",
    "settings.queue_hint": ("Решта чекає «У черзі» й почне сама, коли завершиться інше "
                            "завантаження"),
    # «Внешний вид».
    "settings.language": "Мова",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Як у Windows — {name}",
    "theme.dark": "Темна",
    "theme.light": "Світла",
    "theme.system": "Як у Windows",
    "settings.accent": "Колір акценту",
    "accent.teal": "Бірюзовий",
    "accent.blue": "Синій",
    "accent.purple": "Фіолетовий",
    "accent.orange": "Помаранчевий",
    "accent.pink": "Рожевий",
    "settings.text_size": "Розмір тексту",
    "text_size.normal": "Звичайний",
    "text_size.large": "Великий",
    "settings.appearance_hint": "Зміни видно одразу; «Скасувати» поверне попередній вигляд",
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Порт",
    "settings.port_placeholder": "буде вибрано автоматично",
    "settings.port_hint": "0 — вибрати автоматично",
    "settings.port_error": "Порт: 0 або число від {low} до {high}",
    "settings.encryption": "Шифрування",
    "encryption.prefer": "Віддавати перевагу",
    "encryption.require": "Вимагати",
    "settings.encryption_hint": "«Вимагати» — лише із шифруванням, але учасників менше",
    "settings.dht": "DHT",
    "settings.dht_hint": "Пошук учасників без трекера",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Пошук учасників у домашній мережі",
    "settings.upnp": "UPnP і NAT-PMP",
    "settings.upnp_hint": "Автоматично відкрити порт на роутері",
    "hide.title": "Приховати мою адресу",
    "hide.intro": "Інші учасники й трекери бачитимуть адресу VPN або проксі, а не вашу.",
    "hide.off": "Не приховувати",
    "hide.vpn": "Через VPN",
    "hide.proxy": "Через проксі SOCKS5",
    "hide.vpn_label": "З’єднання",
    "hide.vpn_missing": "{name} — не підключено",
    "hide.vpn_none": "Виберіть VPN-з’єднання",
    "hide.vpn_hint": "Якщо з’єднання обірветься, торенти стануть на паузу й продовжаться, коли воно повернеться. Більшість VPN пропускають через себе й DNS; якщо ваш так не робить, провайдер може бачити назви трекерів.",
    "hide.proxy_host": "Адреса",
    "hide.proxy_port": "Порт",
    "hide.proxy_user": "Логін",
    "hide.proxy_password": "Пароль",
    "hide.proxy_password_again": "Збережений пароль не вдалося прочитати — введіть його ще раз",
    "hide.proxy_error": "Введіть адресу проксі та порт від 1 до 65535",
    "hide.check": "Перевірити",
    "hide.checking": "Перевірка…",
    "hide.result.ok": "Проксі працює",
    "hide.result.no_udp": "Цей проксі не пропускає UDP: торенти без трекера не знайдуть учасників, а інші можуть знайти менше. Для повної швидкості використовуйте VPN або «Не приховувати».",
    "hide.result.auth_failed": "Неправильний логін або пароль",
    "hide.result.unreachable": "Проксі не відповідає: {error}",
    "hide.result.not_socks5": "Ця адреса не є проксі SOCKS5",
    "hide.after_save": "Налаштування збережено, але з проксі щось не так. {result}",
    "hide.mapping_off": "UPnP і пошук у домашній мережі вимкнено, поки вашу адресу приховано",
    "hide.anonymous": "Анонімний режим: не показувати назву й версію програми",
    "hide.anonymous_hint": "Деяким приватним трекерам не подобаються клієнти без назви",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Готово. Якщо .torrent-файли відкриваються іншою програмою, Windows "
                   "попросить вибрати застосунок — виберіть «{app}»."),
    "assoc.already": ("Готово. Файли .torrent відкриваються програмою «{app}». Коли ви вперше "
                      "клацнете magnet-посилання, браузер запитає дозвіл — це нормально."),
    "assoc.failed": "Не вдалося зареєструвати програму: {error}",
    "assoc.settings_failed": "Не вдалося відкрити параметри Windows: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Торент-файл ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Видалити завантажені файли (до Кошика)",
    "remove.no_bin": "На цьому диску немає Кошика, файли буде видалено назавжди. Видалити?",
    "remove.button": "Видалити",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Видалити назавжди",
    "remove.more": "… і ще {n}",
    "remove.recycle_failed": "Не вдалося перемістити до Кошика",
    "remove.delete_failed": "Не вдалося видалити",
    "remove.shared": "Ці файли потрібні іншим торентам зі списку, тому їх залишено на місці:",
    "remove.left": "{failure} ({error}). Файли залишилися на місці:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Не знайдено шлях: {path}",
    "recycle.no_bin": "Для {path} немає Кошика, видалення скасовано",
    "recycle.busy": "Файли зайняті, не вдалося перемістити до Кошика (код {code})",
    "recycle.failed_code": "Не вдалося перемістити до Кошика (код {code})",
    "recycle.aborted": "Переміщення до Кошика перервано",
    "recycle.failed_path": "Не вдалося перемістити до Кошика: {path}",

    # Обновление программы.
    "update.no_network": ("Не вдалося перевірити оновлення: немає зв’язку з GitHub. Спробуйте "
                          "пізніше."),
    "update.up_to_date": "У вас остання версія ({version}).",
    "update.not_authentic": ("Оновлення не пройшло перевірку автентичності й не буде "
                             "встановлене."),
    "update.download_failed": "Не вдалося завантажити оновлення. Спробуйте пізніше.",
    "update.launch_failed": "Не вдалося запустити інсталятор оновлення.",
    "update.available": "Доступне оновлення",
    "update.version": "Доступна версія {version} (у вас {current}).",
    "update.now": "Оновити зараз",
    "update.later": "Пізніше",
    "update.downloading": "Завантаження оновлення…",

    # Значок в трее.
    "tray.open": "Відкрити",
    "tray.pause_all": "Призупинити все",
    "tray.resume_all": "Продовжити все",
    "tray.finished": "Завантажено: {name}",
    "tray.watch_added": "Додано з папки: {names}",
    "privacy.vpn": "Через VPN",
    "privacy.vpn_down": "VPN вимкнено — торенти на паузі",
    "privacy.proxy": "Через проксі",
    "privacy.proxy_down": "Проксі не відповідає",
    "tray.vpn_down": "VPN вимкнено: торенти на паузі, доки він не повернеться.",
    "tray.vpn_up": "VPN знову працює: торенти продовжують роботу.",
    "tray.finished_programs": "Завантажено: {name}. Програми з нього не завантажувалися — натисніть, щоб переглянути.",
    "tray.programs": "У «{name}» є програми — їх не завантажено. Натисніть, щоб переглянути.",
    "tray.update": "{app} {version}. Натисніть, щоб оновити.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Підключена 1 людина», «Підключені 2 людини», «Підключено 5 людей».
    "people.count": ("Підключена {n} людина", "Підключені {n} людини", "Підключено {n} людей"),
    # «5,7 ГБ (2 файли)».
    "add.files_summary": ("{size} ({n} файл)", "{size} ({n} файли)", "{size} ({n} файлів)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("Видалити {n} торент зі списку?", "Видалити {n} торенти зі списку?",
                       "Видалити {n} торентів зі списку?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — {n} файл торента (решту в папці не буде змінено)",
                        "{path} — {n} файли торента (решту в папці не буде змінено)",
                        "{path} — {n} файлів торента (решту в папці не буде змінено)"),
}


# Три формы: 1, 21… / 2–4, 22–24… / остальные (и 11–14).
plural_index = slavic


NUMBERS = {
    "decimal": ",",
    "units": ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ"),
    "speed": "{size}/с",
    "bits": f"≈{NBSP}{{n}}{NBSP}Мбіт/с",
    "percent": f"{{n}}{NBSP}%",
    # Время до конца: «8 с», «10 хв 23 с», «2 год 41 хв 05 с», «3 дн 4 год».
    "eta": {
        "s": f"{{s}}{NBSP}с",
        "ms": f"{{m}}{NBSP}хв {{s:02d}}{NBSP}с",
        "hms": f"{{h}}{NBSP}год {{m:02d}}{NBSP}хв {{s:02d}}{NBSP}с",
        "dh": f"{{d}}{NBSP}дн {{h}}{NBSP}год",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# сід, пір, DHT, хеш/геш, рейтинг, коефіцієнт и співвідношення (ratio), трекер.
FORBIDDEN: tuple[str, ...] = ("сід", "пір", "dht", "хеш", "геш", "рейтинг", "коефіцієнт",
                              "співвідношення", "трекер")
