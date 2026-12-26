# 2. Nişi bul ve ölç

Fikir herkesin aklına gelir. Ölçmeden tek saniye emek verilmez.

## A. Nişi Claude bulur (kullanıcı niş vermez)
Kullanıcıdan yalnız **dil/pazar** alınır (1. adım). Nişi Claude araştırır:

1. **Aday terim üret.** Hedef dilde, yüzsüz uzun videoya uygun 25–40 arama terimi yaz ve her birine bir niş adı ver. Kategorileri geniş tara: tarih, savaş/askeri, suç ve gizem, uzay/bilim, mühendislik/nasıl çalışır, araçlar (otomobil, tren, uçak, gemi), doğa/hayvan, coğrafya/ülkeler, iş/para hikâyeleri, kayıp yerler/şehirler, biyografi, felaketler. Terimleri izleyicinin gerçekten arayacağı dille yaz (o dilin kendi kelimeleri, çeviri kokmasın). Dosyaya `niş | terim` biçiminde yaz.
2. **Tara:** `python scripts/nis_kesfet.py --terimler terimler.txt --dil <dil> --bolge <ülke> --gun 90`
   Her terim için: son 90 günün 20 dk+ videolarında medyan, 100K+ sayısı, **küçük kanal payı** (100K+ videoların kaçı 100 binden az aboneli kanallarda) ve **yeni kanal** sayısı (≤ 180 gün, 5+ uzun video, ortalama ≥ 3.500). Niş bazında puanlanır.
3. **Temizle.** Sonuç listesindeki yeni kanalların dili gerçekten hedef dil mi kontrol et (arama dil filtresi gevşektir). Yüzlü (sunuculu) kanalları ve Shorts kanallarını ayıkla.
4. **İlk 3 nişi derinleştir:** her biri için `nis_olc.py` (12 ay) + birkaç yeni kanalın `kanal_kat.py`'si. TV/büyük medya payına bak.
5. **Öner.** Kullanıcıya 3 nişi tabloyla sun ve birini açıkça öner: neden (talep, yeni gelen kazanıyor mu, TV payı, malzeme bolluğu, RPM), risk, örnek yeni kanallar. Kullanıcı onaylarsa kanal kartına yaz.

Notlar:
- **Neden yeni kanal?** 10 yıllık kanalın başarısı bir şey söylemez. 3 aylık kanalın 5 videoda bu seviyeye çıkması = talep var ve yeni gelen de yakalayabiliyor.
- **Shorts'u ayır.** Uzun video yapacaksan Shorts izlenmesi bilgi değildir (betikler 3 dk altını atar).
- **Patlama skoru** = en çok izlenen video ÷ medyan (`yeni_kanallar.py`). Çok yüksekse (≥ 20) tek video piyango çekmiş olabilir; çoğu videosu iyi giden kanal daha güvenilir kanıttır.
- Kota: terim başına 1 arama; YouTube günde 100 arama verir. Dolarsa betik aramayı yt-dlp ile sürdürür, kullanıcıya bekle deme. yt-dlp yoksa `pip install yt-dlp` iste. Kullanıcı belirli bir niş getirirse yalnız o nişin terimleriyle aynı akışı uygula.

## B. Nişi ölç
`python scripts/nis_olc.py "<ana terim>" --ay 12`

Üç ölçü:
1. **Medyan izlenme** (ortalama değil: tek 10M'lik video ortalamayı bozar).
2. **100K+ video sayısı**: 1 tane şans, 20–30+ tane talep.
3. **Bağımsız kanal payı**: 100K+ videoların kaçı TV/büyük medya kanalında? Çoğunluk TV ise geri çekil.

Örnek karar: iki nişin son 12 ay medyanı 40 bin ve 36 bin çıktı, ikisinde de bağımsız kanallar kazanıyordu → açıldı. Medyanı yüksek ama 100K+ videoların çoğu TV'de olan bir niş → elendi.

## C. Derin tarama
Bir dalı sonuna kadar takip et: terim → outlier video → o videonun kanalı → kanalın diğer outlier'ları (`kanal_kat.py`) → önerilen videolar. Dal bitince sıradaki terime geç. Hepsini tek bir tabloya yaz (`kanal, video, izlenme, kat, süre, konu`). Amaç tek rakip değil, nişin haritası.

## Kapı
- [ ] Medyan, 100K+ sayısı ve bağımsız pay tabloda
- [ ] Niş keşif tablosu (en az 25 terim) yapıldı, seçilen niş gerekçeli
- [ ] En az 5 yeni/küçük kanal bu nişte kazanıyor
- [ ] Niş tablosu (en az 30 outlier video) kanal kartının `strateji` bölümünde
