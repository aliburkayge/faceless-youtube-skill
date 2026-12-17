# 7. Görsel ve kurgu

## Görsel kuralı
- **AI görsel ve AI video yok.** İzleyici "kötü AI görseli" dediği an güven gider; ayrıca şablon görünümü tekrarlayan içerik riskidir.
- Kaynaklar: serbest lisanslı arşiv (Wikimedia Commons, kamu arşivleri), kendi 3D sahnen (Blender + ücretsiz CC modeller), kodla çizilmiş harita, grafik, zaman çizelgesi.
- Haber sitelerinin telifli fotoğrafı ve başkasının videosu kullanılmaz. Her görselin kaynağı, yazarı ve lisansı `kaynaklar.csv`'ye yazılır; gerekiyorsa açıklamaya künye girilir.

## Kodla kurgu
- Claude, Python + ffmpeg ile kurguyu kod olarak yazar: kelime zamanlarına göre hangi saniyede hangi görsel, harita ne zaman açılır, yazı ne zaman çıkar.
- **Önce 30–90 sn önizleme.** Stil, okunabilirlik, geçişler onaylanmadan tam render yok.
- Stil bir kez kurulunca tekrar kullanılır; ama **her videonun girişi ve ambiyansı farklı** (ışık, renk tonu, açılış sahnesi).

## Stil örnekleri (kanala göre biri seçilir)
- **Netflix belgeseli:** bütün görüntüler aynı tona çekilir (S/B + gren), ~3 sn'de kesme, büyük bölüm kartları, tek vurgu rengi.
- **Kâğıt kart:** kâğıt zemin üstünde dergi sayfası gibi kartlar, ~5 sn bekleme, perspektifle savrulan geçiş, zıt yönlü yavaş parallax.
- **Beyaz maket 3D:** her şey beyaz kil, yalnız önemli öğe gerçek renginde; kıyaslarda göz nereye bakacağını bilir.
- **Harita omurgası:** hikâye yer değiştiriyorsa kamera haritanın üstünde uçar, rota çizilir.

## Ses ve yazı
- Ses efekti az ve gerçek kayıt; her yazıya "whoosh" yok.
- Altyazı sade: beyaz, ince gölge, kutu yok.
- Abone hatırlatması küçük ve seyrek.

## Kapı
- [ ] `kaynaklar.csv` tam, AI görsel yok
- [ ] Önizleme onaylandı
- [ ] Giriş/ambiyans önceki videodan farklı
