"""Hazır stillerden hiçbiri uymadığında: nişte en iyi tutan videoyu bulur, kurgusunu ölçer, stil kartı çıkarır.

  python stil_sok.py bul "osmanlı tarihi" "savaş belgeseli" --dil tr     en iyi tutan referans adayları
  python stil_sok.py sok <video dosyası ya da YouTube bağlantısı>          ölçüm + kare sayfaları + stil kartı taslağı
  python stil_sok.py kiyas <referans klasörü> bizim.mp4                    bizim kurgu referansın temposunu tutuyor mu

Gerekli: ffmpeg, pip install numpy pillow; bağlantı için yt-dlp; "bul" için YOUTUBE_API_KEY."""
import argparse, datetime, json, os, re, shutil, statistics, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W, H, FPS = 320, 180, 12


def bul(terimler, dil, ay, son):
    """Aday = kendi kanalının medyanını katlayan uzun video. Dev kanalın normal videosu kanıt sayılmaz."""
    import _yt
    basla = (datetime.date.today() - datetime.timedelta(days=30 * ay)).isoformat() + "T00:00:00Z"
    ids = []
    for t in terimler:
        try:
            for sure in ("medium", "long"):
                r = _yt.api("search", part="id", q=t, type="video", order="viewCount", publishedAfter=basla, relevanceLanguage=dil, videoDuration=sure, maxResults=25)
                ids += [i["id"]["videoId"] for i in r.get("items", [])]
        except SystemExit as e:                                  # arama kotası günde 100 istek: bitince yt-dlp araması
            if "ota" not in str(e) or not shutil.which("yt-dlp"):
                raise
            print("not: API arama kotası dolu, yt-dlp araması kullanıldı")
            ids += subprocess.run(["yt-dlp", "--flat-playlist", "--print", "id", f"ytsearch60:{t}"], capture_output=True, text=True).stdout.split()
    V = [v for v in _yt.videos(dict.fromkeys(ids)) if v["sure_sn"] >= 240 and v["tarih"] >= basla[:10]]
    V.sort(key=lambda v: -v["izlenme"])
    en_iyi = {}
    for v in V:                                                  # kanal başına en çok iki aday
        en_iyi.setdefault(v["kanal_id"], []).append(v)
    K = list(en_iyi)[:20]
    C = _yt.channels(K)
    R = []
    for k in K:
        vids = [v for v in _yt.videos(_yt.upload_ids(C[k]["uploads"], 50)) if v["sure_sn"] >= 181]
        if len(vids) < 4:
            continue
        med = _yt.median([v["izlenme"] for v in vids]) or 1
        for v in en_iyi[k][:2]:
            kat = v["izlenme"] / med
            R.append({**v, "kat": round(kat, 1), "medyan": int(med), "abone": C[k]["abone"], "puan": min(kat, 12) * (v["izlenme"] ** .35) / (1 + C[k]["abone"] / 2e6)})
    R.sort(key=lambda v: -v["puan"])
    _yt.table([{"kat": v["kat"], "izlenme": f"{v['izlenme']:,}", "kanal medyanı": f"{v['medyan']:,}", "abone": f"{v['abone']:,}", "dk": v["sure_sn"] // 60, "kanal": v["kanal"][:24], "baslik": v["baslik"][:52], "bağlantı": "youtu.be/" + v["id"]} for v in R[:son]],
              ["kat", "izlenme", "kanal medyanı", "abone", "dk", "kanal", "baslik", "bağlantı"])
    print("\nİlk üç adayı aç ve yalnız YÜZSÜZ olanları al. Aynı kurgu dili en az iki videoda tutmuşsa format kanıtlıdır; tek videoda tutmuşsa konu tutmuş olabilir.")


def indir(u, klasor, dk):
    if not shutil.which("yt-dlp"):
        raise SystemExit("yt-dlp yok: pip install yt-dlp")
    os.makedirs(klasor, exist_ok=True)
    c = os.path.join(klasor, "video.mp4")
    if not os.path.exists(c):
        ek = ["--js-runtimes", "node"] if shutil.which("node") and not shutil.which("deno") else []
        k = ["yt-dlp", "-q", "--no-warnings", "--no-playlist", *ek, "-f", "bv*[height<=480][ext=mp4]+ba[ext=m4a]/b[height<=480]/b", "--merge-output-format", "mp4", "-o", c]
        # videonun tamamı parça parça çok daha hızlı iner; yalnız başını kesmek YouTube'da sık sık düşüyor
        if subprocess.run([*k, "-N", "4", "--http-chunk-size", "8M", "--", u]).returncode:
            subprocess.run([*k, "--download-sections", f"*0-{dk * 60}", "--", u], check=True)
    return c


def olc(yol, dk):
    """Kesme, geçiş, hareket ve renk ölçümü. Döner: (ölçüm sözlüğü, sahne listesi)"""
    import numpy as np
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-t", str(dk * 60), "-i", yol, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    fark, isik, doy, kucuk, orn, egim = [], [], [], [], [], []
    once = None
    while True:
        d = p.stdout.read(W * H * 3)
        if len(d) < W * H * 3:
            break
        k = np.frombuffer(d, np.uint8).reshape(H, W, 3)
        q = k.reshape(H // 10, 10, W // 10, 10, 3).mean((1, 3)).astype(np.float32)
        g = k[::2, ::2].astype(np.float32)
        fark.append(0 if once is None else float(np.abs(g - once).mean()))
        once = g
        egim.append(float(np.abs(np.diff(g, axis=1)).mean() + np.abs(np.diff(g, axis=0)).mean()) / 2 + .4)
        kucuk.append(q)
        isik.append(float(g.mean()))
        doy.append(float((g.max(2) - g.min(2)).mean()))
        if len(fark) % (FPS * 2) == 1:
            orn.append(k[::9, ::9].reshape(-1, 3))
    n = len(fark)
    if n < FPS * 5:
        raise SystemExit("video okunamadı ya da 5 saniyeden kısa")
    F, Q = np.array(fark), np.array(kucuk)
    KAY = F / np.array(egim)                                     # fark ÷ görüntü ayrıntısı: karede kaç piksel kayıyor
    kes, geri = [], 0
    for i in range(1, n):
        kom = np.r_[F[max(1, i - 5):i], F[i + 1:i + 6]]
        t = float(np.median(kom)) if len(kom) else 0
        if F[i] > 11 and F[i] > 3.2 * t + 4 and i - geri >= 4 and float(np.abs(Q[i] - Q[i - 1]).mean()) > 8:
            kes.append(i)
            geri = i
    yum, m = [], round(FPS * .8)                                 # yumuşak geçiş: 0,8 sn içinde sahne tümden değişir ama kesme yok
    i = m
    while i < n - 1:
        if float(np.abs(Q[i] - Q[i - m]).mean()) > 30 and not any(i - m <= c <= i + 2 for c in kes):
            a = i - m + int(np.argmax(F[i - m + 1:i + 1])) + 1
            yum.append(a)
            i += m
        i += 2
    G = []                                                       # art arda gelenler geçiş değil, hızlı kamera
    for y in yum:
        if G and y - G[-1][-1] <= 2 * m:
            G[-1].append(y)
        else:
            G.append([y])
    yum = [g[0] for g in G if len(g) == 1]
    S = [0] + sorted(kes + yum) + [n]
    sah = [(a, b) for a, b in zip(S, S[1:]) if b - a >= 3]
    sure = [(b - a) / FPS for a, b in sah]
    har = []
    for a, b in sah:
        o = float(np.median(KAY[a + 2:b - 1])) if b - a > 5 else float(KAY[a:b].mean())
        har.append("durağan" if o < .06 else "yavaş kamera" if o < 1.2 else "hareketli")
    P = np.concatenate(orn).astype(np.float32)
    rng = np.random.default_rng(1)
    P = P[rng.choice(len(P), min(20000, len(P)), replace=False)]
    M = P[rng.choice(len(P), 6, replace=False)]
    for _ in range(14):                                          # baskın altı renk
        e = ((P[:, None] - M[None]) ** 2).sum(2).argmin(1)
        M = np.array([P[e == j].mean(0) if (e == j).any() else M[j] for j in range(6)])
    say = np.bincount(e, minlength=6) / len(e)
    pal = [("#%02x%02x%02x" % tuple(int(v) for v in M[j]), round(100 * say[j])) for j in np.argsort(-say)]
    top = n / FPS
    bol = lambda a, b: round(sum(1 for x, _ in sah if a <= x / FPS < b) / (min(b, top) - a) * 60, 1) if top > a + 5 else None
    yuz = lambda t: round(100 * sum(s for s, h in zip(sure, har) if h == t) / sum(sure))
    return {"olculen_dk": round(top / 60, 1), "sahne": len(sah), "sahne_dk": round(len(sah) / top * 60, 1),
            "ilk30_sahne_dk": bol(0, 30), "ilk2dk_sahne_dk": bol(0, 120), "sonrasi_sahne_dk": bol(120, 1e9),
            "sahne_medyan_sn": round(statistics.median(sure), 1), "sahne_en_uzun_sn": round(max(sure), 1),
            "kisa_sahne_yuzde": round(100 * sum(1 for s in sure if s < 2) / len(sure)),
            "yumusak_gecis_yuzde": round(100 * len(yum) / max(1, len(yum) + len(kes))),
            "duragan_yuzde": yuz("durağan"), "yavas_kamera_yuzde": yuz("yavaş kamera"), "hareketli_yuzde": yuz("hareketli"),
            "parlaklik": round(float(np.mean(isik)) / 2.55), "doygunluk": round(float(np.mean(doy)) / 2.55),
            "siyah_beyaz_yuzde": round(100 * float(np.mean(np.array(doy) < 9))), "palet": pal}, [(a / FPS, b / FPS, h) for (a, b), h in zip(sah, har)]


def sayfa(yol, anlar, cikti, sutun=5, g=384):
    from concurrent.futures import ThreadPoolExecutor
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont
    yz = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kurgu", "yazitipi", "Geist-SemiBold.ttf"), 15)
    y = g * 9 // 16

    def al(t):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", yol, "-frames:v", "1", "-vf", f"scale={g}:{y}:force_original_aspect_ratio=decrease,pad={g}:{y}:-1:-1", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout
        return Image.open(BytesIO(r)).convert("RGB") if r else Image.new("RGB", (g, y))

    with ThreadPoolExecutor(6) as h:
        K = list(h.map(al, [a[0] for a in anlar]))
    s = Image.new("RGB", (sutun * g, -(-len(K) // sutun) * (y + 22)), (16, 16, 18))
    d = ImageDraw.Draw(s)
    for i, (k, (t, e)) in enumerate(zip(K, anlar)):
        a, b = i % sutun * g, i // sutun * (y + 22)
        s.paste(k, (a, b + 22))
        d.text((a + 6, b + 2), f"{int(t // 60)}:{t % 60:04.1f}  {e}", font=yz, fill=(255, 220, 140))
    s.save(cikti, quality=88)


KART = """# Stil kartı: {ad}

> Bu kart referans videonun **kurgu dilini** anlatır. Görselleri, metni, logosu, rengi ve fontu alınmaz; onlar kanalın kendisinindir.

Referans: {kaynak}
Neden bu video: <kat, izlenme, aynı kurgu dili başka hangi videoda tuttu>

## Ölçülen tempo (ilk {olculen_dk} dk)
| Ölçü | Referans | Bizim hedef |
|---|---|---|
| Dakikada sahne | {sahne_dk} | |
| İlk 30 sn, dakikada sahne | {ilk30_sahne_dk} | |
| 2. dakikadan sonra | {sonrasi_sahne_dk} | |
| Ortanca sahne süresi | {sahne_medyan_sn} sn | |
| En uzun sahne | {sahne_en_uzun_sn} sn | |
| 2 sn'den kısa sahne | %{kisa_sahne_yuzde} | |
| Yumuşak geçiş (erime, savrulma) | %{yumusak_gecis_yuzde} | |
| Durağan / yavaş kamera / hareketli | %{duragan_yuzde} / %{yavas_kamera_yuzde} / %{hareketli_yuzde} | |
| Parlaklık / doygunluk (0-100) | {parlaklik} / {doygunluk} | |
| Siyah beyaz | %{siyah_beyaz_yuzde} | |
| Baskın renkler | {pal} | kanalın kendi paleti |

## Sahne türleri (kare sayfasından say)
| Tür | Pay | Ne zaman giriyor | Bizde karşılığı |
|---|---|---|---|
| | | | harita / masa / tablo / foto / video / ozel / blender |

## İlk 30 saniye
- Hangi görüntüyle açılıyor:
- Hangi saniyede ne değişiyor:
- Soru ya da vaat ekranda nasıl duruyor:

## Yazı
- Nerede, ne kadar, ne kadar süre:
- Nasıl giriyor:

## Geçiş ve hareket mantığı
- Hangi durumda kesme, hangi durumda geçiş:
- Kamera ne zaman duruyor, ne zaman yürüyor:

## Alınanlar
1.

## Alınmayanlar (kopya sayılır)
- Görseller, metin, bölüm sırası, logo, font, renk paleti

## Plana çevirme
- Taban stil:
- "ton":
- Yazılacak özel sahneler:
"""


def sok(kaynak, dk, klasor):
    v = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", kaynak)
    if not os.path.exists(kaynak) and not v:
        raise SystemExit(f"dosya yok, YouTube bağlantısı da değil: {kaynak}")
    ad = v.group(1) if v and not os.path.exists(kaynak) else os.path.splitext(os.path.basename(kaynak))[0]
    klasor = klasor or os.path.join("rakip", "stil_" + ad)
    os.makedirs(klasor, exist_ok=True)
    yol = kaynak if os.path.exists(kaynak) else indir("https://www.youtube.com/watch?v=" + ad, klasor, dk)
    o, S = olc(yol, dk)
    json.dump({**o, "sahneler": S}, open(os.path.join(klasor, "olcum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    son = o["olculen_dk"] * 60
    sayfa(yol, [(t + .3, "") for t in range(0, int(min(30, son)))], os.path.join(klasor, "acilis_30sn.jpg"), 6, 320)
    A = []
    for a, b, h in S:                                            # uzun sahne tek kareyle anlatılmaz: içinden 6 saniyede bir kare
        n = max(1, round((b - a) / 6))
        A += [(a + (b - a) * (i + .5) / n, f"{b - a:.1f} sn, {h}" + (f" ({i + 1}/{n})" if n > 1 else "")) for i in range(n)]
    ilk = [a for a in A if a[0] < 120][:40]
    kalan = [a for a in A if a[0] >= 120]
    kalan = kalan[::max(1, -(-len(kalan) // 40))]
    if ilk:
        sayfa(yol, ilk, os.path.join(klasor, "sahneler_ilk2dk.jpg"))
    if kalan:
        sayfa(yol, kalan, os.path.join(klasor, "sahneler_sonrasi.jpg"))
    kart = os.path.join(klasor, "stil_karti.md")
    if not os.path.exists(kart):
        open(kart, "w", encoding="utf-8").write(KART.format(ad=ad, kaynak=kaynak, pal=", ".join(f"{r} %{y}" for r, y in o["palet"]), **{k: x for k, x in o.items() if k != "palet"}))
    print(json.dumps({k: x for k, x in o.items()}, ensure_ascii=False, indent=1))
    print("klasör:", klasor, "\nSıradaki: üç kare sayfasını aç ve bak, stil_karti.md'deki boşlukları gördüğünle doldur.")


def kiyas(ref, bizim, dk):
    r = json.load(open(os.path.join(ref, "olcum.json") if os.path.isdir(ref) else ref, encoding="utf-8"))
    b, _ = olc(bizim, dk)
    kotu = 0
    print(f"{'ölçü':26}{'referans':>10}{'bizim':>10}")
    for k, pay, az in (("sahne_dk", .35, 2), ("ilk30_sahne_dk", .4, 4), ("sahne_medyan_sn", .4, 1), ("sahne_en_uzun_sn", .8, 6), ("kisa_sahne_yuzde", 0, 15), ("yumusak_gecis_yuzde", 0, 25), ("duragan_yuzde", 0, 20), ("hareketli_yuzde", 0, 30)):
        x, y = r.get(k), b.get(k)
        if x is None or y is None:
            continue
        ok = abs(x - y) <= max(az, pay * x)
        kotu += not ok
        print(f"{k:26}{x:>10}{y:>10}   {'tamam' if ok else 'SAPIYOR'}")
    print("\ntempo referansla uyumlu" if not kotu else f"\n{kotu} ölçü sapıyor: sahne sürelerini ve geçişleri plana göre düzelt. Bilerek farklıysa stil kartına nedenini yaz.")
    return kotu


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("is_", choices=["bul", "sok", "kiyas"])
    p.add_argument("arg", nargs="+")
    p.add_argument("--dil", default="tr")
    p.add_argument("--ay", type=int, default=12)
    p.add_argument("--son", type=int, default=15)
    p.add_argument("--dk", type=int, default=8, help="ölçülecek ilk dakika sayısı")
    p.add_argument("--klasor")
    a = p.parse_args()
    if a.is_ == "bul":
        bul(a.arg, a.dil, a.ay, a.son)
    elif a.is_ == "sok":
        sok(a.arg[0], a.dk, a.klasor)
    else:
        if len(a.arg) < 2:
            p.error("kiyas <referans klasörü> bizim.mp4")
        sys.exit(1 if kiyas(a.arg[0], a.arg[1], a.dk) else 0)
