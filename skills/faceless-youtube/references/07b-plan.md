# 7b. Plan biçimi

Film tek bir JSON plandan çıkar. Harita, masa, tablo, foto ve video sahneleri on bir stilin hepsinde çalışır; stil değişince plan değişmez. Her stilin çalışan örneği `stiller/planlar/` altındadır: yeni plana en yakın örneği kopyalayarak başla.

```json
{"fps": 24, "stil": "kabartma", "ses": "ses.mp3",
 "sahneler": [ {"tur": "harita", "sure": 12, ...}, {"tur": "foto", "sure": 4, "gecis": "eri", ...} ]}
```
Dosya yolları plana göredir. Sahne içindeki bütün `t` değerleri **o sahnenin başından** saniyedir. Sahne sürelerini ses dosyasının kelime zamanlarından hesapla: yer adı söylendiği anda etiket açılmış olmalı.

## Üst düzey
| Alan | Anlamı |
|---|---|
| `ses`, `ses_basla` | anlatım dosyası, başlama saniyesi |
| `muzik`, `muzik_basla`, `muzik_sure`, `muzik_db` | varsayılan 30 sn, −22 dB. Müziği yalnız açılışa ve dönüm noktasına koy |
| `efektler` | `[{"dosya", "t", "db", "sure"}]`, `t` filmin başından. Gerçek kayıt, az |
| `renkler` | `{"vurgu": "#d8341f", "taraf1": "#a3281e"}` kanalın rengi |
| `yazitipi` | kanalın .ttf dosyası; Türkçe harfleri kontrol et |
| `ton` | `{"doygunluk": 1, "kontrast": 1, "parlaklik": 0, "renk": [1,1,1], "vinyet": 0.3, "gren": 1.6}` |

## Her sahnede
- `sure`, `gecis`: `kes` (varsayılan), `eri`, `savur`. Kesme temel geçiştir; `savur` yalnız konu değişirken.
- `yazilar`: `[{"t0", "t1", "ust": "kısa başlık ya da tarih", "alt": "tek satır"}]`. Anlatımı tekrar etme, tarih, yer ya da sayı ver.
- `takvim`: `[{"t", "gun", "ay", "yil"}]` köşede takvim yaprağı.

## `harita`
```json
{"tur": "harita", "sure": 12, "kutu": [25.65, 39.78, 27.05, 40.60], "sinir_yili": 1914,
 "kamera": [{"t": 0, "yer": [40.13, 26.33], "km": 100, "egim": 22, "yon": 0}, {"t": 12, "yer": [40.08, 26.29], "km": 40, "egim": 48, "yon": 12}]}
```
- `kutu`: `[batı, güney, doğu, kuzey]`. Kameranın gezeceği alanı biraz aşsın.
- `kamera`: `yer` = `[enlem, boylam]`, `km` = ekranın gösterdiği genişlik, `egim` 0 tepeden 50 yatık, `yon` derece. 6–8 saniyede bir yeni durak yeter; kamera hiç durmadan savrulmasın.
- `sinir_yili`: o yılın ülke sınırları. Yazılmazsa bugünkü sınır.
- `bolgeler`: `[{"ad": "Almanya", "renk": "#3b5f7a", "t0": 1}]`, en çok üç grup. İl ya da eyalet için `"duzey": 1`; birden çok yeri tek renge boyamak için `"ekle": ["...", "..."]`. `dosya` stilinde düzey 1 bölge haritadan yükselir, ülkeyi de yükseltmek için `"yuksel": true`.
- `etiketler`: `[{"yazi", "yer", "t0", "t1", "tur"}]`. `tur`: `sehir`, `taraf` (renkli), `deniz` ve `ulke` (zemine yatık). Yakın iki yerden birine `"kaldir": 2`. Yazılar videonun dilinde ve eksiksiz.
- `birlikler`: `[{"tip", "yol" ya da "yer", "t0", "t1", "sayi", "renk", "bayrak", "boy"}]`. `tip`: `ordu`, `tank`, `gemi`, `yelkenli`, `ucak`, `model` (`dosya`: .glb), `kesik` (`dosya`: saydam PNG). Gemi karaya, ordu denize giriyorsa yolu motor kendisi bulur. `bayrak` renk ya da resim; dönemin gerçek bayrağını araştır.
- `yollar`: `[{"noktalar", "t0", "t1", "renk", "ok", "kesik", "havada", "ortam"}]`. Deniz yolunda `"ortam": "deniz"`.
- `hatlar`: cephe hattı. `[{"durum": [{"t": 1, "noktalar": [...]}, {"t": 5, "noktalar": [...]}]}]`. Her durum **kaynaklı** bir güne ait olmalı; noktaların sırası hep aynı yönde. Kaynağın hattı yaklaşıksa anlatımda ya da ekranda "yaklaşık" de.
- `surlar`: `[[[enlem, boylam], ...]]`. `olaylar`: `halka` (`km` çap) ya da `duman`. `isik`: `[{"t", "tip": "gunes" | "gece" | "safak"}]`, arada yumuşak geçer.

## `masa`
```json
{"tur": "masa", "sure": 6, "belgeler": [{"dosya": "telgraf.jpg", "en": 6}, {"dosya": "portre.jpg", "en": 3, "yer": [5.4, 1.5], "don": -6, "foto": true}],
 "vurgular": [{"belge": 0, "kutu": [0.12, 0.415, 0.60, 0.452], "t": 2, "fis": "Meksika"}],
 "kamera": [{"t": 0, "nokta": [0.6, 0.45], "en": 12}, {"t": 6, "nokta": [0.45, 0.45], "en": 6.5}]}
```
`kutu` belgenin sol üstünden 0–1 oranıdır: belgeyi aç, **gerçek satırın** yerini ölç. `fis` o satırın çevirisi ya da çözümüdür, uydurulmaz.

## `tablo`
`kartlar`: `[{"foto", "ad", "grup", "renk"}]`, `tikler`: `[{"kart": 0, "t": 1.4}]`, `kamera`: `{"t", "kart": 0}` yakın, `{"t", "genis": true}` tüm masa. Listeli videoda her maddeden sonra tabloya dönülür, biten kart işaretlenir, sıradaki karta yaklaşıp `eri` ile fotoğrafına geçilir.

## `pano` (suç)
```json
{"tur": "pano", "sure": 10, "kartlar": [{"dosya": "bilet.jpg", "belge": true, "yer": [-5, 1.6], "en": 4}, {"dosya": "cizim.jpg", "yer": [0, 0], "en": 2.5, "yazi": "Dan Cooper", "t0": 2.4}, {"yazi": "24 Kasım 1971\nPortland - Seattle", "yer": [-4.7, -1.9]}],
 "ipler": [{"a": 0, "b": 1, "t0": 2.6, "t1": 3.6}], "daireler": [{"kart": 0, "nokta": [0.175, 0.165], "r": 0.17, "yatay": 3.6, "t": 1.1}],
 "kamera": [{"t": 0, "kart": 0, "nokta": [0.5, 0.5], "en": 5}, {"t": 4, "kart": 1, "en": 4.6}, {"t": 8, "yer": [0, 0], "en": 17}]}
```
Kart fotoğraf, belge (`"belge": true`, çerçevesiz) ya da daktiloyla yazılmış fiştir. `t0` kartın panoya takıldığı an. İp yalnız **kanıtlanmış** bağlantıya çekilir. Halkanın yerini belgeyi açıp ölç. Kamera kanıttan kanıta gider, sonunda panonun tamamını gösterir. Işık kamerayı izler; `isik` ve `lamba_acisi` ile ayarlanır.

## `miktar` (çöküş)
```json
{"tur": "miktar", "sure": 11, "nesne": "dukkan", "renk": "#1f4f9e", "vurgu": "#f2c230", "birim": "Blockbuster mağazası",
 "veri": [[0, 9094, "2004"], [1.8, 9094, "2004"], [3.6, 6500, "2010"], [8, 1, "2020"]],
 "kamera": [{"t": 0, "en": 15, "egim": 76, "yon": -30}, {"t": 5.4, "en": 80, "egim": 58}, {"t": 11, "son": true, "en": 5, "egim": 70}]}
```
`veri`: `[saniye, adet, yıl]`; her satır kaynaklı olmalı; iki satır arasındaki sayı yalnız geçiştir, anlatımda söylenmez. Her nesne gerçekten bir adettir, en çok 20.000. `nesne`: `dukkan` ya da `insan`. `"son": true` kamerayı en son sönene götürür. Marka logosu çizilmez, yalnız renk verilir.

## `meclis` (politika)
```json
{"tur": "meclis", "sure": 6, "gruplar": [{"adet": 435, "renk": "#8a8f98"}],
 "oylar": [{"t": 1, "sure": 1.8, "gruplar": [{"adet": 410, "renk": "#2f6f8f"}, {"adet": 4, "renk": "#d2683c"}]}],
 "sayilar": [{"t0": 1, "sure": 1.9, "son": 410, "yazi": "EVET", "renk": "#4f9dc0"}], "kamera": [{"t": 0, "en": 13, "egim": 66, "yon": -26}, {"t": 6, "en": 31, "egim": 48}]}
```
Koltuk sayısı `gruplar` toplamıdır. Oylamada adı geçmeyen koltuk gri kalır (katılmayan). Seçimden seçime değişim için `oylar`a her seçimin dağılımını yaz. `sayilar` her sahnede kullanılabilir.

## `ses` (gerçek kayıt)
`{"tur": "ses", "sure": 6.5, "dosya": "kayit.mp3", "bas_sn": 6.6, "ust": "Gerçek kayıt · 23 Haziran 1972", "foto": "teyp.jpg", "satirlar": [{"t0": 0.2, "t1": 3, "kim": "ŞÜPHELİ", "yazi": "...", "renk": "#e58a5c"}]}`
Çubuklar sesin kendisinden çizilir ve kayıt filmde otomatik çalar (`db` ile ayarlanır). Konuşan değişince renk değişir. Satır zamanını kaydı dinleyerek ya da kelime zamanından al.

## `derin` (denizaltı)
```json
{"tur": "derin", "sure": 6, "canlilar": [{"ne": "balina", "yol": [{"t": 0, "yer": [0, 0, 0], "yon": [0.1, -0.4, -1]}]}],
 "derinlik": [[0, 30], [6, 1000]], "gosterge": true, "kamera": [{"t": 0, "yer": [14, -9, 3], "bak": [0, -1, -2], "mm": 27}, {"t": 6, "yer": [6, -10, -9], "bak": [0, -2, -4]}]}
```
Ölçüler metredir. `ne`: `balina` (16 m), `kalamar` (13 m) ya da kendi `.glb` modelin (`boy`, burnunun baktığı `on`: `-y`). `derinlik` `[saniye, metre]` ışığı ve rengi değiştirir. `gosterge` sağda metre cetveli açar. `olculer`: `[{"a": [x, y, z], "b": [...], "yazi": "16 m", "t0": 1}]` boy çizgisi. `yuzey: true` su yüzeyini z = 0'a koyar.

## `foto` ve `video`
`siyaset` stilinde fotoğraf iki renkli afiş baskısına döner; renkler `renkler.afis` ile değişir (koyu, orta, açık).
`foto`: `dosya`, isteğe bağlı `bas` ve `son` `[merkez x, merkez y, genişlik]` (0–1). Tarama kenarını önce kırp. Aynı anda tek fotoğraf, tam ekran. Ekranda en çok "Foto: 1971" yazar; yazar ve lisans `kaynaklar.csv` ile açıklamaya gider.
`video`: `dosya`, `bas_sn`.

## `ozel` ve `blender`
```json
{"tur": "ozel", "sure": 5, "dosya": "sahneler/kart.py", "islev": "kart", "baslik": "..."}
{"tur": "blender", "sure": 5, "dosya": "sahneler/oda.py"}
```
`ozel`: `def kart(t, sahne, W, H)` 1920x1080 PIL resmi döndürür. `sahne` plandaki alanların tamamıdır.
`blender`: `from ortak import *` ve `def kur(s, sahne)`; kamerayı `kamera(s)` ile kurar, `ayar(t)` işlevi döndürür. Hazır yardımcılar: `mat`, `kutu`, `koni`, `kure`, `boru`, `yazi`, `isik`, `ara`, `yumusak`, `kamera_koy`.
`t` dışındaki hiçbir şeye bağlı olma: kareler sırasız çizilir, rastgele sayı sabit tohumla üretilir.

## `denetle` ne bulur
Karada giden gemi, denizde yürüyen ordu, kadraja girmeyen, birbirine binen ya da alt yazının altında kalan etiket, görünen harita kenarı. Uyarı varken film çizilmez. Denetim kusursuzluk değildir: çizilen kareleri ayrıca gözünle kontrol et.

## Süre
Kaba hesap (8 GB RTX ekran kartı): taslak saniyede yaklaşık 5 kare, tam kalite bunun birkaç katı yavaş. Uzun videoda önce `--taslak` çiz, kare başına süreyi oku, kullanıcıya gerçek tahmini söyle. 8 GB kartta `--isci` 2'yi geçmesin.
