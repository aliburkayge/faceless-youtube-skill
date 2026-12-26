---
name: faceless-youtube
description: Yüzsüz (faceless) uzun YouTube videosu kanalını sıfırdan açma ve her videoyu üretme protokolü. Pazar seçimi, nişi veriyle ölçme, yeni patlayan kanalları bulma, rakip videoyu söküp analiz etme, konu seçimi, script, seslendirme, kurgu stili seçimi ve kodla kurgu (3D harita, gizli dosya belgeseli, arşiv belgeseli), referans videodan kurgu stili çıkarma, kalite denetimi, kapak/başlık ve yayın sonrası veri. Kullanıcı "kanal açmak istiyorum", "niş bul", "bu nişi ölç", "rakibi analiz et", "konu seç", "script yaz", "kurgu stili seç", "stilleri göster", "harita videosu yap", "videoyu kurgula", "bu videonun kurgusunu bana uyarla", "videoyu denetle", "kapak araştır", "neden tutmadı" gibi bir şey istediğinde kullan.
---

# Yüzsüz YouTube Protokolü

Bu skill, ayda onlarca uzun video çıkaran gerçek bir yüzsüz kanal ağının çalışma protokolüdür. Her adımın bir **kapısı** var: kapıdan geçmeyen iş bir sonraki adıma geçmez.

## Nasıl çalışırsın

1. Kullanıcının hangi adımda olduğunu anla. Belirsizse sor: "Kanal mı açıyoruz, yoksa var olan kanala video mu yapıyoruz?"
2. **Niş kullanıcıdan istenmez.** Kullanıcı yalnız dil/pazar söyler (söylemezse sor). Nişi 2. adımdaki keşif akışıyla sen bulur, ölçer ve önerirsin. Kullanıcı kendisi bir niş getirirse onu da aynı akışla ölçersin.
3. İlgili adımın dosyasını `references/` altından oku ve oradaki sırayı uygula.
4. Veri gereken her yerde `scripts/` altındaki betikleri çalıştır. Tahmin yürütme; ölç.
5. Her adımın sonunda kapı kontrolünü kullanıcıya tablo olarak göster: geçti / kaldı / neden.
6. Alınan kararları ve dersleri kanalın **kanal kartına** yaz (`templates/kanal_karti.md`). Sonraki her iş önce bu kartı okur.

## Adımlar

| # | Adım | Dosya | Kapı |
|---|---|---|---|
| 0 | Kurulum (ilk kullanım) | `references/00-kurulum.md` | `scripts/anahtar.py`: YouTube TAMAM; ses adımından önce AI33 TAMAM |
| 1 | Pazar | `references/01-pazar.md` | Hedef ülke ve dil seçildi, TV'nin domine ettiği konu değil |
| 2 | Nişi bul ve ölç | `references/02-nis.md` | Niş Claude tarafından keşif tablosuyla seçildi; medyan, 100K+ ve küçük kanal payı eşiği geçti |
| 3 | Rakibi sök | `references/03-rakip.md` | En az 5 outlier video transkript + kare sayfasıyla analiz edildi |
| 4 | Konu seçimi | `references/04-konu.md` | Puan + 3 kapı (rakip 60 gün, kendi kanca tekrarı, malzeme) |
| 5 | Script | `references/05-script.md` | %70 izlenme çerçevesi, her rakam kaynaklı, kelime sayısı hedefte |
| 6 | Ses | `references/06-ses.md` | Kelime zamanlı ses, telaffuz listesi temiz |
| 7 | Görsel ve kurgu | `references/07-kurgu.md`, stil seçimi `07a-stil.md`, plan `07b-plan.md` | Kullanıcı stili kendi konusuyla görüp seçti, denetim temiz, AI görsel yok, lisans kayıtlı, önizleme onaylı |
| 8 | Denetim | `references/08-denetim.md` | Whisper ↔ script ≥ %95, kare sayfası temiz, ses seviyesi doğru |
| 9 | Kapak ve başlık | `references/09-kapak.md` | Üst %20 / alt %20 kıyası yapıldı, başlık ≠ kapak yazısı |
| 10 | Yayın sonrası veri | `references/10-veri.md` | Kat tablosu güncel, neden-sonuç dürüstçe yazıldı |

## Betikler

**Windows'ta Python:** `python` "was not found" derse ya da 49 koduyla çıkarsa komut Microsoft Store kısayoluna gidiyordur. Sırayla `py -3` ve PowerShell'de `python` dene; çalışanı bütün betiklerde kullan. **Hiçbiri yoksa Python'u sen kur**, kullanıcıya indirme sayfası gösterip bırakma: tek cümleyle ne kuracağını söyle ve `winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements` çalıştır (izin penceresini kullanıcı onaylar). Açık oturum yeni PATH'i görmez; aynı oturumda tam yolu kullan: `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`. Sonra aynı Python ile `-m pip install yt-dlp numpy pillow scipy`. `winget` yoksa python.org/downloads bağlantısını ver ve kurulumda "Add python.exe to PATH" kutusunu işaretlemesini söyle. YouTube anahtarını ayrıca yoklama: betik, anahtar yoksa kendisi söyler. Betik çalışmadıysa ölçüm yapılmış gibi davranma, kullanıcıdan onay iste.

Hepsi Python 3.10+. Veri betikleri yalnız standart kütüphane ister; kurgu betikleri numpy, Pillow, scipy, ffmpeg ve ücretsiz Blender 4.2+ ister. YouTube betikleri `YOUTUBE_API_KEY` ortam değişkenini okur; günlük arama kotası (100 istek) dolunca aramalar yt-dlp ile sürer (`pip install yt-dlp`). Anahtarı asla dosyaya, koda ya da sohbete yazma.

| Betik | Ne yapar |
|---|---|
| `scripts/anahtar.py` | YouTube ve AI33 anahtarları takılı ve çalışıyor mu (anahtarı göstermez) |
| `scripts/nis_kesfet.py --terimler t.txt --dil xx` | Claude'un ürettiği 25–40 aday terimi tarar, nişleri talep + yeni gelen kazanabiliyor mu ölçüsüyle puanlar |
| `scripts/nis_olc.py "<arama>"` | Son 12 ayın uzun videoları: medyan, 100K+ sayısı, en güçlü kanallar |
| `scripts/yeni_kanallar.py "<arama>" ...` | Yakın zamanda açılıp az videoyla yüksek ortalamaya ulaşan kanallar |
| `scripts/kanal_kat.py @kanal` | Kanalın son uzun videoları + "kat" (izlenme ÷ kanal medyanı) |
| `scripts/yorumlar.py <video_id>` | En çok beğenilen yorumlar (soru/eksik konu çıkarmak için) |
| `scripts/kapak_izgara.py @k1 @k2 ...` | Her kanalın üst %20 ve alt %20 kapaklarından iki ızgara |
| `scripts/kare_sayfasi.py video.mp4` | Sahne değişimlerinden tek sayfalık kare ızgarası |
| `scripts/kurgu/stil.py kontrol` | Blender, ffmpeg ve paketler kurulu mu |
| `scripts/kurgu/stil.py galeri` | On bir kurgu stilini örnek filmleriyle tarayıcıda gösterir |
| `scripts/kurgu/stil.py dene plan.json --stiller a,b` | Kullanıcının konusunu seçilen stillerde yan yana çizer |
| `scripts/kurgu/stil.py denetle plan.json --stil a` | Karada giden gemi, kesilen yazı, görünen harita kenarı gibi hataları çizmeden bulur |
| `scripts/kurgu/stil.py film plan.json --stil a [--taslak]` | Filmi çizer; yazı, geçiş ve sesle birlikte kurgular |
| `scripts/stil_sok.py bul "<niş>"` | Nişte en iyi tutan, referans alınabilecek videolar |
| `scripts/stil_sok.py sok <bağlantı>` | Referansın tempo, geçiş, hareket ve renk ölçümü + stil kartı |
| `scripts/stil_sok.py kiyas <klasör> bizim.mp4` | Bizim kurgu referansın temposunu tutuyor mu |
| `scripts/metin_kiyas.py script.txt transkript.txt` | Script ↔ transkript kelime farkı ve benzerlik yüzdesi |

Video indirme için `yt-dlp`, transkript için `faster-whisper` ya da `openai-whisper`, kurgu için `ffmpeg` kullan. Kurulu değilse kullanıcıya tek satırlık kurulum komutunu ver.

## Değişmez kurallar

- **Rakip = kanıt, kalıp değil.** Rakip video yalnızca "bu konu izleniyor" kanıtıdır. Metnini çevirme, kelimelerini değiştirme, bölüm sırasını kopyalama. Araştırma, kanca ve cümleler kanalın kendisinindir. Kendi kanalların arasında da kopya yok.
- **Ölçmeden karar yok.** "Bence tutar" yerine tablo. Bir teori ancak geçmiş videoların tamamında (batanlar dahil) test edilip tutarsa kural olur.
- **AI görsel ve AI video yok.** Gerçek arşiv (serbest lisanslı), kendi 3D sahnen, kodla çizilmiş harita ve grafik. Her görselin kaynağı ve lisansı kayıtlı.
- **Kaynağı olmayan rakam yok.** Doğrulanamayan rakam cümleden çıkar.
- **Her video farklı.** Kanal kimliği (font, renk, düzen) sabit; giriş, ambiyans, açılış sahnesi her videoda değişir. Hepsi aynı şablondan çıkmış görünen kanal seri üretim gibi görünür.
- **Günlük yükleme yok.** Denetimden geçmeyen video takvime girmez.
- **Stil dayatılmaz, seçtirilir.** Kullanıcı en az iki stili kendi konusuyla görmeden film çizilmez. Hiçbiri uymazsa nişte tutan format araştırılır, sökülür ve onun kurgu dili kanala uyarlanır.
- **Önce küçük göster.** Kapak, stil, kurgu: önce tek kare ya da 30–90 sn önizleme, onaydan sonra tam üretim.
- **Sonradan açıklama yok.** Video tutmadıysa önceki tahmini esnetip "zaten şuydu" deme. Kural yanlışsa atılır.
