# 3. Rakibi sök

Sayılar talebi gösterir; videonun içi **neden tuttuğunu** gösterir.

## Sıra (her outlier video için)
1. **İndir:** `yt-dlp -f "bv*[height<=720]+ba/b" -o "rakip/%(id)s.%(ext)s" <url>` (yalnız kişisel analiz için; yeniden yayınlama yok).
2. **Transkript:** faster-whisper ile kelime zamanlı döküm. İlk 30 sn (kanca), bölüm geçişleri, kapanış.
3. **Dakikada kelime (WPM):** kelime ÷ dakika. Script uzunluğunu bu belirler: 130 WPM × 20 dk ≈ 2.600 kelime.
4. **Kare sayfası:** `python scripts/kare_sayfasi.py rakip/<id>.mp4` → tüm görsel akış tek sayfada. Bak: ortalama sahne süresi, arşiv/harita/grafik/yazı oranı, insan yüzü var mı, renk/ışık.
5. **Yorumlar:** `python scripts/yorumlar.py <id> --adet 300` → en çok sorulan sorular, "keşke anlatsaydın" denen konular. Çoğu zaman bir sonraki videonun konusu buradadır.
6. **Rapor:** Claude bunları okuyup kısa bir rapor yazar: vaat, kanca, yapı (dakika dakika), merak döngüleri, görsel dil, eksik bırakılan yer.

## Yan yana kıyas
Kendi videonun kare sayfasını nişin en iyisinin yanına koy. İzlerken göremediğin farkı (karanlık/aydınlık, yazı yoğunluğu, aynı karede bekleme süresi, insan yüzü) bir saniyede görürsün.

## Çizgi
Rapor **neden tuttu** sorusuna cevaptır, kopyalanacak şablon değildir. Rakibin metni, bölüm sırası, cümleleri alınmaz. Rakibin videosu = "bu konu izleniyor" kanıtı.

## Kapı
- [ ] En az 5 outlier video için transkript + kare sayfası + yorum özeti
- [ ] Nişin hedef WPM'i ve ortalama sahne süresi kanal kartında
