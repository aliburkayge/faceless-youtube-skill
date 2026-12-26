# 7a. Kurgu stilini seç

Stil **kullanıcıya gösterilerek** seçilir, tahminle atanmaz. Sıra bozulmaz: göster → kullanıcının kendi konusuyla dene → seç → kısa önizleme → tam film.

## 0. Kurulumu bir kez kontrol et
```
python scripts/kurgu/stil.py kontrol
```
Eksik varsa çıktıdaki tek satırlık kurulum komutunu ver. Blender kurulamıyorsa `foto`, `video` ve `ozel` sahneleri yine çalışır; harita, masa ve tablo çalışmaz, bunu açıkça söyle.

## 1. Konuya bak, iki ya da üç stil öner
Script bitmiş olmalı. Script'i sahnelere böl ve her sahnenin **neyi göstermesi gerektiğini** yaz. Sonra eşleştir:

| Script'te ağır basan | Stil | Ne ister |
|---|---|---|
| Suç, soygun, kayıp, dolandırıcılık | `suc` | kamu malı belge, çizim, fotoğraf; varsa gerçek ses |
| Batan şirket, kapanan mağaza, biten ürün | `cokus` | yıllara göre kaynaklı sayı |
| Skandal, seçim, oylama, liderin düşüşü | `siyaset` | oy ya da sandalye sayısı, arşiv fotoğrafı |
| Okyanus, deniz canlısı, derin deniz | `derin` | hazır balina ve dev kalamar ya da .glb model |
| Kuşatma, arazi, doğal afet | `kabartma` | yer ve tarih |
| Sefer, göç, ticaret yolu | `sefer` | güzergâh |
| Günü gününe ilerleyen savaş, işgal | `cephe` | tarihli hat bilgisi |
| Operasyon, istihbarat, modern savaş | `kurmay` | birlik yerleri |
| Kişi odaklı, eğlenceli, genç izleyici | `roman` | isteğe bağlı saydam PNG |
| Casusluk, diplomasi, belgeye dayanan olay | `dosya` | gerçek belge ya da arşiv fotoğrafı |
| Uzun belgesel, iki tarafın kıyası, liste | `arsiv` | çok sayıda serbest lisanslı fotoğraf |

Sahneler stiller arasında paylaşılır: suç videosunda bir harita, politika videosunda bir belge masası kullanılabilir. Bu stiller harita sahnesini kendi havasına en yakın görünümle çizer.

**Suç ve politika sınırı.** Suçu kanıtlanmamış kişiye suçlu denmez: "şüpheli", "iddia", "mahkeme kararı" ayrımı ekranda da korunur. Haber ajansı fotoğrafı kullanılmaz; polis, mahkeme, parlamento ve arşivlerin serbest malzemesi aranır. Ses kaydı yalnız gerçekse "gerçek kayıt" yazılır, çeviri kaydın tam karşılığıdır. Seslendirilen canlandırma varsa "Canlandırma" yazılır.

Konu hiçbirine uymuyorsa (psikoloji, kişisel finans, yazılım) zorlanmaz: doğrudan 5. adıma geç.

## 2. Galeriyi göster
```
python scripts/kurgu/stil.py galeri --oner kabartma,arsiv
```
Tarayıcıda örnek filmler açılır, önerdiklerin en üstte durur. Her önerinin nedenini tek cümleyle söyle, kullanıcıdan iki ya da üç ad iste.

## 3. Kullanıcının konusuyla dene
Script'in **en önemli sahnesinden** 10–20 saniyelik `deneme.json` yaz (`references/07b-plan.md`). Yerleri `stil.py bul "<yer>"` ile al, ezberden koordinat yazma.
```
python scripts/kurgu/stil.py denetle deneme.json --stil kabartma
python scripts/kurgu/stil.py dene deneme.json --stiller kabartma,cephe,kurmay
```
Çıkan sayfayı önce sen aç ve bak. Kusur varsa düzelt, sonra göster. Kullanıcı stili adıyla seçer.

## 4. Kısa önizleme, sonra film
```
python scripts/kurgu/stil.py film onizleme.json --stil kabartma --taslak
python scripts/kurgu/stil.py film video.json --stil kabartma
```
Önizleme 30–60 saniyedir ve gerçek sesle yapılır. Onay gelmeden tam film çizilmez. Seçilen stil, ton ve kararlar kanal kartının `gorsel` bölümüne yazılır.

Uzun videoda **bölüm bölüm** çalış: her bölüme ayrı plan (3–5 dk), her birini ayrı onaya sun, sonra birleştir. Plan değişince yalnız değişen sahneler yeniden çizilir.

## 5. Hiçbiri uymuyorsa: tutan formatı bul ve sök
Kullanıcı "bunlar bana uymaz" derse, nişin görsel dili haritaya oturmuyorsa ya da kendi referansı varsa bu yol kullanılır.

**a) Referans.** Kullanıcı bağlantı verdiyse onu al. Vermediyse sen bul:
```
python scripts/stil_sok.py bul "<niş terimi 1>" "<niş terimi 2>" --dil tr
```
Listeden yüzsüz olanları seç. Aynı kurgu dili **en az iki videoda** kanal medyanını katlamış olmalı; tek videoda tuttuysa konu tutmuş olabilir. İki ya da üç adayı kullanıcıya bağlantısı, katı ve bir cümle gerekçeyle göster, hangisini istediğini sor.

**b) Sök.**
```
python scripts/stil_sok.py sok <bağlantı ya da dosya>
```
Tempoyu, geçiş payını, kamera hareketini ve renkleri ölçer; üç kare sayfası ile `stil_karti.md` taslağı çıkarır. **Üç sayfayı aç ve gerçekten bak**, boşlukları gördüğünle doldur. Ölçülmeyen şeyi ölçülmüş gibi yazma.

**c) Çevir.** Referanstaki her sahne türüne bizde bir karşılık bul:

| Referansta | Bizde |
|---|---|
| Harita, rota, bölge | `harita` (yedi görünümden en yakını) |
| Kanıt panosu, ipli bağlantı | `pano` |
| Azalan ya da artan sayı | `miktar` |
| Oylama, sandalye dağılımı | `meclis` |
| Gerçek telefon, sorgu ya da toplantı kaydı | `ses` |
| Su altı, canlı boyu | `derin` |
| Belge, gazete, fotoğraf masası | `masa` |
| Liste, kart, işaretleme | `tablo` |
| Yavaş hareketli fotoğraf | `foto` |
| Arşiv filmi, ekran kaydı | `video` |
| Yazı, grafik, kart, kâğıt kesik, çizim karakter | `ozel`: Python + Pillow ile kendi sahneni yaz |
| 3D nesne, maket, oda | `blender`: kendi Blender sahneni yaz |

Renk havası `ton` ile verilir (doygunluk, kontrast, parlaklık, vinyet, gren). Yazılan özel sahneler proje klasöründe `sahneler/` altında durur ve sonraki videolarda yeniden kullanılır.

**d) Dene ve ölç.** Önizlemeyi çiz, sonra referansla karşılaştır:
```
python scripts/stil_sok.py kiyas rakip/stil_<id> onizleme.mp4
```
"SAPIYOR" çıkan ölçüyü düzelt. Ardından referansın kare sayfasıyla kendi kareni **yan yana** aç; sahne yoğunluğu ve okunurluk aynı seviyede değilse kullanıcıya gösterme.

**e) Kopya sınırı.** Alınan: tempo, sahne türleri, geçiş mantığı, yazının yeri ve süresi. Alınmayan: görseller, metin, bölüm sırası, logo, font, renk paleti, karakter. Kullanıcı "birebir aynısı olsun" derse nedenini söyle: YouTube tekrarlanan ve başkasından alınmış içeriği para kazanma dışında bırakır.

## Kapı
- [ ] Kullanıcı en az iki stili **kendi konusuyla** gördü ve birini adıyla seçti
- [ ] `denetle` temiz, önizleme onaylı
- [ ] Referans kullanıldıysa stil kartı dolu, `kiyas` uyumlu, alınmayanlar yazılı
- [ ] Seçim kanal kartına işlendi
