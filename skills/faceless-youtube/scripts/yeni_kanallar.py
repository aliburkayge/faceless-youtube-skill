"""Yakın zamanda açılıp az videoyla yüksek ortalamaya ulaşan kanalları bul.
Kullanım: python yeni_kanallar.py "space documentary" "universe explained" --gun 30 --yas 90 --min-ort 3500
Kota: terim başına 100 birim."""
import argparse, datetime as dt, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import _yt

p = argparse.ArgumentParser()
p.add_argument("terimler", nargs="+")
p.add_argument("--gun", type=int, default=30, help="videonun yayın aralığı")
p.add_argument("--yas", type=int, default=90, help="kanal en fazla kaç günlük")
p.add_argument("--min-video", type=int, default=5)
p.add_argument("--max-video", type=int, default=40)
p.add_argument("--min-ort", type=int, default=3500)
p.add_argument("--dil", default=None)
a = p.parse_args()

now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
after = (now - dt.timedelta(days=a.gun)).strftime("%Y-%m-%dT%H:%M:%SZ")
kanal_ids = set()
for t in a.terimler:
    q = dict(part="snippet", q=t, type="video", order="viewCount", publishedAfter=after, maxResults=50)
    if a.dil: q["relevanceLanguage"] = a.dil
    for it in _yt.api("search", **q).get("items", []):
        kanal_ids.add(it["snippet"]["channelId"])

chs = _yt.channels(kanal_ids)
rows = []
for cid, c in chs.items():
    yas = (now - dt.datetime.strptime(c["acilis"], "%Y-%m-%d")).days
    if yas > a.yas or not (a.min_video <= c["video_sayisi"] <= a.max_video):
        continue
    vids = [v for v in _yt.videos(_yt.upload_ids(c["uploads"], limit=a.max_video)) if v["sure_sn"] >= 181]
    if len(vids) < a.min_video:
        continue
    iz = [v["izlenme"] for v in vids]
    ort = sum(iz) / len(iz)
    if ort < a.min_ort:
        continue
    med = _yt.median(iz) or 1
    rows.append({"kanal": c["ad"], "gün": yas, "uzun video": len(vids), "ortalama": f"{int(ort):,}",
                 "medyan": f"{int(med):,}", "patlama": round(max(iz) / med, 1), "abone": f"{c['abone']:,}",
                 "_o": ort, "link": f"https://www.youtube.com/channel/{cid}"})
rows.sort(key=lambda r: -r["_o"])
print(f"\n{len(chs)} kanal tarandı, {len(rows)} kanal ölçütü geçti (≤{a.yas} gün, ≥{a.min_video} uzun video, ort ≥{a.min_ort:,})\n")
_yt.table(rows, ["kanal", "gün", "uzun video", "ortalama", "medyan", "patlama", "abone", "link"])
print("\npatlama = en çok izlenen ÷ medyan. 20+ ise tek video piyango çekmiş olabilir.")
