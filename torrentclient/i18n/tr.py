"""Турецкий словарь.

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«siz» (как в турецкой Windows), без жаргона на главном экране: «Başkalarıyla paylaşılıyor», а
не «Seed». Термины: torrent, magnet bağlantısı, paylaşmak (раздача), sıra («Sırada»), öncelik,
kişiler (участники), Duraklat/Sürdür, Kaldır (из списка) и Sil (файлы), Geri Dönüşüm Kutusu,
Ayarlar, bildirim alanı (трей), bağlantı noktası (порт). Кавычки “…”.

Подстановки не получают турецких окончаний (их форма зависит от слова): окончание стоит у
слова рядом («{path} klasörüne», «“{app}” uygulamasını»). Форма по числу одна: после числа
существительное в турецком не меняется («5 dosya»). Процент — «%63».
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import single

NBSP = " "

NAME = "Türkçe"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} zaten çalışıyor ancak henüz yanıt vermiyor; hâlâ açılıyor "
                           "olabilir. Biraz bekleyip yeniden deneyin."),
    "app.crash": "Beklenmeyen bir hata oluştu:\n{error}\n\nAyrıntılar günlüğe kaydedildi.",
    "app.mutex_failed": "Mutex oluşturulamadı (kod {code})",
    "app.pipe_failed": "Kanal açılamadı: {error}",
    "app.about": "{app} {version}\n\nGeliştirici: {author}\nKaynak kod: {url}",

    # Общие кнопки.
    "button.cancel": "İptal",
    "button.browse": "Gözat…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Hazırlanıyor",
    "state.checking": "Denetleniyor",
    "state.downloading": "İndiriliyor",
    "state.seeding": "Tamamlandı",
    "state.paused": "Duraklatıldı",
    "state.queued": "Sırada",
    "state.error": "Hata",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Torrent bilgileri alınıyor…",
    "status.checking": "İndirilen dosyalar denetleniyor…",
    "status.searching": "İndirmek için kişi aranıyor…",
    "status.stalled": "Kişiler bekleniyor…",
    "status.downloading": "İndiriliyor",
    "status.seeding": "Başkalarıyla paylaşılıyor",
    "status.paused": "Elle duraklatıldı",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Sırası gelince paylaşmaya başlayacak",
    "status.queued_after": "“{name}” bitince devam edecek",
    "status.queued": "Diğerleri bitince başlayacak",
    "size.of": "{done} / {total}",
    "status.remaining": "{eta} kaldı",

    # Ошибка торрента.
    "error.no_access": "{path} klasörüne erişim yok",
    "error.not_found": "Klasör bulunamadı: {path}",
    "error.disk_full": "Diskte yer kalmadı",
    "error.other": "Hata: {error}",

    # Строка размера карточки.
    "size.unknown": "Boyut henüz bilinmiyor",
    "size.done": "Tamamlandı · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Eski klasördeki dosyalara ulaşılamıyor. Yeni bir klasör seçin: dosyaları "
                      "oraya taşıdıysanız bulunurlar, yoksa indirme baştan başlar."),
    "relocate.button": "Başka klasör seç",
    "relocate.choose": "Klasör seç…",

    # Кнопки на карточке торрента.
    "action.pause": "Duraklat",
    "action.resume": "Sürdür",
    "action.folder": "Klasörü aç",
    "action.more": "Diğer",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Önce indir",
    "menu.priority": "Öncelik",
    "add.category": "Kategori",
    "category.auto": "Otomatik belirle",
    "category.none": "Kategorisiz",
    "sidebar.categories": "Kategoriler",
    "status.moving": "Dosyalar taşınıyor…",
    "move.failed": "“{name}” taşınamadı: {error}. Torrent eski yerinde kaldı.",
    "move.hint.menu": "Yeniden denemek için torrentin menüsündeki “Hedef klasöre taşı” öğesini kullanabilirsiniz.",
    "move.hint.category": "Yeniden denemek için kategoriyi bir kez daha seçin.",
    "move.reason.exists": "klasörde aynı adlı dosyalar zaten var",
    "move.reason.disk_full": "disk dolu",
    "move.reason.no_access": "klasöre erişim yok",
    "move.reason.not_found": "klasör bulunamadı",
    "menu.category": "Kategori",
    "menu.move_to_target": "Hedef klasöre taşı",
    "settings.section.categories": "Kategoriler",
    "settings.incomplete": "İndirilirken dosyaları bir klasörde tut",
    "settings.incomplete_hint": "Bitince uygulama dosyaları kategorinin klasörüne taşır",
    "settings.watch": "Bir klasörden .torrent dosyalarını ekle",
    "settings.watch_hint": "Bu klasördeki yeni bir .torrent kendiliğinden eklenir",
    "categories.hint": "Uygulama, torrent içeriğine göre bir kategori önerir ve dosyaları o kategorinin klasörüne koyar.",
    "categories.add": "Kategori ekle",
    "categories.name": "Ad",
    "categories.folder": "Klasör",
    "categories.remove": "Kaldır",
    "category.default.video": "Filmler",
    "category.default.audio": "Müzik",
    "category.default.programs": "Programlar",
    "category.default.books": "Kitaplar",
    "category.default.other": "Diğer",
    "share.action": "Paylaş…",
    "share.title": "Arkadaşlarla paylaş",
    "share.intro": "Bir dosya ya da klasör seçin: uygulama bundan bir torrent oluşturur ve arkadaşınız için bir bağlantı verir.",
    "share.pick_file": "Dosya seç…",
    "share.pick_folder": "Klasör seç…",
    "share.create": "Oluştur ve paylaş",
    "share.preparing": "Paylaşıma hazırlanıyor… %{percent}",
    "share.copy": "Kopyala",
    "share.close": "Kapat",
    "share.failed": "Torrent oluşturulamadı: {error}",
    "share.hint": "Dosyalara yalnızca bu bağlantıya sahip olan ulaşabilir. Bağlantıyı Sparrow Torrent’te açın. Torrent listede olduğu ve uygulama çalıştığı sürece arkadaşınız indirebilir. Sağlayıcınız adresinizi değiştirirse bağlantıyı yeniden kopyalayın.",
    "share.no_proxy": "Proxy üzerinden kimse size bağlanamaz: “proxy üzerinden” modunda paylaşım yapılamaz.",
    "share.vpn_hint": "Arkadaşınız yalnızca VPN’iniz gelen bağlantılara izin veriyorsa bağlanabilir.",
    "share.address_unknown": "Adresiniz henüz bilinmiyor — bir dakika bekleyin.",
    "share.home_only": "İnternet adresiniz henüz bilinmiyor: şimdilik bağlantı yalnızca ev ağınızdaki arkadaşlarda çalışır.",
    "share.port_open": "Adres {address}, {port} numaralı bağlantı noktası yönlendiricide açık.",
    "share.port_closed": "Adres {address}. {port} numaralı bağlantı noktası yönlendiricide açılamadı — arkadaşınız bağlanamayabilir. Yönlendiricinizde UPnP’yi açın ya da {port} numaralı bağlantı noktasını yönlendirin.",
    "share.address": "Adres {address}, bağlantı noktası {port}.",
    "menu.copy_share_link": "Arkadaş için bağlantıyı kopyala",
    "status.link_only": "Yalnızca bağlantıyla paylaşılıyor",
    "menu.watch": "İzle",
    "menu.watch_start": "İndirirken izle",
    "status.stream_preparing": "İzlemeye hazırlanıyor… {percent}",
    "status.stream_ready": "İzlemeye hazır",
    "watch.failed": "Dosya açılamadı: {error}",
    "menu.seed_limit": "Paylaşma sınırı",
    "seed.title": "Paylaşma sınırı",
    "seed.default": "Ayarlardaki gibi",
    "seed.none": "Sınırsız",
    "seed.ratio1": "Boyutu kadar paylaşana dek",
    "seed.24h": "24 saat",
    "seed.7d": "7 gün",
    "seed.after": "Sonra:",
    "seed.after_pause": "duraklat",
    "seed.after_remove": "listeden kaldır (dosyalar kalır)",
    "status.seed_done": "Paylaşım tamamlandı",
    "menu.copy_magnet": "Magnet bağlantısını kopyala",
    "menu.recheck": "Dosyaları denetle",
    "menu.remove": "Kaldır…",
    "menu.open_folder_failed": "{path} klasörü açılamadı: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Yüksek",
    "priority.normal": "Normal",
    "priority.low": "Düşük",
    "priority.skip": "İndirilmesin",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Karışık",
    "programs.program_tip": "Program: çift tıklayınca çalışır",
    "programs.disguised_tip": "Bu dosya başka bir şeymiş gibi görünüyor ama aslında bir program",
    "programs.found": "Bu torrentte programlar var: {names}. Bunlar indirilmeyecek.",
    "programs.will_download": "Bu torrentteki programlar indirilecek.",
    "programs.download": "Bunları da indir",
    "programs.more": "{names} ve {count} tane daha",
    "programs.disguised": "Dikkat: başka dosya gibi görünen programlar var: {names}. Bunları yalnızca elle işaretleyebilirsiniz.",
    "priority.hint.high": "Yüksek — hemen başlar, diğerleri bekler",
    "priority.hint.normal": "Normal — sırası gelince başlar",
    "priority.hint.low": "Düşük — başka biri bitince başlar",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Tümü",
    "filter.downloading": "İndiriliyor",
    "filter.seeding": "Paylaşılıyor",
    "filter.paused": "Duraklatıldı",
    "filter.queued": "Sırada",
    "filter.error": "Hatalı",
    "sidebar.title": "Torrentler",
    "sidebar.speed_now": "Anlık hız",
    "sidebar.speed_in": "indirme",
    "sidebar.speed_out": "yükleme",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Torrent ekle…",
    "main.add_magnet": "Bağlantıyla ekle…",
    "main.settings": "Ayarlar…",
    "main.check_updates": "Güncellemeleri denetle…",
    "main.about": "Hakkında",
    "main.exit": "Çıkış",
    "main.add_button": "Torrent ekle",
    "main.magnet_button": "Bağlantıyla",
    "main.remove_button": "Kaldır",
    "main.search": "Ada göre ara",
    "main.menu": "Ayarlar ve menü",
    "main.sort": "Sırala:",
    "main.settings_save_failed": "Ayarlar diske kaydedilemedi.",
    "main.open_failed": "Torrent açılamadı: {error}",
    "main.already_added": "Bu torrent zaten listede",
    "main.file_filter": "Torrent dosyaları (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Bağlantıyla ekle",
    "magnet.label": "Magnet bağlantısı veya .torrent adresi:",
    "link.not_link": "Bu bir bağlantı değil. Bir magnet bağlantısı ya da http:// veya https:// ile başlayan bir .torrent adresi yapıştırın.",
    "link.fetching": "Torrent indiriliyor…",
    "link.not_torrent": "Bağlantı bir torrente çıkmıyor. Site oturum açmanızı istiyorsa dosyayı tarayıcınızda indirin ve Sparrow Torrent ile açın.",
    "link.failed": "Torrent indirilemedi: {error}",
    "link.vpn_missing": "VPN bağlı değil — Sparrow Torrent, VPN olmadan bağlantıyla indirme yapmaz.",
    "link.reason.http": "site {code} hatasıyla yanıt verdi",
    "link.reason.too_big": "dosya çok büyük",
    "link.reason.timeout": "site zamanında yanıt vermedi",
    "link.reason.redirects": "site çok fazla kez başka bir adrese yönlendirdi",
    "link.reason.bad_redirect": "site, Sparrow Torrent’ın açmadığı bir adrese yönlendirdi",
    "link.reason.proxy_unreachable": "proxy yanıt vermiyor",
    "link.reason.proxy_login": "proxy kullanıcı adını veya parolayı kabul etmedi",
    "link.reason.proxy_refused": "proxy siteye bağlanamadı",
    "link.reason.not_socks5": "bu bir SOCKS5 proxy’si değil",
    "link.reason.cut_short": "indirme yarıda kesildi",
    "link.reason.bad_link": "bağlantı yanlış",
    "link.reason.not_found": "site bulunamadı — internet bağlantınızı kontrol edin",
    "link.reason.certificate": "site güvenilmeyen bir sertifika sundu",
    "import.action": "Başka programdan aktar…",
    "import.title": "Torrentleri başka bir programdan aktar",
    "import.nothing": "Bu bilgisayarda qBittorrent, uTorrent veya BitTorrent bulunamadı",
    "import.close_program": "Torrentleri aktarmak için {program} programını kapatın",
    "import.sqlite": "{program} programının bu sürümü torrentleri bir veritabanında saklıyor — Sparrow Torrent bunu henüz okuyamıyor",
    "import.recheck": "Yeniden denetle",
    "import.button": "Aktar ({count})",
    "import.state.seeding": "paylaşılıyor",
    "import.state.paused": "duraklatıldı",
    "import.state.downloading": "indiriliyor",
    "import.present": "Sparrow Torrent’te zaten var",
    "import.missing": "dosyalar bulunamadı",
    "import.broken": "okunamıyor",
    "import.done": "Aktarılan torrent sayısı: {count}. Torrentler {program} içinde duruyor — her şeyin yerinde olduğundan emin olunca onları oradan kaldırın.",
    "import.failed_some": "Aktarılamayanlar: {count} (ayrıntılar günlükte).",
    "import.nothing_new": "Hiçbir şey aktarılmadı: bu torrentler zaten Sparrow Torrent’te",
    "import.offer": "{program} içinde {count} torrent bulundu. Sparrow Torrent’e aktarılsın mı?",
    "import.offer_yes": "Aktar…",
    "import.offer_no": "Hayır, teşekkürler",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Önce en yeni",
    "sort.name": "Ada göre",
    "sort.size": "Boyuta göre",
    "sort.progress": "İlerlemeye göre",
    "sort.priority": "Önceliğe göre",

    # Пустой список.
    "empty.title": "İndirmeleriniz burada görünecek",
    "empty.hint": "ya da bir .torrent dosyasını pencereye sürükleyin",
    "empty.nothing_found": "Hiçbir şey bulunamadı",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Bağlanılıyor…",
    "connection.online": "Bağlandı",
    "connection.no_incoming": "Gelen bağlantı yok — indirme daha yavaş olabilir",
    "connection.offline": "Bağlantı yok",
    "connection.no_incoming_tip": ("Hız düşük olabilir. Yönlendiricinizde UPnP’yi açın ya da "
                                   "{port} numaralı bağlantı noktasını elle yönlendirin."),
    "connection.offline_tip": "Kimseye ulaşılamıyor. İnternet bağlantınızı denetleyin.",
    "limit.tip": "Sınırı değiştirmek için tıklayın",
    "quiet.title": "Sessiz mod",
    "quiet.schedule": "Zamanlama:",
    "quiet.until": "–",
    "quiet.hint": "Pencerenin altındaki kaplumbağa sessiz modu elle açıp kapatır; zamanlamadaki bir sonraki değişikliğe kadar geçerlidir.",
    "quiet.tip_on": "Sessiz mod açık: ↓ {down}, ↑ {up}. Kapatmak için tıklayın.",
    "quiet.tip_off": "Sessiz mod: ↓ {down}, ↑ {up}. Açmak için tıklayın.",
    "limit.none": "Sınırsız",
    "limit.current": "(sınır {speed})",
    # «D: sürücüsünde 412 GB boş»; без буквы диска — «Diskte 412 GB boş».
    "space.free_drive": "{drive} sürücüsünde {size} boş",
    "space.free_place": "{place} {size} boş",
    "space.disk": "Diskte",
    "space.enough": "{free} — yeterli",
    "space.short": "Yer yetmiyor: {size} daha gerekli",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Dosyalar",
    "details.details": "Ayrıntılar",
    "details.column.name": "Ad",
    "details.column.size": "Boyut",
    "details.column.done": "İlerleme",
    "details.column.priority": "Öncelik",
    "details.location": "Konum",
    "details.advanced": "Gelişmiş",
    "details.copy": "Kopyala",
    "details.peers": "Kişiler",
    "details.column.address": "Adres",
    "details.column.state": "Durum",
    "details.column.client": "Uygulama",
    "details.column.have": "Onlarda bulunan",
    "details.added": "Eklenme tarihi: {date}",
    "details.added_unknown": "Eklenme tarihi: —",
    "details.ratio": "Yüklenen: indirilenin {ratio} kadarı",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Yalnızca özel izleyicilerde önemli",
    "details.advanced_hint": "hash, izleyiciler, kişiler",
    "details.hash": "Hash",
    "details.trackers": "İzleyiciler",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Güncelleniyor",
    "tracker.working": "Çalışıyor",
    "tracker.error": "Hata: {error}",
    "tracker.error_code": "kod {code}",
    "tracker.not_contacted": "Henüz sorgulanmadı",

    # Окно «Добавить торрент».
    "add.title": "Torrent ekle",
    "add.magnet_title": "Magnet bağlantısı",  # вместо названия, если в ссылке его нет
    "add.save_to": "Kayıt yeri",
    "add.subfolder": "Ayrı bir klasöre koy",
    "add.subfolder_named": "“{name}” adlı ayrı bir klasöre koy",
    "add.subfolder_hint": "Kapalıysa dosyalar doğrudan seçilen klasöre gider",
    "add.select_all": "Tümünü seç",
    "add.clear_all": "Seçimi kaldır",
    "add.start": "Hemen başlat",
    "add.first": "Önce indir",
    "add.button": "Ekle",
    "add.no_files_yet": "Dosya listesi, torrent bilgileri alınınca görünecek",
    "add.selected": "Seçilen: {selected} / {total}",

    # Окно «Настройки».
    "settings.title": "Ayarlar",
    "settings.section.general": "Genel",
    "settings.section.speed": "Hız",
    "settings.section.appearance": "Görünüm",
    "settings.section.expert": "Gelişmiş",
    "settings.save": "Kaydet",
    # «Основные».
    "settings.dir": "İndirme klasörü",
    "settings.subfolder": "Her torrenti ayrı bir klasöre koy",
    "settings.subfolder_hint": "Her torrent için eklerken değiştirilebilir",
    "settings.tray": "Kapat düğmesine basınca bildirim alanına küçült",
    "settings.tray_hint": ("İndirmeler sürer; çıkmak için saatin yanındaki simgenin menüsünü "
                           "kullanın"),
    "settings.assoc": ".torrent dosyalarını ve magnet bağlantılarını bu uygulamayla aç",
    "settings.updates": "Güncellemeleri otomatik denetle",
    "settings.updates_hint": "Günde bir kez; güncelleme yalnızca onayınızla yüklenir",
    "shutdown.action": "Her şey indirildiğinde bilgisayarı kapat",
    "shutdown.title": "Bilgisayar kapatılıyor",
    "shutdown.countdown": "Her şey indirildi. Bilgisayar {seconds} sn içinde kapanacak.",
    "shutdown.nothing": "Şu anda indirilen bir şey yok.",
    "settings.keep_awake": "İndirme sürerken bilgisayarın uykuya geçmesine izin verme",
    "settings.keep_awake_hint": "Paylaşım ve duraklatılmış torrentler bilgisayarı uyanık tutmaz",
    # «Скорость».
    "settings.limits": "Hız sınırları",
    "settings.limit_down": "İndirme hızı sınırı",
    "settings.limit_up": "Yükleme hızı sınırı",
    "settings.no_limit": "sınırsız",
    "settings.queue": "Aynı anda kaç torrent etkin olsun",
    "settings.max_down": "Aynı anda indirilen",
    "settings.max_seed": "Aynı anda paylaşılan",
    "settings.max_total": "Toplam etkin",
    "settings.queue_hint": "Diğerleri “Sırada” bekler ve başka biri bitince kendiliğinden başlar",
    # «Внешний вид».
    "settings.language": "Dil",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Windows ile aynı — {name}",
    "theme.dark": "Koyu",
    "theme.light": "Açık",
    "theme.system": "Windows ile aynı",
    "settings.accent": "Vurgu rengi",
    "accent.teal": "Turkuaz",
    "accent.blue": "Mavi",
    "accent.purple": "Mor",
    "accent.orange": "Turuncu",
    "accent.pink": "Pembe",
    "settings.text_size": "Metin boyutu",
    "text_size.normal": "Normal",
    "text_size.large": "Büyük",
    "settings.appearance_hint": "Değişiklikler hemen görünür; “İptal” eski görünümü geri getirir",
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Bağlantı noktası",
    "settings.port_placeholder": "otomatik seçilir",
    "settings.port_hint": "0 — otomatik seç",
    "settings.port_error": "Bağlantı noktası: 0 ya da {low}–{high} arası bir sayı",
    "settings.encryption": "Şifreleme",
    "encryption.prefer": "Tercih et",
    "encryption.require": "Zorunlu kıl",
    "settings.encryption_hint": "“Zorunlu kıl” — yalnızca şifreli bağlantılar, ama daha az kişi",
    "settings.dht": "DHT",
    "settings.dht_hint": "İzleyici olmadan kişi bul",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Ev ağında kişi bul",
    "settings.upnp": "UPnP ve NAT-PMP",
    "settings.upnp_hint": "Yönlendiricide bağlantı noktasını otomatik aç",
    "hide.title": "Adresimi gizle",
    "hide.intro": "Diğer kişiler ve izleyiciler sizin değil, VPN'in veya proxy'nin adresini görür.",
    "hide.off": "Gizleme",
    "hide.vpn": "VPN üzerinden",
    "hide.proxy": "SOCKS5 proxy üzerinden",
    "hide.vpn_label": "Bağlantı",
    "hide.vpn_missing": "{name} — bağlı değil",
    "hide.vpn_none": "VPN bağlantısını seçin",
    "hide.vpn_hint": "Bağlantı kesilirse torrentler duraklatılır, bağlantı gelince devam eder. Çoğu VPN DNS'i de kendi üzerinden geçirir; sizinki geçirmiyorsa sağlayıcınız izleyici adlarını görebilir.",
    "hide.proxy_host": "Adres",
    "hide.proxy_port": "Bağlantı noktası",
    "hide.proxy_user": "Kullanıcı adı",
    "hide.proxy_password": "Parola",
    "hide.proxy_password_again": "Kayıtlı parola okunamadı — yeniden girin",
    "hide.proxy_error": "Proxy adresini ve 1 ile 65535 arasında bir bağlantı noktası girin",
    "hide.check": "Denetle",
    "hide.checking": "Denetleniyor…",
    "hide.result.ok": "Proxy çalışıyor",
    "hide.result.no_udp": "Bu proxy UDP geçirmiyor: izleyicisiz torrentler kişi bulamaz, diğerleri daha az bulabilir. Tam hız için VPN kullanın ya da “Gizleme” seçin.",
    "hide.result.auth_failed": "Kullanıcı adı veya parola yanlış",
    "hide.result.unreachable": "Proxy yanıt vermiyor: {error}",
    "hide.result.not_socks5": "Bu adres bir SOCKS5 proxy değil",
    "hide.after_save": "Ayarlar kaydedildi ama proxy ile ilgili bir sorun var. {result}",
    "hide.mapping_off": "Adresiniz gizliyken UPnP ve ev ağında arama kapalıdır",
    "hide.anonymous": "Anonim mod: uygulamanın adını ve sürümünü gösterme",
    "hide.anonymous_hint": "Bazı özel izleyiciler adsız istemcileri sevmez",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Tamam. .torrent dosyaları başka bir uygulamayla açılıyorsa Windows bir "
                   "uygulama seçmenizi isteyecek — “{app}” uygulamasını seçin."),
    "assoc.already": ("Tamam. .torrent dosyaları “{app}” ile açılıyor. Bir magnet bağlantısına "
                      "ilk tıkladığınızda tarayıcı izin isteyecek — bu normal."),
    "assoc.failed": "Uygulama kaydedilemedi: {error}",
    "assoc.settings_failed": "Windows ayarları açılamadı: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Torrent dosyası ({app})",

    # Удаление торрентов.
    "remove.checkbox": "İndirilen dosyaları da sil (Geri Dönüşüm Kutusu’na taşınır)",
    "remove.no_bin": ("Bu sürücüde Geri Dönüşüm Kutusu yok, dosyalar kalıcı olarak silinecek. "
                      "Silinsin mi?"),
    "remove.button": "Kaldır",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Kalıcı olarak sil",
    "remove.more": "… ve {n} tane daha",
    "remove.recycle_failed": "Geri Dönüşüm Kutusu’na taşınamadı",
    "remove.delete_failed": "Silinemedi",
    "remove.shared": ("Listedeki başka torrentler bu dosyaları kullanıyor, bu yüzden yerinde "
                      "bırakıldılar:"),
    "remove.left": "{failure} ({error}). Dosyalar yerinde bırakıldı:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Yol bulunamadı: {path}",
    "recycle.no_bin": "{path} için Geri Dönüşüm Kutusu yok, silme iptal edildi",
    "recycle.busy": "Dosyalar kullanımda; Geri Dönüşüm Kutusu’na taşınamadı (kod {code})",
    "recycle.failed_code": "Geri Dönüşüm Kutusu’na taşınamadı (kod {code})",
    "recycle.aborted": "Geri Dönüşüm Kutusu’na taşıma yarıda kesildi",
    "recycle.failed_path": "Geri Dönüşüm Kutusu’na taşınamadı: {path}",

    # Обновление программы.
    "update.no_network": ("Güncellemeler denetlenemedi: GitHub’a ulaşılamıyor. Daha sonra "
                          "yeniden deneyin."),
    "update.up_to_date": "En son sürümü kullanıyorsunuz ({version}).",
    "update.not_authentic": "Güncelleme orijinallik denetiminden geçemedi ve yüklenmeyecek.",
    "update.download_failed": "Güncelleme indirilemedi. Daha sonra yeniden deneyin.",
    "update.launch_failed": "Güncelleme yükleyicisi başlatılamadı.",
    "update.available": "Güncelleme var",
    "update.version": "{version} sürümü çıktı (sizdeki: {current}).",
    "update.now": "Şimdi güncelle",
    "update.later": "Daha sonra",
    "update.downloading": "Güncelleme indiriliyor…",

    # Значок в трее.
    "tray.open": "Aç",
    "tray.pause_all": "Tümünü duraklat",
    "tray.resume_all": "Tümünü sürdür",
    "tray.finished": "İndirildi: {name}",
    "tray.watch_added": "Klasörden eklendi: {names}",
    "privacy.vpn": "VPN üzerinden",
    "privacy.vpn_down": "VPN kapalı — torrentler duraklatıldı",
    "privacy.proxy": "Proxy üzerinden",
    "privacy.proxy_down": "Proxy yanıt vermiyor",
    "tray.vpn_down": "VPN kapalı: geri gelene kadar torrentler duraklatıldı.",
    "tray.vpn_up": "VPN yeniden çalışıyor: torrentler devam ediyor.",
    "tray.finished_programs": "İndirildi: {name}. İçindeki programlar indirilmedi — görmek için tıklayın.",
    "tray.programs": "“{name}” programlar içeriyor; bunlar indirilmiyor. Görmek için tıklayın.",
    "tray.update": "{app} {version}. Güncellemek için tıklayın.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «5 kişiye bağlı» (одна форма).
    "people.count": ("{n} kişiye bağlı",),
    # «5,7 GB (2 dosya)».
    "add.files_summary": ("{size} ({n} dosya)",),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("{n} torrent listeden kaldırılsın mı?",),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — bu torrentin {n} dosyası (klasördeki başka hiçbir şeye "
                        "dokunulmaz)",),
}


# Одна форма: после числа слово не меняется.
plural_index = single


NUMBERS = {
    "decimal": ",",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": "%{n}",
    # Время до конца: «8 sn», «10 dk 23 sn», «2 sa 41 dk 05 sn», «3 gün 4 sa».
    "eta": {
        "s": f"{{s}}{NBSP}sn",
        "ms": f"{{m}}{NBSP}dk {{s:02d}}{NBSP}sn",
        "hms": f"{{h}}{NBSP}sa {{m:02d}}{NBSP}dk {{s:02d}}{NBSP}sn",
        "dh": f"{{d}}{NBSP}gün {{h}}{NBSP}sa",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# seed, peer, DHT, hash, tracker, izleyici (трекер; заглавная «İ» тоже ловится: проверка убирает
# точку U+0307, которую оставляет `casefold`), eşler (участники), gönderen (так турецкие клиенты
# зовут раздающих), oranı (ratio: «paylaşım oranı»), tohum (seed дословно). «eşler» и «oranı», а
# не «eş» и «oran»: с тех начинаются обычные слова («eşit», «eşzamanlı», «orantılı»).
FORBIDDEN: tuple[str, ...] = ("seed", "peer", "dht", "hash", "tracker", "izleyici", "eşler",
                              "gönderen", "oranı", "tohum")
