"""Русский словарь — исходный: остальные словари переводят его ключи.

Устройство словаря (у всех языков одинаковое):
- `NAME` — подпись языка в списке, на самом языке;
- `TEXTS` — ключ → текст; ключи латиницей с точками (`раздел.что`), подстановки — `{имя}`,
  фигурные скобки как текст — `{{ }}`; пустая строка считается переводом, которого нет;
- `PLURALS` — ключ → формы по числу, в порядке `plural_index`; в формах есть `{n}`;
- `plural_index(n)` — номер формы для числа n;
- `NUMBERS` — разделитель, единицы и шаблоны чисел (неразрывный пробел перед единицей);
- `FORBIDDEN` — слова, которых не должно быть на главном экране.
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import slavic

NBSP = " "

NAME = "Русский"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} уже запущен, но пока не отвечает — возможно, он ещё "
                           "загружается. Подождите немного и попробуйте снова."),
    "app.crash": "Произошла непредвиденная ошибка:\n{error}\n\nПодробности записаны в журнал.",
    "app.mutex_failed": "Не удалось создать мьютекс (код {code})",
    "app.pipe_failed": "Не удалось открыть канал: {error}",
    "app.about": "{app} {version}\n\nАвтор: {author}\nИсходный код: {url}",

    # Общие кнопки.
    "button.cancel": "Отмена",
    "button.browse": "Обзор…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Сведения",
    "state.checking": "Проверка",
    "state.downloading": "Скачивается",
    "state.seeding": "Готово",
    "state.paused": "На паузе",
    "state.queued": "В очереди",
    "state.error": "Ошибка",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Получаем сведения о торренте…",
    "status.checking": "Проверяем скачанные файлы…",
    "status.searching": "Ищем, у кого скачать…",
    "status.stalled": "Ждём участников…",
    "status.downloading": "Скачивается",
    "status.seeding": "Раздаётся другим",
    "status.paused": "Остановлено вручную",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Раздача начнётся, когда подойдёт очередь",
    "status.queued_after": "Продолжит после «{name}»",
    "status.queued": "Начнётся, когда закончатся другие",
    "size.of": "{done} из {total}",
    "status.remaining": "Осталось {eta}",

    # Ошибка торрента.
    "error.no_access": "Нет доступа к папке {path}",
    "error.not_found": "Папка не найдена: {path}",
    "error.disk_full": "На диске закончилось место",
    "error.other": "Ошибка: {error}",

    # Строка размера карточки.
    "size.unknown": "Размер пока неизвестен",
    "size.done": "Готово · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Скачанное в старой папке недоступно. Выберите новую папку: если вы "
                      "перенесли туда файлы, они найдутся, иначе скачивание начнётся заново."),
    "relocate.button": "Выбрать другую папку",
    "relocate.choose": "Выбрать папку…",

    # Кнопки на карточке торрента.
    "action.pause": "Пауза",
    "action.resume": "Продолжить",
    "action.folder": "Открыть папку",
    "action.more": "Ещё",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Скачивать первым",
    "menu.priority": "Приоритет",
    "add.category": "Категория",
    "category.auto": "Определится сама",
    "category.none": "Без категории",
    "sidebar.categories": "Категории",
    "status.moving": "Переносим файлы…",
    "move.failed": "Не удалось перенести «{name}»: {error}. Торрент остался на прежнем месте.",
    "move.hint.menu": "Повторить можно в меню торрента: «Перенести в папку назначения».",
    "move.hint.category": "Чтобы повторить, выберите категорию ещё раз.",
    "move.reason.exists": "в папке уже есть файлы с такими именами",
    "move.reason.disk_full": "на диске закончилось место",
    "move.reason.no_access": "нет доступа к папке",
    "move.reason.not_found": "папка не найдена",
    "menu.category": "Категория",
    "menu.move_to_target": "Перенести в папку назначения",
    "settings.section.categories": "Категории",
    "settings.incomplete": "Пока качается — держать в папке",
    "settings.incomplete_hint": "Готовое программа сама перенесёт в папку категории",
    "settings.watch": "Добавлять .torrent из папки",
    "settings.watch_hint": "Новый .torrent в этой папке добавится сам",
    "categories.hint": "Программа подсказывает категорию по содержимому торрента, а файлы кладёт в её папку.",
    "categories.add": "Добавить категорию",
    "categories.name": "Название",
    "categories.folder": "Папка",
    "categories.remove": "Удалить",
    "category.default.video": "Фильмы",
    "category.default.audio": "Музыка",
    "category.default.programs": "Программы",
    "category.default.books": "Книги",
    "category.default.other": "Разное",
    "share.action": "Поделиться…",
    "share.title": "Поделиться с друзьями",
    "share.intro": "Выберите файл или папку: программа сделает из них торрент и даст ссылку для друга.",
    "share.pick_file": "Выбрать файл…",
    "share.pick_folder": "Выбрать папку…",
    "share.create": "Создать и раздать",
    "share.preparing": "Готовим к раздаче… {percent} %",
    "share.copy": "Скопировать",
    "share.close": "Закрыть",
    "share.failed": "Не удалось сделать торрент: {error}",
    "share.hint": "Файлы получит только тот, у кого есть эта ссылка. Открывайте её в Sparrow Torrent. Пока торрент в списке и программа работает, друг может скачать. Если провайдер сменит ваш адрес, ссылку нужно скопировать заново.",
    "share.no_proxy": "Через прокси к вам никто не сможет подключиться: в режиме «Через прокси» поделиться нельзя.",
    "share.vpn_hint": "Друг подключится, только если ваш VPN пропускает входящие подключения.",
    "share.address_unknown": "Адрес ещё не известен — подождите минуту.",
    "share.home_only": "Адрес в интернете ещё не известен: пока ссылка сработает только у друзей в вашей домашней сети.",
    "share.port_open": "Адрес {address}, порт {port} открыт на роутере.",
    "share.port_closed": "Адрес {address}. Порт {port} на роутере открыть не удалось — друг может не подключиться. Включите UPnP на роутере или пробросьте порт {port}.",
    "share.address": "Адрес {address}, порт {port}.",
    "menu.copy_share_link": "Скопировать ссылку для друга",
    "status.link_only": "Раздаётся только по ссылке",
    "menu.watch": "Смотреть",
    "menu.watch_start": "Смотреть, пока качается",
    "status.stream_preparing": "Готовим к просмотру… {percent}",
    "status.stream_ready": "Можно смотреть",
    "watch.failed": "Не удалось открыть файл: {error}",
    "menu.seed_limit": "Раздавать до",
    "seed.title": "Раздавать до",
    "seed.default": "Как в настройках",
    "seed.none": "Без ограничения",
    "seed.ratio1": "Пока не отдам столько же",
    "seed.24h": "24 часа",
    "seed.7d": "7 дней",
    "seed.after": "Потом:",
    "seed.after_pause": "поставить на паузу",
    "seed.after_remove": "убрать из списка (файлы остаются)",
    "status.seed_done": "Раздача завершена",
    "menu.copy_magnet": "Скопировать magnet-ссылку",
    "menu.recheck": "Проверить файлы",
    "menu.remove": "Удалить…",
    "menu.open_folder_failed": "Не удалось открыть папку {path}: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Высокий",
    "priority.normal": "Обычный",
    "priority.low": "Низкий",
    "priority.skip": "Не скачивать",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Разный",
    "programs.program_tip": "Программа: запустится двойным щелчком",
    "programs.disguised_tip": "Файл выдаёт себя за другой, а на деле это программа",
    "programs.found": "В торренте есть программы: {names}. Они не будут скачаны.",
    "programs.will_download": "Программы из торрента будут скачаны.",
    "programs.download": "Скачать и их",
    "programs.more": "{names} и ещё {count}",
    "programs.disguised": "Осторожно, есть программы под видом других файлов: {names}. Отметить их можно только вручную.",
    "priority.hint.high": "Высокий — начнёт качаться сразу, остальные подождут",
    "priority.hint.normal": "Обычный — в порядке очереди",
    "priority.hint.low": "Низкий — начнёт, когда закончится другая загрузка",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Все",
    "filter.downloading": "Качаются",
    "filter.seeding": "Раздаются",
    "filter.paused": "На паузе",
    "filter.queued": "В очереди",
    "filter.error": "С ошибкой",
    "sidebar.title": "Торренты",
    "sidebar.speed_now": "Скорость сейчас",
    "sidebar.speed_in": "вход",
    "sidebar.speed_out": "выход",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Добавить торрент…",
    "main.add_magnet": "Добавить по ссылке…",
    "main.settings": "Настройки…",
    "main.check_updates": "Проверить обновления…",
    "main.about": "О программе",
    "main.exit": "Выход",
    "main.add_button": "Добавить торрент",
    "main.magnet_button": "По ссылке",
    "main.remove_button": "Удалить",
    "main.search": "Поиск по названию",
    "main.menu": "Настройки и меню",
    "main.sort": "Сортировка:",
    "main.settings_save_failed": "Не удалось сохранить настройки на диск.",
    "main.open_failed": "Не удалось открыть торрент: {error}",
    "main.already_added": "Этот торрент уже есть в списке",
    "main.file_filter": "Торрент-файлы (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Добавить по ссылке",
    "magnet.label": "Magnet-ссылка или адрес .torrent:",
    "link.not_link": "Это не ссылка. Вставьте magnet-ссылку или адрес .torrent, начинающийся с http:// или https://",
    "link.fetching": "Скачиваем торрент…",
    "link.not_torrent": "По ссылке не торрент. Если сайт требует входа, скачайте файл в браузере и откройте его в Sparrow Torrent.",
    "link.failed": "Не удалось скачать торрент: {error}",
    "link.vpn_missing": "VPN не подключён — Sparrow Torrent не скачивает по ссылке без него.",
    "link.reason.http": "сайт ответил ошибкой {code}",
    "link.reason.too_big": "файл слишком большой",
    "link.reason.timeout": "сайт не ответил вовремя",
    "link.reason.redirects": "сайт слишком много раз перенаправил на другой адрес",
    "link.reason.bad_redirect": "сайт перенаправил на адрес, который Sparrow Torrent не открывает",
    "link.reason.proxy_unreachable": "прокси не отвечает",
    "link.reason.proxy_login": "прокси не принял логин или пароль",
    "link.reason.proxy_refused": "прокси не смог соединиться с сайтом",
    "link.reason.not_socks5": "это не прокси SOCKS5",
    "link.reason.cut_short": "скачивание оборвалось",
    "link.reason.bad_link": "ссылка неправильная",
    "link.reason.not_found": "сайт не найден — проверьте подключение к интернету",
    "link.reason.certificate": "сайт показал сертификат, которому нельзя доверять",
    "import.action": "Перенести из другой программы…",
    "import.title": "Перенести торренты из другой программы",
    "import.nothing": "Не нашёл qBittorrent, uTorrent или BitTorrent на этом компьютере",
    "import.close_program": "Закройте {program}, чтобы перенести торренты",
    "import.sqlite": "Эта версия {program} хранит торренты в базе — Sparrow Torrent её пока не читает",
    "import.recheck": "Проверить снова",
    "import.button": "Перенести ({count})",
    "import.state.seeding": "раздаётся",
    "import.state.paused": "на паузе",
    "import.state.downloading": "качается",
    "import.present": "уже в Sparrow Torrent",
    "import.missing": "файлы не найдены",
    "import.broken": "не читается",
    "import.done": "Перенесено торрентов: {count}. В {program} они остались — уберите их там, когда убедитесь, что всё на месте.",
    "import.failed_some": "Не удалось перенести: {count} (подробности — в журнале).",
    "import.nothing_new": "Ничего не перенесено: эти торренты уже есть в Sparrow Torrent",
    "import.offer": "Нашёл торрентов в {program}: {count}. Перенести их в Sparrow Torrent?",
    "import.offer_yes": "Перенести…",
    "import.offer_no": "Не нужно",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Сначала новые",
    "sort.name": "По названию",
    "sort.size": "По размеру",
    "sort.progress": "По готовности",
    "sort.priority": "По приоритету",

    # Пустой список.
    "empty.title": "Здесь появятся ваши загрузки",
    "empty.hint": "или перетащите .torrent-файл в окно",
    "empty.nothing_found": "Ничего не найдено",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Подключаемся…",
    "connection.online": "Подключено к сети",
    "connection.no_incoming": "Нет входящих подключений — скачивание может быть медленнее",
    "connection.offline": "Нет сети",
    "connection.no_incoming_tip": ("Скорость может быть ниже. Включите UPnP на роутере или "
                                   "пробросьте порт {port} вручную."),
    "connection.offline_tip": "Не удаётся связаться ни с кем. Проверьте подключение к интернету.",
    "limit.tip": "Нажмите, чтобы изменить лимит",
    "quiet.title": "Тихий режим",
    "quiet.schedule": "По расписанию: с",
    "quiet.until": "до",
    "quiet.hint": "Черепаха внизу окна включает и выключает тихий режим вручную — до ближайшей смены по расписанию.",
    "quiet.tip_on": "Тихий режим включён: ↓ {down}, ↑ {up}. Щёлкните, чтобы выключить.",
    "quiet.tip_off": "Тихий режим: ↓ {down}, ↑ {up}. Щёлкните, чтобы включить.",
    "limit.none": "Без ограничения",
    "limit.current": "(лимит {speed})",
    # «Свободно на D: 412 ГБ»; без буквы диска — «Свободно на диске: 412 ГБ».
    "space.free_drive": "Свободно на {drive} {size}",
    "space.free_place": "Свободно на {place}: {size}",
    "space.disk": "диске",
    "space.enough": "{free} — хватит",
    "space.short": "Не хватит места: нужно ещё {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Файлы",
    "details.details": "Подробнее",
    "details.column.name": "Имя",
    "details.column.size": "Размер",
    "details.column.done": "Готово",
    "details.column.priority": "Приоритет",
    "details.location": "Где лежит",
    "details.advanced": "Для опытных",
    "details.copy": "Скопировать",
    "details.peers": "Участники",
    "details.column.address": "Адрес",
    "details.column.state": "Состояние",
    "details.column.client": "Программа",
    "details.column.have": "Есть у них",
    "details.added": "Добавлен: {date}",
    "details.added_unknown": "Добавлен: —",
    "details.ratio": "Отдано: {ratio} от скачанного",
    # «Для опытных»: по спецификации («Панель выбранного торрента») во вкладке «Подробнее» можно
    # назвать трекеры и хеш — в подсказке про отдачу и в свёрнутом блоке «Для опытных». Проверка
    # FORBIDDEN (главный экран) их не касается; на главный экран они не попадают.
    "details.ratio_hint": "Важно только на закрытых трекерах",
    "details.advanced_hint": "хеш, трекеры, люди",
    "details.hash": "Хеш",
    "details.trackers": "Трекеры",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Обновляется",
    "tracker.working": "Работает",
    "tracker.error": "Ошибка: {error}",
    "tracker.error_code": "код {code}",
    "tracker.not_contacted": "Не опрашивался",

    # Окно «Добавить торрент».
    "add.title": "Добавить торрент",
    "add.magnet_title": "Magnet-ссылка",  # вместо названия, если в ссылке его нет
    "add.save_to": "Сохранить в",
    "add.subfolder": "Сложить в отдельную папку",
    "add.subfolder_named": "Сложить в отдельную папку «{name}»",
    "add.subfolder_hint": "Если выключить, файлы окажутся прямо в выбранной папке",
    "add.select_all": "Выбрать все",
    "add.clear_all": "Снять все",
    "add.start": "Начать сразу",
    "add.first": "Скачивать первым",
    "add.button": "Добавить",
    "add.no_files_yet": "Список файлов появится, когда программа получит сведения о торренте",
    "add.selected": "Выбрано {selected} из {total}",

    # Окно «Настройки».
    "settings.title": "Настройки",
    "settings.section.general": "Основные",
    "settings.section.speed": "Скорость",
    "settings.section.appearance": "Внешний вид",
    "settings.section.expert": "Для опытных",
    "settings.save": "Сохранить",
    # «Основные».
    "settings.dir": "Папка загрузки",
    "settings.subfolder": "Складывать каждый торрент в отдельную папку",
    "settings.subfolder_hint": "Можно поменять для каждого торрента при добавлении",
    "settings.tray": "Крестик сворачивает в трей",
    "settings.tray_hint": "Закачки продолжатся; выйти можно из меню значка у часов",
    "settings.assoc": "Открывать файлы .torrent и magnet-ссылки этой программой",
    "settings.updates": "Проверять обновления автоматически",
    "settings.updates_hint": "Раз в день; обновление ставится только после вашего согласия",
    "shutdown.action": "Выключить компьютер, когда всё скачается",
    "shutdown.title": "Выключение компьютера",
    "shutdown.countdown": "Всё скачано. Компьютер выключится через {seconds} с.",
    "shutdown.nothing": "Сейчас ничего не скачивается.",
    "settings.keep_awake": "Не давать компьютеру уснуть, пока идёт загрузка",
    "settings.keep_awake_hint": "Раздача и пауза ноутбуку спать не мешают",
    # «Скорость».
    "settings.limits": "Ограничение скорости",
    "settings.limit_down": "Ограничить скачивание до",
    "settings.limit_up": "Ограничить отдачу до",
    "settings.no_limit": "без ограничения",
    "settings.queue": "Сколько торрентов работает одновременно",
    "settings.max_down": "Одновременно качать",
    "settings.max_seed": "Одновременно раздавать",
    "settings.max_total": "Всего активных",
    "settings.queue_hint": ("Остальные ждут «В очереди» и начнут сами, когда закончится другая "
                            "загрузка"),
    # «Внешний вид».
    "settings.language": "Язык",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Как в Windows — {name}",
    "theme.dark": "Тёмная",
    "theme.light": "Светлая",
    "theme.system": "Как в Windows",
    "settings.accent": "Цвет акцента",
    "accent.teal": "Бирюзовый",
    "accent.blue": "Синий",
    "accent.purple": "Фиолетовый",
    "accent.orange": "Оранжевый",
    "accent.pink": "Розовый",
    "settings.text_size": "Размер текста",
    "text_size.normal": "Обычный",
    "text_size.large": "Крупный",
    "settings.appearance_hint": "Изменения видны сразу; «Отмена» вернёт прежний вид",
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Порт",
    "settings.port_placeholder": "выбирается автоматически",
    "settings.port_hint": "0 — выбрать автоматически",
    "settings.port_error": "Порт: 0 или число от {low} до {high}",
    "settings.encryption": "Шифрование",
    "encryption.prefer": "Предпочитать",
    "encryption.require": "Требовать",
    "settings.encryption_hint": "«Требовать» — только с шифрованием, но участников меньше",
    "settings.dht": "DHT",
    "settings.dht_hint": "Поиск участников без трекера",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Поиск участников в домашней сети",
    "settings.upnp": "UPnP и NAT-PMP",
    "settings.upnp_hint": "Автоматически открыть порт на роутере",
    "hide.title": "Скрыть мой адрес",
    "hide.intro": "Другие участники и трекеры увидят адрес VPN или прокси, а не ваш.",
    "hide.off": "Не скрывать",
    "hide.vpn": "Через VPN",
    "hide.proxy": "Через прокси SOCKS5",
    "hide.vpn_label": "Подключение",
    "hide.vpn_missing": "{name} — нет подключения",
    "hide.vpn_none": "Выберите подключение VPN",
    "hide.vpn_hint": "Если подключение пропадёт, торренты встанут на паузу и продолжат работу, когда оно вернётся. Большинство VPN сами направляют DNS через себя; если ваш — нет, провайдер может видеть названия трекеров.",
    "hide.proxy_host": "Адрес",
    "hide.proxy_port": "Порт",
    "hide.proxy_user": "Логин",
    "hide.proxy_password": "Пароль",
    "hide.proxy_password_again": "Сохранённый пароль не удалось прочитать — введите его заново",
    "hide.proxy_error": "Укажите адрес прокси и порт от 1 до 65535",
    "hide.check": "Проверить",
    "hide.checking": "Проверяю…",
    "hide.result.ok": "Прокси работает",
    "hide.result.no_udp": "Этот прокси не пропускает UDP: торренты без трекеров не найдут участников, остальные могут найти меньше. Для полной скорости лучше VPN или «Не скрывать».",
    "hide.result.auth_failed": "Неверный логин или пароль",
    "hide.result.unreachable": "Прокси не отвечает: {error}",
    "hide.result.not_socks5": "По этому адресу не SOCKS5-прокси",
    "hide.after_save": "Настройки сохранены, но с прокси что-то не так. {result}",
    "hide.mapping_off": "UPnP и поиск в домашней сети выключены, пока адрес скрыт",
    "hide.anonymous": "Анонимный режим: не сообщать название и версию программы",
    "hide.anonymous_hint": "Некоторые закрытые трекеры не любят клиентов без названия",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Готово. Если .torrent-файлы открываются другой программой, Windows попросит "
                   "выбрать приложение — выберите «{app}»."),
    "assoc.already": ("Готово. Файлы .torrent открываются программой «{app}». При первом клике "
                      "по magnet-ссылке браузер спросит разрешение — это нормально."),
    "assoc.failed": "Не удалось зарегистрировать программу: {error}",
    "assoc.settings_failed": "Не удалось открыть настройки Windows: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Торрент-файл ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Удалить скачанные файлы (в Корзину)",
    "remove.no_bin": "На этом диске нет Корзины, файлы будут удалены навсегда. Удалить?",
    "remove.button": "Удалить",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Удалить навсегда",
    "remove.more": "… и ещё {n}",
    "remove.recycle_failed": "Не удалось переместить в Корзину",
    "remove.delete_failed": "Не удалось удалить",
    "remove.shared": "Эти файлы нужны другим торрентам из списка и оставлены на месте:",
    "remove.left": "{failure} ({error}). Файлы остались на месте:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Не найден путь: {path}",
    "recycle.no_bin": "Для {path} нет Корзины, удаление отменено",
    "recycle.busy": "Файлы заняты, не удалось переместить в Корзину (код {code})",
    "recycle.failed_code": "Не удалось переместить в Корзину (код {code})",
    "recycle.aborted": "Перемещение в Корзину прервано",
    "recycle.failed_path": "Не удалось переместить в Корзину: {path}",

    # Обновление программы.
    "update.no_network": "Не удалось проверить обновления: нет связи с GitHub. Попробуйте позже.",
    "update.up_to_date": "У вас последняя версия ({version}).",
    "update.not_authentic": "Обновление не прошло проверку подлинности и не будет установлено.",
    "update.download_failed": "Не удалось скачать обновление. Попробуйте позже.",
    "update.launch_failed": "Не удалось запустить установщик обновления.",
    "update.available": "Доступно обновление",
    "update.version": "Доступна версия {version} (у вас {current}).",
    "update.now": "Обновить сейчас",
    "update.later": "Позже",
    "update.downloading": "Скачивание обновления…",

    # Значок в трее.
    "tray.open": "Открыть",
    "tray.pause_all": "Приостановить всё",
    "tray.resume_all": "Продолжить всё",
    "tray.finished": "Скачано: {name}",
    "tray.watch_added": "Добавлено из папки: {names}",
    "privacy.vpn": "Через VPN",
    "privacy.vpn_down": "VPN отключён — торренты на паузе",
    "privacy.proxy": "Через прокси",
    "privacy.proxy_down": "Прокси не отвечает",
    "tray.vpn_down": "VPN отключён: торренты на паузе, пока он не вернётся.",
    "tray.vpn_up": "VPN снова работает: торренты продолжают работу.",
    "tray.finished_programs": "Скачано: {name}. Программы из него не скачивались — нажмите, чтобы посмотреть.",
    "tray.programs": "В «{name}» есть программы — они не скачиваются. Нажмите, чтобы посмотреть.",
    "tray.update": "{app} {version}. Нажмите, чтобы обновить.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Подключён 1 человек», «Подключено 2 человека», «Подключено 5 человек».
    "people.count": ("Подключён {n} человек", "Подключено {n} человека",
                     "Подключено {n} человек"),
    # «5,7 ГБ (2 файла)».
    "add.files_summary": ("{size} ({n} файл)", "{size} ({n} файла)", "{size} ({n} файлов)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("Удалить {n} торрент из списка?", "Удалить {n} торрента из списка?",
                       "Удалить {n} торрентов из списка?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — {n} файл торрента (остальное в папке не трогается)",
                        "{path} — {n} файла торрента (остальное в папке не трогается)",
                        "{path} — {n} файлов торрента (остальное в папке не трогается)"),
}


# Три формы: 1, 21… / 2–4, 22–24… / остальные (и 11–14).
plural_index = slavic


NUMBERS = {
    "decimal": ",",
    "units": ("Б", "КБ", "МБ", "ГБ", "ТБ", "ПБ"),
    "speed": "{size}/с",
    "bits": f"≈{NBSP}{{n}}{NBSP}Мбит/с",
    "percent": f"{{n}}{NBSP}%",
    # Время до конца: «8 с», «10 мин 23 с», «2 ч 41 мин 05 с», «3 дн 4 ч».
    "eta": {
        "s": f"{{s}}{NBSP}с",
        "ms": f"{{m}}{NBSP}мин {{s:02d}}{NBSP}с",
        "hms": f"{{h}}{NBSP}ч {{m:02d}}{NBSP}мин {{s:02d}}{NBSP}с",
        "dh": f"{{d}}{NBSP}дн {{h}}{NBSP}ч",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием).
FORBIDDEN: tuple[str, ...] = ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")
