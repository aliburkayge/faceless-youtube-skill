# 2. Nişi bul ve ölç

Fikir herkesin aklına gelir. Ölçmeden tek saniye emek verilmez.

## A. Aday bul: yeni patlayan kanallar
`python scripts/yeni_kanallar.py "<terim 1>" "<terim 2>" --gun 30 --dil en`

Ölçüt: son 90 gün içinde açılmış, en az 5 uzun videosu olan ve video başına ortalaması ≥ 3.500 izlenme olan kanallar.
- **Neden yeni kanal?** 10 yıllık kanalın başarısı bir şey söylemez. 3 aylık kanalın 5 videoda bu seviyeye çıkması = talep var ve yeni gelen de yakalayabiliyor.
- **Shorts'u ayır.** Uzun video yapacaksan Shorts izlenmesi bilgi değildir (betik 3 dk altını atar).
- **Patlama skoru** = en çok izlenen video ÷ medyan. Çok yüksekse (≥ 20) tek video piyango çekmiş olabilir; çoğu videosu iyi giden kanal daha güvenilir kanıttır.

Arama terimlerini Claude'a ürettir: "Bu nişin izleyicilerinin YouTube'da arayacağı 15 terimi yaz." Sonra her terimi ara.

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
- [ ] En az 5 yeni/küçük kanal bu nişte kazanıyor
- [ ] Niş tablosu (en az 30 outlier video) kanal kartının `strateji` bölümünde
