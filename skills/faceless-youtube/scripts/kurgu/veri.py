"""Harita verisi: herhangi bir yer için yükseklik, kıyı, göl ve sınır indirir; seçilen stilin dokusunu çizer.
Doğrudan çalıştırılmaz, stil.py kullanır. Gerekli: pip install numpy pillow scipy"""
import difflib, io, json, math, os, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

Image.MAX_IMAGE_PIXELS = None
EN = 12.0                 # iç haritanın sahnedeki genişliği (birim)
BOY = EN * 9 / 16
CEVRE = 2.0               # doku iç haritanın kaç katını kaplar (kamera eğilince kenar görünmesin)
ONBELLEK = os.path.join(os.path.expanduser("~"), ".cache", "faceless-youtube", "harita")
BASLIK = {"User-Agent": "faceless-youtube-skill/2.0"}
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
TARIHI = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/"
YILLAR = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1279, 1300, 1400, 1492, 1500, 1530, 1600,
          1650, 1700, 1715, 1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000, 2010]


def indir(url, ad):
    yol = os.path.join(ONBELLEK, ad)
    if not os.path.exists(yol):
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        for deneme in range(4):
            try:
                veri = urllib.request.urlopen(urllib.request.Request(url, headers=BASLIK), timeout=60).read()
                break
            except Exception as e:
                if deneme == 3:
                    raise SystemExit(f"İndirilemedi: {url}\n{e}")
                time.sleep(1 + deneme * 2)
        gecici = f"{yol}.{os.getpid()}.{time.time_ns()}"
        with open(gecici, "wb") as f:
            f.write(veri)
        os.replace(gecici, yol)
    return yol


def yer_bul(ad):
    """OpenStreetMap'te yer arar: [(ad, enlem, boylam)]"""
    u = "https://nominatim.openstreetmap.org/search?format=json&limit=4&accept-language=tr&q=" + urllib.parse.quote(ad)
    r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=BASLIK), timeout=30).read())
    return [(x["display_name"], round(float(x["lat"]), 4), round(float(x["lon"]), 4)) for x in r]


def merk(enlem, boylam):
    e = math.radians(max(-84.0, min(84.0, enlem)))
    return (boylam + 180) / 360, (1 - math.asinh(math.tan(e)) / math.pi) / 2


class Cerceve:
    """Coğrafi kutuyu 16:9'a tamamlar; enlem/boylamı sahne koordinatına çevirir."""

    def __init__(s, kutu):
        bati, guney, dogu, kuzey = kutu
        if not (bati < dogu and guney < kuzey):
            raise SystemExit("kutu sırası [batı, güney, doğu, kuzey] olmalı")
        x0, y0 = merk(kuzey, bati)
        x1, y1 = merk(guney, dogu)
        w = max(x1 - x0, (y1 - y0) * 16 / 9)
        s.cx, s.cy, s.w = (x0 + x1) / 2, (y0 + y1) / 2, w
        s.enlem = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * s.cy))))
        s.km = w * 40075 * math.cos(math.radians(s.enlem))      # iç haritanın genişliği, km
        s.derece = w * 360

    def xy(s, enlem, boylam):
        x, y = merk(enlem, boylam)
        return (x - s.cx) / s.w * EN, (s.cy - y) / s.w * EN


def karolar(c, W, H):
    """Yükseklik (metre), doku çözünürlüğünde."""
    w = c.w * CEVRE
    z = int(min(13, max(2, math.ceil(math.log2(W / 2 / (w * 256))))))
    while True:
        n = 2 ** z
        x0, x1 = (c.cx - w / 2) * n, (c.cx + w / 2) * n
        y0, y1 = (c.cy - w * 9 / 32) * n, (c.cy + w * 9 / 32) * n
        a, b, d, e = math.floor(x0) - 1, math.floor(x1) + 1, max(0, math.floor(y0) - 1), min(n - 1, math.floor(y1) + 1)
        if (b - a + 1) * (e - d + 1) <= 420 or z == 2:
            break
        z -= 1
    M = np.zeros(((e - d + 1) * 256, (b - a + 1) * 256), np.float32)

    def al(q):
        x, y = q
        yol = indir(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x % n}/{y}.png", f"dem/{z}_{x % n}_{y}.png")
        r = np.asarray(Image.open(yol).convert("RGB")).astype(np.float32)
        M[(y - d) * 256:(y - d + 1) * 256, (x - a) * 256:(x - a + 1) * 256] = r[..., 0] * 256 + r[..., 1] + r[..., 2] / 256 - 32768

    with ThreadPoolExecutor(12) as p:
        list(p.map(al, [(x, y) for x in range(a, b + 1) for y in range(d, e + 1)]))
    px = ((x0 + (np.arange(W) + .5) / W * (x1 - x0)) - a) * 256 - .5
    py = ((y0 + (np.arange(H) + .5) / H * (y1 - y0)) - d) * 256 - .5
    return ornekle(M, py, px)


def ornekle(M, py, px):
    """Ayrılabilir doğrusal örnekleme (hızlı, az bellek)."""
    py, px = np.clip(py, 0, M.shape[0] - 1.001), np.clip(px, 0, M.shape[1] - 1.001)
    i, j = py.astype(int), px.astype(int)
    f, g = (py - i).astype(np.float32)[:, None], (px - j).astype(np.float32)[None]
    A = M[:, j] * (1 - g) + M[:, j + 1] * g
    return A[i] * (1 - f) + A[i + 1] * f


def buyut(a, W, H):
    h, w = a.shape
    return ornekle(a, (np.arange(H) + .5) / H * h - .5, (np.arange(W) + .5) / W * w - .5)


def cokgenler(g):
    return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []


def maske(c, dosya, W, H):
    """GeoJSON alanlarını doku boyunda boyar."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    k = W / (EN * CEVRE)
    for f in json.load(open(dosya, encoding="utf-8"))["features"]:
        for p in cokgenler(f["geometry"] or {"type": ""}):
            for i, halka in enumerate(p):
                q = [c.xy(la, lo) for lo, la, *_ in halka]
                xs, ys = [v[0] for v in q], [v[1] for v in q]
                if max(xs) < -EN or min(xs) > EN or max(ys) < -EN or min(ys) > EN:
                    continue
                d.polygon([(x * k + W / 2, H / 2 - y * k) for x, y in q], fill=0 if i else 255)
    return np.asarray(m) > 127


def nehirler(c, W, H, kal):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    k = W / (EN * CEVRE)
    esik = 5 if c.derece > 12 else 7 if c.derece > 5 else 12
    for f in json.load(open(indir(NE + "ne_10m_rivers_lake_centerlines.geojson", "ne_10m_rivers.geojson"), encoding="utf-8"))["features"]:
        g = f["geometry"]
        if not g or (f["properties"].get("scalerank") or 9) > esik:
            continue
        for L in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]):
            q = [c.xy(la, lo) for lo, la, *_ in L]
            if any(abs(x) < EN and abs(y) < EN * .6 for x, y in q):
                d.line([(x * k + W / 2, H / 2 - y * k) for x, y in q], fill=255, width=max(1, round(kal * W / 6400)), joint="curve")
    return nd.gaussian_filter(np.asarray(m).astype(np.float32) / 255, .7)


def bolge_maskesi(plan, klasor, c, W=3200):
    """İlk üç bölgeyi R, G, B kanalına yazar (kabartma üstünde renklendirme için)."""
    B = plan.get("bolgeler", [])
    if not B:
        return
    O = json.load(open(os.path.join(klasor, "ulkeler.json"), encoding="utf-8"))
    H = W * 9 // 16
    k = W / (EN * CEVRE)
    K = []
    for i in range(3):
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        for o in O:
            if i < len(B) and o["ad"] in [B[i]["ad"], *B[i].get("ekle", [])]:
                al = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:]))
                R = sorted((p[0] for p in o["alan"]), key=lambda r: -abs(al(r)))
                for r in R:                                      # ters yönlü halka deliktir (göl, komşu toprak)
                    d.polygon([(x * k + W / 2, H / 2 - y * k) for x, y in r], fill=255 if al(r) * al(R[0]) > 0 else 0)
        K.append(m)
    Image.merge("RGB", K).save(os.path.join(klasor, "bolge.png"))
    Z = []                                                       # birleşik bölgenin dış sınırı (içteki eyalet çizgileri olmadan)
    for m in K[:len(B)]:
        a = np.pad(np.asarray(m.resize((W // 2, H // 2), Image.BOX)) > 127, 8)
        a = nd.binary_closing(a, iterations=4)[8:-8, 8:-8]
        L = []
        for r in izle(a):
            if len(r) < 60:
                continue
            for _ in range(3):
                r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
            L.append([[round((x * 2 - W / 2) / k, 4), round((H / 2 - y * 2) / k, 4)] for y, x in r[::2]])
        Z.append(L)
    json.dump(Z, open(os.path.join(klasor, "kenar.json"), "w", encoding="utf-8"))


def izle(m):
    """Maske sınırını hücre kenarı boyunca kapalı halkalara çevirir (piksel koordinatı)."""
    p = np.pad(m, 1)
    K = {}
    for dj, di, a, b in ((-1, 0, (0, 0), (0, 1)), (0, 1, (0, 1), (1, 1)), (1, 0, (1, 1), (1, 0)), (0, -1, (1, 0), (0, 0))):
        J, I = np.nonzero(p & ~np.roll(p, (-dj, -di), (0, 1)))
        for j, i in zip((J - 1).tolist(), (I - 1).tolist()):
            K.setdefault((j + a[0], i + a[1]), []).append((j + b[0], i + b[1]))
    H = []
    while K:
        bas = c = next(iter(K))
        r = []
        while c in K:
            r.append(c)
            n = K[c].pop()
            if not K[c]:
                del K[c]
            c = n
            if c == bas:
                break
        H.append(np.array(r, float))
    return H


def kiyiya_oturt(plan, c, klasor, kara):
    """Ülke dosyasının kaba kıyısını haritadaki gerçek kıyıyla değiştirir: renk ile kıyı birebir çakışır."""
    yol = os.path.join(klasor, "ulkeler.json")
    O = json.load(open(yol, encoding="utf-8"))
    W, H = 1920, 1080
    k = W / (EN * CEVRE)
    kara = np.asarray(Image.fromarray(kara.astype(np.uint8) * 255).resize((W, H), Image.BOX)) > 127

    def doldur(o, deger, im):
        d = ImageDraw.Draw(im)
        for p in o["alan"]:
            for j, r in enumerate(p):
                d.polygon([(x * k + W / 2, H / 2 - y * k) for x, y in r], fill=0 if j else deger)

    E = Image.new("I", (W, H), 0)
    A = [o for o in O if o["duzey"] == 0]
    for i, o in enumerate(A, 1):
        doldur(o, i, E)
    E = np.asarray(E)
    en_yakin = E[tuple(nd.distance_transform_edt(E == 0, return_distances=False, return_indices=True))] if E.any() else E
    yeni = []
    for o in O:
        if o["duzey"] == 0:
            m = (en_yakin == A.index(o) + 1) & kara
        else:
            im = Image.new("L", (W, H), 0)
            doldur(o, 1, im)
            ic = np.asarray(im) > 0
            m = (ic | ((E == 0) & (nd.distance_transform_edt(~ic) < 14))) & kara
        P = []
        for r in izle(m):
            if len(r) < 14:
                continue
            for _ in range(2):                                   # merdiven basamağını yumuşat
                r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
            r = r[::2]
            P.append([[round((x - W / 2) / k, 4), round((H / 2 - y) / k, 4)] for y, x in r])
        if P:
            for p in P:
                p.append(p[0])
            o["alan"] = [[p] for p in P]
            yeni.append(o)
    json.dump(yeni, open(yol, "w", encoding="utf-8"), ensure_ascii=False)


def gurultu(W, H, olcek, tohum):
    """Yumuşak gürültü; olcek = leke boyu (piksel, 6400 genişlikte)."""
    b = max(2, int(olcek * W / 6400))
    a = np.random.default_rng(tohum).normal(0, 1, (H // b + 6, W // b + 6)).astype(np.float32)
    a = nd.gaussian_filter(a, 1.1)
    return buyut(a / a.std(), W, H)


def golge(h, metre, guc, sig):
    """Kuzeybatıdan gelen ışıkla yamaç gölgesi, 0..1"""
    gy, gx = np.gradient(nd.gaussian_filter(h, sig) * guc / metre)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    return np.clip(((gx + gy) * .5255 + .669) * n, 0, 1)


def rampa(v, D):
    xs = [d[0] for d in D]
    return np.stack([np.interp(v, xs, [d[1][i] for d in D]).astype(np.float32) for i in range(3)], -1)


def hazirla(plan, klasor, stil, W=6400):
    """Doku + yükseklik ızgarası + meta. Aynı plan ve stil için yeniden üretmez."""
    os.makedirs(klasor, exist_ok=True)
    c = Cerceve(plan["kutu"])
    imza = json.dumps([9, plan["kutu"], stil, W, plan.get("kiyi"), plan.get("sinir_yili"), [[b["ad"], b.get("duzey", 0), b.get("ekle")] for b in plan.get("bolgeler", [])]])
    meta_yolu = os.path.join(klasor, f"meta_{stil}.json")
    if os.path.exists(meta_yolu) and json.load(open(meta_yolu, encoding="utf-8"))["imza"] == imza:
        return
    H = W * 9 // 16
    k = W / 6400
    metre = c.km * 1000 * CEVRE / W
    ham = karolar(c, W, H)
    kiyi = plan.get("kiyi") or ("cizim" if c.derece > 2.5 else "yukseklik")
    if kiyi == "cizim":
        kara = maske(c, indir(NE + "ne_10m_land.geojson", "ne_10m_land.geojson"), W, H)
        yum = nd.gaussian_filter(kara.astype(np.float32), 2.0 * k) > .5
    else:
        deniz = ham <= .5
        for ters, esik in ((False, 9000), (True, 3000)):          # küçük su lekeleri ve sahte adacıklar
            a = ~deniz if ters else deniz
            l, n = nd.label(a)
            boy = np.bincount(l.ravel())
            boy[0] = 0
            iri = (boy > esik * k * k)[l]
            deniz = ~iri if ters else iri
        yum = nd.gaussian_filter((~deniz).astype(np.float32), 1.8 * k) > .5
    gol = maske(c, indir(NE + "ne_10m_lakes.geojson", "ne_10m_lakes.geojson"), W, H)
    kara = yum & ~gol
    if plan.get("bolgeler") or stil == "dosya":
        ulkeler(plan, c, klasor)
        kiyiya_oturt(plan, c, klasor, kara)
        bolge_maskesi(plan, klasor, c)
    h = np.where(kara, np.maximum(ham, 1), 0).astype(np.float32)
    ust = float(max(np.percentile(h[kara], 99.5) if kara.any() else 1, 120))
    r = min(1.0, 3200 / W)                                       # uzaklık alanı yarı boyda: hızlı, gözle aynı
    kk = buyut(kara.astype(np.float32), int(W * r), int(H * r)) > .5
    ks = buyut(nd.distance_transform_edt(~kk).astype(np.float32), W, H) / r / k if not kk.all() else np.full((H, W), 999, np.float32)
    ki = buyut(nd.distance_transform_edt(kk).astype(np.float32), W, H) / r / k if kk.any() and not kk.all() else np.full((H, W), 999, np.float32)
    kb = np.where(kara, ki, ks)
    g = lambda o, t, s: gurultu(W, H, o, t) * s
    # Gölge gücü araziye göre: düz ovada tepe seçilsin, Alplerde boğulmasın
    guc = .62 * EN / (c.km * 1000) * 1e3 * 160 / ust * (c.km / 15.5) * 1.0
    sek = golge(h, metre, max(1.0, min(60.0, guc * 5)), 2.2 * k)
    n = h / ust * 160
    if stil in ("kabartma", "sefer", "cephe"):
        if stil == "kabartma":
            a = rampa(n, [(0, (236, 214, 170)), (35, (238, 205, 146)), (75, (222, 168, 96)), (115, (190, 118, 58)), (160, (142, 78, 38))])
            a *= (1 + g(4, 1, .03) + g(16, 4, .022) + g(110, 2, .03))[..., None] * (.70 + .38 * sek)[..., None]
        elif stil == "sefer":
            a = rampa(n, [(0, (158, 164, 102)), (14, (138, 152, 84)), (40, (160, 152, 92)), (80, (156, 126, 82)), (160, (122, 94, 66))])
            tarla = np.clip((g(56, 21, 1) - .2) * 1.6, 0, 1) * (n < 45) * .35
            a = a * (1 - tarla[..., None]) + np.array([196, 178, 104], np.float32) * tarla[..., None]
            orman = np.clip((g(20, 22, 1) + np.clip((n - 32) / 46, 0, 1.2) - .5) * 1.5, 0, 1) * .42
            a = a * (1 - orman[..., None]) + np.array([74, 100, 54], np.float32) * orman[..., None]
            a *= (.55 + .66 * sek)[..., None] * (1 + g(5, 3, .035))[..., None]
        else:
            a = rampa(n, [(0, (176, 164, 118)), (40, (170, 150, 104)), (90, (150, 122, 80)), (160, (124, 96, 62))])
            ot = np.clip(g(70, 31, .5) + .35, 0, .75)
            a = a * (1 - ot[..., None]) + np.array([146, 150, 92], np.float32) * ot[..., None]
            a *= (.62 + .54 * sek)[..., None] * (1 + g(5, 3, .035))[..., None]
        d = rampa(ks, [(0, (104, 160, 170)), (14, (62, 118, 142)), (44, (40, 86, 114)), (140, (26, 60, 90)), (420, (18, 44, 72))])
        d *= (1 + g(40, 3, .025))[..., None]
        a = np.where(kara[..., None], a, d) * (1 - .55 * np.exp(-(kb / 2.0) ** 2))[..., None]
    elif stil == "kurmay":
        a = np.zeros((H, W, 3), np.float32) + np.array([7, 11, 18], np.float32)
        a[kara] = (17, 24, 34)
        a *= (1 + g(12, 5, .05))[..., None]
        yh = nd.gaussian_filter(h, 2.5 * k)
        adim = max(5, round(ust / 14 / 5) * 5)
        ey, ex = np.gradient(yh)
        egim = np.hypot(ex, ey) + 1e-4
        for carp, renk, kal in ((1, (40, 56, 74), .9), (5, (62, 86, 110), 1.2)):
            s_ = adim * carp
            uz = np.abs((yh + s_ / 2) % s_ - s_ / 2) / egim
            q = np.clip(kal * k + .6 - uz, 0, 1) * (ki > 5) * kara * (yh > adim * .5)
            a = a * (1 - q[..., None]) + np.array(renk, np.float32) * q[..., None]
        q = np.clip(2.6 - kb, 0, 1)
        a = a * (1 - q[..., None]) + np.array([70, 128, 168], np.float32) * q[..., None]
    elif stil == "roman":
        kg = np.array([240, 224, 188], np.float32) * (1 + g(12, 7, .02) + g(320, 8, .025))[..., None]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        p, t = 20 * k, math.radians(30)
        u, v = (xx * math.cos(t) + yy * math.sin(t)) / p, (-xx * math.sin(t) + yy * math.cos(t)) / p
        del xx, yy
        nok = np.hypot(u - np.round(u), v - np.round(v))
        del u, v
        boya = lambda a, q, renk: a * (1 - q[..., None]) + np.array(renk, np.float32) * q[..., None]
        kes = lambda esik: np.clip((esik - nok) * p / 1.2 + .5, 0, 1)
        a = np.where(kara[..., None], kg * np.array([1, .97, .88], np.float32), np.array([126, 176, 178], np.float32) * (1 + g(24, 9, .02))[..., None])
        a = boya(a, kes(np.clip((.70 - sek) * 1.25, 0, .62)) * kara * (sek < .68), (196, 150, 92))
        a = boya(a, kes(np.clip(.42 - ks / 230, 0, .42)) * ~kara * (ks < 225), (58, 118, 132))
        a = boya(a, np.clip(np.clip(3.4 + g(48, 11, 1.6), 1.8, 7) - kb, 0, 1), (26, 20, 20))
    elif stil == "arsiv":                                        # açık gri kabartma, bölge rengi Blender'da çarpılır
        gy, gx = np.gradient(nd.gaussian_filter(h, 1.4 * k))
        isik = np.tanh((-gx - gy) * 6400 / W * 40 / ust) * .5
        v = 218 - isik * 92 + g(80, 1, 3) + g(6, 2, 2.2) - np.clip(h / ust, 0, 1) * 10
        a = np.repeat(np.clip(v, 40, 252)[..., None], 3, -1) * np.array([1, .975, .93], np.float32)
        d = rampa(ks, [(0, (176, 208, 222)), (60, (150, 192, 212)), (400, (128, 176, 200))]) * (1 + g(60, 3, .012))[..., None]
        a = np.where(kara[..., None], a, d)
        q = nehirler(c, W, H, 5) * kara
        a = a * (1 - q[..., None]) + np.array([190, 224, 238], np.float32) * q[..., None]
        a *= (1 - .45 * np.exp(-(kb / 2.2) ** 2))[..., None]
    else:                                                        # dosya: gri kabartma kâğıt + koyu deniz
        gy, gx = np.gradient(nd.gaussian_filter(h, 1.6 * k))
        isik = np.tanh((-gx - gy) * 6400 / W * 46 / ust) * .5
        leke, ince = g(80, 1, 3.2) + g(18, 2, 2.0), np.random.default_rng(3).normal(0, 2.2, (H, W)).astype(np.float32)
        a = np.clip(205 - isik * 95 + leke + ince - np.clip(h / ust, 0, 1) * 20, 30, 250)
        d = np.clip(24 + leke * .5 + ince * .5 + 9 * np.exp(-ks / 60), 4, 70)
        a = np.where(gol, 40, a)
        Image.fromarray(np.clip(np.repeat(d[..., None], 3, -1), 0, 255).astype(np.uint8)).save(os.path.join(klasor, "deniz_dosya.png"), compress_level=1)
        a = np.repeat(a[..., None], 3, -1)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(klasor, f"doku_{stil}.png"), compress_level=1)
    gw, gh = 2240, 1260
    kucuk = lambda q: buyut(nd.gaussian_filter(q, W / gw * .45), gw, gh)
    Y = kucuk(h) / ust * np.clip((kucuk(kara.astype(np.float32)) - .15) / .6, 0, 1)
    Y.astype(np.float32).tofile(os.path.join(klasor, "yukseklik.f32"))
    kucuk(kara.astype(np.float32)).astype(np.float32).tofile(os.path.join(klasor, "kara.f32"))
    json.dump({"imza": imza, "gw": gw, "gh": gh, "en": EN, "cevre": CEVRE, "km": c.km, "cx": c.cx, "cy": c.cy, "w": c.w,
               "ust": ust, "enlem": c.enlem}, open(meta_yolu, "w", encoding="utf-8"))


def ulkeler(plan, c, klasor):
    """Ülke ve (istenirse) il/eyalet sınırlarını sahne koordinatında yazar."""
    yil = plan.get("sinir_yili")
    if yil and yil < 2015:
        y = min(YILLAR, key=lambda q: abs(q - yil))
        if y != yil:
            print(f"not: {yil} için sınır dosyası yok, en yakın yıl {y} kullanıldı")
        dosya = indir(f"{TARIHI}world_{y}.geojson", f"world_{y}.geojson")
    else:
        dosya = indir(NE + "ne_10m_admin_0_countries.geojson", "ne_10m_admin_0_countries.geojson")
    O = []

    def ekle(f, ad, duzey):
        P = []
        for p in cokgenler(f["geometry"] or {"type": ""}):
            q = [[c.xy(la, lo) for lo, la, *_ in halka] for halka in p]
            xs, ys = [v[0] for v in q[0]], [v[1] for v in q[0]]
            if max(xs) < -EN * 1.1 or min(xs) > EN * 1.1 or max(ys) < -EN * .8 or min(ys) > EN * .8:
                continue
            P.append([[[round(x, 4), round(y, 4)] for x, y in r] for r in q])
        if P:
            O.append({"ad": ad, "duzey": duzey, "alan": P})

    aranan = {a for b in plan.get("bolgeler", []) if not b.get("duzey") for a in [b["ad"], *b.get("ekle", [])]}
    ing, nokta = {}, {}                                          # Türkçe ya da başka dildeki ülke adı da kabul edilir
    for f in json.load(open(indir(NE + "ne_10m_admin_0_countries.geojson", "ne_10m_admin_0_countries.geojson"), encoding="utf-8"))["features"]:
        p = f["properties"]
        for a in aranan & {v for k, v in p.items() if k.startswith("NAME") or k == "ADMIN"}:
            ing[p["NAME"]] = a
            nokta[a] = (p.get("LABEL_X"), p.get("LABEL_Y"))
    ing.update({"Ottoman Empire": "Osmanlı İmparatorluğu"} if "Osmanlı İmparatorluğu" in aranan else {})
    for i, f in enumerate(json.load(open(dosya, encoding="utf-8"))["features"]):
        p = f["properties"]
        ad = p.get("NAME") or p.get("ADMIN") or f"?{i}"
        ekle(f, ad if ad in aranan else ing.get(ad, ad), 0)
    var = {o["ad"] for o in O}
    for a, (lo, la) in nokta.items():                            # eski devletin adı farklıysa bugünkü ülkenin ortasındaki devlet alınır
        if a not in var and lo is not None:
            x, y = c.xy(la, lo)
            for o in O:
                if any(sum((r[i][1] > y) != (r[i - 1][1] > y) and x < (r[i - 1][0] - r[i][0]) * (y - r[i][1]) / (r[i - 1][1] - r[i][1]) + r[i][0] for i in range(len(r))) % 2 for r in (p[0] for p in o["alan"])):
                    print(f"not: {a} için {yil} haritasındaki '{o['ad']}' kullanıldı")
                    o["ad"] = a
                    break
    istenen = [a for b in plan.get("bolgeler", []) if b.get("duzey") == 1 for a in [b["ad"], *b.get("ekle", [])]]
    if istenen:
        d1 = indir(NE + "ne_10m_admin_1_states_provinces.geojson", "ne_10m_admin_1_states_provinces.geojson")
        for f in json.load(open(d1, encoding="utf-8"))["features"]:
            p = f["properties"]
            for a in {p.get("name"), p.get("name_en"), p.get("name_tr")} & set(istenen):
                ekle(f, a, 1)
    for b in plan.get("bolgeler", []):
        adlar = [o["ad"] for o in O if o["duzey"] == b.get("duzey", 0)]
        if b["ad"] not in adlar:
            print(f"UYARI bölge bulunamadı: {b['ad']} · yakın adlar: {difflib.get_close_matches(b['ad'], adlar, 5, .3)} · haritadakiler: {sorted(set(adlar))[:40]}")
    json.dump(O, open(os.path.join(klasor, "ulkeler.json"), "w", encoding="utf-8"), ensure_ascii=False)
