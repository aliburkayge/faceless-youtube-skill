<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/banner.jpg">
    <img src="assets/banner.webp" alt="faceless-youtube: Claude Code için yüzsüz YouTube kanalı skill'i" width="100%">
  </picture>
</p>

<h3 align="center">Nişi bulur, rakibi söker, script'i yazar, videoyu kurar.<br>Kararı sana bırakır.</h3>

<p align="center">
  <a href="#kurulum">Kurulum</a> &nbsp;·&nbsp;
  <a href="#kurgu-stilleri">Kurgu stilleri</a> &nbsp;·&nbsp;
  <a href="#on-adım">On adım</a> &nbsp;·&nbsp;
  <a href="#betikler">Betikler</a> &nbsp;·&nbsp;
  <a href="#kurallar">Kurallar</a>
</p>

<br>

## Kurulum

Claude Code içinde iki komutu ayrı ayrı gönder, sonra yeni bir oturum aç:

```
/plugin marketplace add aliburkayge/faceless-youtube-skill
```

```
/plugin install faceless-youtube@burkay-skills
```

Sonra yazman yeterli:

```text
> Almanca yüzsüz bir kanal açmak istiyorum. Nişi sen bul.
```

<details>
<summary><b>API anahtarları, Blender ve elle kurulum</b></summary>

<br>

**1. YouTube API anahtarı** (ücretsiz, niş ve rakip verisi için): [Google Cloud Console](https://console.cloud.google.com)'da yeni proje aç, YouTube Data API v3'ü etkinleştir, Kimlik bilgileri sayfasında API anahtarı oluştur, sonra:

```powershell
setx YOUTUBE_API_KEY "anahtarın"
```

**2. AI33 API anahtarı** (seslendirme için): [ai33.pro](https://ai33.pro) hesabında kredi al, API key bölümünden anahtarını kopyala, sonra:

```powershell
setx AI33_API_KEY "anahtarın"
```

Claude Code'u kapatıp yeniden aç. Takılırsan `anahtarlarımı kuralım` yaz, Claude adım adım götürür.

Anahtarı asla bir dosyaya, repoya ya da sohbete yazma.

**Kurgu için:** ücretsiz [Blender](https://www.blender.org/download/) 4.2+, `ffmpeg` ve `pip install numpy pillow scipy`. Ekran kartı olmadan da çalışır ama yavaştır. Kurulumu `python scripts/kurgu/stil.py kontrol` ile denetle.

**Python 3.10+** gerekir. Windows'ta yoksa Claude senden izin isteyip kendisi kurar. Elle kurmak istersen:

```powershell
winget install -e --id Python.Python.3.12 --scope user
```

**Referans video ve yedek arama için:** `pip install yt-dlp`. **İsteğe bağlı:** `faster-whisper`.

**Elle kurulum:** `skills/faceless-youtube` klasörünü `~/.claude/skills/` altına kopyala.

</details>

<br>

## Kurgu stilleri

On bir hazır stil kendi konunla çizilip önüne gelir, seçimi sen yaparsın. Hiçbiri uymazsa Claude nişinde en iyi tutan videoyu bulur, kurgusunu ölçer ve senin videona uyarlar.

<p align="center">
  <a href="skills/faceless-youtube/stiller/suc.jpg"><img src="assets/stil/suc.jpg" alt="Suç dosyası panosu: faili meçhul, soygun, kayıp, dolandırıcılık" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/cokus.jpg"><img src="assets/stil/cokus.jpg" alt="Şirket çöküşü: batan şirket, kapanan mağaza, biten ürün" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/siyaset.jpg"><img src="assets/stil/siyaset.jpg" alt="Politik hikâye: skandal, seçim, oylama, liderin düşüşü" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/derin.jpg"><img src="assets/stil/derin.jpg" alt="Denizaltı belgeseli: okyanus, deniz canlıları, derin deniz gizemi" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/kabartma.jpg"><img src="assets/stil/kabartma.jpg" alt="Kabartma harita: kuşatma, keşif, doğal afet" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/sefer.jpg"><img src="assets/stil/sefer.jpg" alt="Bayraklı sefer: ordu seferi, göç, ticaret yolu" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/cephe.jpg"><img src="assets/stil/cephe.jpg" alt="Gün gün cephe hattı: günü bilinen savaş, işgal, sınır değişimi" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/kurmay.jpg"><img src="assets/stil/kurmay.jpg" alt="Karanlık kurmay haritası: modern savaş, operasyon, istihbarat" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/roman.jpg"><img src="assets/stil/roman.jpg" alt="Çizgi roman haritası: genç izleyici, kişi odaklı tarih" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/dosya.jpg"><img src="assets/stil/dosya.jpg" alt="Gizli dosya belgeseli: casusluk, diplomasi, gerçek belgeli olay" width="32%"></a>
  <a href="skills/faceless-youtube/stiller/arsiv.jpg"><img src="assets/stil/arsiv.jpg" alt="Harita ve arşiv belgeseli: uzun belgesel, kıyas, listeli video" width="32%"></a>
  <a href="skills/faceless-youtube/references/07a-stil.md"><img src="assets/stil/referans.jpg" alt="Senin referansın: beğendiğin videonun kurgusunu ölçüp uyarlar" width="32%"></a>
</p>

```text
> Script'im hazır. Bana uygun kurgu stillerini göster.
> Kabartma ve kurmay stilini benim konumla dene, yan yana göster.
> Bunların hiçbiri uymadı. [şu videonun] kurgusunu sök, benim videoma uyarla.
```

<details>
<summary><b>Hangi stil hangi konuya uyar?</b></summary>

<br>

| Stil | Kısa adı | Uyduğu konular |
|---|---|---|
| **Suç dosyası panosu** | `suc` | faili meçhul, soygun, kayıp, dolandırıcılık |
| **Şirket çöküşü** | `cokus` | batan şirket, kapanan mağaza, biten ürün |
| **Politik hikâye** | `siyaset` | skandal, seçim, oylama, liderin düşüşü |
| **Denizaltı belgeseli** | `derin` | okyanus, deniz canlıları, derin deniz gizemi |
| **Kabartma harita** | `kabartma` | kuşatma, keşif, doğal afet |
| **Bayraklı sefer** | `sefer` | ordu seferi, göç, ticaret yolu |
| **Gün gün cephe hattı** | `cephe` | günü bilinen savaş, işgal, sınır değişimi |
| **Karanlık kurmay haritası** | `kurmay` | modern savaş, operasyon, istihbarat |
| **Çizgi roman haritası** | `roman` | genç izleyici, kişi odaklı tarih |
| **Gizli dosya belgeseli** | `dosya` | casusluk, diplomasi, gerçek belgeli olay |
| **Harita ve arşiv belgeseli** | `arsiv` | uzun belgesel, kıyas, listeli video |

</details>

Haritalar gerçek arazi yüksekliğinden çizilir ve eski yılların sınırlarını açabilir. Gemiler denizden, ordular karadan kendi yolunu bulur. Film çizilmeden önce karada giden gemi, kesilen yazı ve görünen harita kenarı otomatik aranır.

<br>

## On adım

<p align="center">
  <img src="assets/adimlar.png" alt="On adım: pazar, niş, rakip, konu, script, ses, kurgu, denetim, kapak, veri" width="100%">
</p>

Her adımın bir kapısı var. Kapıdan geçmeyen iş bir sonraki adıma geçmez.

<details>
<summary><b>On kapının tamamı</b></summary>

<br>

| # | Adım | Kapı |
|---|---|---|
| 01 | **Pazar** | Hedef ülke/dil seçildi, TV'nin domine ettiği konu değil |
| 02 | **Niş** | Niş Claude tarafından 25–40 terimlik keşif taramasıyla seçildi, eşikler geçti |
| 03 | **Rakip** | En az 5 outlier video transkript + kare sayfasıyla analiz edildi |
| 04 | **Konu** | Puan + 3 kapı: rakip son 60 gün, kendi kanca tekrarı, malzeme |
| 05 | **Script** | %70 izlenme çerçevesi, her rakam kaynaklı, kelime sayısı hedefte |
| 06 | **Ses** | Kelime zamanlı ses, telaffuz listesi temiz |
| 07 | **Kurgu** | Stil kendi konunla gösterilip seçtirildi, denetim temiz, AI görsel yok, önizleme onaylı |
| 08 | **Denetim** | Whisper ↔ script ≥ %95, kare sayfası temiz, −14 LUFS |
| 09 | **Kapak** | Üst/alt %20 kıyası yapıldı, başlık ≠ kapak yazısı |
| 10 | **Veri** | Kat tablosu güncel, neden-sonuç dürüstçe yazıldı |

</details>

Ayrıntılar [`references`](skills/faceless-youtube/references) klasöründe. Claude'a doğal dille yaz, hangi adımda olduğunu kendisi anlar:

```text
> Önerdiğin ilk nişi derinleştir: son 12 ay, yeni kanallar, TV payı.
> [şu videoyu] sök: transkript, kare sayfası, yorumlar ve neden tuttuğu.
> Kanal kartımı oku ve [şu konu] için [X] dakikalık script iskeleti çıkar.
> [şu videoyu] denetle: script ile ses aynı mı, karelerde sorun var mı?
```

Her kanalın bir [kartı](skills/faceless-youtube/templates/kanal_karti.md) olur: izleyici, ton, yasak kelimeler, telaffuz listesi, dersler ve video tablosu. Claude işe başlamadan önce kartı okur, her yeni dersi karta yazar.

<br>

## Betikler

<details>
<summary><b>12 komut ve YouTube kotaları</b></summary>

<br>

Veri betikleri yalnız standart kütüphane kullanır (+ kapak ve kare sayfası için Pillow). Hepsi `skills/faceless-youtube/scripts/` altında.

| Betik | Ne yapar | Kota |
|---|---|---|
| `nis_kesfet.py --terimler t.txt` | Claude'un ürettiği aday terimleri tarar; nişleri talep, küçük kanal payı ve yeni kanal sayısıyla puanlar | 1 arama / terim |
| `nis_olc.py "<arama>"` | Son 12 ayın 20 dk+ videoları: medyan, 100K+ sayısı, en güçlü kanallar | 2 arama |
| `yeni_kanallar.py "<terim>" ...` | ≤ 90 günlük, 5+ uzun videoda ortalaması ≥ 3.500 olan kanallar + patlama skoru | 1 arama / terim |
| `kanal_kat.py @kanal` | Son uzun videolar + **kat** (izlenme ÷ kanal medyanı) | düşük |
| `yorumlar.py <video>` | En alakalı yorumlar (soru ve eksik konu madenciliği) | düşük |
| `kapak_izgara.py @k1 @k2 ...` | Her kanalın en çok/en az izlenen %20 kapaklarından iki ızgara | düşük |
| `kare_sayfasi.py video.mp4` | Sahne değişimlerinden tek sayfalık kare ızgarası + ortalama sahne süresi | – |
| `kurgu/stil.py galeri / dene / denetle / film` | Stilleri gösterir, konunla dener, hataları bulur, filmi çizer | – |
| `stil_sok.py bul "<niş>"` | Nişte en iyi tutan referans videolar | 2 arama / terim |
| `stil_sok.py sok <bağlantı>` | Referansın temposu, geçişleri, hareketi, renkleri + stil kartı | – |
| `stil_sok.py kiyas <klasör> bizim.mp4` | Senin kurgun referansın temposunu tutuyor mu | – |
| `metin_kiyas.py script.txt transkript.txt` | Atlanan / değişen / tekrar eden satırlar ve benzerlik yüzdesi | – |

YouTube günde 100 arama isteği verir. Dolunca betikler aramayı `yt-dlp` ile sürdürür (`pip install yt-dlp`).

</details>

<br>

## Kurallar

1. **Ölçmeden karar yok.** Bir teori, batanlar dahil bütün geçmiş videolarda tutarsa kural olur.
2. **Rakip kanıttır, kalıp değil.** Metin, bölüm sırası ve cümleler kopyalanmaz. Kendi kanalların arasında da kopya yok.
3. **AI görsel ve AI video yok.** Serbest lisanslı arşiv, 3D ve kodla çizilmiş grafik; her görselin lisansı kayıtlı.
4. **Kaynağı olmayan rakam yok.**
5. **Her video farklı.** Kimlik sabit, giriş ve ambiyans her videoda değişir.
6. **Günlük yükleme yok.** Denetimden geçmeyen video takvime girmez.
7. **Önce küçük göster.** Tek kare ya da 30–90 saniyelik önizleme, sonra tam üretim.
8. **Sonradan açıklama yok.** Tutmayan tahmin esnetilmez, yanlış kural atılır.

<br>

---

<p align="center">
  <sub>Kod MIT lisanslı. Görsel ve modellerin lisansları: <a href="skills/faceless-youtube/stiller/KUNYE.md">stiller</a>, <a href="assets/KUNYE.md">bu sayfa</a>.</sub>
</p>

<p align="center">
  <sub>İndirilen rakip videolar yalnız kişisel analiz içindir, yeniden yayımlanmaz.</sub>
</p>

<p align="center">
  Burkay G. · Nasıl kullanıldığını <a href="https://www.youtube.com/@burkaytube">YouTube kanalımda</a> adım adım anlatıyorum.
</p>
