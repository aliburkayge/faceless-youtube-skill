"""Nişi ölç: son N ayın uzun videolarında medyan, 100K+ sayısı, kanal dağılımı.
Kullanım: python nis_olc.py "<arama terimi>" --ay 12 --dil <dil kodu>
Kota: her sayfa 1 arama isteği (günde 100 istek). Dolarsa yt-dlp ile aranır."""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import _yt

p = argparse.ArgumentParser()
p.add_argument("terim")
p.add_argument("--ay", type=int, default=12)
p.add_argument("--dil", default=None, help="relevanceLanguage, ör. en, de, tr")
p.add_argument("--bolge", default=None, help="regionCode, ör. US, DE")
p.add_argument("--sayfa", type=int, default=2, help="arama sayfası (50 video/sayfa)")
a = p.parse_args()

ids = _yt.ara(a.terim, 30 * a.ay, a.dil, a.bolge, "long", 50 * a.sayfa)

vids = _yt.dilde(_yt.videos(ids), a.dil)
views = [v["izlenme"] for v in vids]
big = [v for v in vids if v["izlenme"] >= 100_000]
print(f'\n"{a.terim}" · son {a.ay} ay · 20 dk+ · {len(vids)} video (izlenmeye göre ilk sonuçlar)\n')
print(f"Medyan izlenme     : {int(_yt.median(views)):,}")
print(f"100K+ video sayısı : {len(big)}")
kanallar = {}
for v in big:
    kanallar.setdefault(v["kanal"], []).append(v["izlenme"])
print(f"100K+ videoların kanal sayısı: {len(kanallar)}\n")
rows = sorted(({"kanal": k, "100K+ video": len(x), "toplam": f"{sum(x):,}"} for k, x in kanallar.items()),
              key=lambda r: -r["100K+ video"])
_yt.table(rows[:20], ["kanal", "100K+ video", "toplam"])
print("\nNot: hangi kanalların TV/büyük medya olduğunu listeye bakarak işaretle. Çoğunluk TV ise niş tek kişilik kanal için zor.")
print("Not: arama sonuçları izlenmeye göre sıralı ilk sonuçlardır; medyan nişin tepesini gösterir, kıyas için aynı yöntemi her nişte kullan.")
