"""Kurgu stili: galeri göster, kullanıcının kendi konusunu her stilde dene, seçilenle filmi üret.

  python stil.py kontrol                                  kurulum tamam mı (Blender, ffmpeg, paketler)
  python stil.py galeri [--oner kabartma,arsiv]           stillerin örneklerini tarayıcıda açar
  python stil.py bul "Çanakkale"                          yerin enlem ve boylamı
  python stil.py denetle plan.json                        çizmeden önce plan hatalarını bulur
  python stil.py dene plan.json --stiller a,b,c           aynı planı her stilde tek sayfada gösterir
  python stil.py film plan.json --stil a [--taslak]       filmi çizer ve kurgular

Plan biçimi: references/07b-plan.md. Gerekli: Blender 4.2+, ffmpeg, pip install numpy pillow scipy"""
import collections
import concurrent.futures as cf
import argparse
import base64, glob, hashlib, html, json, math, os, shutil, subprocess, sys, time, webbrowser

BURASI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(BURASI))
STILLER = json.load(open(os.path.join(SKILL, "stiller", "stiller.json"), encoding="utf-8"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def blender():
    y = os.environ.get("BLENDER") or shutil.which("blender")
    if y:
        return y
    A = glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe") + ["/Applications/Blender.app/Contents/MacOS/Blender"]
    A = [a for a in A if os.path.exists(a)]
    if not A:
        raise SystemExit("Blender bulunamadı. blender.org'dan ücretsiz kur (Windows: winget install BlenderFoundation.Blender) ya da BLENDER ortam değişkenine yolunu yaz.")
    return max(A, key=lambda a: [int(x) for x in "".join(c if c.isdigit() else " " for c in os.path.basename(os.path.dirname(a))).split()] or [0])


def kontrol():
    ok = True
    for ad in ("numpy", "PIL", "scipy"):
        try:
            __import__(ad)
            print("tamam :", ad)
        except ImportError:
            ok = False
            print("EKSİK :", ad, "->  pip install", {"PIL": "pillow"}.get(ad, ad))
    for ad in ("ffmpeg", "ffprobe"):
        v = shutil.which(ad)
        ok &= bool(v)
        print("tamam :" if v else "EKSİK :", ad, "" if v else "->  winget install Gyan.FFmpeg  (Mac: brew install ffmpeg)")
    try:
        b = blender()
        s = subprocess.run([b, "--version"], capture_output=True, text=True).stdout.split("\n")[0]
        iyi = [int(x) for x in s.split()[1].split(".")[:2]] >= [4, 2]
        ok &= iyi
        print("tamam :" if iyi else "ESKİ  :", s, "" if iyi else "-> 4.2 ya da üstü gerekli")
    except SystemExit as e:
        ok = False
        print("EKSİK :", e)
    return ok


# ---------------------------------------------------------------- plan
def plan_oku(yol):
    try:
        P = json.load(open(yol, encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"{yol} geçerli JSON değil: {e}")
    P.setdefault("fps", 24)
    P["_kok"] = os.path.dirname(os.path.abspath(yol))
    P["_ad"] = os.path.splitext(os.path.basename(yol))[0]
    if not P.get("sahneler"):
        raise SystemExit("planda 'sahneler' yok")

    def tam(d):
        if d.startswith("#"):
            return d
        y = os.path.normpath(os.path.join(P["_kok"], d))
        if not os.path.exists(y):
            raise SystemExit(f"dosya yok: {y}")
        return y

    zorunlu = {"harita": ("kutu", "kamera"), "masa": ("belgeler", "kamera"), "tablo": ("kartlar", "kamera"), "foto": ("dosya",), "video": ("dosya",), "ozel": ("dosya", "islev"), "blender": ("dosya",),
               "derin": ("canlilar", "kamera"), "pano": ("kartlar", "kamera"), "miktar": ("veri", "kamera"), "meclis": ("gruplar", "kamera"), "ses": ("dosya",)}
    for i, s in enumerate(P["sahneler"], 1):
        if s.get("tur") not in zorunlu:
            raise SystemExit(f"sahne {i}: tur {list(zorunlu)} içinden olmalı")
        for a in ("sure", *zorunlu[s["tur"]]):
            if a not in s:
                raise SystemExit(f"sahne {i} ({s['tur']}): '{a}' eksik")
        for k in ("dosya", "foto"):
            if s.get(k):
                s[k] = tam(s[k])
        for b in s.get("belgeler", []):
            b["dosya"] = tam(b["dosya"])
        for b in s.get("kartlar", []):
            for k in ("foto", "dosya"):
                if b.get(k):
                    b[k] = tam(b[k])
        for b in s.get("canlilar", []):
            if b["ne"] not in ("balina", "kalamar"):
                b["ne"] = tam(b["ne"])
        for b in s.get("birlikler", []):
            for k in ("dosya", "bayrak"):
                if isinstance(b.get(k), str):
                    b[k] = tam(b[k])
    for k in ("ses", "muzik"):
        if P.get(k):
            P[k] = tam(P[k])
    for e in P.get("efektler", []):
        e["dosya"] = tam(e["dosya"])
    if P.get("yazitipi"):
        P["yazitipi"] = tam(P["yazitipi"])
    return P


def is_klasoru(P):
    return os.path.join(P["_kok"], P["_ad"] + "_is")


def motor(dosya=None):
    """Motor dosyası değişince yalnız onu kullanan sahnelerin eski kareleri geçersiz olur."""
    D = ["ortak.py"] + ([dosya] if dosya else []) + (["veri.py"] if dosya == "harita.py" else []) + (["derin_yardim.py"] if dosya == "derin.py" else [])
    return hashlib.sha1(b"".join(open(os.path.join(BURASI, f), "rb").read() for f in D)).hexdigest()[:6]


def ozet(*a):
    return hashlib.sha1(json.dumps(a, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8]


def ahsap(stil):
    import veri
    a = "wood_table_001" if stil == "dosya" else "plywood"
    return {k: veri.indir(f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{a}/{a}_{k}_2k.jpg", f"doku/{a}_{k}.jpg") for k in ("diff", "rough", "nor_gl")}


SAHNE = {"harita": "harita.py", "masa": "masa.py", "tablo": "masa.py", "blender": "ozel.py", "derin": "derin.py", "pano": "pano.py", "miktar": "sayim.py", "meclis": "sayim.py"}
HARITA = {"derin": "kurmay", "suc": "dosya", "cokus": "arsiv", "siyaset": "dosya"}   # haritası olmayan stil, harita sahnesinde bunu kullanır


class Is:
    """Bir sahnenin Blender işi. Klasör adı içeriğe bağlı: plan değişince eski kare kullanılmaz."""

    def __init__(s, P, i, stil, olcek, ornek, W):
        s.P, s.i, s.s, s.stil, s.olcek, s.ornek, s.W = P, i, P["sahneler"][i], stil, olcek, ornek, W
        s.kok = is_klasoru(P)
        gorsel = {k: v for k, v in s.s.items() if k not in ("yazilar", "takvim", "gecis", "sayilar", "gosterge")}
        if s.s["tur"] in ("ozel", "blender"):
            gorsel["_kod"] = open(s.s["dosya"], encoding="utf-8").read()
        s.ozel = {k: P[k] for k in ("renkler", "yazitipi") if P.get(k)}
        s.hstil = HARITA.get(stil, stil)
        s.cikti = os.path.join(s.kok, f"{stil}_s{i + 1:02d}_{ozet(motor(SAHNE.get(s.s['tur'])), gorsel, s.ozel, olcek, ornek, P['fps'], W)}")
        s.n = round(s.s["sure"] * P["fps"])

    @property
    def blenderli(s):
        return s.s["tur"] in SAHNE

    def hazirla(s):
        os.makedirs(s.cikti, exist_ok=True)
        if s.s["tur"] == "harita":
            import veri
            s.veri = os.path.join(s.kok, "veri_" + ozet(s.s["kutu"], s.s.get("sinir_yili"), s.s.get("kiyi"), [[b["ad"], b.get("duzey"), b.get("ekle")] for b in s.s.get("bolgeler", [])]))
            veri.hazirla(s.s, s.veri, s.hstil, s.W)

    def komut(s, kareler, ek="", denetle=None):
        d = {"sahne": s.s, "stil": s.hstil if s.s["tur"] == "harita" else "dosya" if s.stil == "suc" else s.stil, "cikti": s.cikti, "kareler": kareler, "fps": s.P["fps"], "olcek": s.olcek, "ornek": s.ornek, "denetle": denetle, "ozel": s.ozel}
        if s.s["tur"] == "harita":
            d["veri"] = s.veri
        elif s.s["tur"] in ("masa", "tablo"):
            d["ahsap"] = ahsap("dosya" if s.stil == "suc" else s.stil)
        y = os.path.join(s.cikti, f"is{ek}.json")
        json.dump(d, open(y, "w", encoding="utf-8"), ensure_ascii=False)
        return [blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(BURASI, SAHNE[s.s["tur"]]), "--", y]

    def eksik(s, kareler):
        return [f for f in kareler if not os.path.exists(os.path.join(s.cikti, f"{f:05d}.jpg"))]


def calistir(isler, isci):
    """[(komut, günlük, ad)] işlerini en çok 'isci' tanesi aynı anda çalıştırır."""
    sira, acik = list(isler), []
    while sira or acik:
        while sira and len(acik) < isci:
            k, g, ad = sira.pop(0)
            f = open(g, "w", encoding="utf-8")
            acik.append((subprocess.Popen(k, stdout=f, stderr=subprocess.STDOUT), f, g, ad))
        time.sleep(.3)
        for a in list(acik):
            if a[0].poll() is not None:
                acik.remove(a)
                a[1].close()
                if a[0].returncode:
                    for b in acik:
                        b[0].kill()
                    son = [l for l in open(a[2], encoding="utf-8", errors="replace").read().splitlines() if l.strip()]
                    raise SystemExit(f"Blender hatası ({a[3]}):\n" + "\n".join(son[-12:]) + f"\ngünlük: {a[2]}")


def denetle(P, stil, yaz=True):
    """Çizmeden hata arar: karada giden gemi, kesilen ya da çakışan yazı, harita kenarı."""
    J = [Is(P, i, stil, .5, 8, 3200) for i in range(len(P["sahneler"]))]
    J = [j for j in J if j.s["tur"] == "harita"]
    isler = []
    for j in J:
        j.hazirla()
        j.rapor = os.path.join(j.cikti, "denetim.json")
        isler.append((j.komut([], "_denetim", j.rapor), os.path.join(j.cikti, "denetim.log"), f"sahne {j.i + 1}"))
    calistir(isler, 2)
    U = [f"sahne {j.i + 1}: {u}" for j in J for u in json.load(open(j.rapor, encoding="utf-8"))]
    if yaz:
        print("\n".join("UYARI  " + u for u in U) if U else "denetim temiz")
    return U


# ---------------------------------------------------------------- yazı ve kurgu
def P_(P, ad, yedek):
    return P.get("renkler", {}).get(ad, yedek)


class Kurgu:
    def __init__(s, P, stil):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
        s.np, s.Im, s.Dr, s.Fi, s.Fo = np, Image, ImageDraw, ImageFilter, ImageFont
        s.P, s.stil, s.W, s.H, s.bel = P, stil, 1920, 1080, {}
        r = P.get("renkler", {})
        s.vurgu = s.rgb(r.get("vurgu", {"dosya": "#e8552f", "kurmay": "#96cdf0", "derin": "#bfe6f5", "suc": "#ffd9a0", "cokus": "#ffffff", "siyaset": "#f3ead6"}.get(stil, "#fff6e2")))
        yy, xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32)
        s.alt = (np.clip((yy - 690) / 390, 0, 1) ** 1.4 * np.clip(1 - (xx - 500) / 1100, 0, 1) ** 1.1 * (.9 if stil == "kurmay" else .72))[..., None]
        k = np.hypot((xx - 960) / 960, (yy - 540) / 540)
        s.t = P.get("ton", {})
        s.vin = (1 - np.clip(k - .55, 0, 1) ** 2 * s.t.get("vinyet", {"dosya": .75, "suc": 1.05, "derin": .6, "cokus": .5, "siyaset": .55}.get(stil, .30)))[..., None]
        s.gren = np.random.default_rng(5).normal(0, 1, (s.H + 64, s.W + 64, 1)).astype(np.float32) * s.t.get("gren", {"dosya": 3.4, "suc": 3.4, "siyaset": 3.0}.get(stil, 1.6))

    @staticmethod
    def rgb(h):
        return tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))

    def font(s, ad, boy):
        if s.P.get("yazitipi"):
            ad = s.P["yazitipi"]
        return s.Fo.truetype(ad if os.path.isabs(ad) else os.path.join(BURASI, "yazitipi", ad), boy)

    def katman(s, ciz, golge=0, gr=(0, 0, 0)):
        """Çizimi bir kez üretir, kırpılmış (x, y, renk, saydamlık) döndürür."""
        np = s.np
        L = s.Im.new("RGBA", (s.W, s.H))
        ciz(s.Dr.Draw(L), L)
        if golge:
            g = s.Im.new("RGBA", (s.W, s.H), (*gr, 0))
            g.putalpha(L.getchannel("A").filter(s.Fi.GaussianBlur(9)).point(lambda v: min(255, int(v * golge))))
            L = s.Im.alpha_composite(g, L)
        b = L.getbbox()
        if not b:
            return None
        a = np.asarray(L.crop(b)).astype(np.float32)
        return b[0], b[1], a[..., :3], a[..., 3:] / 255

    def bas(s, k, q, al, dx=0, dy=0, ac=1.0):
        if q is None or al <= 0:
            return
        x, y, c, a = q
        x, y = int(x + dx), int(y + dy)
        w = max(1, int(c.shape[1] * ac))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(s.W, x + w), min(s.H, y + c.shape[0])
        if x1 <= x0 or y1 <= y0:
            return
        A = a[y0 - y:y1 - y, x0 - x:x1 - x] * al
        k[y0:y1, x0:x1] = k[y0:y1, x0:x1] * (1 - A) + c[y0 - y:y1 - y, x0 - x:x1 - x] * A

    def sar(s, d, m, f, en):
        S, a = [], ""
        for w in m.split():
            if a and d.textlength(a + " " + w, font=f) > en:
                S.append(a)
                a = w
            else:
                a = (a + " " + w).strip()
        return S + [a] if a else S

    def yazi(s, ust, alt, x=80):
        an = ("y", ust, alt, x)
        if an in s.bel:
            return s.bel[an]
        st = s.stil

        def roman(d, L):
            fu, fa = s.font("SpecialElite-Regular.ttf", 60), s.font("SpecialElite-Regular.ttf", 46)
            S = s.sar(d, alt or "", fa, 1100)
            w = max([d.textlength(q, font=fa) for q in S] + [d.textlength(ust or "", font=fu)])
            h = 44 + 56 * len(S) + (72 if ust else 0)
            x0 = x - 10
            d.rectangle((x0, s.H - 70 - h, x0 + 64 + w, s.H - 70), fill=(255, 214, 84, 255), outline=(18, 14, 12, 255), width=6)
            y = s.H - 70 - h + 24
            if ust:
                d.text((x0 + 32, y), ust, font=fu, fill=(20, 16, 14))
                y += 72
            for q in S:
                d.text((x0 + 32, y), q, font=fa, fill=(20, 16, 14))
                y += 56

        def dosya(d, L):
            if ust:
                f = s.font("SpecialElite-Regular.ttf", 44)
                w = d.textlength(ust, font=f)
                d.rectangle((0, 62, w + 78, 136), fill=(14, 13, 12, 242))
                d.text((50, 79), ust, font=f, fill=s.vurgu)
            if alt:
                f = s.font("SpecialElite-Regular.ttf", 38)
                S = s.sar(d, alt, f, 1300)
                y = s.H - 74 - 56 * len(S)
                for q in S:
                    d.rectangle((x + 16, y, x + 60 + d.textlength(q, font=f), y + 56), fill=(14, 13, 12, 240))
                    d.text((x + 38, y + 11), q, font=f, fill=(244, 240, 230))
                    y += 56

        def genel(d, L):
            fu, fa, bu, ba, ru = {
                "kurmay": ("Geist-SemiBold.ttf", "Geist-SemiBold.ttf", 78, 44, s.vurgu),
                "derin": ("Geist-SemiBold.ttf", "Geist-SemiBold.ttf", 66, 40, s.vurgu),
                "suc": ("SpecialElite-Regular.ttf", "Geist-SemiBold.ttf", 78, 38, s.vurgu),
                "cokus": ("InstrumentSerif-Regular.ttf", "Geist-SemiBold.ttf", 104, 38, (255, 255, 255)),
                "siyaset": ("BarlowCondensed-SemiBold.ttf", "BarlowCondensed-SemiBold.ttf", 108, 52, s.vurgu),
                "arsiv": ("InstrumentSerif-Regular.ttf", "Geist-SemiBold.ttf", 118 if ust and len(ust) <= 9 else 84, 38, (255, 255, 255)),
            }.get(st, ("SpecialElite-Regular.ttf", "SpecialElite-Regular.ttf", 84, 48, s.vurgu))
            f = s.font(fa, ba)
            S = s.sar(d, alt or "", f, 1250)
            y = s.H - 92 - (len(S) - 1) * ba * 1.25
            if ust:
                d.text((x, y - ba * 1.35), ust, font=s.font(fu, bu), fill=ru, anchor="ls")
            for i, q in enumerate(S):
                d.text((x, y + i * ba * 1.25), q, font=f, fill=(255, 250, 240) if st != "kurmay" else (236, 246, 252), anchor="ls")

        s.bel[an] = s.katman({"roman": roman, "dosya": dosya}.get(st, genel), 0 if st in ("roman", "dosya") else 1.5)
        return s.bel[an]

    def yaprak(s, g, ay, yil):
        an = ("t", g, ay, yil)
        if an not in s.bel:
            def ciz(d, L):
                k = 3
                i = s.Im.new("RGBA", (210 * k, 236 * k))
                e = s.Dr.Draw(i)
                f = lambda b: s.font("SpecialElite-Regular.ttf", b * k)
                e.rounded_rectangle((0, 0, 210 * k - 1, 236 * k - 1), 10 * k, fill=(251, 246, 236, 255))
                e.rounded_rectangle((0, 0, 210 * k - 1, 66 * k), 10 * k, fill=(196, 58, 48, 255))
                e.rectangle((0, 40 * k, 210 * k, 62 * k), fill=(196, 58, 48, 255))
                for t, y, b, r in ((ay, 32, 34, (255, 246, 232)), (str(g), 138, 112, (18, 22, 30)), (str(yil), 212, 30, (170, 70, 40))):
                    e.text((105 * k, y * k), t, font=f(b), fill=r, anchor="mm")
                L.paste(i.resize((210, 236), s.Im.LANCZOS), (86, s.H - 300))
            s.bel[an] = s.katman(ciz)
        return s.bel[an]

    def yer(s, m, tur):
        an = ("e", m, tur)
        if an not in s.bel:
            def ciz(d, L):
                f = s.font("Geist-SemiBold.ttf", 36)
                w = d.textlength(m, font=f)
                if s.stil == "dosya":
                    z = s.rgb(tur) if tur else (58, 52, 44)
                    d.rectangle((400 - w / 2 - 18, 380, 400 + w / 2 + 18, 432), fill=(*z, 255))
                d.text((400, 406), m, font=f, fill=(255, 255, 255), anchor="mm")
            q = s.katman(ciz, 0 if s.stil == "dosya" else 2.2)
            s.bel[an] = (q[0] - 400, q[1] - 432, q[2], q[3])
        return s.bel[an]

    def ton(s, k, foto):
        np = s.np
        if s.stil == "kurmay" and not foto:                      # ışıma
            g = s.Im.fromarray(k.astype(np.uint8)).resize((480, 270))
            g = s.Im.fromarray(np.clip(np.asarray(g).astype(np.float32) - 95, 0, 255).astype(np.uint8)).filter(s.Fi.GaussianBlur(5)).resize((s.W, s.H), s.Im.BICUBIC)
            k = 255 - (255 - k) * (1 - np.asarray(g).astype(np.float32) / 255 * .55)
        t = s.t
        if t.keys() & {"doygunluk", "kontrast", "parlaklik", "renk"}:  # stil kartından gelen renk ayarı
            g = k.mean(2, keepdims=True)
            k = g + (k - g) * t.get("doygunluk", 1)
            k = np.clip(((k - 128) * t.get("kontrast", 1) + 128 + 2.55 * t.get("parlaklik", 0)) * np.array(t.get("renk", [1, 1, 1]), np.float32), 0, 255)
        elif foto and s.stil == "dosya":                           # gerçek arşiv, tek tona çekilmiş
            g = k.mean(2, keepdims=True) / 255
            k = np.clip((g - .5) * 1.12 + .5, 0, 1) ** .96 * np.array([250, 246, 224], np.float32)
        elif foto and s.stil == "siyaset":                         # afiş baskısı: iki mürekkep, nokta tram
            g = np.clip((k @ np.array([.30, .59, .11], np.float32) / 255 - .5) * 1.25 + .52, 0, 1)
            if not hasattr(s, "tram"):
                yy, xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32)
                a, b = (xx + yy) * math.pi / 9.9, (xx - yy) * math.pi / 9.9
                s.tram = (np.cos(a) * np.cos(b) * .5 + .5)
                s.murek = [np.array(s.rgb(q), np.float32) for q in P_(s.P, "afis", ["#17233a", "#c4583a", "#f1e6cc"])]
            y1 = np.clip((g - .06 - .34 * s.tram) * 9 + .5, 0, 1)[..., None]
            y2 = np.clip((g - .38 - .30 * s.tram) * 9 + .5, 0, 1)[..., None]
            k = (s.murek[0] * (1 - y1) + s.murek[1] * y1) * (1 - y2) + s.murek[2] * y2
        elif foto and s.stil == "suc":                             # soluk, soğuk gölgeli
            g = k.mean(2, keepdims=True)
            k = np.clip(((g + (k - g) * .55) - 128) * 1.14 + 116, 0, 255) * np.array([1.02, .99, .93], np.float32)
        elif foto and s.stil == "arsiv":
            g = k.mean(2, keepdims=True)
            k = np.clip((g + (k - g) * 1.10 - 128) * 1.06 + 128, 0, 255)
        return k * s.vin

    def ekler(s, k, sah, t, nj, yum):
        """Sahneye özel ölçü yazıları: derinlik göstergesi, boy ölçüsü, sayaç, oy sonucu."""
        def say(n):
            return f"{int(round(n)):,}".replace(",", s.P.get("binlik", "."))

        def ara_(K):
            for a, b in zip(K, K[1:]):
                if a[0] <= t <= b[0]:
                    u = yum((t - a[0]) / max(1e-6, b[0] - a[0]))
                    return a[1] + (b[1] - a[1]) * u
            return K[0][1] if t < K[0][0] else K[-1][1]

        def cz(f):
            s.bas(k, s.katman(f, 1.2), 1)

        if sah["tur"] == "derin" and sah.get("gosterge"):
            g = sah["gosterge"] if isinstance(sah["gosterge"], dict) else {}
            son, d_ = g.get("son", max(q[1] for q in sah["derinlik"])), ara_(sah["derinlik"])
            a, x, y0, y1, br = yum((t - .3) / .5), 1630, 170, 910, g.get("birim", "m")

            def ciz(d, L):
                f, F = s.font("Geist-SemiBold.ttf", 28), s.font("Geist-SemiBold.ttf", 76)
                r = (236, 246, 250, int(255 * a))
                d.line((x, y0, x, y0 + (y1 - y0) * a), fill=r, width=3)
                y = y0 + (y1 - y0) * min(1, d_ / son)
                for i in range(6):
                    q = y0 + (y1 - y0) * i / 5
                    if q <= y0 + (y1 - y0) * a + 1:
                        d.line((x - 13, q, x + 13, q), fill=r, width=3)
                        d.text((x + 34, q), f"{say(son * i / 5)} {br}", font=f, fill=(*r[:3], int(200 * a)), anchor="lm")
                d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(*s.rgb("#ff9c4a"), int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=3)
                d.text((x - 36, y), f"{say(d_ if d_ < 100 else round(d_ / 10) * 10)} {br}", font=F, fill=(255, 255, 255, int(255 * a)), anchor="rm")
            cz(ciz)
        if sah.get("olculer") and os.path.exists(nj):
            N = json.load(open(nj))
            for i, o in enumerate(sah["olculer"]):
                q = yum((t - o.get("t0", 0)) / .7) * (1 - yum((t - o.get("t1", 1e9) + .3) / .3))
                if q <= 0:
                    continue
                (ax, ay, _), (bx, by, _) = N[f"o{i}a"], N[f"o{i}b"]
                ax, ay, bx, by = ax * s.W, (1 - ay) * s.H, bx * s.W, (1 - by) * s.H
                mx, my = (ax + bx) / 2, (ay + by) / 2
                ax, ay, bx, by = mx + (ax - mx) * q, my + (ay - my) * q, mx + (bx - mx) * q, my + (by - my) * q

                def ciz(d, L):
                    r = (255, 255, 255, int(255 * q))
                    d.line((ax, ay, bx, by), fill=r, width=4)
                    for px, py in ((ax, ay), (bx, by)):
                        d.line((px, py - 15, px, py + 15), fill=r, width=4)
                    d.text((mx, my + (24 if o.get("alta") else -24)), o["yazi"], font=s.font("Geist-SemiBold.ttf", 66), fill=r, anchor="ma" if o.get("alta") else "mb")
                cz(ciz)
        if sah["tur"] == "miktar" and sah.get("sayac", True):
            V = sah["veri"]
            n = max(V[-1][1], ara_([q[:2] for q in V]))
            et = [q[2] for q in V if len(q) > 2 and q[0] <= t + .01]
            if et and all(len(q) > 2 and str(q[2]).isdigit() for q in V):   # yıl da sayıyla birlikte akar, geride kalmaz
                et = [round(ara_([[q[0], int(q[2])] for q in V]))]

            def ciz(d, L):
                d.text((84, s.H - 146), say(n), font=s.font("InstrumentSerif-Regular.ttf", 210), fill=(255, 255, 255), anchor="ls")
                d.text((92, s.H - 88), sah.get("birim", ""), font=s.font("Geist-SemiBold.ttf", 40), fill=(255, 246, 226), anchor="ls")
                if et:
                    d.text((92, s.H - 330), str(et[-1]), font=s.font("Geist-SemiBold.ttf", 46), fill=(255, 226, 160), anchor="ls")
            k *= 1 - s.alt * .8
            cz(ciz)
        Y = [q for q in sah.get("sayilar", []) if q.get("t0", 0) <= t]
        if Y:
            k *= 1 - s.alt * .6

            def ciz(d, L):
                x = 84
                F, f = s.font("BarlowCondensed-SemiBold.ttf", 190), s.font("BarlowCondensed-SemiBold.ttf", 54)
                for q in Y:
                    a = yum((t - q.get("t0", 0)) / .3) * (1 - yum((t - q.get("t1", 1e9) + .3) / .3))
                    n = say(q.get("bas", 0) + (q["son"] - q.get("bas", 0)) * yum((t - q.get("t0", 0)) / q.get("sure", 1.2)))
                    en = max(d.textlength(say(q["son"]), font=F), d.textlength(q["yazi"], font=f))
                    r = s.rgb(q.get("renk", "#f3ead6"))
                    d.rectangle((x, s.H - 300, x + en, s.H - 290), fill=(*r, int(255 * a)))
                    d.text((x, s.H - 128), n, font=F, fill=(255, 250, 240, int(255 * a)), anchor="ls")
                    d.text((x + 2, s.H - 72), q["yazi"], font=f, fill=(255, 250, 240, int(235 * a)), anchor="ls")
                    x += en + 90
            cz(ciz)

    def yazilar(s, k, sah, t, f, cikti):
        np = s.np
        yum = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
        Y = sah.get("yazilar", [])
        al = [yum((t - y["t0"]) / .3) * (1 - yum((t - y["t1"] + .25) / .25)) for y in Y]
        tk = [q for q in sah.get("takvim", []) if q["t"] <= t]
        if s.stil not in ("roman", "dosya") and (al or tk) and sah["tur"] != "ses":
            k = k * (1 - s.alt * (1 if tk else max(al)))
        nj = os.path.join(cikti, f"{f:05d}.json")
        if sah["tur"] == "harita" and s.stil in ("kurmay", "dosya", "arsiv") and os.path.exists(nj):
            E = sah.get("etiketler", [])
            for i, (x, y, z) in json.load(open(nj)).items():
                e = E[int(i)]
                q = yum((t - e.get("t0", 0)) / .3) * (1 - yum((t - e.get("t1", 1e9) + .3) / .3))
                x_, y_ = x * s.W, (1 - y) * s.H - 16 - 54 * (e.get("kaldir", 1) - 1)
                s.bas(k, s.yer(e["yazi"], e.get("renk")), q, x_, y_ - 8 * (1 - q))
        s.ekler(k, sah, t, nj, yum)
        if tk:
            q = tk[-1]
            s.bas(k, s.yaprak(q["gun"], q["ay"], q["yil"]), yum((t - tk[0]["t"]) / .35))
        for y, a in zip(Y, al):
            q = s.yazi(y.get("ust"), y.get("alt"), 336 if tk else 80)
            if s.stil == "dosya":
                s.bas(k, q, min(1, a * 3), ac=yum((t - y["t0"]) / .55))
            else:
                s.bas(k, q, a, dy=14 * (1 - a))
        return k


class Foto:
    """Durağan fotoğrafta yavaş, titremesiz kamera. bas/son: [merkez x, merkez y, genişlik] (0-1)"""

    def __init__(s, K, sah):
        im = K.Im.open(sah["dosya"]).convert("RGB")
        w, h = im.size
        eg = min(1.0, h * 16 / 9 / w)
        s.a = sah.get("bas") or [.5, .5, eg]
        s.b = sah.get("son") or [s.a[0], s.a[1], s.a[2] * .88]
        dar = min(s.a[2], s.b[2]) * w
        if dar < 960:
            print(f"UYARI  {os.path.basename(sah['dosya'])}: yakın kadraj yalnız {dar:.0f} piksel, bulanık görünür")
        k = min(1.0, 1920 * 1.15 / dar)
        s.im = im.resize((max(1, int(w * k)), max(1, int(h * k))), K.Im.LANCZOS) if k < 1 else im
        s.K = K

    def __call__(s, u):
        K, (w, h) = s.K, s.im.size
        e = u * .75 + u * u * (3 - 2 * u) * .25
        x, y, g = [a + (b - a) * e for a, b in zip(s.a, s.b)]
        g = min(g * w, w, h * 16 / 9)
        b = g * 9 / 16
        x, y = min(max(x * w, g / 2), w - g / 2), min(max(y * h, b / 2), h - b / 2)
        q = g / K.W
        return K.np.asarray(s.im.transform((K.W, K.H), K.Im.AFFINE, (q, 0, x - g / 2, 0, q, y - b / 2), K.Im.BICUBIC)).astype(K.np.float32).copy()


class Ozel:
    """Kodla çizilen sahne: dosyadaki islev(t, sahne, W, H) 1920x1080 PIL resmi ya da RGB dizi döndürür."""

    def __init__(s, K, sah):
        import importlib.util
        b = importlib.util.spec_from_file_location("ozel_" + ozet(sah["dosya"]), sah["dosya"])
        m = importlib.util.module_from_spec(b)
        b.loader.exec_module(m)
        s.f, s.K, s.sah = getattr(m, sah["islev"]), K, sah

    def __call__(s, u):
        k = s.f(u * s.sah["sure"], s.sah, s.K.W, s.K.H)
        k = s.K.np.asarray(k.convert("RGB") if hasattr(k, "convert") else k).astype(s.K.np.float32).copy()
        if k.shape != (s.K.H, s.K.W, 3):
            raise SystemExit(f"{s.sah['islev']} {s.K.W}x{s.K.H} RGB görüntü döndürmeli, gelen: {k.shape}")
        return k


class Ses:
    """Gerçek ses kaydı: karanlık ekran, sesin kendisinden çizilen çubuklar ve söylenen söz."""

    def __init__(s, K, sah):
        np = K.np
        s.K, s.sah, hz = K, sah, 16000
        b, sr = sah.get("bas_sn", 0), sah["sure"]
        o = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(b), "-t", str(sr), "-i", sah["dosya"], "-ac", "1", "-ar", str(hz), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(o, np.int16).astype(np.float32)
        if not len(a):
            raise SystemExit(f"{sah['dosya']}: {b}. saniyeden sonra ses yok")
        s.n, s.adim = 96, .055                                   # çubuk sayısı ve bir çubuğun süresi
        w = int(hz * s.adim)
        m = len(a) // w
        e = np.sqrt((a[:m * w].reshape(m, w) ** 2).mean(1)) if m else np.zeros(1, np.float32)
        s.e = np.clip((e - np.percentile(e, 8)) / max(1e-6, np.percentile(e, 97) - np.percentile(e, 8)), 0, 1.15) ** .8
        s.zemin = np.zeros((K.H, K.W, 3), np.float32) + np.array([9, 10, 13], np.float32)
        if sah.get("foto"):
            s.foto = Foto(K, {**sah, "dosya": sah["foto"]})
            x = np.linspace(0, 1, K.W, dtype=np.float32)
            s.maske = (np.clip((x - .42) / .5, 0, 1) ** 1.3 * .62)[None, :, None]

    def __call__(s, u):
        K, np, t = s.K, s.K.np, u * s.sah["sure"]
        k = s.zemin.copy()
        if s.sah.get("foto"):
            f = s.foto(u)
            g = f.mean(2, keepdims=True)
            k = k * (1 - s.maske) + (g + (f - g) * .35) * s.maske
        S = [q for q in s.sah.get("satirlar", []) if q["t0"] <= t < q.get("t1", 1e9)]
        r = K.rgb((S[-1] if S else {}).get("renk", "#f0e6d2"))
        ta = np.array(r, np.float32)
        x0, g, a0, orta = 100, 11, t / s.adim, 420
        for i in range(s.n):                                     # sağdan akan ses izi: en sağdaki çubuk şu an
            j = a0 - (s.n - 1 - i)
            if j < 0:
                h, al = 2, .25
            else:
                j0 = int(j)
                v = s.e[min(j0, len(s.e) - 1)]
                h, al = 3 + 165 * v * (1 if i < s.n - 1 else j - j0), .35 + .65 * (i / s.n) ** 1.5
            x = int(x0 + i * g)
            y0, y1 = int(orta - h), int(orta + h)
            k[y0:y1, x:x + 6] = k[y0:y1, x:x + 6] * (1 - al) + ta * al
        yum = lambda q: (lambda z: z * z * (3 - 2 * z))(min(1, max(0, q)))
        if s.sah.get("ust"):
            an = ("su", s.sah["ust"])
            if an not in K.bel:
                K.bel[an] = K.katman(lambda d, L: d.text((100, 150), s.sah["ust"], font=K.font("Geist-SemiBold.ttf", 36), fill=(205, 200, 188), anchor="ls"))
            K.bas(k, K.bel[an], yum(t / .5))
        for q in S:
            an = ("ss", q["yazi"], q.get("kim"))
            if an not in K.bel:
                def ciz(d, L):
                    f = K.font("SpecialElite-Regular.ttf", 60)
                    y = 690
                    if q.get("kim"):
                        d.text((100, y), q["kim"], font=K.font("Geist-SemiBold.ttf", 34), fill=r, anchor="ls")
                        y += 78
                    for z in K.sar(d, q["yazi"], f, 1420):
                        d.text((100, y), z, font=f, fill=(250, 246, 236), anchor="ls")
                        y += 78
                K.bel[an] = K.katman(ciz, 1.0)
            K.bas(k, K.bel[an], yum((t - q["t0"]) / .2))
        return k


def kaynak_ac(K, sah, fps):
    t = sah["tur"]
    return Ses(K, sah) if t == "ses" else Foto(K, sah) if t == "foto" else Video(K, sah, fps) if t == "video" else Ozel(K, sah) if t == "ozel" else None


class Video:
    def __init__(s, K, sah, fps):
        s.K, s.son = K, None
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(sah.get("bas_sn", 0)), "-i", sah["dosya"], "-vf", f"fps={fps},scale={K.W}:{K.H}:force_original_aspect_ratio=increase,crop={K.W}:{K.H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def __call__(s, u):
        d = s.p.stdout.read(s.K.W * s.K.H * 3)
        if len(d) == s.K.W * s.K.H * 3:
            s.son = s.K.np.frombuffer(d, s.K.np.uint8).reshape(s.K.H, s.K.W, 3).astype(s.K.np.float32)
        if s.son is None:
            raise SystemExit("video okunamadı")
        return s.son.copy()


def kare_uret(K, J, kaynak, f, ham=None):
    """Sahne karesi + ton + yazı"""
    if J.blenderli:
        k = K.np.asarray(K.Im.open(os.path.join(J.cikti, f"{f:05d}.jpg")).convert("RGB").resize((K.W, K.H), K.Im.LANCZOS)).astype(K.np.float32).copy()
    else:
        k = kaynak(f / max(1, J.n - 1)) if ham is None else ham
    k = K.ton(k, J.s["tur"] in ("foto", "video"))
    return K.yazilar(k, J.s, f / K.P["fps"], f, J.cikti)


def ses_kur(P, sure):
    """Anlatım + müzik + efektler -> ffmpeg girdileri"""
    G, F, E = [], [], []

    say = [0]

    def ek(dosya, t, db, kesit=None, bas=0):
        say[0] += 1
        i = say[0]
        G.extend([*(["-ss", str(bas)] if bas else []), "-i", dosya])
        F.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{f',atrim=0:{kesit},afade=t=out:st={max(0, kesit - .6)}:d=0.6' if kesit else ''},adelay={int(t * 1000)}:all=1,volume={db}dB[a{i}]")
        E.append(f"[a{i}]")

    if P.get("ses"):
        ek(P["ses"], P.get("ses_basla", 0), 0)
    if P.get("muzik"):
        ek(P["muzik"], P.get("muzik_basla", 0), P.get("muzik_db", -22), P.get("muzik_sure", 30))
    b = 0
    for s in P["sahneler"]:                                      # gerçek kayıt sahnesi kendi sesini çalar
        if s["tur"] == "ses":
            ek(s["dosya"], b, s.get("db", 0), s["sure"], s.get("bas_sn", 0))
        b += s["sure"]
    for e in P.get("efektler", []):
        ek(e["dosya"], e["t"], e.get("db", -18), e.get("sure"))
    if not E:
        return [], []
    F.append(f"{''.join(E)}amix=inputs={len(E)}:normalize=0,apad,atrim=0:{sure:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ses]")
    return G, ["-filter_complex", ";".join(F), "-map", "0:v", "-map", "[ses]", "-c:a", "aac", "-b:a", "192k"]


def film(P, stil, cikti, taslak, isci, zorla):
    U = denetle(P, stil)
    if U and not zorla:
        raise SystemExit("Önce uyarıları düzelt (bilerek böyleyse --zorla ekle).")
    olcek, ornek, W = (.4, 12, 4800) if taslak else (.85, 40, 9600)
    fps = P["fps"]
    J = [Is(P, i, stil, olcek, ornek, W) for i in range(len(P["sahneler"]))]
    isler, top = [], 0
    for j in J:
        if j.blenderli:
            j.hazirla()
            e = j.eksik(range(j.n))
            top += len(e)
            b = isci if len(e) > 60 else 1
            for p in range(b):
                if e[p::b]:
                    isler.append((j.komut(e[p::b], f"_{p}"), os.path.join(j.cikti, f"cizim_{p}.log"), f"sahne {j.i + 1}"))
    t = time.time()
    if top:
        print(f"{top} kare çizilecek ({isci} iş yan yana)...", flush=True)
        calistir(isler, isci)
        print(f"çizim bitti: {(time.time() - t) / 60:.1f} dk, kare başına {(time.time() - t) / top:.2f} sn")
    K = Kurgu(P, stil)
    np = K.np
    sure = sum(j.n for j in J) / fps
    G, A = ses_kur(P, sure)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{K.W}x{K.H}", "-r", str(fps), "-i", "-", *G, *A,
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    def bitir(k, f):                                             # ince gren + 8 bit
        r = (f * 7919) % 64
        return np.clip(k + K.gren[r:r + K.H, 63 - r:63 - r + K.W], 0, 255).astype(np.uint8).tobytes()

    def is_(j, kay, f, ham, gec):
        k = kare_uret(K, j, kay, f, ham)
        return (k if gec or f == j.n - 1 else None), (None if gec else bitir(k, f))

    son = None
    isci_k = max(2, min(8, (os.cpu_count() or 4) - 2))
    with cf.ThreadPoolExecutor(isci_k) as havuz:
        for j in J:
            kay = kaynak_ac(K, j.s, fps)
            g, n = j.s.get("gecis", "kes"), max(2, round(.32 * fps))
            sirali = isinstance(kay, (Video, Ozel))              # video akışı ve kullanıcının kodu sırayla okunur
            kuyruk, f0 = collections.deque(), 0
            for f in range(j.n):
                while f0 < j.n and len(kuyruk) < isci_k * 2:
                    ham = kay(f0 / max(1, j.n - 1)) if sirali else None
                    kuyruk.append(havuz.submit(is_, j, kay, f0, ham, son is not None and f0 < n and g != "kes"))
                    f0 += 1
                k, hazir = kuyruk.popleft().result()
                if hazir is None:
                    q = (f + 1) / (n + 1)
                    q = q * q * (3 - 2 * q)
                    if g == "eri":
                        k = son * (1 - q) + k * q
                    elif g == "savur":                           # yana hızlı savrulma, hareket bulanıklığıyla
                        x = int(K.W * q)
                        c = np.concatenate([son, k], 1)[:, x:x + K.W]
                        b = 1 + int(150 * math.sin(math.pi * q))
                        c = np.cumsum(np.pad(c, ((0, 0), (b, 0), (0, 0)), "edge"), 1, dtype=np.float64)
                        k = ((c[:, b:] - c[:, :-b]) / b).astype(np.float32) if b > 1 else k
                    hazir = bitir(k, f)
                p.stdin.write(hazir)
            son = k
            if isinstance(kay, Video):
                kay.p.kill()
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg kurguyu bitiremedi")
    print(f"film hazır: {cikti}  ({sure:.1f} sn)")


def dene(P, stiller, cikti, zamanlar, isci):
    """Kullanıcının kendi konusunu her stilde, aynı anlarda gösterir."""
    from PIL import Image, ImageDraw, ImageFont
    T = zamanlar or P.get("dene")
    top = sum(s["sure"] for s in P["sahneler"])
    T = T or [round(top * q, 2) for q in (.35, .8)]
    A, isler = [], []
    for st in stiller:
        J = [Is(P, i, st, .5, 32, 4800) for i in range(len(P["sahneler"]))]
        for t in T:
            b = 0
            for j in J:
                if t < b + j.s["sure"] or j is J[-1]:
                    A.append((st, j, min(j.n - 1, round((t - b) * P["fps"]))))
                    break
                b += j.s["sure"]
    grup = {}
    for st, j, f in A:
        grup.setdefault(j.cikti, (j, []))[1].append(f)
    t0 = time.time()
    for j, F in grup.values():
        if j.blenderli:
            j.hazirla()
            e = j.eksik(sorted(set(F)))
            if e:
                isler.append((j.komut(e), os.path.join(j.cikti, "cizim.log"), f"{j.stil}, sahne {j.i + 1}"))
        else:
            os.makedirs(j.cikti, exist_ok=True)
    calistir(isler, isci)
    w, h, n = 960, 540, len(T)
    S = Image.new("RGB", (w * n, (h + 64) * len(stiller)), (18, 18, 20))
    d = ImageDraw.Draw(S)
    f_ = ImageFont.truetype(os.path.join(BURASI, "yazitipi", "Geist-SemiBold.ttf"), 34)
    for i, st in enumerate(stiller):
        K = Kurgu(P, st)
        d.text((24, i * (h + 64) + 13), f"{i + 1}  {STILLER[st]['ad']}", font=f_, fill=(255, 255, 255))
        for c, (_, j, f) in enumerate(A[i * n:i * n + n]):
            kay = kaynak_ac(K, {**j.s, "bas_sn": j.s.get("bas_sn", 0) + f / P["fps"]} if j.s["tur"] == "video" else j.s, P["fps"])
            k = kare_uret(K, j, kay, f)
            S.paste(Image.fromarray(K.np.clip(k, 0, 255).astype(K.np.uint8)).resize((w, h), Image.LANCZOS), (c * w, i * (h + 64) + 64))
    S.save(cikti, quality=92)
    print(f"deneme sayfası: {cikti}  ({time.time() - t0:.0f} sn)")


def galeri(oner, cikti, ac):
    """Stil kartları: örnek kareler, hangi konuya uyar, ne ister."""
    o = [q for q in (oner or "").split(",") if q]
    for q in o:
        if q not in STILLER:
            raise SystemExit(f"bilinmeyen stil: {q}. Var olanlar: {', '.join(STILLER)}")
    def gom(yol, tip):                                           # sayfanın içine gömülür: önizleme pencereleri yerel dosya yüklemez
        return f"data:{tip};base64," + base64.b64encode(open(yol, "rb").read()).decode()

    K = {}
    for a in o + [q for q in STILLER if q not in o]:
        s = STILLER[a]
        r = os.path.join(SKILL, "stiller", a + ".jpg")
        m = os.path.join(SKILL, "stiller", a + ".webm")
        gor = f'<video poster="{gom(r, "image/jpeg")}" src="{gom(m, "video/webm")}" autoplay muted loop playsinline></video>' if os.path.exists(m) else f'<img src="{gom(r, "image/jpeg")}" alt="">'
        K.setdefault("Konuna uygun" if a in o else s.get("grup", "Diğer"), []).append(f'<article{" class=oneri" if a in o else ""}>{gor}<div><h2>{html.escape(s["ad"])}{"<b>Konuna uygun</b>" if a in o else ""}</h2><p>{html.escape(s["ne"])}</p><p><strong>Uyduğu konular:</strong> {html.escape(s["konu"])}</p><p><strong>Gereken malzeme:</strong> {html.escape(s["malzeme"])}</p><code>{a}</code></div></article>')
    open(cikti, "w", encoding="utf-8").write(f"""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Kurgu stilini seç</title><style>
body{{margin:0;background:#141416;color:#f2efe8;font:17px/1.5 system-ui,sans-serif}}main{{max-width:1320px;margin:auto;padding:40px 24px}}h1{{font-size:34px;margin:0 0 6px}}header p{{color:#b9b5ab;margin:0 0 28px}}
section{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:24px}}article{{background:#1f1f22;border-radius:12px;overflow:hidden}}article.oneri{{outline:3px solid #ffb84d}}
img,video{{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}}div{{padding:18px 22px 22px}}h2{{margin:0 0 8px;font-size:23px}}h3{{font-size:24px;margin:36px 0 16px}}h2 b{{font-size:14px;color:#ffb84d;margin-left:12px}}p{{margin:0 0 8px;color:#d6d2c8}}code{{color:#ffb84d;font-size:15px}}</style>
<main><header><h1>Kurgu stilini seç</h1><p>Beğendiğin iki ya da üç stilin adını Claude'a yaz. Sonra aynı stilleri senin konunla çizip gösterecek.</p></header>{"".join(f"<h3>{html.escape(g)}</h3><section>{''.join(L)}</section>" for g, L in K.items())}</main></html>""")
    print("galeri:", cikti)
    if ac:
        webbrowser.open("file:///" + os.path.abspath(cikti).replace("\\", "/"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("is_", choices=["kontrol", "galeri", "bul", "denetle", "dene", "film"])
    p.add_argument("hedef", nargs="?")
    p.add_argument("--stil")
    p.add_argument("--stiller")
    p.add_argument("--oner")
    p.add_argument("--t", help="deneme anları, sn: 4,18")
    p.add_argument("--cikti")
    p.add_argument("--taslak", action="store_true", help="hızlı, düşük çözünürlük")
    p.add_argument("--isci", type=int, default=2, help="aynı anda çalışan Blender sayısı (8 GB ekran kartında en çok 2)")
    p.add_argument("--zorla", action="store_true")
    p.add_argument("--acma", action="store_true", help="galeriyi tarayıcıda açma")
    a = p.parse_args()
    sys.path.insert(0, BURASI)
    if a.is_ == "kontrol":
        sys.exit(0 if kontrol() else 1)
    if a.is_ == "galeri":
        galeri(a.oner, a.cikti or "stil_galerisi.html", not a.acma)
        sys.exit()
    if not a.hedef:
        p.error("plan dosyası ya da yer adı gerekli")
    if a.is_ == "bul":
        import veri
        for ad, la, lo in veri.yer_bul(a.hedef) or [("bulunamadı", 0, 0)]:
            print(f"[{la}, {lo}]  {ad}")
        sys.exit()
    P = plan_oku(a.hedef)
    st = (a.stiller or a.stil or P.get("stil") or "").split(",")
    for q in st:
        if q not in STILLER:
            p.error(f"stil seç: {', '.join(STILLER)}")
    if a.is_ == "denetle":
        sys.exit(1 if denetle(P, st[0]) else 0)
    if a.is_ == "dene":
        dene(P, st, a.cikti or os.path.join(P["_kok"], P["_ad"] + "_stiller.jpg"), [float(x) for x in a.t.split(",")] if a.t else None, a.isci)
    else:
        film(P, st[0], a.cikti or os.path.join(P["_kok"], f"{P['_ad']}_{st[0]}{'_taslak' if a.taslak else ''}.mp4"), a.taslak, a.isci, a.zorla)
