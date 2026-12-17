"""Videonun sahne değişimlerinden tek sayfalık kare ızgarası.
Kullanım: python kare_sayfasi.py video.mp4 [--esik 0.3] [--sutun 8] [--cikti kare_sayfasi.jpg]
Gerekli: ffmpeg (PATH'te), pip install pillow"""
import argparse, glob, os, re, subprocess, tempfile
from PIL import Image, ImageDraw

p = argparse.ArgumentParser()
p.add_argument("video")
p.add_argument("--esik", type=float, default=0.3, help="sahne değişim hassasiyeti (düşük = daha çok kare)")
p.add_argument("--sutun", type=int, default=8)
p.add_argument("--max", type=int, default=240)
p.add_argument("--aralik", type=float, default=10, help="az kesimli videoda örnekleme aralığı (sn)")
p.add_argument("--cikti", default=None)
a = p.parse_args()
out = a.cikti or os.path.splitext(a.video)[0] + "_kare_sayfasi.jpg"

with tempfile.TemporaryDirectory() as d:
    cmd = ["ffmpeg", "-hide_banner", "-i", a.video, "-vf",
           f"select='eq(n,0)+gt(scene,{a.esik})',showinfo,scale=320:-2", "-vsync", "vfr",
           os.path.join(d, "k_%04d.jpg")]
    log = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", log)]
    files = sorted(glob.glob(os.path.join(d, "k_*.jpg")))[:a.max]
    if len(files) < 12:  # az kesimli video (konuşan kafa vb.): sabit aralıkla örnekle
        for f in files: os.remove(f)
        cmd[5] = f"fps=1/{a.aralik},showinfo,scale=320:-2"
        log = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", log)]
        files = sorted(glob.glob(os.path.join(d, "k_*.jpg")))[:a.max]
        print(f"Az sahne değişimi bulundu; her {a.aralik} sn'de bir kare alındı.")
    if not files:
        raise SystemExit("Kare çıkarılamadı; ffmpeg kurulu mu, video yolu doğru mu?")
    w, h = Image.open(files[0]).size
    rows = (len(files) + a.sutun - 1) // a.sutun
    sheet = Image.new("RGB", (a.sutun * w, rows * h), "black")
    dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        x, y = (i % a.sutun) * w, (i // a.sutun) * h
        sheet.paste(Image.open(f), (x, y))
        t = times[i] if i < len(times) else 0
        dr.rectangle([x, y, x + 58, y + 16], fill="black")
        dr.text((x + 3, y + 2), f"{int(t // 60)}:{int(t % 60):02d}", fill="white")
    sheet.save(out, quality=88)
gaps = [b - a_ for a_, b in zip(times, times[1:])]
if gaps:
    print(f"{len(files)} sahne · ortalama sahne {sum(gaps) / len(gaps):.1f} sn · en uzun {max(gaps):.1f} sn")
print("yazıldı:", out)
