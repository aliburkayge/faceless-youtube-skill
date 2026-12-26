# 7. Görsel ve kurgu

## Görsel kuralı
- **AI görsel ve AI video yok.** İzleyici "kötü AI görseli" dediği an güven gider; ayrıca şablon görünümü tekrarlayan içerik riskidir.
- Kaynaklar: serbest lisanslı arşiv (Wikimedia Commons, kamu arşivleri), kendi 3D sahnen (Blender + ücretsiz CC modeller), kodla çizilmiş harita, grafik, zaman çizelgesi.
- Haber sitelerinin telifli fotoğrafı ve başkasının videosu kullanılmaz. Her görselin kaynağı, yazarı ve lisansı `kaynaklar.csv`'ye yazılır; gerekiyorsa açıklamaya künye girilir.

## Lisans kontrolü (indirmeden önce)
| Lisans | Ne yapılır |
|---|---|
| Public domain, CC0 | kullan |
| CC BY | kullan, yazarı açıklamaya yaz |
| CC BY-SA | yazarı yaz, aynı lisansla paylaşma şartını kullanıcıya söyle |
| NC (ticari olmayan) ya da ND | para kazanan kanalda kullanma |
| Lisans yazmıyor | kullanma |

Konuya göre bak: Wikimedia Commons, Library of Congress, NASA, Europeana; bugünün görüntüsü için Pexels. Olayın eski olması görüntüyü serbest yapmaz: film kareleri ve yeni fotoğraflar telifli kalır.

## Kurgu akışı
1. **Stil seçtir:** `07a-stil.md`. Galeriyi göster, kullanıcının konusunu iki ya da üç stilde dene, birini seçtir. Hiçbiri uymazsa nişte tutan formatı bul, sök, uyarla.
2. **Planı yaz:** `07b-plan.md`. Kelime zamanlarına göre hangi saniyede hangi görsel, harita ne zaman açılır, yazı ne zaman çıkar.
3. **Denetle, 30–60 sn önizle, onay al, sonra filmi çiz.** Stil, okunabilirlik ve geçişler onaylanmadan tam render yok.

Stil sabit kalır ama **her videonun girişi ve ambiyansı farklıdır** (ışık, açılış sahnesi, kamera düzeni). Aynı planı yalnız yer adlarını değiştirerek kullanma.

## Göz ne ister
- Sahnenin tek görevi olsun: izleyici ilk bakışta "neresi, kim, ne oluyor" sorusuna cevap bulsun.
- Harita uzun kalıyorsa araya belge, fotoğraf ya da yakın plan gir; aynı görüntü türü 20 saniyeyi geçmesin.
- Kara kara, deniz deniz: renk kıyıya tam oturur, cephe hattı incedir, parlak kırmızı boya gibi durmaz.
- Aynı anda tek fotoğraf, tam ekran.

## Ses ve yazı
- Ses efekti az ve gerçek kayıt; her yazıya "whoosh" yok.
- Altyazı sade: beyaz, ince gölge, kutu yok.
- Abone hatırlatması küçük ve seyrek.

## Kapı
- [ ] `kaynaklar.csv` tam, AI görsel yok
- [ ] Stil kullanıcıya kendi konusuyla gösterilip seçtirildi
- [ ] `stil.py denetle` temiz, çizilen kareler gözle kontrol edildi
- [ ] Önizleme onaylandı
- [ ] Giriş/ambiyans önceki videodan farklı
