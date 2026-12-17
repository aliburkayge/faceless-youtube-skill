"""Her kanalın en çok izlenen %20 ve en az izlenen %20 kapaklarından iki ızgara.
Kullanım: python kapak_izgara.py @k1 @k2 @k3 --son 40 --cikti kapaklar
Gerekli: pip install pillow"""
import argparse, io, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import _yt
from PIL import Image, ImageDraw

p = argparse.ArgumentParser()
p.add_argument("kanallar", nargs="+")
p.add_argument("--son", type=int, default=40)
p.add_argument("--cikti", default="kapaklar")
a = p.parse_args()
os.makedirs(a.cikti, exist_ok=True)

ust, alt = [], []
for k in a.kanallar:
    ch, vids = _yt.long_videos(_yt.resolve_channel(k), son=a.son)
    vids.sort(key=lambda v: -v["izlenme"])
    n = max(1, len(vids) // 5)
    ust += vids[:n]; alt += vids[-n:]
    print(f"{ch['ad']}: {len(vids)} video, üst/alt {n}'er kapak")


def grid(vs, path, etiket):
    W, H, cols = 320, 180, 6
    rows = (len(vs) + cols - 1) // cols
    img = Image.new("RGB", (cols * W, rows * H + 40), "white")
    ImageDraw.Draw(img).text((10, 12), etiket, fill="black")
    for i, v in enumerate(vs):
        try:
            req = urllib.request.Request(v["kapak"], headers={"User-Agent": "Mozilla/5.0"})
            t = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("RGB")
            t = t.resize((W, int(t.height * W / t.width))).crop((0, 0, W, H))
            img.paste(t, ((i % cols) * W, 40 + (i // cols) * H))
        except Exception as e:
            print("kapak alınamadı:", v["id"], e)
    img.save(path, quality=90)
    print("yazıldı:", path)


grid(ust, os.path.join(a.cikti, "ust_20.jpg"), "EN COK IZLENEN %20")
grid(alt, os.path.join(a.cikti, "alt_20.jpg"), "EN AZ IZLENEN %20")
print("\nClaude'a iki görseli göster: 'Tutanlarda olup batanlarda olmayan ne? Foto/yüz/rakam/renk/yazı uzunluğu.'")
