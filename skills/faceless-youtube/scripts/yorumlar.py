"""Bir videonun en alakalı yorumları (soru ve eksik konu çıkarmak için).
Kullanım: python yorumlar.py <video_id veya url> --adet 300 > yorumlar.txt"""
import argparse, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import _yt

p = argparse.ArgumentParser()
p.add_argument("video")
p.add_argument("--adet", type=int, default=300)
a = p.parse_args()
m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", a.video)
vid = m.group(1) if m else a.video

out, token = [], None
while len(out) < a.adet:
    q = dict(part="snippet", videoId=vid, order="relevance", maxResults=100, textFormat="plainText")
    if token: q["pageToken"] = token
    r = _yt.api("commentThreads", **q)
    for it in r.get("items", []):
        s = it["snippet"]["topLevelComment"]["snippet"]
        out.append((int(s.get("likeCount", 0)), s["textDisplay"].replace("\n", " ")))
    token = r.get("nextPageToken")
    if not token: break
out.sort(key=lambda x: -x[0])
for likes, text in out[:a.adet]:
    print(f"[{likes}] {text}")
print(f"\n# {len(out[:a.adet])} yorum. Claude'a: 'En çok sorulan soruları ve keşke anlatsaydın denen konuları grupla.'", file=sys.stderr)
