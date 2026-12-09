# O‘zgarishlar jurnali

## 0.6.4

0.6.1–0.6.3 dan keyin qolgan mayda ishlar.

- Kuzatiladigan jild .torrent faylni yarim ko‘chirilgan faylni buzuq deb belgilash o‘rniga, u to‘liq ko‘chirib bo‘lingandagina oladi. U yuklamalaringiz jildi bilan bir xil bo‘lishi mumkin: brauzer saqlagan .torrent o‘zi qo‘shiladi, o‘z yuklamalaringiz ichidagi .torrent esa qo‘shilmaydi. Jild uzib qo‘yilgan bo‘lsa, bu jurnalga yoziladi. Sozlama “Jilddan .torrent fayllarini qo‘shish” deb ataladi.
- Toifalarning standart nomlari tilga qarab o‘zgaradi, jildlari esa endi o‘zgarmaydi: tilni almashtirgandan keyin ham “Filmlar” avvalgi jildga olib boradi. O‘zingiz nomini o‘zgartirgan toifalar o‘z holicha qoladi.
- Ko‘chirish bajarilmagandan keyingi maslahat aynan shu holatda qanday qayta urinishni aytadi: menyudagi “Maqsad jildiga ko‘chirish” bandi orqali yoki toifani yana bir marta tanlab.
- Ko‘chirib olish oynasida “Qayta tekshirish” endi belgilaringizni olib tashlamaydi.
- uTorrent’da majburan ishga tushirilgan torrent ishlab turgan holda ko‘chadi. qBittorrent’dagi avtomatik boshqariladigan tugallanmagan torrent tugagach qayerga ko‘chishini biladi.

## 0.6.3

0.6.1 va 0.6.2 dan keyingi sayqal: tushunarli xabarlar va mayda tuzatishlar.

- Havola orqali yuklab olish va fayllarni ko‘chirish xatolari endi dastur tilida: “sayt 404 xatosi bilan javob berdi”, “fayl juda katta”, “jildda bunday nomli fayllar allaqachon bor”, “diskda joy qolmadi” va boshqalar.
- Tayyor torrentni vaqtinchalik jilddan ko‘chirish muvaffaqiyatsiz bo‘lsa, uni takrorlash mumkin: torrent menyusidagi “Maqsad jildiga ko‘chirish”.
- Vaqtinchalik jilddagi magnet havola endi maqsad jildiga vaqtidan oldin ko‘chmaydi, faqat yuklab olib bo‘lingach ko‘chadi. Agar unga toifa topilmasa, tayyor fayllar qo‘shish oynasi ko‘rsatgan jildga tushadi.
- Qo‘shish oynasi faqat o‘zingiz tanlagan jildni eslab qoladi: toifa jildi endi “Toifasiz” uchun taklif qilinmaydi.
- Havola orqali qo‘shish oynasi xizmat fayli nomi o‘rniga torrent nomini va saytni ko‘rsatadi.
- qBittorrent va uTorrent’ni qidirish fonda ketadi: eski dastur jildlari uzilgan diskda bo‘lsa ham, oyna qotib qolmaydi. Yangi hech narsa ko‘chirilmagan bo‘lsa, xulosa buni ochiq aytadi.
- uTorrent’dan ko‘chirilgan va tekshiruv paytida to‘xtatilgan yoki davom ettirilgan torrent endi o‘z-o‘zidan pauzaga tushmaydi.
- qBittorrent’dagi magnet havolalar “Alohida jildga joylash” sozlamasiga amal qiladi.

## 0.6.2

Torrentlarni boshqa dasturlardan olib keling: qBittorrent va uTorrent’dan — bir harakatda, qaytadan yuklab olmasdan. Va .torrent’ni unga havolani qo‘yish bilangina qo‘shing.

- Tishli g‘ildirak menyusidagi “Boshqa dasturdan ko‘chirib olish…”: dastur ushbu kompyuterdagi qBittorrent, uTorrent va BitTorrent torrentlarini topadi va ularni belgi qo‘yiladigan ro‘yxat ko‘rinishida ko‘rsatadi. Fayllar joyida qoladi; jildlar, pauza, fayllar tanlovi va toifalar torrentlar bilan birga ko‘chadi. qBittorrent’dagi torrentlar qayta tekshirilmasdan darhol tayyor bo‘ladi; uTorrent’dagilar — fayllari tekshirilgandan keyin.
- Ko‘chirishdan oldin eski dasturni yoping: Sparrow Torrent buni o‘zi so‘raydi. Uning ma’lumotlarida hech narsa o‘zgartirilmaydi va o‘chirilmaydi — hammasi joyida ekaniga ishonch hosil qilgach, torrentlarni u yerdan o‘zingiz olib tashlang.
- Birinchi ishga tushirishda Sparrow Torrent topilgan torrentlarni ko‘chirish-ko‘chirmaslikni bir marta so‘raydi. Rad etsangiz, boshqa so‘ramaydi; menyudagi band qoladi.
- “Tarqatish muddati…” ko‘chirilgan torrentlar uchun ko‘chirilgan paytdan boshlab hisoblanadi: eski dasturda ko‘p tarqatgan torrentlar darhol to‘xtab qolmaydi.
- “Havola orqali” tugmasi (avval “Magnet havola”) ham magnet havolani, ham .torrent fayl manzilini (http:// yoki https://) qabul qiladi. Havolani brauzerdan oynaga sudrab ham olib o‘tish mumkin. Dastur faqat shu faylni va torrentlar yuradigan yo‘l bilan yuklab oladi: “Manzilimni yashirish” yoqilganda — proksi orqali yoki faqat VPN orqali.
- Kirish talab qilinadigan saytlar havola bo‘yicha kirmasdan ochilganda torrent o‘rniga kirish sahifasini beradi va dastur buni aytadi. Bunday .torrent’ni brauzerda yuklab oling va ikki marta bosib oching.

## 0.6.1

Fayllaringizda tartib: filmlar, musiqa, dasturlar va kitoblar o‘z jildlariga o‘zi joylashadi.

- Toifalar: “Filmlar”, “Musiqa”, “Dasturlar”, “Kitoblar” va “Boshqa”, har birining yuklab olish jildi ichida o‘z jildi bor. Qo‘shish oynasida dastur torrent tarkibiga qarab (qaysi fayllar hajmi bo‘yicha ko‘proq ekaniga qarab) toifani taklif qiladi va fayllar darhol uning jildiga yuklab olinadi. Taklifni o‘zgartirish yoki jildni qo‘lda tanlash mumkin: unda torrent o‘sha yerga yuklab olinadi.
- Magnet havolaning tarkibi hali noma’lum, shuning uchun odatda “O‘zi aniqlaydi” tanlangan: toifa torrent haqidagi ma’lumot kelganda tanlanadi.
- Toifalar chapda, filtrlar ostida, torrentlar soni bilan turadi. Torrent toifasini uning menyusida o‘zgartirish mumkin: yuklab olingan fayllar yangi toifa jildiga ko‘chadi. Agar u yerda xuddi shunday nomli fayllar bo‘lsa, dastur ularga tegmaydi va ko‘chirib bo‘lmaganini xabar qiladi.
- O‘z toifalaringiz, ularning nomlari va jildlari “Sozlamalar → Toifalar” bo‘limida.
- “Yuklanayotganda fayllarni jildda saqlash”: tugallanmagan yuklamalar alohida jildda turadi, tayyorlarini dastur toifa jildiga o‘zi ko‘chiradi.
- “Jilddan .torrent fayllarini qo‘shish”: tanlangan jildda paydo bo‘lgan yangi .torrent oynasiz, taklif qilingan toifa bilan o‘zi qo‘shiladi. Qo‘shilgan fayl ikki marta qo‘shilmasligi uchun “.torrent.added” deb qayta nomlanadi.

## 0.6.0

Fayllaringizni do‘stlar bilan ulashishingiz mumkin, ularni faqat havolasi bor kishi oladi. Kompyuter esa endi yuklab olish o‘rtasida uxlab qolmaydi va hammasi yuklab olingach, o‘zi o‘chishi mumkin.

- Asboblar paneli va tishli g‘ildirak menyusidagi “Ulashish…”: fayl yoki jildni tanlang, dastur undan torrent yasaydi, tarqatishni boshlaydi va do‘stingiz uchun havola beradi. Bunday torrent hech qayerda e’lon qilinmaydi: na ishtirokchilarni qidirishda, na trekerlarga, na uy tarmog‘ida. Shuning uchun fayllarni faqat havola bergan kishingiz topib, yuklab olishi mumkin. Do‘stingiz uni Sparrow Torrent’da ochadi va to‘g‘ridan-to‘g‘ri sizga ulanadi.
- Do‘stingiz ulanishi uchun kompyuteringizga internetdan kirish mumkin bo‘lishi kerak: ko‘pincha bu routerdagi portni yo‘naltirish (UPnP), u odatda yoqilgan. “Do‘stlar bilan ulashish” oynasi port ochilganini yoki ochilmaganini ko‘rsatadi. Provayder manzilingizni o‘zgartirsa, havolani qayta nusxalash kerak: torrent menyusidagi “Do‘st uchun havolani nusxalash”. “Proksi orqali” rejimida ulashib bo‘lmaydi.
- O‘zingiz tarqatayotgan torrentni olib tashlash fayllaringizni o‘chirmaydi: ular asl nusxalar.
- “Sozlamalar → Asosiy” bo‘limida “Yuklab olish davomida kompyuter uxlab qolmasin”, odatda yoqilgan. Tarqatish va pauzadagi torrentlar kompyuterni uyg‘oq ushlamaydi.
- Tishli g‘ildirak menyusida va trayda “Hammasi yuklab olingach, kompyuterni o‘chirish”. Hammasi tugagach, 60 soniya sanaydigan va “Bekor qilish” tugmali oyna paydo bo‘ladi. VPN yo‘qolgani uchun pauzaga qo‘yilgan torrentlar o‘chirishni kechiktiradi.
- Magnet havolada manba bitta bo‘lsa, dastur unga bir daqiqadan keyin emas, 10 soniyadan keyin qayta ulanadi.

## 0.5.2

Torrentlar kamroq xalaqit beradi: internet kerak bo‘lganda sokin rejim, o‘zingiz belgilagan muddatcha tarqatish va filmni yuklab bo‘lishini kutmay ko‘rish imkoniyati.

- Sokin rejim: oynaning pastida, tezliklar yonidagi toshbaqa. U yoqilgan paytda sokin cheklovlar amal qiladi (odatda yuklab olish 1 MB/s, uzatish 205 KB/s). “Sozlamalar → Tezlik” bo‘limida ularni o‘zgartirish va jadvalni yoqish mumkin: vaqt va hafta kunlari, masalan ish kunlari soat 9 dan 18 gacha. Toshbaqani bosish jadvaldagi eng yaqin o‘zgarishgacha amal qiladi.
- “Tarqatish muddati…” “Sozlamalar → Asosiy” bo‘limida: cheklovsiz (avvalgidek), hajmicha tarqatguncha, 24 soat yoki 7 kun. Keyin torrent “Tarqatish yakunlandi” yozuvi bilan pauzaga qo‘yiladi yoki ro‘yxatdan olib tashlanadi; fayllar qoladi. Alohida torrent uchun o‘z qiymatini uning menyusida belgilash mumkin. Bunday torrentda “Davom ettirish” cheklovni olib tashlaydi, “Hammasini davom ettirish” esa unga tegmaydi.
- “Yuklanayotganda ko‘rish” torrent menyusida va “Fayllar” yorlig‘ida (video faylni sichqonchaning o‘ng tugmasi bilan bosing). Fayl tartib bilan yuklanadi, avval boshi va oxiri. Boshi tayyor bo‘lganda kartada “Ko‘rishga tayyor” paydo bo‘ladi, “Ko‘rish” tugmasi esa faylni pleyeringizda ochadi. Yuklash video ijrosidan sekinroq bo‘lsa, pleyer to‘xtab kutadi.

## 0.5.1

Manzilingizni boshqa ishtirokchilar va trekerlardan yashirish mumkin: VPN orqali yoki SOCKS5 proksi orqali. Odatda hammasi avvalgidek ishlaydi, yoqish esa “Sozlamalar → Qo‘shimcha → Manzilimni yashirish” bo‘limida.

- “VPN orqali”: Windows ro‘yxatidan VPN ulanishini tanlang. Torrentlar faqat shu ulanish orqali ishlaydi. VPN uzilsa, barcha torrentlar pauzaga qo‘yiladi va VPN ulanishidan tashqariga hech narsa chiqmaydi. U qaytganda, avval ishlayotgan torrentlargina davom etadi, dastur qayta ishga tushirilgan bo‘lsa ham. Oynaning pastida “VPN orqali” yoki “VPN uzildi — torrentlar pauzada” ko‘rinadi.
- “SOCKS5 proksi orqali”: manzil, port, login va parol. Parol Windows vositalari bilan shifrlangan holda saqlanadi. “Tekshirish” tugmasi va saqlagandan keyingi tekshiruv proksi ishlayotganini ko‘rsatadi. Proksi UDP o‘tkazmasa, trekersiz torrentlar ishtirokchilarni topa olmaydi: to‘liq tezlik uchun VPN yaxshiroq.
- Manzil yashirilgan paytda UPnP va uy tarmog‘ida ishtirokchilarni qidirish o‘chirilgan: ular manzilni oshkor qilishi mumkin.
- “Anonim rejim” ishtirokchilar va trekerlarga ilovaning nomi va versiyasini bildirmaydi. U manzilni yashirmaydi va odatda o‘chirilgan.
- Dastur yangilanishlari avvalgidek to‘g‘ridan-to‘g‘ri GitHub orqali tekshiriladi.

## 0.5.0

Torrentlar ichidagi dasturlar endi o‘z-o‘zidan yuklab olinmaydi: soxta “film” kompyuteringizga zararli dastur o‘tkazib yubora olmaydi.

- Agar torrentda dasturlar bo‘lsa (`.exe`, `.msi`, `.bat`, `.lnk` yorliqlari va boshqalar), ular odatda yuklab olinmaydi. Qo‘shish oynasida fayllar ro‘yxati ustidagi sariq qator shu fayllarni ko‘rsatadi va “Ularni ham yuklab olish” tugmasiga ega: o‘yin yoki o‘rnatuvchi kerak bo‘lsa, bitta bosish yetadi.
- Magnet havolada fayllar ro‘yxati keyinroq keladi. U kelishi bilan dasturlardagi belgi olib tashlanadi va trayda bildirishnoma chiqadi: unga bosing, shu torrentning “Fayllar” yorlig‘i ochiladi. Faqat dasturlardan iborat torrent pauzaga qo‘yiladi.
- Boshqa narsa bo‘lib ko‘rinadigan fayllar (`film.mp4.exe`, nomdagi yashirin harflar teskarisi, kengaytma oldidagi ko‘p bo‘shliqlar) qizil rangda ko‘rsatiladi. Ularni na “Ularni ham yuklab olish”, na jild belgisi yoqadi: faqat faylning o‘zidagi belgi.
- Yuklab olingan har bir faylga brauzerdagi fayllardagi kabi “internetdan” belgisi qo‘yiladi. Windows dasturni ishga tushirishdan oldin so‘raydi, Word va Excel hujjatni himoyalangan ko‘rinishda ochadi. SmartScreen bo‘lmagan yengillashtirilgan Windows yig‘malarida bu savol chiqmasligi mumkin: u holda sizni belgisi olib tashlangan katakchalar himoya qiladi.
- Ro‘yxatingizda allaqachon bo‘lgan torrentlar o‘zgarmaydi.
- “Dastur haqida”, Windows ilovalar ro‘yxati va dastur faylining xossalari endi muallifni ko‘rsatadi: Fazilbek (Fazilbek-dev).

## 0.4.1

Dastur fayli endi `SparrowTorrent.exe`, dastur jildi esa “Sparrow Torrent” deb ataladi. Yangilanish hamma narsani o‘zi ko‘chiradi: yuklab olishlar va sozlamalar saqlanadi.

- Dastur eski “TorrentClient” jildi yonidagi “Sparrow Torrent” jildiga o‘rnatiladi, eski versiya fayllari esa u yerdan o‘chiriladi. Agar boshqa nomli jildni o‘zingiz tanlagan bo‘lsangiz, dastur o‘sha jildda qoladi.
- Yuklab olishlar va sozlamalar birinchi ishga tushirishda `%APPDATA%\TorrentClient` dan `%APPDATA%\SparrowTorrent` ga ko‘chadi.
- .torrent fayllar va magnet havolalarni ochish hamda vazifalar panelida mahkamlangan belgi yangi faylga o‘tkaziladi.
- Windows bir marta `SparrowTorrent.exe` ga tarmoqdan foydalanishga ruxsat berasizmi, deb so‘rashi mumkin (xavfsizlik devori). Ruxsat bering: shunda boshqa ishtirokchilar sizga ulana oladi.
- GitHub’dagi loyiha endi [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent) deb ataladi. Eski havolalar hamon ishlaydi.
- Tishli g‘ildirak belgisi tugmaning aynan o‘rtasida turadi.

## 0.4.0

Dastur endi Sparrow Torrent deb ataladi (avval — “Vorobey”). Fayllar, jildlar, `TorrentClient.exe` va o‘rnatuvchi hamon `TorrentClient` deb ataladi, shuning uchun yangilash odatdagidek ishlaydi: yuklab olishlar va sozlamalar saqlanadi.

- Dastur 11 tilda ishlaydi: English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Til “Sozlamalar → Ko‘rinish → Til” bo‘limida tanlanadi va “Saqlash” bosilishi bilan qayta ishga tushirishsiz darhol o‘zgaradi.
- “Windows kabi” Windows tilini oladi, agar bu til dasturda bo‘lmasa — inglizchani. 0.3.x dan yangilangandan keyin boshqa til tanlamaguningizcha dastur ruscha qoladi.
- Sonlar, hajmlar, tezlik va vaqt tanlangan til qoidalariga ko‘ra yoziladi: masalan, o‘zbekchada “0,12×” va “10 daq 23 s”, inglizchada “0.12×” va “10 min 23 s”.
- Keyingi yangilanishdan boshlab “Yangilanish mavjud” oynasi o‘zgarishlar tavsifini dastur tilida ko‘rsatadi.
- O‘rnatuvchi Windows tilida gapiradi (9 til; o‘zbek va xitoy tilidagi Windowsda — inglizcha). “Start” menyusida va ish stolida bitta “Sparrow Torrent” yorlig‘i bo‘ladi: eski yorliqlar olib tashlanadi.
- Diskda Savat bo‘lmasa, fayllarni o‘chirish tugmasi endi aniq qilib “Butunlay o‘chirish” deydi.

## 0.3.1

- Yuklab olish jildi uzilgan tarmoq diskida bo‘lsa, oyna endi qotib qolmaydi: bo‘sh joy endi fonda tekshiriladi.
- Tarmoq diskidagi jildga magnet havola qo‘shish ham endi oynani ushlab turmaydi.
- Oyna yig‘ilgan paytda pastdagi panel behuda yangilanmaydi. Oyna qayta ochilganda u darhol yangi ma’lumotlarni ko‘rsatadi.

## 0.3.0

Dastur endi “Vorobey” deb ataladi (ruscha “chumchuq”). Fayllar, jildlar, `TorrentClient.exe` va o‘rnatuvchi avvalgidek `TorrentClient` deb ataladi, shuning uchun 0.2.1 dan yangilash odatdagidek ishlaydi, yuklanmalar va sozlamalar saqlanadi.

- Yangi nom va yangi belgi.
- Yangi ko‘rinish: torrentlar kartochkalar bo‘lib ko‘rsatiladi, chapda filtrlar, pastda holat satri. Oyna menyusi o‘rniga tishli g‘ildirak tugmasi: “Sozlamalar”, “Yangilanishlarni tekshirish”, “Dastur haqida”, “Chiqish”.
- “Qorong‘i”, “Yorug‘” va “Windows kabi” mavzular, beshta urg‘u rangi, matn o‘lchami “Oddiy” yoki “Katta”. Sozlamalar bo‘limlarga ajratilgan, ko‘rinish darhol o‘zgaradi.
- Oyna o‘lchami, joyi va monitorini eslab qoladi.
- Texnik holatlar o‘rniga tushunarli holatlar: torrent bilan nima bo‘lyapti va u to‘xtab qolsa nima qilish kerak.
- Tezlik MB/s (baytlar) va taxminan Mbit/s (bitlar) da ko‘rsatiladi. Qolgan vaqt soniyalari bilan ko‘rsatiladi.
- Shunchaki “nisbat” o‘rniga kartochkada “Uzatildi: yuklab olinganning 0,12×” deb yoziladi. Bu faqat yopiq trekerlarda muhim.
- Torrent ustuvorligi: “Yuqori” darhol yuklab olishda joy oladi, yuklanayotganlarning eng pasti esa navbatda kutadi va “‘…’ tugagach davom etadi” deb ko‘rsatadi. Pauzadagi torrentlarga ta’sir qilmaydi. Ustuvorlik hech narsani tezlashtirmaydi, u hozir qaysilari yuklanishini hal qiladi.
- Fayllar ustuvorligi: “Yuqori”, “Oddiy”, “Past”, “Yuklab olinmasin”. Fayl belgisini olib tashlash “Yuklab olinmasin” degani.
- Qo‘shish oynasida (eslab qolinadi) va “Sozlamalar → Asosiy” bo‘limida “Alohida jildga joylash” belgisi. Odatda yoqilgan; bitta fayldan iborat torrentlar ham jild oladi.
- Diskdagi bo‘sh joy qo‘shish oynasida va holat satrida ko‘rsatiladi.
- Xato kartochkasidagi “Boshqa jildni tanlash” tugmasi hech narsani ko‘chirmaydi: torrent yangi jildga qaray boshlaydi va fayllarni qaytadan tekshiradi.

## 0.2.1

- Tuzatildi: manzilingizdan (VPN, provayderning umumiy manzili) GitHub API’ga juda ko‘p murojaat bo‘lganda, yangilanishlarni tekshirish “GitHub bilan aloqa yo‘q” deyishi mumkin edi. Endi dastur versiya ma’lumotlarini API’siz, to‘g‘ridan-to‘g‘ri versiya fayllaridan oladi.

## 0.2.0

- Dasturni “Yordam → Yangilanishlarni tekshirish” menyusidan yangilash; avtomatik tekshirish — sozlamalardagi belgi (odatda o‘chirilgan).

## 0.1.0

- Birinchi versiya.
