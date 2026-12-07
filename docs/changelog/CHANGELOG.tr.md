# Değişiklik günlüğü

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
