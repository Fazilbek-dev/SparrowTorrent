[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Türkçe** · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

Windows 10/11 (x64) için Python, libtorrent ve PySide6 ile yazılmış basit bir BitTorrent istemcisi. Uygulama 11 dilde kullanılabilir. Yönetici izni gerektirmez ve yalnızca `%APPDATA%\SparrowTorrent\` klasörüne ve `HKCU` altına yazar.

Yazar: Fazilbek (Fazilbek-dev).

**Ad hakkında.** 0.4.0 sürümünden önce uygulamanın adı “Vorobey” idi (Rusçada “serçe”); 0.4.1’den önce dosyası `TorrentClient.exe`, klasörleri `TorrentClient` adını taşıyordu. Güncelleme sırasında uygulama yeni klasöre kendiliğinden taşınır, indirmeleriniz ve ayarlarınız korunur. Yalnızca kurulum programı hâlâ `TorrentClient-Setup-<sürüm>.exe` adını taşır: eski sürümler güncellemeyi bu adla bulur.

Her sürümde neler değişti: [değişiklik günlüğü](docs/changelog/CHANGELOG.tr.md).

## Kurulum

1. `TorrentClient-Setup-<sürüm>.exe` dosyasını [sürümler](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) sayfasından indirip çalıştırın.
2. Windows “Windows kişisel bilgisayarınızı korudu” derse “Ek bilgi”ye, ardından “Yine de çalıştır”a tıklayın. Bu, kurulum programının dijital imzası olmadığı için olur.
3. Uygulama `%LOCALAPPDATA%\Programs\Sparrow Torrent` klasörüne kurulur. Sihirbazda “.torrent dosyalarını ve magnet bağlantılarını bu uygulamayla aç” kutusunu işaretli bırakabilir ve masaüstüne kısayol ekleyebilirsiniz.

Kurulum programı Windows’un dilini konuşur: İngilizce, Rusça, İspanyolca, Brezilya Portekizcesi, Fransızca, Almanca, Türkçe, Ukraynaca veya Japonca. Windows başka bir dildeyse İngilizce açılır.

**Kaldırma.** Windows “Ayarlar” → “Uygulamalar” → “Sparrow Torrent” → “Kaldır”. Uygulama açıksa kapatmanız istenir. Kaldırma programı ayarların ve indirme listesinin silinip silinmeyeceğini sorar. İndirilen dosyalar, cevabınız ne olursa olsun asla silinmez.

## Güncelleme

- Uygulamada: dişli düğmesi → “Güncellemeleri denetle…”. Yeni sürüm varsa uygulama yenilikleri gösteren bir pencere açar. “Şimdi güncelle” kurulum programını indirir, sürümün imzasını ve kurulum programının sağlama toplamını denetler, yeni sürümü sessizce kurar ve uygulamayı yeniden başlatır. İndirmeler ve ayarlar korunur.
- Otomatik denetim için “Ayarlar → Genel” bölümünde “Güncellemeleri otomatik denetle” kutusunu işaretleyin. Varsayılan olarak kapalıdır. Açıksa ilk denetim uygulama başladıktan bir dakika sonra, sonra günde bir kez yapılır.
- Uygulama GitHub’a (`github.com` ve indirmelerin yönlendirildiği `*.githubusercontent.com`; GitHub API’si kullanılmaz) yalnızca bu düğmeye bastığınızda veya kutu işaretliyken bağlanır. Size sormadan önce sürüm dosyalarından yalnızca bildirimi (manifest), imzayı ve değişiklik listesini indirir (birkaç KB). Kurulum programı izniniz olmadan ne indirilir ne de kurulur.
- Yenilikler uygulamanın dilinde gösterilir (0.4.0’dan itibaren; 0.3.x sürümü Rusça gösterir).
- 0.1.0 sürümü kendini güncelleyemez: bir kereliğine yeni kurulum programını eski sürümün üzerine elle çalıştırın (uygulama açıksa kurulum programı kapatmayı önerir). Sonrasında güncellemeler uygulamadan gelir.
- İlk kurulumda Windows, kurulum programı bir yayımcı sertifikasıyla imzalanmadığı için “Windows kişisel bilgisayarınızı korudu” (SmartScreen) gösterebilir. “Ek bilgi”ye, ardından “Yine de çalıştır”a tıklayın. Uygulamadan gelen güncellemeler ayrı bir sürüm imzasıyla denetlenir; uygulamanın kendisinin indirdiği dosyayı Windows “internetten” diye işaretlemez, bu yüzden güncellemede bu pencere genellikle çıkmaz.

## Dil

Dişli düğmesi → “Ayarlar…” → “Görünüm” → “Dil”. Listede her biri kendi dilinde yazılmış 11 dil ve “Windows ile aynı” vardır: uygulama Windows’un dilini, o dil yoksa İngilizceyi kullanır. Yeni dil “Kaydet”e basınca hemen geçerli olur, yeniden başlatmak gerekmez.

Yeni kurulum “Windows ile aynı” ile başlar. 0.3.x’ten güncellediyseniz, siz başka bir dil seçene kadar uygulama Rusça kalır.

Sayılar, boyutlar ve süreler dilin kurallarına uyar: Türkçede “0,12×” ve “%63”, İngilizcede “0.12×” ve “63%”, Fransızcada “Mo/s”, Çince ve Japoncada “10分23秒”.

## Nasıl kullanılır

**Durumlar.** Her torrent kartı ne olduğunu basit sözlerle söyler: indiriliyor, başkalarıyla paylaşılıyor, sırada, duraklatıldı, denetleniyor, hata. Bir torrent durduysa kartta nedeni ve ne yapılacağı yazar.

**Hız ve süre.** Hız MB/s (bayt) olarak ve yanında yaklaşık Mbit/s (bit) olarak gösterilir: internet sağlayıcıları genellikle bit ile sayar. Kalan süre saniyeleri de içerir.

**Torrent önceliği.** Öncelik hiçbir şeyi hızlandırmaz; şu anda hangi torrentlerin indirileceğine karar verir. “Yüksek” öncelikli bir torrent hemen indirmede yer alır. İndirilenlerden en alttaki “Sırada” durumuna geçer ve ““…” bitince devam edecek” gösterir. Duraklatılmış torrentler etkilenmez.

**Dosya önceliği.** “Dosyalar” sekmesinde her dosyanın önceliği “Yüksek”, “Normal”, “Düşük” veya “İndirilmesin” olur. İşareti kaldırılmış kutu “İndirilmesin” demektir.

**Arkadaşlarla paylaş.** Araç çubuğunda “Paylaş…”: bir dosya ya da klasör seçin ve arkadaşınız için bağlantıyı kopyalayın. Torrent hiçbir yerde duyurulmaz, bu yüzden dosyaları yalnızca bağlantıya sahip olan alabilir (bağlantıyı Sparrow Torrent’te açın). Bilgisayarınıza erişilebilmesi gerekir: modemdeki port UPnP ile açılır. Adresiniz değişirse bağlantıyı torrent menüsünden yeniden kopyalayın. Kendi paylaşımınızı kaldırmak dosyaları silmez.

**Uyku ve kapatma.** İndirme sürerken bilgisayar uykuya geçmez (bunu “Genel” bölümünden kapatabilirsiniz). “Her şey indirildiğinde bilgisayarı kapat” dişli menüsünde ve bildirim alanında bulunur; 60 saniyelik geri sayım ve “İptal” ile birlikte.

**Kategoriler.** Filmler, müzik, programlar ve kitaplar her biri kendi klasörüne iner. Uygulama kategoriyi ekleme penceresinde torrentin içeriğine göre önerir; kategoriyi orada ya da torrent menüsünde değiştirebilirsiniz (indirilenler taşınır). Kategoriler solda listelenir; kendi kategorileriniz ve klasörleriniz “Ayarlar → Kategoriler” bölümündedir.

**Tamamlanmamış indirmeler için klasör.** “Ayarlar → Kategoriler → İndirilirken dosyaları bir klasörde tut”: tamamlanmamışlar ayrı durur, tamamlananlar kategori klasörüne taşınır.

**İzlenen klasör.** “Bir klasörden .torrent dosyalarını ekle”: seçilen klasöre bir .torrent koyun, kendiliğinden eklenir; dosya “.torrent.added” olarak yeniden adlandırılır.

**Bağlantıyla ekleme.** “Bağlantıyla” düğmesi bir magnet bağlantısını veya bir .torrent dosyasının adresini (http:// veya https://) kabul eder; bağlantıyı tarayıcıdan sürükleyebilirsiniz de. Dosya torrentlerle aynı yoldan indirilir (“Adresimi gizle” açıksa proxy üzerinden ya da yalnızca VPN üzerinden). Oturum açmayı gerektiren sitelerde .torrent dosyasını tarayıcınızda indirin.

**qBittorrent ve uTorrent’ten torrent aktarma.** Dişli menüsü → “Başka programdan aktar…” (ilk açılışta uygulama bunu kendisi önerir, yalnızca bir kez). Eski programı kapatın ve torrentleri işaretleyin: klasörleri, duraklatma durumu, dosya seçimleri ve kategorileriyle gelirler; dosyalar olduğu yerde kalır. qBittorrent’ten yeniden denetlenmeden, uTorrent’ten dosyalar denetlendikten sonra. Eski programda hiçbir şey değişmez.

**Sessiz mod.** Pencerenin altındaki kaplumbağa, sessiz hız sınırlarını açar (varsayılan olarak indirme 1 MB/s, yükleme 205 KB/s); böylece internete ihtiyaç duyduğunuzda torrentler engel olmaz. “Ayarlar → Hız” bölümünde kendi sınırlarınızı ve saate ve haftanın günlerine göre bir zamanlama belirleyebilirsiniz.

**Paylaşma sınırı.** “Ayarlar → Genel”: sınırsız, boyutu kadar paylaşana dek, 24 saat ya da 7 gün; sonra duraklat (“Paylaşım tamamlandı”) ya da listeden kaldır (dosyalar kalır). Bir torrentin menüsünde kendi değeri olabilir.

**İndirirken izle.** Torrent menüsünde ya da “Dosyalar” sekmesinde bir video dosyasına sağ tıklayarak. Dosya sırayla indirilir; başı hazır olunca “İzle” düğmesi onu oynatıcınızda açar. İndirme oynatmadan yavaşsa oynatıcı bekler.

**Adresimi gizle.** “Ayarlar → Gelişmiş”: “Gizleme” (varsayılan), “VPN üzerinden” (torrentler yalnızca seçilen bağlantı üzerinden çalışır; bağlantı kopunca duraklatılır, geri gelince devam eder) ya da “SOCKS5 proxy üzerinden” (parola Windows tarafından şifrelenerek saklanır, “Denetle” düğmesi vardır). Proxy UDP geçirmiyorsa izleyicisiz torrentler eş bulamaz: tam hız için VPN’i ya da “Gizleme”yi kullanın.

**Torrentlerdeki programlar.** Torrentin içindeki programlar (`.exe`, `.msi`, `.bat`, `.lnk` kısayolları vb.) varsayılan olarak indirilmez: dosya listesinin üstünde “Bunları da indir” düğmeli bir çubuk görünür. Başka bir şey gibi görünen dosyalar (örneğin `film.mp4.exe`) kırmızı gösterilir ve yalnızca elle işaretlenebilir. İndirilen her dosyaya tarayıcıdaki gibi “internetten” işareti konur; bu yüzden Windows bir programı çalıştırmadan önce sorar.

**Yüklenen: indirilenin 0,12×.** Bu, indirdiğinize göre başkalarına ne kadar verdiğinizdir: 0,12× indirdiğinizin %12’sini yüklediğiniz anlamına gelir. Yalnızca bu sayıyı yeterince yüksek tutmanızı isteyen özel izleyicilerde önemlidir. Herkese açık torrentlerde hiçbir şeyi etkilemez.

**Ayrı klasör.** Varsayılan olarak her torrent, tek dosyalı olsa bile, seçilen klasörün içinde kendi klasörüne konur. Bunu kapatmak için ekleme penceresinde “Ayrı bir klasöre koy” (seçim hatırlanır) veya “Ayarlar → Genel” bölümünde “Her torrenti ayrı bir klasöre koy” kutusunun işaretini kaldırın.

**Boş alan** ekleme penceresinde ve durum çubuğunda gösterilir.

**Klasör hatası.** Hata kartındaki “Başka klasör seç” düğmesi hiçbir şeyi taşımaz: torrent yeni klasöre bakmaya başlar ve dosyaları yeniden denetler.

**Görünüm.** Dişli düğmesi → “Ayarlar…” → “Görünüm”: “Koyu”, “Açık” veya “Windows ile aynı” tema, beş vurgu rengi, “Normal” veya “Büyük” metin ve dil. Pencere boyutunu, konumunu ve ekranını hatırlar. Dişli menüsünde ayrıca “Güncellemeleri denetle…”, “Hakkında” ve “Çıkış” vardır.

**Dosyaları silme.** Bir torrenti listeden kaldırırken indirilen dosyalarını da silebilirsiniz: dosyalar Geri Dönüşüm Kutusu’na gider. Sürücüde Geri Dönüşüm Kutusu yoksa uygulama bir kez daha sorar ve düğmede “Kalıcı olarak sil” yazar.

## Başka bir istemciden indirmeleri taşıma

qBittorrent, uTorrent ve BitTorrent’ten her şeyi bir seferde getirmek en kolayıdır: dişli menüsü → “Başka programdan aktar…”. Diğer programlardan elle:

1. Aynı `.torrent` dosyasını veya magnet bağlantısını Sparrow Torrent’e ekleyin.
2. Ekleme penceresinde, indirilmiş dosyaların zaten bulunduğu klasörü seçin.
3. Uygulama bu dosyaları kendisi denetler (“Denetleniyor” durumu) ve yalnızca eksik olanı indirir. Magnet bağlantısında denetim, torrent bilgileri geldiğinde başlar.

Torrent menüsündeki “Dosyaları denetle” yalnızca dosyaları torrenti ekledikten sonra klasöre koyduysanız gerekir.

## Uygulamanın ağı gerekenden fazla kullanmadığından nasıl emin olunur

- `tests/test_no_network.py` testi, kodda yasak ağ içe aktarmaları (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` ve diğerleri) olmadığını denetler. İstisnalar şunlardır: `torrentclient/updater.py`: `urllib`, `ssl` ve `http` kullanabilir, test de içindeki tüm adreslerin yalnızca `https://github.com/Fazilbek-dev/SparrowTorrent/` adresine gittiğini denetler; ve `torrentclient/link_fetch.py`: bir .torrent dosyasını yalnızca sizin kendiniz yapıştırdığınız ya da sürüklediğiniz bağlantıdan (“Bağlantıyla”), torrentlerle aynı yoldan indirir.
- `libtorrent` modülü yalnızca `torrentclient/engine.py` içinde içe aktarılır.
- “SOCKS5 proxy üzerinden” modunda uygulama, denetlemek için girdiğiniz proxy’ye bağlanır (`torrentclient/proxy_check.py` ve `torrentclient/link_fetch.py`, testin `socket` kullanmasına izin verdiği tek modüllerdir).
- Windows “Kaynak İzleyicisi”nin “Ağ” sekmesinde yalnızca eşlerle, izleyicilerle, DHT ile ve modeminizle bağlantılar görünmelidir. Güncelleme denetimi orada yalnızca “Güncellemeleri denetle…”ye bastıktan sonra veya otomatik denetim açıkken ve yalnızca GitHub’a görünür. İstatistik toplanmaz.

## Bir çeviriyi düzeltme

Bir dilin tüm metinleri tek bir dosyadadır: `torrentclient/i18n/<kod>.py`. Türkçe metinler [torrentclient/i18n/tr.py](torrentclient/i18n/tr.py) dosyasındadır.

1. Metni `TEXTS` içinde bulun (sayıya bağlı biçimler `PLURALS` içindedir) ve değiştirin. `{name}` gibi yer tutucuları ve `{{ }}` ayraçlarını olduğu gibi bırakın.
2. Testleri çalıştırın: `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. Eksik bir anahtarı, bozuk bir yer tutucuyu veya ana ekrandaki teknik jargonu yakalarlar.

Koda dokunmak istemiyorsanız [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) üzerinde bir issue açın: şimdiki metin, onu nerede gördüğünüz ve düzeltmeniz.

## Geliştiriciler için

Python 3.13 gerekir: libtorrent’in 3.14 için derlemesi yoktur.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Kaynaktan çalıştırma:

```powershell
.venv\Scripts\python -m torrentclient
```

Testler:

```powershell
.venv\Scripts\python -m pytest -q
```

Testler pencere açmadan çalışır: `tests/conftest.py` varsayılan olarak `QT_QPA_PLATFORM=offscreen` ayarlar. Bu kipte ekran görüntülerinde metin görünsün diye `QT_QPA_FONTDIR=C:/Windows/Fonts` ayarlayın. Pencerelerin ekran görüntülerini `tools/demo.py` alır.

### Kodun yapısı

- `torrentclient/i18n/`: çeviriler. `__init__.py` geçerli dili ve `t()` (anahtara göre metin) ile `tp()` (sayıya göre biçim) işlevlerini tutar; bir dilde anahtar yoksa İngilizce, sonra Rusça kullanılır. Her `<kod>.py` bir dildir: `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (ondalık ayırıcı, birimler, süre) ve `FORBIDDEN` (ana ekranda olmaması gereken jargon). `plurals.py` ortak çoğul kurallarını içerir. `LANGUAGES` sırası, ayarlardaki listenin sırasıdır.
- `torrentclient/ui/`: arayüz. `theme.py` (temalar, vurgu renkleri, metin boyutu), `icons.py` ve `icons/` (temaya göre yeniden renklendirilen çizgi simgeler), `wording.py` (durum ve ipucu metinleri, basit sözlerle), `formatting.py` (geçerli dilde boyut, hız ve süre), `qt_translations.py` (Qt’nin standart düğmeleri geçerli dilde), `torrent_list.py` (model, filtre ve kart çizimi), `sidebar.py` (soldaki filtreler), `status_bar.py` (durum çubuğu), `window_geometry.py` (boyut, konum ve ekran), `torrent_actions.py` (torrent menüsü eylemleri), `widgets.py` (ortak bileşenler).
- Arayüz dışında: `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (boş alan), `torrentclient/updater.py` (güncellemeler). Araçlar: `tools/make_icon.py` (simge), `tools/version_info.py` (exe özellikleri), `tools/release.py` (sürüm imzası ve değişiklik notları).

### Dil ekleme

1. `torrentclient/i18n/en.py` dosyasını `torrentclient/i18n/<kod>.py` olarak kopyalayıp çevirin: `NAME` (dilin kendi dilindeki adı), `TEXTS`, dilin gerektirdiği sayıda biçimle `PLURALS`, `plural_index`, `NUMBERS` ve `FORBIDDEN`.
2. Kodu `torrentclient/i18n/__init__.py` içindeki `LANGUAGES` listesine ekleyin. Windows dili alışılmadık bir kodla bildiriyorsa aynı dosyada `resolve_system()` işlevine bakın.
3. Testler: dili `tests/numbers_table.py` dosyasına (`SPEC`, `PERCENT`, `ETA`) ve `tests/test_i18n_catalogs.py` içindeki `NAMES`, `PLURAL_RULES` ile, Latin alfabeli bir dilse, `LATIN_SCRIPT` listesine ekleyin. Sözcükler arasında boşluk olmayan bir yazı için dili `torrentclient/ui/wording.py` içindeki `SUBSTRING_LANGUAGES` listesine ekleyin.
4. Inno Setup’ın o dil için bir ileti dosyası varsa (`compiler:Languages\<Name>.isl`), onu `installer/TorrentClient.iss` içindeki `[Languages]` ve `[CustomMessages]` bölümlerine ve `tests/test_build_files.py` içindeki `INSTALLER_LANGUAGES` listesine ekleyin. Yoksa kurulum programı o dil için İngilizce olur.
5. Geçerli sürüm için bir bölümü olan `docs/changelog/CHANGELOG.<kod>.md` ile `README.<kod>.md` dosyalarını yazın ve dili her README’nin dil satırına (ve `tests/test_build_files.py` içindeki `README_BAR` listesine) ekleyin.
6. Tüm testleri çalıştırın. `build.ps1` tüm sözlükleri kendisi pakete koyar. PySide6’da `qtbase_<kod>.qm` varsa Qt’nin standart düğmeleri çevrilir; yoksa İngilizce kalır.

### Derleme

```powershell
powershell -File build.ps1
```

Betik, uygulama klasörü `dist\SparrowTorrent`’ı PyInstaller ile (`--onedir` kipi), ardından kurulum programı `dist\TorrentClient-Setup-<sürüm>.exe`’yi Inno Setup ile oluşturur. Sürüm `torrentclient/__init__.py` dosyasından alınır.

Kurulum programı olmadan yalnızca uygulama klasörü:

```powershell
powershell -File build.ps1 -NoInstaller
```

Kurulum programı için Inno Setup 6 gerekir (yalnızca derlerken; kullanıcıların ihtiyacı yoktur). Şu yollardan biriyle kurun:

- yönetici olarak açılmış PowerShell’den `choco install innosetup`;
- jrsoftware.org’daki resmî kurulum programı, “Install for me only” seçeneği.

`build.ps1`, `ISCC.exe` dosyasını `PATH` içinde, `%LOCALAPPDATA%\Programs\Inno Setup 6`, `C:\Program Files (x86)\Inno Setup 6` ve `C:\Program Files\Inno Setup 6` klasörlerinde arar.

`torrentclient/ui/icon.ico` simgesi `docs/superpowers/specs/assets/vorobey/icon-source.png` dosyasından `.venv\Scripts\python.exe -m tools.make_icon` komutuyla oluşturulur (16, 20, 24, 32, 40, 48, 64, 256 boyutları). `build.ps1`, `SparrowTorrent.exe` özelliklerini (açıklama ve ürün “Sparrow Torrent”) `tools/version_info.py` dosyasından alır.

### Yeni sürüm yayımlama

1. `torrentclient/__init__.py` içindeki `__version__` değerini artırın.
2. `CHANGELOG.md` dosyasına (Rusça) değişikliklerle bir `## <sürüm>` bölümü ve her `docs/changelog/CHANGELOG.<kod>.md` çevirisine aynı bölümü ekleyin (uygulamanın tüm dilleri).
3. Her şeyi commit edin: çalışma klasörü temiz olmalıdır.
4. Commit’i GitHub’a gönderin: `git push`.
5. Çalıştırın:

```powershell
powershell -File build.ps1 -Release
```

GitHub deposu herkese açık olmalıdır: özel bir depoda uygulama 404 alır ve herkese “En son sürümü kullanıyorsunuz” der. Betik; depo herkese açık değilse, git’te commit edilmemiş değişiklikler varsa, geçerli commit GitHub’a gönderilmemişse, `gh` oturum açmamışsa, `v<sürüm>` sürümü GitHub’da zaten varsa veya `CHANGELOG.md` ya da `docs/changelog/CHANGELOG.<kod>.md` çevirilerinden birinde sürümün bölümü yoksa çalışmayı reddeder. Ardından kurulum programını oluşturur, `dist\update.json` bildirimini (ve `dist\update.json.sig`) imzalar, `dist\release-notes.md` (Rusça, 0.3.x için) ve tüm dillerde `dist\release-notes.<kod>.md` değişiklik notlarını (uygulama kendi dilinin dosyasını gösterir), sürüm sayfası metni `dist\release-body.md`’yi (İngilizce ve Rusça tam, diğer diller daraltılmış bloklarda) yazar ve sürümün yayımlanıp yayımlanmayacağını sorar (y/n). Ancak `y`’den sonra `gh release create` çağrılır. Kurulu ve oturum açılmış GitHub CLI (`gh auth login`) ile sürüm anahtarı gerekir.

İlk seferde anahtarı `.venv\Scripts\python -m tools.release keygen` ile oluşturun; açık kısmı `torrentclient/update_key.py` dosyasına yazılır.

**`%USERPROFILE%\.torrentclient-release\release.key` dosyasını yedekleyin.** Bu dosya olmadan güncelleme yayımlanamaz: kurulu uygulamalar yalnızca bu anahtarla imzalanmış güncellemeleri kabul eder. Bu dosyayı asla commit etmeyin ve kimseye vermeyin.
