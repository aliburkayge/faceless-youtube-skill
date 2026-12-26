<p align="center">
  <img src="assets/banner.svg" alt="Yüzsüz YouTube Protokolü: Claude Code Skill" width="100%">
</p>

<p align="center">
  <b>Yüzsüz (faceless) uzun YouTube kanalını sıfırdan açmanın ve her videoyu üretmenin protokolü.</b><br>
  Claude Code'a "kanal açmak istiyorum" dediğin anda devreye girer; nişi kendisi araştırıp seçer, rakibi söker, kurgu stilini sana gösterip seçtirir; script'i, sesi, kurguyu ve denetimi adım adım yürütür.
</p>

<p align="center">
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude%20Code-skill-FF3B30?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-2a2622?style=flat-square">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-2a2622?style=flat-square">
  <img alt="Dil" src="https://img.shields.io/badge/dil-T%C3%BCrk%C3%A7e-2a2622?style=flat-square">
</p>

---

## Bu ne?

Bu skill, ayda onlarca uzun video çıkaran gerçek bir yüzsüz kanal ağının çalışma protokolüdür. İçinde "şunu dene" tarzı tavsiye yok; her adımın bir **kapısı** var. Kapıdan geçmeyen iş bir sonraki adıma geçmez.

- **Nişi Claude bulur.** Sen yalnız dili söylersin; Claude onlarca aday nişi tarar, ölçer ve gerekçesiyle önerir.
- **Tahmin değil ölçüm.** Niş, konu ve kapak kararları YouTube Data API'den çekilen veriyle verilir.
- **Rakip = kanıt, kalıp değil.** Rakip video yalnızca "bu konu izleniyor" kanıtıdır. Metin, bölüm sırası, cümleler kopyalanmaz.
- **Dil bilmeden denetim.** Bitmiş videonun sesi yazıya dökülür ve script'le kelime kelime karşılaştırılır.
- **Kurgu stilini sen seçersin.** On bir hazır stil kendi konunla çizilip önüne gelir. Hiçbiri uymazsa Claude nişinde en iyi tutan formatı bulur, kurgusunu ölçer ve senin videona uyarlar.
- **AI görsel yok.** Gerçek arşiv, 3D ve kodla çizilmiş grafik; her görselin lisansı kayıtlı.

## Kurulum

**Eklenti olarak (önerilen):** Claude Code içinde iki komutu **ayrı ayrı** gönder, sonra yeni bir oturum aç:

```
/plugin marketplace add aliburkayge/faceless-youtube-skill
/plugin install faceless-youtube@burkay-skills
```

**Elle:** `skills/faceless-youtube` klasörünü `~/.claude/skills/` altına kopyala.

**YouTube API anahtarı** (betikler için): Google Cloud Console → YouTube Data API v3'ü etkinleştir → API anahtarı oluştur. Sonra:

```powershell
setx YOUTUBE_API_KEY "anahtarın"
```

> Anahtarı asla bir dosyaya, repoya ya da sohbete yazma.

İsteğe bağlı araçlar: `ffmpeg`, `yt-dlp`, `faster-whisper`, `pip install pillow`.

## Nasıl kullanılır?

Claude Code'a doğal dille yaz; skill hangi adımda olduğunu anlar:

```text
> [şu dilde] yüzsüz bir kanal açmak istiyorum. Nişi sen bul.
> Önerdiğin ilk nişi derinleştir: son 12 ay, yeni kanallar, TV payı.
> [şu videoyu] sök: transkript, kare sayfası, yorumlar ve neden tuttuğu.
> Kanal kartımı oku ve [şu konu] için [X] dakikalık script iskeleti çıkar.
> [şu videoyu] denetle: script ile ses aynı mı, kare sayfasında sorun var mı?
> [şu kanalların] üst %20 ve alt %20 kapaklarını karşılaştır.
```

## On bir kurgu stili

![On bir kurgu stili](assets/stiller.jpg)

| Stil | Uyduğu konular |
|---|---|
| **Suç dosyası panosu** (`suc`) | faili meçhul, soygun, kayıp, dolandırıcılık |
| **Şirket çöküşü** (`cokus`) | batan şirket, kapanan mağaza, biten ürün |
| **Politik hikâye** (`siyaset`) | skandal, seçim, oylama, liderin düşüşü |
| **Denizaltı belgeseli** (`derin`) | okyanus, deniz canlıları, derin deniz gizemi |
| **Kabartma harita** (`kabartma`) | kuşatma, coğrafyanın belirlediği savaş, keşif, doğal afet |
| **Bayraklı sefer** (`sefer`) | ordu seferi, göç, ticaret yolu |
| **Gün gün cephe hattı** (`cephe`) | günü bilinen savaş, işgal, sınır değişimi |
| **Karanlık kurmay haritası** (`kurmay`) | modern savaş, operasyon, istihbarat |
| **Çizgi roman haritası** (`roman`) | genç izleyici, kişi odaklı tarih |
| **Gizli dosya belgeseli** (`dosya`) | casusluk, diplomasi, gerçek belgeye dayanan olay |
| **Harita ve arşiv belgeseli** (`arsiv`) | uzun belgesel, iki tarafın kıyası, listeli video |

```text
> Script'im hazır. Bana uygun kurgu stillerini göster.
> Kabartma ve kurmay stilini benim konumla dene, yan yana göster.
> Bunların hiçbiri bana uymadı. Nişimde en iyi tutan kurguyu bul ve bana uyarla.
> [şu videonun] kurgusunu sök, temposunu benim videoma uygula.
```

Haritalar gerçek arazi yüksekliğinden çizilir, dünyanın her yerinde çalışır ve eski yılların sınırlarını açabilir. Gemiler denizden, ordular karadan kendi yolunu bulur. Film çizilmeden önce karada giden gemi, kesilen yazı ve görünen harita kenarı otomatik aranır.

**Kurgu için gerekenler:** ücretsiz [Blender](https://www.blender.org/download/) 4.2+, `ffmpeg` ve `pip install numpy pillow scipy`. Ekran kartı olmadan da çalışır ama yavaştır. Kurulumu `python scripts/kurgu/stil.py kontrol` ile denetle.

## 10 adım, 10 kapı

```mermaid
flowchart LR
  A[01 Pazar] --> B[02 Niş] --> C[03 Rakip] --> D[04 Konu] --> E[05 Script]
  E --> F[06 Ses] --> G[07 Kurgu] --> H[08 Denetim] --> I[09 Kapak] --> J[10 Veri]
  J -. sonraki video .-> D
  style H fill:#FF3B30,color:#fff,stroke:#FF3B30
```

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

Her adımın ayrıntısı: [`skills/faceless-youtube/references/`](skills/faceless-youtube/references)

## Betikler

Veri betikleri yalnız standart kütüphane kullanır (+ kapak ve kare sayfası için Pillow). Hepsi `skills/faceless-youtube/scripts/` altında.

| Betik | Ne yapar | Kota |
|---|---|---|
| `nis_kesfet.py --terimler t.txt` | Claude'un ürettiği aday terimleri tarar; nişleri talep, küçük kanal payı ve yeni kanal sayısıyla puanlar | 100 / terim |
| `nis_olc.py "<arama>"` | Son 12 ayın 20 dk+ videoları: medyan, 100K+ sayısı, en güçlü kanallar | ~200 |
| `yeni_kanallar.py "<terim>" ...` | ≤ 90 günlük, 5+ uzun videoda ortalaması ≥ 3.500 olan kanallar + patlama skoru | 100 / terim |
| `kanal_kat.py @kanal` | Son uzun videolar + **kat** (izlenme ÷ kanal medyanı) | düşük |
| `yorumlar.py <video>` | En alakalı yorumlar (soru ve eksik konu madenciliği) | düşük |
| `kapak_izgara.py @k1 @k2 ...` | Her kanalın en çok/en az izlenen %20 kapaklarından iki ızgara | düşük |
| `kare_sayfasi.py video.mp4` | Sahne değişimlerinden tek sayfalık kare ızgarası + ortalama sahne süresi | – |
| `kurgu/stil.py galeri / dene / denetle / film` | Stilleri gösterir, konunla dener, hataları bulur, filmi çizer | – |
| `stil_sok.py bul "<niş>"` | Nişte en iyi tutan referans videolar | 200 / terim |
| `stil_sok.py sok <bağlantı>` | Referansın temposu, geçişleri, hareketi, renkleri + stil kartı | – |
| `stil_sok.py kiyas <klasör> bizim.mp4` | Senin kurgun referansın temposunu tutuyor mu | – |
| `metin_kiyas.py script.txt transkript.txt` | Atlanan / değişen / tekrar eden satırlar ve benzerlik yüzdesi | – |

YouTube Data API günlük 10.000 birim verir; arama 100 birimdir.

## Kanal kartı

Her kanalın bir kartı olur ([`templates/kanal_karti.md`](skills/faceless-youtube/templates/kanal_karti.md)): izleyici, ton, yasak kelimeler, hedef süre, telaffuz listesi, başlık kalıpları, dersler, konu havuzu ve video tablosu. Claude o kanalla ilgili her işten önce kartı okur; her yeni ders karta yazılır. Sistemin hafızası budur.

## Değişmez kurallar

1. **Ölçmeden karar yok.** Bir teori, geçmiş videoların tamamında (batanlar dahil) test edilip tutarsa kural olur.
2. **Rakip = kanıt, kalıp değil.** Kendi kanalların arasında da kopya yok.
3. **AI görsel ve AI video yok.** Serbest lisanslı arşiv, kendi 3D'n, kodla çizilmiş grafik.
4. **Kaynağı olmayan rakam yok.**
5. **Her video farklı.** Kimlik sabit; giriş ve ambiyans her videoda değişir.
6. **Günlük yükleme yok.** Denetimden geçmeyen video takvime girmez.
7. **Önce küçük göster.** Tek kare ya da 30–90 sn önizleme, sonra tam üretim.
8. **Sonradan açıklama yok.** Tutmayan tahmin esnetilmez; kural yanlışsa atılır.

## Not

İndirilen rakip videolar yalnız kişisel analiz içindir; yeniden yayımlanmaz. YouTube'un kullanım şartlarına ve telif kurallarına uymak kullanıcının sorumluluğundadır.

---

<p align="center">
  Burkay G. · Bu skill'in nasıl kullanıldığı YouTube kanalımda adım adım anlatılıyor.
</p>
