"""Niş keşfi: çok sayıda aday terimi tarar, her biri için talep ve "yeni gelen kazanabiliyor mu" ölçüsünü çıkarır.
Kullanıcı niş vermez; terimleri Claude üretir (hedef dilde, yüzsüz formata uygun) ve bu betiğe verir.

Kullanım:
  python nis_kesfet.py --terimler terimler.txt --dil de --bolge DE --gun 90
  python nis_kesfet.py "terim 1" "terim 2" ... --dil en
terimler.txt: her satır "niş adı | arama terimi" (niş adı aynı olan terimler birlikte puanlanır) ya da yalnız terim.

Ölçüler (terim başına, son --gun gün içinde yayımlanmış 20 dk+ videolar):
  medyan     : izlenmeye göre ilk 50 videonun medyanı (talep)
  100K+      : 100 bin üstü video sayısı
  küçük pay  : 100K+ videoların kaçı 100 binden az aboneli kanallarda (bağımsız/yeni gelen kazanabiliyor mu)
  yeni kanal : ≤ --yas günlük, ≥ --min-video uzun videolu, ortalaması ≥ --min-ort olan kanal sayısı
Kota: terim başına 1 arama isteği (günde 100 istek) + birkaç birim. Arama kotası dolarsa bütün terimler
yt-dlp ile baştan aranır; böylece tablodaki her niş aynı yöntemle ölçülür."""
import argparse, concurrent.futures as cf, datetime as dt, json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import _yt

p = argparse.ArgumentParser()
p.add_argument("terimler_arg", nargs="*")
p.add_argument("--terimler", help="dosya: her satır 'niş | terim' ya da 'terim'")
p.add_argument("--dil", default=None, help="relevanceLanguage (en, de, tr, es ...)")
p.add_argument("--bolge", default=None, help="regionCode (US, DE, TR ...)")
p.add_argument("--gun", type=int, default=90, help="video yayın aralığı")
p.add_argument("--yas", type=int, default=180, help="'yeni kanal' en fazla kaç günlük")
p.add_argument("--min-video", type=int, default=5)
p.add_argument("--min-ort", type=int, default=3500)
p.add_argument("--json", help="ham sonuçları yaz")
a = p.parse_args()

pairs = []
if a.terimler:
    for line in open(a.terimler, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        nis, _, terim = line.partition("|") if "|" in line else (line, "", line)
        pairs.append((nis.strip(), terim.strip()))
pairs += [(t, t) for t in a.terimler_arg]
if not pairs:
    sys.exit("Terim yok. Claude'dan hedef dilde 20-40 aday terim üretmesini iste, dosyaya yaz.")

now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
kanal_cache, yeni_cache = {}, {}


def kanal_bilgi(ids):
    eksik = [i for i in ids if i not in kanal_cache]
    if eksik:
        kanal_cache.update(_yt.channels(eksik))
    return {i: kanal_cache[i] for i in ids if i in kanal_cache}


def yeni_mi(cid, c):
    if cid in yeni_cache:
        return yeni_cache[cid]
    sonuc = None
    yas = (now - dt.datetime.strptime(c["acilis"], "%Y-%m-%d")).days
    if yas <= a.yas and a.min_video <= c["video_sayisi"] <= 60:
        vids = [v for v in _yt.videos(_yt.upload_ids(c["uploads"], limit=60)) if v["sure_sn"] >= 181]
        if len(vids) >= a.min_video:
            ort = sum(v["izlenme"] for v in vids) / len(vids)
            if ort >= a.min_ort:
                sonuc = {"kanal": c["ad"], "gun": yas, "video": len(vids), "ort": int(ort)}
    yeni_cache[cid] = sonuc
    return sonuc


def ara(terim):
    return _yt.ara(terim, a.gun, a.dil, a.bolge, "long")


BULUNAN = {}
for _, terim in pairs:
    BULUNAN[terim] = ara(terim)
    if _yt.YEDEK:                                            # yöntem karışmasın: hepsi yedek yoldan, dörder dörder
        with cf.ThreadPoolExecutor(4) as e:
            T = list(dict.fromkeys(t for _, t in pairs))
            BULUNAN = dict(zip(T, e.map(ara, T)))
        break

def olc(p):
    nis, terim = p
    vids = _yt.dilde(_yt.videos(BULUNAN[terim]), a.dil)
    chs = kanal_bilgi({v["kanal_id"] for v in vids})
    big = [v for v in vids if v["izlenme"] >= 100_000]
    kucuk = [v for v in big if chs.get(v["kanal_id"], {}).get("abone", 0) < 100_000]
    yeniler = [y for cid in chs if (y := yeni_mi(cid, chs[cid]))]
    return {"nis": nis, "terim": terim, "video": len(vids),
            "medyan": int(_yt.median([v["izlenme"] for v in vids])),
            "100K+": len(big), "kucuk_pay": round(len(kucuk) / len(big), 2) if big else 0,
            "yeni_kanal": len(yeniler), "yeniler": yeniler}


sonuclar = []
with cf.ThreadPoolExecutor(8) as e:
    for i, s in enumerate(e.map(olc, pairs), 1):
        sonuclar.append(s)
        print(f"[{i}/{len(pairs)}] {s['terim']}: medyan {s['medyan']:,} · 100K+ {s['100K+']} · yeni {s['yeni_kanal']}", file=sys.stderr, flush=True)

# niş bazında topla
nisler = {}
for s in sonuclar:
    n = nisler.setdefault(s["nis"], {"nis": s["nis"], "terim": 0, "medyanlar": [], "100K+": 0, "kucuk": [], "yeni": {}})
    n["terim"] += 1
    n["medyanlar"].append(s["medyan"])
    n["100K+"] += s["100K+"]
    n["kucuk"].append(s["kucuk_pay"])
    for y in s["yeniler"]:
        n["yeni"][y["kanal"]] = y
rows = []
for n in nisler.values():
    med = int(_yt.median(n["medyanlar"]))
    kucuk = round(sum(n["kucuk"]) / len(n["kucuk"]), 2)
    yeni = len(n["yeni"])
    # puan: talep (medyan, log ölçek) + yeni gelenin kazanabilmesi (küçük kanal payı, yeni kanal sayısı)
    puan = round(math.log10(max(med, 1)) * 10 * 0.4 + kucuk * 100 * 0.3 + min(yeni, 10) * 10 * 0.3, 1)
    rows.append({"puan": puan, "niş": n["nis"][:40], "terim": n["terim"], "medyan": f"{med:,}",
                 "100K+": n["100K+"], "küçük pay": f"%{int(kucuk * 100)}", "yeni kanal": yeni,
                 "örnek yeni kanal": ", ".join(sorted(n["yeni"], key=lambda k: -n["yeni"][k]["ort"])[:2])[:50]})
rows.sort(key=lambda r: -r["puan"])
print(f"\nNiş keşfi · son {a.gun} gün · 20 dk+ · {len(pairs)} terim · {len(rows)} niş\n")
_yt.table(rows, ["puan", "niş", "terim", "medyan", "100K+", "küçük pay", "yeni kanal", "örnek yeni kanal"])
if _yt.YEDEK: print("\nArama yolu: yt-dlp (API arama kotası dolu). API ile yapılmış eski bir tabloyla kıyaslama.")
print("\npuan = %40 talep (medyan, log) + %30 küçük kanal payı + %30 yeni kanal sayısı (10'da tavan).")
print("Sonraki adım: ilk 3 nişi nis_olc.py ile 12 ayda ölç, yeni kanallarını kanal_kat.py ile incele.")
if a.json:
    json.dump(sonuclar, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
