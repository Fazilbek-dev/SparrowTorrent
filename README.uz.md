[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · **O‘zbekcha** · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

Windows 10/11 (x64) uchun Python, libtorrent va PySide6 asosida yozilgan oddiy BitTorrent mijoz. Dastur 11 tilda ishlaydi. Administrator huquqlari kerak emas. Dastur faqat `%APPDATA%\SparrowTorrent\` jildiga va `HKCU` bo‘limiga yozadi.

Muallif: Fazilbek (Fazilbek-dev).

**Nomi haqida.** 0.4.0 versiyasigacha dastur “Vorobey” (ruschada “chumchuq”) deb atalgan, 0.4.1 gacha esa uning fayli `TorrentClient.exe`, jildlari `TorrentClient` deb atalgan. Yangilanganda dastur yangi jildga o‘zi ko‘chadi, yuklab olishlaringiz va sozlamalaringiz saqlanib qoladi. Faqat o‘rnatuvchi hamon `TorrentClient-Setup-<versiya>.exe` deb ataladi: eski versiyalar yangilanishni shu nom bo‘yicha topadi.

Har bir versiyada nima o‘zgargani: [o‘zgarishlar jurnali](docs/changelog/CHANGELOG.uz.md).

## O‘rnatish

1. `TorrentClient-Setup-<versiya>.exe` faylini [relizlar](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) sahifasidan yuklab oling va ishga tushiring.
2. Windows “Windows protected your PC” (rus tilidagi Windowsda “Система Windows защитила ваш компьютер”) oynasini ko‘rsatsa, “More info” (“Подробнее”), so‘ng “Run anyway” (“Выполнить в любом случае”) tugmasini bosing. Bu o‘rnatuvchida raqamli imzo yo‘qligi uchun chiqadi.
3. Dastur `%LOCALAPPDATA%\Programs\Sparrow Torrent` jildiga o‘rnatiladi. O‘rnatish ustasida “Open .torrent files and magnet links with this app” (.torrent fayllar va magnet havolalarni shu dasturda ochish) belgisini qoldirish va “Create a desktop shortcut” bilan ish stoliga yorliq qo‘shish mumkin (o‘zbek tilidagi Windowsda o‘rnatish ustasi inglizcha).

O‘rnatuvchi Windows tilida gapiradi: ingliz, rus, ispan, braziliya portugal, fransuz, nemis, turk, ukrain yoki yapon tilida. Inno Setup bilan birga o‘zbekcha tarjima kelmaydi, shuning uchun o‘zbek va boshqa tillardagi Windowsda o‘rnatuvchi inglizcha bo‘ladi.

**O‘chirib tashlash.** Windows “Sozlamalar” → “Ilovalar” → “Sparrow Torrent” → “O‘chirish” (inglizcha Windowsda: “Settings” → “Apps” → “Uninstall”). Dastur ishlab turgan bo‘lsa, uni yopish taklif qilinadi. O‘chiruvchi sozlamalar va yuklab olishlar ro‘yxatini o‘chirish-o‘chirmaslikni so‘raydi. Yuklab olingan fayllar qanday javob bermang, hech qachon o‘chirilmaydi.

## Yangilash

- Dasturda: tishli g‘ildirak tugmasi → “Yangilanishlarni tekshirish…”. Yangi versiya bo‘lsa, dastur o‘zgarishlar tavsifi bilan oyna ko‘rsatadi. “Hozir yangilash” o‘rnatuvchini yuklab oladi, reliz imzosini va o‘rnatuvchining nazorat yig‘indisini tekshiradi, yangi versiyani jimgina o‘rnatadi va dasturni qayta ishga tushiradi. Yuklab olishlar va sozlamalar saqlanadi.
- Avtomatik tekshirish “Sozlamalar → Asosiy” bo‘limidagi “Yangilanishlarni avtomatik tekshirish” belgisi bilan yoqiladi. Odatda u o‘chiq. Yoqilsa, birinchi tekshiruv dastur ishga tushgandan bir daqiqa keyin, so‘ng kuniga bir marta bo‘ladi.
- Dastur GitHub’ga (`github.com` va yuklab olishlar yo‘naltiriladigan `*.githubusercontent.com`; GitHub API ishlatilmaydi) faqat shu tugma bosilganda yoki belgi yoqilganda murojaat qiladi. Sizdan so‘rashdan oldin reliz fayllaridan faqat manifest, imzo va o‘zgarishlar ro‘yxatini yuklab oladi (bir necha KB). O‘rnatuvchi roziligingizsiz yuklab olinmaydi va o‘rnatilmaydi.
- O‘zgarishlar tavsifi dastur tilida ko‘rsatiladi (0.4.0 versiyasidan boshlab; 0.3.x versiyalari uni ruscha ko‘rsatadi).
- 0.1.0 versiyasi o‘zini yangilay olmaydi: bir marta yangi o‘rnatuvchini eski versiya ustidan qo‘lda ishga tushiring (dastur ishlab turgan bo‘lsa, o‘rnatuvchi uni yopishni taklif qiladi). Keyin yangilanishlar dasturning o‘zidan keladi.
- Birinchi o‘rnatishda Windows SmartScreen oynasini (“Windows protected your PC”) ko‘rsatishi mumkin: o‘rnatuvchi nashriyotchi sertifikati bilan imzolanmagan. “More info”, so‘ng “Run anyway” tugmasini bosing. Dasturdan keladigan yangilanishlar alohida reliz imzosi bilan tekshiriladi; dastur o‘zi yuklab olgan faylni Windows “internetdan olingan” deb belgilamaydi, shuning uchun yangilashda bu oyna odatda chiqmaydi.

## Til

Tishli g‘ildirak tugmasi → “Sozlamalar…” → “Ko‘rinish” → “Til”. Ro‘yxatda 11 ta til (har biri o‘z tilida yozilgan) va “Windows kabi” bor: dastur Windows tilini oladi, agar bu til dasturda bo‘lmasa — inglizchani. Yangi til “Saqlash” bosilishi bilan darhol ishlaydi, qayta ishga tushirish shart emas.

Yangi o‘rnatishda “Windows kabi” tanlangan bo‘ladi. Agar 0.3.x dan yangilangan bo‘lsangiz, boshqa til tanlamaguningizcha dastur ruscha qoladi.

Sonlar, hajmlar va vaqt til qoidalariga ko‘ra yoziladi: o‘zbekchada “0,12×” va “10 daq 23 s”, inglizchada “0.12×”, fransuzchada “Mo/s”, xitoy va yapon tillarida “10分23秒”.

## Qanday foydalanish

**Holatlar.** Har bir torrent kartasi nima bo‘layotganini oddiy so‘zlar bilan aytadi: yuklanmoqda, boshqalarga tarqatilmoqda, navbatda, pauzada, tekshirilmoqda, xato. Torrent to‘xtab qolsa, kartada sababi va nima qilish kerakligi yoziladi.

**Tezlik va vaqt.** Tezlik MB/s (baytlar) da va yonida taxminan Mbit/s (bitlar) da ko‘rsatiladi: internet provayderlari odatda bitlarda hisoblaydi. Qolgan vaqt soniyalari bilan ko‘rsatiladi.

**Torrent ustuvorligi.** Ustuvorlik hech narsani tezlashtirmaydi, u hozir qaysi torrentlar yuklanishini hal qiladi. “Yuqori” ustuvorlikdagi torrent yuklab olishda darhol joy oladi. Yuklanayotganlarning eng pastdagisi “Navbatda” holatiga o‘tadi va “… tugagach davom etadi” deb ko‘rsatadi. Pauzadagi torrentlarga ustuvorlik ta’sir qilmaydi.

**Fayllar ustuvorligi.** “Fayllar” yorlig‘ida har bir faylda “Yuqori”, “Oddiy”, “Past” yoki “Yuklab olinmasin” bor. Olib tashlangan belgi “Yuklab olinmasin” degani.

**Do‘stlar bilan ulashish.** Asboblar panelidagi “Ulashish…”: fayl yoki jildni tanlang va do‘stingiz uchun havolani nusxalang. Torrent hech qayerda e’lon qilinmaydi, shuning uchun fayllarni faqat havolasi bor kishi oladi (uni Sparrow Torrent’da oching). Kompyuteringizga kirish mumkin bo‘lishi kerak: routerdagi port UPnP orqali ochiladi. Manzil o‘zgarsa, havolani torrent menyusidan qayta nusxalang. O‘zingiz tarqatayotgan torrentni olib tashlash fayllarni o‘chirmaydi.

**Uyqu va o‘chirish.** Yuklab olish davomida kompyuter uxlab qolmaydi (buni “Asosiy” bo‘limida o‘chirib qo‘yish mumkin). “Hammasi yuklab olingach, kompyuterni o‘chirish” tishli g‘ildirak menyusida va trayda bor, 60 soniyalik sanoq va “Bekor qilish” bilan.

**Toifalar.** Filmlar, musiqa, dasturlar va kitoblar har biri o‘z jildiga yuklab olinadi. Dastur toifani qo‘shish oynasida torrent tarkibiga qarab taklif qiladi; uni o‘sha yerda yoki torrent menyusida o‘zgartirish mumkin (yuklab olingani ko‘chadi). Toifalar ro‘yxati chapda; o‘z toifalaringiz va jildlaringiz “Sozlamalar → Toifalar” bo‘limida.

**Tugallanmagan yuklamalar jildi.** “Sozlamalar → Toifalar → Yuklanayotganda fayllarni jildda saqlash”: tugallanmagani alohida turadi, tayyori toifa jildiga ko‘chadi.

**Kuzatiladigan jild.** “Jilddan .torrent fayllarini qo‘shish”: tanlangan jildga .torrent qo‘ying, u o‘zi qo‘shiladi; fayl “.torrent.added” deb qayta nomlanadi.

**Havola orqali qo‘shish.** “Havola orqali” tugmasi magnet havolani yoki .torrent fayl manzilini (http:// yoki https://) qabul qiladi; havolani brauzerdan sudrab olib o‘tish ham mumkin. Fayl torrentlar yuradigan yo‘l bilan yuklab olinadi (“Manzilimni yashirish” yoqilganda — proksi orqali yoki faqat VPN orqali). Kirish talab qilinadigan saytlardan .torrent’ni brauzerda yuklab oling.

**qBittorrent va uTorrent’dan ko‘chirish.** Tishli g‘ildirak menyusi → “Boshqa dasturdan ko‘chirib olish…” (birinchi ishga tushirishda dastur buni o‘zi taklif qiladi, bir marta). Eski dasturni yoping, torrentlarni belgilang — ular jildlari, pauzasi, fayllar tanlovi va toifalari bilan ko‘chadi; fayllar joyida qoladi. qBittorrent’dan — qayta tekshirmasdan, uTorrent’dan — fayllar tekshirilgach. Eski dasturda hech narsa o‘zgarmaydi.

**Sokin rejim.** Oynaning pastidagi toshbaqa sokin tezlik cheklovlarini yoqadi (odatda yuklab olish 1 MB/s, uzatish 205 KB/s), shunda internet kerak bo‘lganda torrentlar xalaqit bermaydi. “Sozlamalar → Tezlik” bo‘limida o‘z cheklovlaringizni va vaqt hamda hafta kunlari bo‘yicha jadvalni belgilash mumkin.

**Tarqatish muddati.** “Sozlamalar → Asosiy”: cheklovsiz, hajmicha tarqatguncha, 24 soat yoki 7 kun, so‘ng pauza (“Tarqatish yakunlandi”) yoki ro‘yxatdan olib tashlash (fayllar qoladi). Torrent uchun uning menyusida o‘z qiymatini tanlash mumkin.

**Yuklanayotganda ko‘rish.** Torrent menyusida yoki “Fayllar” yorlig‘ida video faylni o‘ng tugma bilan bosib. Fayl tartib bilan yuklanadi; boshi tayyor bo‘lganda “Ko‘rish” tugmasi uni pleyerda ochadi. Yuklash ijrodan sekinroq bo‘lsa, pleyer kutadi.

**Manzilimni yashirish.** “Sozlamalar → Qo‘shimcha”: “Yashirmaslik” (odatda), “VPN orqali” (torrentlar faqat tanlangan ulanish orqali ishlaydi; u yo‘qolsa — pauza, qaytsa — davom etadi) yoki “SOCKS5 proksi orqali” (parol Windows vositalari bilan shifrlangan holda saqlanadi, “Tekshirish” tugmasi bor). Proksi UDP o‘tkazmasa, trekersiz torrentlar ishtirokchilarni topa olmaydi: to‘liq tezlik uchun VPN yoki “Yashirmaslik” dan foydalaning.

**Torrentlardagi dasturlar.** Torrent ichidagi dasturlar (`.exe`, `.msi`, `.bat`, `.lnk` yorliqlari va hokazo) odatda yuklab olinmaydi: fayllar ro‘yxati tepasida “Ularni ham yuklab olish” tugmali qator paydo bo‘ladi. Boshqa narsa bo‘lib ko‘rinadigan fayllar (masalan, `film.mp4.exe`) qizil rangda ko‘rsatiladi va ularni faqat qo‘lda belgilash mumkin. Yuklab olingan har bir faylga brauzerdagidek “internetdan” belgisi qo‘yiladi, shuning uchun Windows dasturni ishga tushirishdan oldin so‘raydi.

**Uzatildi: yuklab olinganning 0,12×.** Bu yuklab olganingizga nisbatan boshqalarga qancha berganingiz: 0,12× yuklab olingan hajmning 12 foizi uzatilganini bildiradi. Bu faqat shu sonni yetarlicha yuqori ushlab turishni talab qiladigan yopiq (xususiy) trekerlarda muhim. Ochiq torrentlarda bu son hech narsaga ta’sir qilmaydi.

**Alohida jild.** Odatda har bir torrent, hatto unda bitta fayl bo‘lsa ham, tanlangan jild ichida o‘z jildiga joylanadi. Buni o‘chirish uchun qo‘shish oynasidagi “Alohida jildga joylash” (tanlov eslab qolinadi) yoki “Sozlamalar → Asosiy” dagi “Har bir torrentni alohida jildga joylash” belgisini olib tashlang.

**Bo‘sh joy** qo‘shish oynasida va holat qatorida ko‘rsatiladi.

**Jild xatosi.** Xato kartasidagi “Boshqa jildni tanlash” tugmasi hech narsani ko‘chirmaydi: torrent yangi jildga qaray boshlaydi va fayllarni qaytadan tekshiradi.

**Ko‘rinish.** Tishli g‘ildirak tugmasi → “Sozlamalar…” → “Ko‘rinish”: “Qorong‘i”, “Yorug‘” yoki “Windows kabi” mavzu, beshta urg‘u rangi, “Oddiy” yoki “Katta” matn va til. Oyna o‘z o‘lchami, joylashuvi va monitorini eslab qoladi. Tishli g‘ildirak menyusida “Yangilanishlarni tekshirish…”, “Dastur haqida” va “Chiqish” ham bor.

**Fayllarni o‘chirish.** Torrentni ro‘yxatdan olib tashlayotganda yuklab olingan fayllarini ham o‘chirish mumkin: ular Savatga tushadi. Diskda Savat bo‘lmasa, dastur yana bir bor so‘raydi va tugmada “Butunlay o‘chirish” deb yoziladi.

## Boshqa mijozdan yuklab olishlarni ko‘chirish

qBittorrent, uTorrent va BitTorrent’dan hammasini birdaniga ko‘chirish eng oson: tishli g‘ildirak menyusi → “Boshqa dasturdan ko‘chirib olish…”. Boshqa dasturlardan — qo‘lda:

1. Xuddi shu `.torrent` fayl yoki magnet havolani Sparrow Torrent’ga qo‘shing.
2. Qo‘shish oynasida yuklab olingan fayllar allaqachon turgan jildni tanlang.
3. Dastur bu fayllarni o‘zi tekshiradi (“Tekshirilmoqda” holati) va faqat yetishmaganini yuklab oladi. Magnet havolada tekshiruv torrent haqida ma’lumot kelgach boshlanadi.

Torrent menyusidagi “Fayllarni tekshirish” faqat fayllarni torrent qo‘shilgandan keyin jildga qo‘ygan bo‘lsangiz kerak.

## Dastur tarmoqdan keragidan ortiq foydalanmasligiga qanday ishonch hosil qilish mumkin

- `tests/test_no_network.py` testi kodda taqiqlangan tarmoq importlari (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` va boshqalar) yo‘qligini tekshiradi. Istisnolar: `torrentclient/updater.py`: unga `urllib`, `ssl` va `http` ruxsat etilgan, test esa undagi barcha manzillar faqat `https://github.com/Fazilbek-dev/SparrowTorrent/` ga olib borishini tekshiradi; va `torrentclient/link_fetch.py`: u .torrent’ni faqat siz o‘zingiz qo‘ygan yoki sudrab olib o‘tgan havola bo‘yicha (“Havola orqali”), torrentlar yuradigan yo‘l bilan yuklab oladi.
- `libtorrent` moduli faqat `torrentclient/engine.py` da import qilinadi.
- “SOCKS5 proksi orqali” rejimida dastur tekshirish uchun siz kiritgan proksiga o‘zi ulanadi (`torrentclient/proxy_check.py` va `torrentclient/link_fetch.py` — testda `socket` ishlatishga ruxsat berilgan yagona modullar).
- Windows “Resurslar monitori” (Resource Monitor) ning “Tarmoq” (Network) yorlig‘ida faqat ishtirokchilar, trekerlar, DHT va routeringiz bilan ulanishlar ko‘rinishi kerak. Yangilanishlarni tekshirish u yerda faqat “Yangilanishlarni tekshirish…” bosilgandan keyin yoki avtomatik tekshirish yoqilganda va faqat GitHub’ga ko‘rinadi. Statistika yig‘ilmaydi.

## Tarjimani qanday tuzatish mumkin

Bir tilning barcha matnlari bitta faylda: `torrentclient/i18n/<kod>.py`. O‘zbekcha matnlar [torrentclient/i18n/uz.py](torrentclient/i18n/uz.py) faylida.

1. Matnni `TEXTS` ichidan toping (songa bog‘liq shakllar `PLURALS` ichida) va tuzating. `{name}` kabi o‘rinbosarlarni va `{{ }}` qavslarini o‘zgartirmang.
2. Testlarni ishga tushiring: `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. Ular yo‘qolgan kalitni, buzilgan o‘rinbosarni yoki asosiy ekrandagi texnik jargonni topadi.

Kodga tegishni xohlamasangiz, [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) da issue oching: hozirgi matn, uni qayerda ko‘rganingiz va to‘g‘ri varianti.

## Dasturchilar uchun

Python 3.13 kerak: libtorrent’ning 3.14 uchun yig‘malari yo‘q.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Manba kodidan ishga tushirish:

```powershell
.venv\Scripts\python -m torrentclient
```

Testlar:

```powershell
.venv\Scripts\python -m pytest -q
```

Testlar oynalarsiz ishlaydi: `tests/conftest.py` odatda `QT_QPA_PLATFORM=offscreen` ni o‘rnatadi. Bu rejimda ekran rasmlarida matn ko‘rinishi uchun `QT_QPA_FONTDIR=C:/Windows/Fonts` ni belgilang. Oynalarning ekran rasmlarini `tools/demo.py` oladi.

### Kod tuzilishi

- `torrentclient/i18n/`: tarjimalar. `__init__.py` joriy tilni va `t()` (kalit bo‘yicha matn) hamda `tp()` (son bo‘yicha shakl) funksiyalarini saqlaydi; tilda kalit bo‘lmasa, inglizcha, keyin ruscha olinadi. Har bir `<kod>.py` — bitta til: `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (o‘nlik ajratgich, birliklar, vaqt) va `FORBIDDEN` (asosiy ekranda bo‘lmasligi kerak bo‘lgan jargon). `plurals.py` da umumiy ko‘plik qoidalari. `LANGUAGES` tartibi — sozlamalardagi ro‘yxat tartibi.
- `torrentclient/ui/`: interfeys. `theme.py` (mavzular, urg‘u ranglari, matn o‘lchami), `icons.py` va `icons/` jildi (mavzuga qarab qayta bo‘yaladigan chiziqli belgilar), `wording.py` (holat va maslahat matnlari oddiy so‘zlar bilan), `formatting.py` (joriy tilda hajm, tezlik va vaqt), `qt_translations.py` (Qt standart tugmalari joriy tilda), `torrent_list.py` (model, filtr va kartalarni chizish), `sidebar.py` (chapdagi filtrlar), `status_bar.py` (holat qatori), `window_geometry.py` (o‘lcham, joylashuv va monitor), `torrent_actions.py` (torrent menyusi amallari), `widgets.py` (umumiy vidjetlar).
- Interfeysdan tashqari: `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (bo‘sh joy), `torrentclient/updater.py` (yangilanishlar). Asboblar: `tools/make_icon.py` (belgi), `tools/version_info.py` (exe xususiyatlari), `tools/release.py` (reliz imzosi va o‘zgarishlar tavsifi).

### Til qo‘shish

1. `torrentclient/i18n/en.py` ni `torrentclient/i18n/<kod>.py` sifatida nusxalang va tarjima qiling: `NAME` (tilning o‘z tilidagi nomi), `TEXTS`, til talab qilgancha shakllar bilan `PLURALS`, `plural_index`, `NUMBERS` va `FORBIDDEN`.
2. Kodni `torrentclient/i18n/__init__.py` dagi `LANGUAGES` ga qo‘shing. Windows tilni g‘alati kod bilan bildirsa, o‘sha faylda `resolve_system()` ni tekshiring.
3. Testlar: tilni `tests/numbers_table.py` ga (`SPEC`, `PERCENT`, `ETA`) va `tests/test_i18n_catalogs.py` dagi `NAMES`, `PLURAL_RULES` ga, lotin yozuvidagi til bo‘lsa, `LATIN_SCRIPT` ga qo‘shing. So‘zlar orasida bo‘sh joy bo‘lmaydigan yozuv uchun — `torrentclient/ui/wording.py` dagi `SUBSTRING_LANGUAGES` ga.
4. Inno Setup’da bu til uchun xabarlar fayli (`compiler:Languages\<Name>.isl`) bo‘lsa, uni `installer/TorrentClient.iss` dagi `[Languages]` va `[CustomMessages]` ga hamda `tests/test_build_files.py` dagi `INSTALLER_LANGUAGES` ga qo‘shing. Aks holda bu til uchun o‘rnatuvchi inglizcha bo‘ladi.
5. Joriy versiya bo‘limi bilan `docs/changelog/CHANGELOG.<kod>.md` va `README.<kod>.md` ni yozing hamda tilni har bir README dagi tillar qatoriga (va `tests/test_build_files.py` dagi `README_BAR` ga) qo‘shing.
6. Barcha testlarni ishga tushiring. `build.ps1` barcha lug‘atlarni yig‘maga o‘zi qo‘shadi. PySide6 da `qtbase_<kod>.qm` bo‘lsa, Qt standart tugmalari tarjima qilinadi; bo‘lmasa, inglizcha qoladi (o‘zbek tili uchun shunday).

### Yig‘ish

```powershell
powershell -File build.ps1
```

Skript PyInstaller orqali (`--onedir` rejimi) dastur jildi `dist\SparrowTorrent` ni, so‘ng Inno Setup orqali `dist\TorrentClient-Setup-<versiya>.exe` o‘rnatuvchisini yig‘adi. Versiya `torrentclient/__init__.py` dan olinadi.

Faqat dastur jildi, o‘rnatuvchisiz:

```powershell
powershell -File build.ps1 -NoInstaller
```

O‘rnatuvchi uchun Inno Setup 6 kerak (faqat yig‘ish uchun, foydalanuvchilarga kerak emas). Uni quyidagi usullardan biri bilan o‘rnating:

- administrator sifatida ochilgan PowerShell’dan `choco install innosetup`;
- jrsoftware.org dagi rasmiy o‘rnatuvchi, “Install for me only” varianti.

`build.ps1` `ISCC.exe` ni `PATH` da, `%LOCALAPPDATA%\Programs\Inno Setup 6`, `C:\Program Files (x86)\Inno Setup 6` va `C:\Program Files\Inno Setup 6` jildlarida qidiradi.

`torrentclient/ui/icon.ico` belgisi `docs/superpowers/specs/assets/vorobey/icon-source.png` dan `.venv\Scripts\python.exe -m tools.make_icon` buyrug‘i bilan yig‘iladi (16, 20, 24, 32, 40, 48, 64, 256 o‘lchamlari). `SparrowTorrent.exe` xususiyatlarini (tavsif va “Sparrow Torrent” mahsuloti) `build.ps1` `tools/version_info.py` dan oladi.

### Yangi versiyani chiqarish

1. `torrentclient/__init__.py` dagi `__version__` ni oshiring.
2. `CHANGELOG.md` ga (ruscha) o‘zgarishlar tavsifi bilan `## <versiya>` bo‘limini va har bir `docs/changelog/CHANGELOG.<kod>.md` tarjimasiga xuddi shunday bo‘limni qo‘shing (dasturning barcha tillari).
3. Hammasini commit qiling: ishchi jild toza bo‘lishi kerak.
4. Commit’ni GitHub’ga yuboring: `git push`.
5. Ishga tushiring:

```powershell
powershell -File build.ps1 -Release
```

GitHub’dagi repozitoriy ochiq bo‘lishi kerak: yopiq repozitoriyda dastur 404 javobini oladi va hammaga “Sizda eng so‘nggi versiya” deb ko‘rsatadi. Repozitoriy ochiq bo‘lmasa, git’da commit qilinmagan o‘zgarishlar bo‘lsa, joriy commit GitHub’ga yuborilmagan bo‘lsa, `gh` avtorizatsiyadan o‘tmagan bo‘lsa, `v<versiya>` relizi GitHub’da allaqachon bo‘lsa yoki `CHANGELOG.md` yoki `docs/changelog/CHANGELOG.<kod>.md` tarjimalaridan birida versiya bo‘limi bo‘lmasa, skript ishlashdan bosh tortadi. So‘ng u o‘rnatuvchini yig‘adi, `dist\update.json` manifestini imzolaydi (va `dist\update.json.sig`), `dist\release-notes.md` (ruscha, 0.3.x uchun) va barcha tillarda `dist\release-notes.<kod>.md` o‘zgarishlar tavsifini (dastur o‘z tilidagi faylni ko‘rsatadi), reliz sahifasi matni `dist\release-body.md` ni (inglizcha va ruscha to‘liq, qolgan tillar yig‘ilgan bloklarda) yozadi va relizni chiqarish-chiqarmaslikni so‘raydi (y/n). Faqat `y` dan keyin `gh release create` chaqiriladi. O‘rnatilgan va avtorizatsiyadan o‘tgan GitHub CLI (`gh auth login`) va reliz kaliti kerak.

Birinchi marta kalit `.venv\Scripts\python -m tools.release keygen` buyrug‘i bilan yaratiladi; uning ochiq qismi `torrentclient/update_key.py` ga yoziladi.

**`%USERPROFILE%\.torrentclient-release\release.key` faylining zaxira nusxasini oling.** Bu faylsiz yangilanish chiqarib bo‘lmaydi: o‘rnatilgan dasturlar faqat shu kalit bilan imzolangan yangilanishlarni qabul qiladi. Bu faylni commit qilmang va hech kimga bermang.
