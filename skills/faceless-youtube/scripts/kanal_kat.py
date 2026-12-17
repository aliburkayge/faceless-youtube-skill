"""Kanalın son uzun videoları + kat (izlenme ÷ kanal medyanı).
Kullanım: python kanal_kat.py @kanal --son 40 [--csv cikti.csv]
Kota: çok düşük (arama yok)."""
import argparse, csv, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import _yt

p = argparse.ArgumentParser()
p.add_argument("kanal")
p.add_argument("--son", type=int, default=40)
p.add_argument("--csv")
a = p.parse_args()

ch, vids = _yt.long_videos(_yt.resolve_channel(a.kanal), son=a.son)
med = _yt.median([v["izlenme"] for v in vids]) or 1
for v in vids:
    v["kat"] = round(v["izlenme"] / med, 2)
    v["dk"] = round(v["sure_sn"] / 60, 1)
vids.sort(key=lambda v: -v["kat"])
print(f"\n{ch['ad']} · son {len(vids)} uzun video · medyan {int(med):,}\n")
_yt.table([{**v, "izlenme": f"{v['izlenme']:,}", "baslik": v["baslik"][:70]} for v in vids],
          ["kat", "izlenme", "dk", "tarih", "baslik"])
print(f"\n2 katı geçen: {sum(v['kat'] >= 2 for v in vids)} video. Ortak noktalarını (konu, başlık kalıbı, süre, kapak) karşılaştır.")
if a.csv:
    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kat", "izlenme", "dk", "tarih", "baslik", "id"], extrasaction="ignore")
        w.writeheader(); w.writerows(vids)
