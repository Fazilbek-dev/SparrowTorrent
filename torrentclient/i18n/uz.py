"""Узбекский словарь (латиница).

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«siz», без жаргона на главном экране: «Boshqalarga tarqatilmoqda», а не «Seed». Термины:
torrent, magnet havola, tarqatish (раздача), navbat («Navbatda»), ustuvorlik (приоритет),
ishtirokchilar (участники), Pauza/Davom ettirish, Olib tashlash (из списка) и O‘chirish (файлы),
Savat, Sozlamalar, Ko‘rib chiqish…, Bekor qilish, Saqlash, bildirishnomalar maydoni (трей),
jild (папка). Кавычки “…”.

Буквы o‘ и g‘ — с ‘ (U+2018), как в подписи «O‘zbekcha»; знак тутук (ma’lumot) — ’ (U+2019).
Подстановки не получают окончаний (их форма зависит от слова): окончание стоит у слова рядом
(«{path} jildini», «“{app}” dasturini»). Форма по числу одна: после числа слово не меняется
(«5 ta fayl»). Процент — «63%».
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import single

NBSP = " "

NAME = "O‘zbekcha"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} allaqachon ishlayapti, lekin hozircha javob bermayapti — "
                           "ehtimol, hali ishga tushmoqda. Biroz kuting va qayta urinib "
                           "ko‘ring."),
    "app.crash": "Kutilmagan xato yuz berdi:\n{error}\n\nTafsilotlar jurnalga yozildi.",
    "app.mutex_failed": "Myuteks yaratib bo‘lmadi (kod {code})",
    "app.pipe_failed": "Kanalni ochib bo‘lmadi: {error}",
    "app.about": "{app} {version}\n\nMuallif: {author}\nManba kodi: {url}",

    # Общие кнопки.
    "button.cancel": "Bekor qilish",
    "button.browse": "Ko‘rib chiqish…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Ma’lumot",
    "state.checking": "Tekshirilmoqda",
    "state.downloading": "Yuklanmoqda",
    "state.seeding": "Tayyor",
    "state.paused": "Pauzada",
    "state.queued": "Navbatda",
    "state.error": "Xato",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Torrent haqida ma’lumot olinmoqda…",
    "status.checking": "Yuklab olingan fayllar tekshirilmoqda…",
    "status.searching": "Kimdan yuklab olish mumkinligi qidirilmoqda…",
    "status.stalled": "Ishtirokchilar kutilmoqda…",
    "status.downloading": "Yuklab olinmoqda",
    "status.seeding": "Boshqalarga tarqatilmoqda",
    "status.paused": "Qo‘lda to‘xtatilgan",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Navbat kelganda tarqatish boshlanadi",
    "status.queued_after": "“{name}” tugagach davom etadi",
    "status.queued": "Boshqalari tugagach boshlanadi",
    "size.of": "{done} / {total}",
    "status.remaining": "{eta} qoldi",

    # Ошибка торрента.
    "error.no_access": "{path} jildiga kirish imkoni yo‘q",
    "error.not_found": "Jild topilmadi: {path}",
    "error.disk_full": "Diskda joy qolmadi",
    "error.other": "Xato: {error}",

    # Строка размера карточки.
    "size.unknown": "Hajmi hozircha noma’lum",
    "size.done": "Tayyor · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Eski jilddagi fayllarga kirib bo‘lmaydi. Yangi jildni tanlang: agar "
                      "fayllarni u yerga ko‘chirgan bo‘lsangiz, ular topiladi, aks holda "
                      "yuklab olish qaytadan boshlanadi."),
    "relocate.button": "Boshqa jildni tanlash",
    "relocate.choose": "Jildni tanlash…",

    # Кнопки на карточке торрента.
    "action.pause": "Pauza",
    "action.resume": "Davom ettirish",
    "action.folder": "Jildni ochish",
    "action.more": "Yana",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Birinchi bo‘lib yuklab olish",
    "menu.priority": "Ustuvorlik",
    "add.category": "Toifa",
    "category.auto": "O‘zi aniqlaydi",
    "category.none": "Toifasiz",
    "sidebar.categories": "Toifalar",
    "status.moving": "Fayllar ko‘chirilmoqda…",
    "move.failed": "“{name}” ko‘chirilmadi: {error}. Torrent avvalgi joyida qoldi.",
    "move.hint.menu": "Qayta urinib ko‘rish torrent menyusida mumkin: “Maqsad jildiga ko‘chirish”.",
    "move.hint.category": "Qayta urinish uchun toifani yana bir marta tanlang.",
    "move.reason.exists": "jildda bunday nomli fayllar allaqachon bor",
    "move.reason.disk_full": "diskda joy qolmadi",
    "move.reason.no_access": "jildga kirish huquqi yo‘q",
    "move.reason.not_found": "jild topilmadi",
    "menu.category": "Toifa",
    "menu.move_to_target": "Maqsad jildiga ko‘chirish",
    "settings.section.categories": "Toifalar",
    "settings.incomplete": "Yuklanayotganda fayllarni jildda saqlash",
    "settings.incomplete_hint": "Tayyor bo‘lgach, dastur ularni toifa jildiga ko‘chiradi",
    "settings.watch": "Jilddan .torrent fayllarini qo‘shish",
    "settings.watch_hint": "Bu jilddagi yangi .torrent o‘zi qo‘shiladi",
    "categories.hint": "Dastur torrent tarkibiga qarab toifani taklif qiladi va fayllarni uning jildiga joylaydi.",
    "categories.add": "Toifa qo‘shish",
    "categories.name": "Nomi",
    "categories.folder": "Jild",
    "categories.remove": "O‘chirish",
    "category.default.video": "Filmlar",
    "category.default.audio": "Musiqa",
    "category.default.programs": "Dasturlar",
    "category.default.books": "Kitoblar",
    "category.default.other": "Boshqa",
    "share.action": "Ulashish…",
    "share.title": "Do‘stlar bilan ulashish",
    "share.intro": "Fayl yoki papkani tanlang: dastur undan torrent yaratadi va do‘stingiz uchun havola beradi.",
    "share.pick_file": "Fayl tanlash…",
    "share.pick_folder": "Papka tanlash…",
    "share.create": "Yaratish va tarqatish",
    "share.preparing": "Tarqatishga tayyorlanmoqda… {percent}%",
    "share.copy": "Nusxalash",
    "share.close": "Yopish",
    "share.failed": "Torrentni yaratib bo‘lmadi: {error}",
    "share.hint": "Fayllarni faqat shu havolasi bor kishi oladi. Havolani Sparrow Torrent dasturida oching. Torrent ro‘yxatda turgan va dastur ishlayotgan paytda do‘stingiz yuklab olishi mumkin. Provayder manzilingizni o‘zgartirsa, havolani qayta nusxalang.",
    "share.no_proxy": "Proksi orqali sizga hech kim ulana olmaydi: “Proksi orqali” rejimida ulashib bo‘lmaydi.",
    "share.vpn_hint": "Do‘stingiz faqat VPN kiruvchi ulanishlarga ruxsat bersa ulana oladi.",
    "share.address_unknown": "Manzilingiz hali noma’lum — bir daqiqa kuting.",
    "share.home_only": "Internetdagi manzilingiz hali noma’lum: hozircha havola faqat uy tarmog‘ingizdagi do‘stlarda ishlaydi.",
    "share.port_open": "Manzil {address}, {port}-port routerda ochiq.",
    "share.port_closed": "Manzil {address}. {port}-portni routerda ochib bo‘lmadi — do‘stingiz ulana olmasligi mumkin. Routerda UPnP ni yoqing yoki {port}-portni yo‘naltiring.",
    "share.address": "Manzil {address}, port {port}.",
    "menu.copy_share_link": "Do‘st uchun havolani nusxalash",
    "status.link_only": "Faqat havola orqali tarqatilmoqda",
    "menu.watch": "Ko‘rish",
    "menu.watch_start": "Yuklanayotganda ko‘rish",
    "status.stream_preparing": "Ko‘rishga tayyorlanmoqda… {percent}",
    "status.stream_ready": "Ko‘rishga tayyor",
    "watch.failed": "Faylni ochib bo‘lmadi: {error}",
    "menu.seed_limit": "Tarqatish muddati",
    "seed.title": "Tarqatish muddati",
    "seed.default": "Sozlamalardagidek",
    "seed.none": "Cheklovsiz",
    "seed.ratio1": "Hajmicha tarqatguncha",
    "seed.24h": "24 soat",
    "seed.7d": "7 kun",
    "seed.after": "Keyin:",
    "seed.after_pause": "pauzaga qo‘yish",
    "seed.after_remove": "ro‘yxatdan olib tashlash (fayllar qoladi)",
    "status.seed_done": "Tarqatish yakunlandi",
    "menu.copy_magnet": "Magnet havolasini nusxalash",
    "menu.recheck": "Fayllarni tekshirish",
    "menu.remove": "Olib tashlash…",
    "menu.open_folder_failed": "{path} jildini ochib bo‘lmadi: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Yuqori",
    "priority.normal": "Oddiy",
    "priority.low": "Past",
    "priority.skip": "Yuklab olinmasin",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Aralash",
    "programs.program_tip": "Dastur: ikki marta bosilganda ishga tushadi",
    "programs.disguised_tip": "Bu fayl o‘zini boshqa fayl qilib ko‘rsatmoqda, aslida esa dastur",
    "programs.found": "Torrentda dasturlar bor: {names}. Ular yuklab olinmaydi.",
    "programs.will_download": "Torrentdagi dasturlar yuklab olinadi.",
    "programs.download": "Ularni ham yuklab olish",
    "programs.more": "{names} va yana {count} ta",
    "programs.disguised": "Ehtiyot bo‘ling: boshqa fayl qiyofasidagi dasturlar bor: {names}. Ularni faqat qo‘lda belgilash mumkin.",
    "priority.hint.high": "Yuqori — darhol boshlanadi, qolganlari kutadi",
    "priority.hint.normal": "Oddiy — navbatini kutadi",
    "priority.hint.low": "Past — boshqasi tugagach boshlanadi",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Hammasi",
    "filter.downloading": "Yuklanmoqda",
    "filter.seeding": "Tarqatilmoqda",
    "filter.paused": "Pauzada",
    "filter.queued": "Navbatda",
    "filter.error": "Xatolar",
    "sidebar.title": "Torrentlar",
    "sidebar.speed_now": "Hozirgi tezlik",
    "sidebar.speed_in": "yuklab olish",
    "sidebar.speed_out": "uzatish",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Torrent qo‘shish…",
    "main.add_magnet": "Havola orqali qo‘shish…",
    "main.settings": "Sozlamalar…",
    "main.check_updates": "Yangilanishlarni tekshirish…",
    "main.about": "Dastur haqida",
    "main.exit": "Chiqish",
    "main.add_button": "Torrent qo‘shish",
    "main.magnet_button": "Havola orqali",
    "main.remove_button": "Olib tashlash",
    "main.search": "Nomi bo‘yicha qidirish",
    "main.menu": "Sozlamalar va menyu",
    "main.sort": "Tartib:",
    "main.settings_save_failed": "Sozlamalarni diskka saqlab bo‘lmadi.",
    "main.open_failed": "Torrentni ochib bo‘lmadi: {error}",
    "main.already_added": "Bu torrent allaqachon ro‘yxatda bor",
    "main.file_filter": "Torrent fayllar (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Havola orqali qo‘shish",
    "magnet.label": "Magnet havola yoki .torrent manzili:",
    "link.not_link": "Bu havola emas. Magnet havolani yoki http:// yoki https:// bilan boshlanadigan .torrent manzilini qo‘ying.",
    "link.fetching": "Torrent yuklab olinmoqda…",
    "link.not_torrent": "Havola torrentga olib bormaydi. Sayt kirishni talab qilsa, faylni brauzerda yuklab oling va Sparrow Torrent’da oching.",
    "link.failed": "Torrentni yuklab olib bo‘lmadi: {error}",
    "link.vpn_missing": "VPN ulanmagan — Sparrow Torrent VPN’siz havola orqali yuklab olmaydi.",
    "link.reason.http": "sayt {code} xatosi bilan javob berdi",
    "link.reason.too_big": "fayl juda katta",
    "link.reason.timeout": "sayt o‘z vaqtida javob bermadi",
    "link.reason.redirects": "sayt boshqa manzilga juda ko‘p marta yo‘naltirdi",
    "link.reason.bad_redirect": "sayt Sparrow Torrent ocha olmaydigan manzilga yo‘naltirdi",
    "link.reason.proxy_unreachable": "proksi javob bermayapti",
    "link.reason.proxy_login": "proksi login yoki parolni qabul qilmadi",
    "link.reason.proxy_refused": "proksi sayt bilan ulana olmadi",
    "link.reason.not_socks5": "bu SOCKS5 proksi emas",
    "link.reason.cut_short": "yuklab olish uzilib qoldi",
    "link.reason.bad_link": "havola noto‘g‘ri",
    "link.reason.not_found": "sayt topilmadi — internet ulanishini tekshiring",
    "link.reason.certificate": "sayt ishonib bo‘lmaydigan sertifikat ko‘rsatdi",
    "import.action": "Boshqa dasturdan ko‘chirib olish…",
    "import.title": "Torrentlarni boshqa dasturdan ko‘chirib olish",
    "import.nothing": "Bu kompyuterda qBittorrent, uTorrent yoki BitTorrent topilmadi",
    "import.close_program": "Torrentlarni ko‘chirish uchun {program} dasturini yoping",
    "import.sqlite": "{program} dasturining bu versiyasi torrentlarni bazada saqlaydi — Sparrow Torrent hozircha uni o‘qiy olmaydi",
    "import.recheck": "Qayta tekshirish",
    "import.button": "Ko‘chirish ({count})",
    "import.state.seeding": "tarqatilmoqda",
    "import.state.paused": "pauzada",
    "import.state.downloading": "yuklanmoqda",
    "import.present": "Sparrow Torrent’da allaqachon bor",
    "import.missing": "fayllar topilmadi",
    "import.broken": "o‘qib bo‘lmaydi",
    "import.done": "Ko‘chirilgan torrentlar: {count}. Ular {program} dasturida qoldi — hammasi joyida ekaniga ishonch hosil qilgach, o‘sha yerdan olib tashlang.",
    "import.failed_some": "Ko‘chirib bo‘lmadi: {count} (tafsilotlar jurnalda).",
    "import.nothing_new": "Hech narsa ko‘chirilmadi: bu torrentlar Sparrow Torrent’da allaqachon bor",
    "import.offer": "{program} dasturida torrentlar topildi: {count}. Ularni Sparrow Torrent’ga ko‘chirish kerakmi?",
    "import.offer_yes": "Ko‘chirish…",
    "import.offer_no": "Kerak emas",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Avval yangilari",
    "sort.name": "Nomi bo‘yicha",
    "sort.size": "Hajmi bo‘yicha",
    "sort.progress": "Jarayon bo‘yicha",
    "sort.priority": "Ustuvorlik bo‘yicha",

    # Пустой список.
    "empty.title": "Yuklab olinayotganlar shu yerda ko‘rinadi",
    "empty.hint": "yoki .torrent faylni oynaga torting",
    "empty.nothing_found": "Hech narsa topilmadi",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Ulanmoqda…",
    "connection.online": "Ulangan",
    "connection.no_incoming": "Kiruvchi ulanishlar yo‘q — yuklab olish sekinroq bo‘lishi mumkin",
    "connection.offline": "Aloqa yo‘q",
    "connection.no_incoming_tip": ("Tezlik pastroq bo‘lishi mumkin. Routerda UPnP funksiyasini "
                                   "yoqing yoki {port} portini qo‘lda yo‘naltiring."),
    "connection.offline_tip": "Hech kimga ulanib bo‘lmayapti. Internet aloqasini tekshiring.",
    "limit.tip": "Cheklovni o‘zgartirish uchun bosing",
    "quiet.title": "Sokin rejim",
    "quiet.schedule": "Jadval bo‘yicha:",
    "quiet.until": "–",
    "quiet.hint": "Oynaning pastidagi toshbaqa sokin rejimni qo‘lda yoqadi va o‘chiradi — jadvaldagi keyingi o‘zgarishgacha.",
    "quiet.tip_on": "Sokin rejim yoqilgan: ↓ {down}, ↑ {up}. O‘chirish uchun bosing.",
    "quiet.tip_off": "Sokin rejim: ↓ {down}, ↑ {up}. Yoqish uchun bosing.",
    "limit.none": "Cheklovsiz",
    "limit.current": "(cheklov {speed})",
    # «D: diskida 412 GB bo‘sh»; без буквы диска — «Diskda 412 GB bo‘sh».
    "space.free_drive": "{drive} diskida {size} bo‘sh",
    "space.free_place": "{place} {size} bo‘sh",
    "space.disk": "Diskda",
    "space.enough": "{free} — yetarli",
    "space.short": "Joy yetmaydi: yana {size} kerak",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Fayllar",
    "details.details": "Tafsilotlar",
    "details.column.name": "Nomi",
    "details.column.size": "Hajmi",
    "details.column.done": "Tayyor",
    "details.column.priority": "Ustuvorlik",
    "details.location": "Joylashuv",
    "details.advanced": "Qo‘shimcha",
    "details.copy": "Nusxalash",
    "details.peers": "Ishtirokchilar",
    "details.column.address": "Manzil",
    "details.column.state": "Holat",
    "details.column.client": "Dastur",
    "details.column.have": "Ularda bor",
    "details.added": "Qo‘shilgan: {date}",
    "details.added_unknown": "Qo‘shilgan: —",
    "details.ratio": "Uzatildi: yuklab olinganning {ratio}",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Faqat yopiq trekerlarda ahamiyatli",
    "details.advanced_hint": "xesh, trekerlar, ishtirokchilar",
    "details.hash": "Xesh",
    "details.trackers": "Trekerlar",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Yangilanmoqda",
    "tracker.working": "Ishlayapti",
    "tracker.error": "Xato: {error}",
    "tracker.error_code": "kod {code}",
    "tracker.not_contacted": "Hali ulanilmagan",

    # Окно «Добавить торрент».
    "add.title": "Torrent qo‘shish",
    "add.magnet_title": "Magnet havola",  # вместо названия, если в ссылке его нет
    "add.save_to": "Saqlash jildi",
    "add.subfolder": "Alohida jildga joylash",
    "add.subfolder_named": "“{name}” alohida jildiga joylash",
    "add.subfolder_hint": "Belgilanmasa, fayllar to‘g‘ridan-to‘g‘ri tanlangan jildga tushadi",
    "add.select_all": "Hammasini belgilash",
    "add.clear_all": "Barcha belgilarni olib tashlash",
    "add.start": "Darhol boshlash",
    "add.first": "Birinchi bo‘lib yuklab olish",
    "add.button": "Qo‘shish",
    "add.no_files_yet": "Torrent haqida ma’lumot olingach, fayllar ro‘yxati paydo bo‘ladi",
    "add.selected": "{total} tadan {selected} tasi tanlandi",

    # Окно «Настройки».
    "settings.title": "Sozlamalar",
    "settings.section.general": "Asosiy",
    "settings.section.speed": "Tezlik",
    "settings.section.appearance": "Ko‘rinish",
    "settings.section.expert": "Qo‘shimcha",
    "settings.save": "Saqlash",
    # «Основные».
    "settings.dir": "Yuklab olish jildi",
    "settings.subfolder": "Har bir torrentni alohida jildga joylash",
    "settings.subfolder_hint": "Buni har bir torrentni qo‘shayotganda o‘zgartirish mumkin",
    "settings.tray": "Yopish tugmasi bildirishnomalar maydoniga yig‘adi",
    "settings.tray_hint": ("Yuklab olish davom etadi; chiqish uchun soat yonidagi belgi "
                           "menyusidan foydalaning"),
    "settings.assoc": ".torrent fayllar va magnet havolalarni shu dasturda ochish",
    "settings.updates": "Yangilanishlarni avtomatik tekshirish",
    "settings.updates_hint": "Kuniga bir marta; yangilanish faqat roziligingiz bilan o‘rnatiladi",
    "shutdown.action": "Hammasi yuklab olingach, kompyuterni o‘chirish",
    "shutdown.title": "Kompyuterni o‘chirish",
    "shutdown.countdown": "Hammasi yuklab olindi. Kompyuter {seconds} soniyadan keyin o‘chadi.",
    "shutdown.nothing": "Hozir hech narsa yuklab olinmayapti.",
    "settings.keep_awake": "Yuklab olish davomida kompyuter uxlab qolmasin",
    "settings.keep_awake_hint": "Tarqatish va pauzadagi torrentlar kompyuterning uxlashiga xalaqit bermaydi",
    # «Скорость».
    "settings.limits": "Tezlik cheklovlari",
    "settings.limit_down": "Yuklab olishni cheklash",
    "settings.limit_up": "Uzatishni cheklash",
    "settings.no_limit": "cheklovsiz",
    "settings.queue": "Bir vaqtda nechta torrent ishlaydi",
    "settings.max_down": "Bir vaqtda yuklab olish",
    "settings.max_seed": "Bir vaqtda tarqatish",
    "settings.max_total": "Jami faol",
    "settings.queue_hint": "Qolganlari “Navbatda” kutadi va boshqasi tugagach o‘zi boshlanadi",
    # «Внешний вид».
    "settings.language": "Til",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Windows kabi — {name}",
    "theme.dark": "Qorong‘i",
    "theme.light": "Yorug‘",
    "theme.system": "Windows kabi",
    "settings.accent": "Urg‘u rangi",
    "accent.teal": "Moviy-yashil",
    "accent.blue": "Ko‘k",
    "accent.purple": "Binafsha",
    "accent.orange": "To‘q sariq",
    "accent.pink": "Pushti",
    "settings.text_size": "Matn o‘lchami",
    "text_size.normal": "Oddiy",
    "text_size.large": "Katta",
    "settings.appearance_hint": ("O‘zgarishlar darhol ko‘rinadi; “Bekor qilish” eski "
                                 "ko‘rinishni qaytaradi"),
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Port",
    "settings.port_placeholder": "avtomatik tanlanadi",
    "settings.port_hint": "0 — avtomatik tanlash",
    "settings.port_error": "Port: 0 yoki {low}–{high} oralig‘idagi son",
    "settings.encryption": "Shifrlash",
    "encryption.prefer": "Afzal",
    "encryption.require": "Majburiy",
    "settings.encryption_hint": ("“Majburiy” — faqat shifrlangan ulanishlar, lekin "
                                 "ishtirokchilar kamroq"),
    "settings.dht": "DHT",
    "settings.dht_hint": "Trekersiz ishtirokchilarni topish",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Uy tarmog‘ingizdagi ishtirokchilarni topish",
    "settings.upnp": "UPnP va NAT-PMP",
    "settings.upnp_hint": "Routerda portni avtomatik ochish",
    "hide.title": "Manzilimni yashirish",
    "hide.intro": "Boshqa ishtirokchilar va trekerlar sizning emas, VPN yoki proksi manzilini ko‘radi.",
    "hide.off": "Yashirmaslik",
    "hide.vpn": "VPN orqali",
    "hide.proxy": "SOCKS5 proksi orqali",
    "hide.vpn_label": "Ulanish",
    "hide.vpn_missing": "{name} — ulanmagan",
    "hide.vpn_none": "VPN ulanishini tanlang",
    "hide.vpn_hint": "Ulanish uzilsa, torrentlar pauzaga qo‘yiladi va u qaytgach davom etadi. Ko‘pchilik VPN DNS so‘rovlarini ham o‘zi orqali o‘tkazadi; sizniki o‘tkazmasa, provayderingiz trekerlar nomini ko‘rishi mumkin.",
    "hide.proxy_host": "Manzil",
    "hide.proxy_port": "Port",
    "hide.proxy_user": "Login",
    "hide.proxy_password": "Parol",
    "hide.proxy_password_again": "Saqlangan parolni o‘qib bo‘lmadi — uni qaytadan kiriting",
    "hide.proxy_error": "Proksi manzilini va 1 dan 65535 gacha portni kiriting",
    "hide.check": "Tekshirish",
    "hide.checking": "Tekshirilmoqda…",
    "hide.result.ok": "Proksi ishlayapti",
    "hide.result.no_udp": "Bu proksi UDP o‘tkazmaydi: trekersiz torrentlar ishtirokchilarni topa olmaydi, boshqalari esa kamroq topishi mumkin. To‘liq tezlik uchun VPN dan foydalaning yoki “Yashirmaslik” ni tanlang.",
    "hide.result.auth_failed": "Login yoki parol noto‘g‘ri",
    "hide.result.unreachable": "Proksi javob bermayapti: {error}",
    "hide.result.not_socks5": "Bu manzil SOCKS5 proksi emas",
    "hide.after_save": "Sozlamalar saqlandi, lekin proksida nimadir noto‘g‘ri. {result}",
    "hide.mapping_off": "Manzilingiz yashirilgan paytda UPnP va uy tarmog‘ida qidirish o‘chirilgan",
    "hide.anonymous": "Anonim rejim: ilova nomi va versiyasini ko‘rsatmaslik",
    "hide.anonymous_hint": "Ba’zi yopiq trekerlar nomsiz mijozlarni yoqtirmaydi",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Tayyor. Agar .torrent fayllar boshqa dasturda ochilsa, Windows dasturni "
                   "tanlashni so‘raydi — “{app}” dasturini tanlang."),
    "assoc.already": ("Tayyor. .torrent fayllar “{app}” dasturida ochiladi. Magnet havolani "
                      "birinchi marta bosganingizda brauzer ruxsat so‘raydi — bu odatiy hol."),
    "assoc.failed": "Dasturni ro‘yxatdan o‘tkazib bo‘lmadi: {error}",
    "assoc.settings_failed": "Windows sozlamalarini ochib bo‘lmadi: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Torrent fayl ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Yuklab olingan fayllarni ham o‘chirish (Savatga o‘tkazish)",
    "remove.no_bin": ("Bu diskda Savat yo‘q, shuning uchun fayllar butunlay o‘chiriladi. "
                      "O‘chirilsinmi?"),
    "remove.button": "Olib tashlash",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Butunlay o‘chirish",
    "remove.more": "… va yana {n} ta",
    "remove.recycle_failed": "Savatga o‘tkazib bo‘lmadi",
    "remove.delete_failed": "O‘chirib bo‘lmadi",
    "remove.shared": ("Bu fayllar ro‘yxatdagi boshqa torrentlarga kerak, shuning uchun ular "
                      "joyida qoldirildi:"),
    "remove.left": "{failure} ({error}). Fayllar joyida qoldirildi:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Yo‘l topilmadi: {path}",
    "recycle.no_bin": "Savat yo‘q: {path}. O‘chirish bekor qilindi",
    "recycle.busy": "Fayllar band; Savatga o‘tkazib bo‘lmadi (kod {code})",
    "recycle.failed_code": "Savatga o‘tkazib bo‘lmadi (kod {code})",
    "recycle.aborted": "Savatga o‘tkazish to‘xtatildi",
    "recycle.failed_path": "Savatga o‘tkazib bo‘lmadi: {path}",

    # Обновление программы.
    "update.no_network": ("Yangilanishlarni tekshirib bo‘lmadi: GitHub bilan aloqa yo‘q. "
                          "Keyinroq qayta urinib ko‘ring."),
    "update.up_to_date": "Sizda eng so‘nggi versiya ({version}).",
    "update.not_authentic": "Yangilanish haqiqiylik tekshiruvidan o‘tmadi va o‘rnatilmaydi.",
    "update.download_failed": "Yangilanishni yuklab olib bo‘lmadi. Keyinroq qayta urinib ko‘ring.",
    "update.launch_failed": "Yangilanish o‘rnatuvchisini ishga tushirib bo‘lmadi.",
    "update.available": "Yangilanish mavjud",
    "update.version": "{version} versiyasi chiqdi (sizda {current}).",
    "update.now": "Hozir yangilash",
    "update.later": "Keyinroq",
    "update.downloading": "Yangilanish yuklab olinmoqda…",

    # Значок в трее.
    "tray.open": "Ochish",
    "tray.pause_all": "Hammasini pauza qilish",
    "tray.resume_all": "Hammasini davom ettirish",
    "tray.finished": "Yuklab olindi: {name}",
    "tray.watch_added": "Jilddan qo‘shildi: {names}",
    "privacy.vpn": "VPN orqali",
    "privacy.vpn_down": "VPN uzildi — torrentlar pauzada",
    "privacy.proxy": "Proksi orqali",
    "privacy.proxy_down": "Proksi javob bermayapti",
    "tray.vpn_down": "VPN uzildi: u qaytguncha torrentlar pauzada.",
    "tray.vpn_up": "VPN yana ishlayapti: torrentlar davom etmoqda.",
    "tray.finished_programs": "Yuklab olindi: {name}. Undagi dasturlar yuklab olinmadi — ko‘rish uchun bosing.",
    "tray.programs": "“{name}” ichida dasturlar bor — ular yuklab olinmayapti. Ko‘rish uchun bosing.",
    "tray.update": "{app} {version}. Yangilash uchun bosing.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «5 ta ishtirokchiga ulangan» (одна форма).
    "people.count": ("{n} ta ishtirokchiga ulangan",),
    # «5,7 GB (2 ta fayl)».
    "add.files_summary": ("{size} ({n} ta fayl)",),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("{n} ta torrent ro‘yxatdan olib tashlansinmi?",),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — torrentning {n} ta fayli (jilddagi boshqa narsalarga "
                        "tegilmaydi)",),
}


# Одна форма: после числа слово не меняется.
plural_index = single


NUMBERS = {
    "decimal": ",",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": "{n}%",
    # Время до конца: «8 s», «10 daq 23 s», «2 soat 41 daq 05 s», «3 kun 4 soat».
    "eta": {
        "s": f"{{s}}{NBSP}s",
        "ms": f"{{m}}{NBSP}daq {{s:02d}}{NBSP}s",
        "hms": f"{{h}}{NBSP}soat {{m:02d}}{NBSP}daq {{s:02d}}{NBSP}s",
        "dh": f"{{d}}{NBSP}kun {{h}}{NBSP}soat",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# sid (seed), pir (peer), xesh (hash), treker, reyting, nisbat (ratio); английские seed, peer,
# DHT, hash, ratio, tracker проверяются для языков латиницей и так.
FORBIDDEN: tuple[str, ...] = ("sid", "pir", "dht", "xesh", "treker", "reyting", "nisbat")
