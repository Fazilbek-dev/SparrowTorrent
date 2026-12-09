# Değişiklik günlüğü

## 0.6.4

0.6.1–0.6.3 sonrasında kalan küçük işler.

- İzlenen klasör, yarım kopyalanmış bir dosyayı bozuk diye işaretlemek yerine bir .torrent dosyasını yalnızca tamamen kopyalandığında alır. İndirmelerinizle aynı klasör olabilir: tarayıcının kaydettiği .torrent kendiliğinden eklenir, kendi indirmelerinizin içindeki .torrent ise eklenmez. Klasörün bağlantısı kesilmişse bu günlüğe yazılır. Ayarın adı “Bir klasörden .torrent dosyalarını ekle”.
- Kategorilerin varsayılan adları dile uyar, klasörleri ise artık değişmez: dili değiştirdikten sonra “Filmler” eskisiyle aynı klasöre götürür. Kendi yeniden adlandırdığınız kategoriler olduğu gibi kalır.
- Başarısız bir taşımadan sonraki ipucu, o duruma uygun yeniden deneme yolunu söyler: menüdeki “Hedef klasöre taşı” öğesi veya kategoriyi bir kez daha seçmek.
- Aktarma penceresinde “Yeniden denetle” artık işaretlerinizi sıfırlamaz.
- uTorrent’te zorla başlatılmış bir torrent çalışır durumda taşınır. qBittorrent’teki otomatik yönetimli, bitmemiş bir torrent, bittikten sonra nereye taşınacağını bilir.

## 0.6.3

0.6.1 ve 0.6.2 sonrası cilalama: anlaşılır iletiler ve küçük düzeltmeler.

- Bağlantıyla indirme ve dosya taşıma hataları artık uygulamanın dilinde: “site 404 hatasıyla yanıt verdi”, “dosya çok büyük”, “klasörde aynı adlı dosyalar zaten var”, “disk dolu” ve diğerleri.
- Biten bir torrentin geçici klasörden taşınması başarısız olduysa yeniden deneyebilirsiniz: torrentin menüsündeki “Hedef klasöre taşı”.
- Geçici klasördeki bir magnet bağlantısı artık hedef klasöre erken taşınmaz, yalnızca indirme bitince taşınır. Bunun için kategori bulunamadıysa biten dosyalar ekleme penceresinin gösterdiği klasöre gider.
- Ekleme penceresi yalnızca sizin seçtiğiniz klasörü hatırlar: bir kategorinin klasörü artık “Kategorisiz” için önerilmez.
- Bağlantıyla ekleme penceresi, dahili bir dosya adı yerine torrentin adını ve siteyi gösterir.
- qBittorrent ve uTorrent aranması arka planda yapılır: eski programın klasörleri bağlantısı kesilmiş bir diskte olsa bile pencere donmaz. Yeni bir şey aktarılmadığında özet bunu dürüstçe söyler.
- uTorrent’ten aktarılan ve denetimi sırasında duraklatılıp sürdürülen bir torrent artık kendiliğinden duraklamaz.
- qBittorrent’teki magnet bağlantıları “Ayrı bir klasöre koy” ayarına uyar.

## 0.6.2

Torrentlerinizi diğer programlardan getirin: qBittorrent ve uTorrent’ten tek seferde, hiçbir şeyi yeniden indirmeden. Ayrıca bir .torrent dosyasını, bağlantısını yapıştırarak ekleyin.

- Dişli menüsündeki “Başka programdan aktar…”: uygulama bu bilgisayardaki qBittorrent, uTorrent ve BitTorrent torrentlerini bulur ve onay kutularıyla bir liste olarak gösterir. Dosyalar olduğu yerde kalır; klasörler, duraklatma, dosya seçimleri ve kategoriler torrentlerle birlikte gelir. qBittorrent’teki torrentler yeniden denetlenmeden hemen hazır olur; uTorrent’tekiler dosyaları denetlendikten sonra.
- Torrentleri aktarmadan önce eski programı kapatın: Sparrow Torrent bunu sizden kendisi ister. Eski programın verilerinde hiçbir şey değiştirilmez ya da silinmez; her şeyin yerinde olduğundan emin olunca oradaki torrentleri kendiniz kaldırın.
- İlk açılışta Sparrow Torrent, bulduğu torrentleri aktarıp aktarmayacağını bir kez sorar. Hayır derseniz bir daha sormaz; menü öğesi yerinde kalır.
- “Paylaşma sınırı…” torrentin aktarıldığı andan itibaren sayılır: eski programda çok paylaşmış torrentler hemen durmaz.
- “Bağlantıyla” düğmesi (eskiden “Magnet bağlantısı”) hem magnet bağlantısını hem de bir .torrent dosyasının adresini (http:// veya https://) kabul eder. Bağlantıyı tarayıcıdan pencerenin üzerine sürükleyebilirsiniz de. Uygulama yalnızca bu dosyayı indirir, üstelik torrentlerle aynı yoldan: “Adresimi gizle” açıksa proxy üzerinden ya da yalnızca VPN üzerinden.
- Oturum açmayı gerektiren siteler, bağlantıyla oturum açmadan açıldığında torrent yerine oturum açma sayfasını verir ve uygulama bunu söyler. Böyle bir .torrent dosyasını tarayıcınızda indirin ve çift tıklayarak açın.

## 0.6.1

Dosyalarınızda düzen: filmler, müzik, programlar ve kitaplar kendi klasörlerine kendiliğinden yerleşir.

- Kategoriler: “Filmler”, “Müzik”, “Programlar”, “Kitaplar” ve “Diğer”; her birinin indirme klasörünün içinde kendi klasörü vardır. Ekleme penceresinde uygulama, torrentin içeriğine göre (hangi dosyaların daha çok yer kapladığına bakarak) bir kategori önerir ve dosyalar doğrudan onun klasörüne iner. Öneriyi değiştirebilir ya da klasörü kendiniz seçebilirsiniz: bu durumda torrent oraya iner.
- Bir magnet bağlantısının içeriği henüz bilinmediği için varsayılan olarak “Otomatik belirle” seçilidir: kategori, torrentin bilgileri geldiğinde seçilir.
- Kategoriler solda, filtrelerin altında, torrent sayılarıyla birlikte durur. Bir torrentin kategorisini menüsünden değiştirebilirsiniz: indirilen dosyalar yeni kategorinin klasörüne taşınır. Orada aynı adlı dosyalar zaten varsa uygulama onlara dokunmaz ve taşıma işleminin yapılamadığını bildirir.
- Kendi kategorileriniz, adları ve klasörleri “Ayarlar → Kategoriler” bölümündedir.
- “İndirilirken dosyaları bir klasörde tut”: tamamlanmamış indirmeler ayrı bir klasörde durur, tamamlananları uygulama kategori klasörüne taşır.
- “Bir klasörden .torrent dosyalarını ekle”: seçilen klasörde beliren yeni bir .torrent, pencere açılmadan, önerilen kategoriyle kendiliğinden eklenir. Eklenen dosya iki kez eklenmesin diye “.torrent.added” olarak yeniden adlandırılır.

## 0.6.0

Dosyalarınızı arkadaşlarınızla, yalnızca bağlantıya sahip olan alabilecek şekilde paylaşabilirsiniz. Üstelik bilgisayar artık indirmenin ortasında uykuya geçmez ve her şey indirildiğinde kendini kapatabilir.

- Araç çubuğundaki ve dişli menüsündeki “Paylaş…”: bir dosya ya da klasör seçin, uygulama ondan bir torrent yapar, paylaşmaya başlar ve size arkadaşınız için bir bağlantı verir. Böyle bir torrent hiçbir yerde duyurulmaz: ne eş aramasında, ne trackerlarda, ne de ev ağında. Bu yüzden dosyaları yalnızca bağlantıyı verdiğiniz kişi bulup indirebilir. Arkadaşınız bağlantıyı Sparrow Torrent’te açar ve doğrudan size bağlanır.
- Arkadaşınızın bağlanabilmesi için bilgisayarınıza internetten erişilebilmesi gerekir: genellikle bu, modemdeki port yönlendirmesidir (UPnP) ve varsayılan olarak açıktır. “Arkadaşlarla paylaş” penceresi portun açılıp açılamadığını gösterir. Servis sağlayıcınız adresinizi değiştirirse bağlantıyı yeniden kopyalamanız gerekir: torrent menüsündeki “Arkadaş için bağlantıyı kopyala”. “proxy üzerinden” modunda paylaşım yapılamaz.
- Kendi paylaşımınızı kaldırmak dosyalarınızı silmez: onlar orijinallerdir.
- “Ayarlar → Genel” bölümünde “İndirme sürerken bilgisayarın uykuya geçmesine izin verme”, varsayılan olarak açık. Paylaşım ve duraklatılmış torrentler bilgisayarı uyanık tutmaz.
- Dişli menüsünde ve bildirim alanında “Her şey indirildiğinde bilgisayarı kapat”. Her şey bittiğinde 60 saniyelik geri sayımı ve “İptal” düğmesi olan bir pencere açılır. VPN koptuğu için duraklatılan torrentler kapanmayı geciktirir.
- Bir magnet bağlantısının yalnızca tek kaynağı varsa uygulama ona bir dakika yerine 10 saniye sonra yeniden bağlanır.

## 0.5.2

Torrentler daha az engel olur: internete ihtiyaç duyduğunuzda sessiz mod, karar verdiğiniz kadar paylaşma ve bir filmi indirme bitmeden izleyebilme.

- Sessiz mod: pencerenin altında, hızların yanında bir kaplumbağa. Açık olduğu sürece sessiz sınırlar geçerlidir (varsayılan olarak indirme 1 MB/s, yükleme 205 KB/s). “Ayarlar → Hız” bölümünde bunları değiştirebilir ve bir zamanlama açabilirsiniz: saat ve haftanın günleri, örneğin hafta içi 9 ile 18 arası. Kaplumbağaya tıklamak, zamanlamadaki bir sonraki değişikliğe kadar geçerlidir.
- “Paylaşma sınırı…” “Ayarlar → Genel” bölümünde: sınırsız (eskisi gibi), boyutu kadar paylaşana dek, 24 saat ya da 7 gün. Sonra torrent “Paylaşım tamamlandı” yazısıyla duraklatılır ya da listeden kaldırılır; dosyalar kalır. Tek bir torrentin kendi değeri menüsünden verilebilir. Böyle bir torrentte “Sürdür” sınırı kaldırır, “Tümünü sürdür” ise ona dokunmaz.
- “İndirirken izle”, torrent menüsünde ve “Dosyalar” sekmesinde (bir video dosyasına sağ tıklayın). Dosya sırayla indirilir, önce başı ve sonu. Başlangıç hazır olunca kartta “İzlemeye hazır” görünür ve “İzle” düğmesi dosyayı oynatıcınızda açar. İndirme, videonun oynamasından yavaşsa oynatıcı durup bekler.

## 0.5.1

Adresinizi diğer eşlerden ve izleyicilerden gizleyebilirsiniz: VPN üzerinden ya da SOCKS5 proxy üzerinden. Varsayılan olarak her şey eskisi gibi çalışır; “Ayarlar → Gelişmiş → Adresimi gizle” bölümünden açılır.

- “VPN üzerinden”: Windows listesinden VPN bağlantısını seçin. Torrentler yalnızca onun üzerinden çalışır. VPN kopunca tüm torrentler duraklatılır ve hiçbir şey VPN’in dışından geçmez. VPN geri geldiğinde, uygulama yeniden başlatılmış olsa bile, yalnızca daha önce çalışan torrentler devam eder. Pencerenin altında “VPN üzerinden” ya da “VPN kapalı — torrentler duraklatıldı” yazar.
- “SOCKS5 proxy üzerinden”: adres, bağlantı noktası, kullanıcı adı ve parola. Parola Windows tarafından şifrelenerek saklanır. “Denetle” düğmesi ve kaydettikten sonraki denetim proxy’nin çalışıp çalışmadığını söyler. Proxy UDP geçirmiyorsa izleyicisiz torrentler eş bulamaz: tam hız için VPN daha iyidir.
- Adresiniz gizliyken UPnP ve ev ağındaki eş araması kapalıdır: adresinizi ele verebilirler.
- “Anonim mod” eşlere ve izleyicilere uygulamanın adını ve sürümünü bildirmez. Adresi gizlemez ve varsayılan olarak kapalıdır.
- Güncellemeler yine doğrudan GitHub’da denetlenir.

## 0.5.0

Torrentlerin içindeki programlar artık kendiliğinden indirilmiyor: sahte bir “film” bilgisayarınıza zararlı bir program sokuşturamaz.

- Bir torrent programlar içeriyorsa (`.exe`, `.msi`, `.bat`, `.lnk` kısayolları ve diğerleri), bunlar varsayılan olarak indirilmez. Ekleme penceresinde dosya listesinin üstündeki sarı bir çubuk bu dosyaları adlarıyla gösterir ve “Bunları da indir” düğmesi içerir: bir oyun ya da kurulum programı istiyorsanız tek tık yeter.
- Magnet bağlantısında dosya listesi sonradan gelir. Liste gelir gelmez programların işareti kaldırılır ve bildirim alanında bir bildirim görünür: ona tıklayınca o torrentin “Dosyalar” sekmesi açılır. Yalnızca programlardan oluşan torrent duraklatılır.
- Başka bir şey gibi görünen dosyalar (`film.mp4.exe`, addaki gizli harf sırası ters çevirme, uzantıdan önce çok sayıda boşluk) kırmızı gösterilir. Ne “Bunları da indir” ne de klasörün kutusu bunları açar: yalnızca dosyanın kendi kutusu.
- İndirilen her dosyaya, tarayıcıdan gelen dosyalardaki gibi aynı “internetten” işareti konur. Windows bir programı çalıştırmadan önce sorar, Word ve Excel belgeyi Korumalı Görünümde açar. SmartScreen olmayan sadeleştirilmiş Windows sürümlerinde bu soru çıkmayabilir: o zaman sizi işareti kaldırılmış kutular korur.
- Listenizde zaten bulunan torrentler değişmez.
- “Hakkında”, Windows uygulama listesi ve program dosyasının özellikleri artık yazarın adını gösteriyor: Fazilbek (Fazilbek-dev).

## 0.4.1

Programın dosyası artık `SparrowTorrent.exe`, klasörü ise “Sparrow Torrent” adını taşıyor. Güncelleme her şeyi kendisi taşır: indirmeleriniz ve ayarlarınız korunur.

- Uygulama, eski “TorrentClient” klasörünün yanında “Sparrow Torrent” klasörüne kurulur; eski sürümün dosyaları oradan silinir. Başka adlı bir klasörü kendiniz seçtiyseniz uygulama o klasörde kalır.
- İlk açılışta indirmeleriniz ve ayarlarınız `%APPDATA%\TorrentClient` konumundan `%APPDATA%\SparrowTorrent` konumuna taşınır.
- .torrent dosyalarını ve magnet bağlantılarını açma ile görev çubuğuna sabitlenmiş simge yeni dosyaya geçirilir.
- Windows bir kez, `SparrowTorrent.exe` için ağ erişimine (güvenlik duvarı) izin verip vermeyeceğinizi sorabilir. İzin verin: böylece diğer kullanıcılar size bağlanabilir.
- GitHub’daki projenin adı artık [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent). Eski bağlantılar çalışmaya devam eder.
- Dişli simgesi artık düğmenin tam ortasında duruyor.

## 0.4.0

Uygulamanın adı artık Sparrow Torrent (önceki adı “Vorobey”). Dosyalar, klasörler, `TorrentClient.exe` ve kurulum programı hâlâ `TorrentClient` adını taşır; bu yüzden güncelleme her zamanki gibi çalışır, indirmeleriniz ve ayarlarınız korunur.

- Uygulama 11 dilde kullanılabilir: English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Dili “Ayarlar → Görünüm → Dil” bölümünden seçin; “Kaydet”e basınca hemen değişir, yeniden başlatmak gerekmez.
- “Windows ile aynı”, Windows’un dilini, uygulamada o dil yoksa İngilizceyi kullanır. 0.3.x’ten güncellemeden sonra, siz başka bir dil seçene kadar uygulama Rusça kalır.
- Sayılar, boyutlar, hız ve süre seçilen dilin kurallarına uyar: örneğin Türkçede “0,12×” ve “%63”, İngilizcede “0.12×” ve “63%”.
- Bir sonraki güncellemeden itibaren “Güncelleme var” penceresi yenilikleri uygulamanın dilinde gösterir.
- Kurulum programı Windows’un dilini konuşur (9 dil; Özbekçe veya Çince Windows’ta İngilizce açılır). Başlat menüsünde ve masaüstünde tek bir “Sparrow Torrent” kısayolu olur; eski kısayollar kaldırılır.
- Sürücüde Geri Dönüşüm Kutusu yoksa, dosyaları silme düğmesi artık açıkça “Kalıcı olarak sil” der.

## 0.3.1

- İndirme klasörü bağlantısı kesilmiş bir ağ sürücüsündeyse pencere artık donmuyor: boş alan artık arka planda denetleniyor.
- Ağ sürücüsündeki bir klasöre magnet bağlantısı eklemek de pencereyi artık bekletmiyor.
- Pencere simge durumundayken alttaki çubuk boş yere güncellenmiyor. Pencere geri açıldığında hemen güncel bilgileri gösteriyor.

## 0.3.0

Programın adı artık “Vorobey” (Rusçada “serçe”). Dosyalar, klasörler, `TorrentClient.exe` ve kurulum programı hâlâ `TorrentClient` adını taşıyor; bu yüzden 0.2.1’den güncelleme her zamanki gibi çalışıyor, indirmeler ve ayarlar korunuyor.

- Yeni ad ve yeni simge.
- Yeni görünüm: torrentler kartlar hâlinde gösteriliyor; solda filtreler, altta durum çubuğu var. Pencere menüsünün yerini dişli çark düğmesi aldı: “Ayarlar”, “Güncellemeleri denetle”, “Hakkında”, “Çıkış”.
- “Koyu”, “Açık” ve “Windows ile aynı” temaları, beş vurgu rengi, “Normal” veya “Büyük” yazı boyutu. Ayarlar bölümlere ayrıldı, görünüm hemen değişiyor.
- Pencere boyutunu, konumunu ve ekranını hatırlıyor.
- Teknik durumlar yerine anlaşılır durumlar: torrentle ne oluyor ve durduysa ne yapmalı.
- Hız MB/s (bayt) ve yaklaşık Mbit/s (bit) olarak gösteriliyor. Kalan süre saniyeleri de içeriyor.
- Çıplak bir “oran” yerine kartta “Yüklenen: indirilenin 0,12×” yazıyor. Bu yalnızca özel trackerlarda önemli.
- Torrent önceliği: “Yüksek” indirmede hemen yer alıyor; inenlerin en düşük öncelikli olanı kuyrukta bekliyor ve “‘…’ bitince devam edecek” diye gösteriyor. Duraklatılmış torrentler etkilenmiyor. Öncelik hiçbir şeyi hızlandırmaz; şu anda hangilerinin ineceğine karar verir.
- Dosya önceliği: “Yüksek”, “Normal”, “Düşük”, “İndirilmesin”. Bir dosyanın işaretini kaldırmak “İndirilmesin” demektir.
- Ekleme penceresinde (hatırlanır) ve “Ayarlar → Genel” bölümünde “Ayrı bir klasöre koy” onay kutusu. Varsayılan olarak açık; tek dosyalık torrentler de kendi klasörünü alıyor.
- Diskteki boş alan ekleme penceresinde ve durum çubuğunda gösteriliyor.
- Hata kartındaki “Başka klasör seç” düğmesi hiçbir şeyi taşımıyor: torrent yeni klasöre bakmaya başlıyor ve dosyaları yeniden denetliyor.

## 0.2.1

- Düzeltildi: adresinizden (VPN, sağlayıcının ortak adresi) GitHub API’sine çok fazla istek gittiğinde güncelleme denetimi “GitHub ile bağlantı yok” diyebiliyordu. Program artık sürüm bilgilerini API kullanmadan doğrudan sürümün dosyalarından alıyor.

## 0.2.0

- Programı “Yardım → Güncellemeleri denetle” menüsünden güncelleme; otomatik denetim ayarlarda bir onay kutusu (varsayılan olarak kapalı).

## 0.1.0

- İlk sürüm.
