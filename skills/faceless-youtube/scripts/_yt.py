"""Ortak YouTube Data API v3 yardımcısı (yalnız standart kütüphane).
Anahtar YOUTUBE_API_KEY ortam değişkeninden okunur."""
import base64, datetime, importlib.util, json, os, re, shutil, statistics, subprocess, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3/"


YEDEK = False          # arama kotası dolunca True olur: aramalar yt-dlp ile yapılır


class KotaDoldu(SystemExit):
    pass


def ytdlp():
    """yt-dlp komutu; PATH'te yoksa bu Python'a kurulu modül, o da yoksa None."""
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    return [sys.executable, "-m", "yt_dlp"] if importlib.util.find_spec("yt_dlp") else None


def ortam(ad):
    """Ortam değişkeni; Windows'ta setx ile yeni eklenmişse açık oturum görmez, kullanıcı ayarından okunur."""
    if os.environ.get(ad) or os.name != "nt":
        return os.environ.get(ad, "").strip()
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return str(winreg.QueryValueEx(k, ad)[0]).strip()
    except OSError:
        return ""


def key():
    k = ortam("YOUTUBE_API_KEY")
    if not k:
        sys.exit("YOUTUBE_API_KEY ortam değişkeni yok. Adımlar: references/00-kurulum.md")
    return k


def api(endpoint, **params):
    params["key"] = key()
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")
        if "quotaExceeded" in body or (e.code == 429 and "Quota exceeded" in body):
            raise KotaDoldu("Günlük API kotası doldu (Pasifik gece yarısı sıfırlanır)." + ("" if endpoint != "search" else " Arama için yedek yol: pip install yt-dlp"))
        sys.exit(f"API hatası {e.code}: {body[:300]}")


def _yedek_ara(terim, gun, dil, sure, adet):
    """YouTube arama sayfası: izlenmeye göre sıralı, tarih ve süre filtreli. API arama kotası harcamaz."""
    f = bytes([8, 4 if gun <= 30 else 5, 16, 1]) + (bytes([24, {"long": 2, "medium": 3}[sure]]) if sure else b"")
    sp = base64.b64encode(bytes([8, 3, 18, len(f)]) + f).decode()
    u = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": terim, "sp": sp})
    son = adet if gun <= 30 or gun >= 330 else min(adet * 4, 200)       # filtre "bu yıl": fazlasını alıp tarihe göre süz
    k = ytdlp() + ["--flat-playlist", "--no-warnings", "--playlist-end", str(son), "--print", "id"]
    if dil:
        k += ["--extractor-args", f"youtube:lang={dil}"]
    s = subprocess.run(k + [u], capture_output=True, text=True, timeout=120)
    ids = s.stdout.split()
    if s.returncode and not ids:
        raise SystemExit("yt-dlp araması başarısız: " + s.stderr.strip()[-200:])
    esik = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=gun)).strftime("%Y-%m-%d")
    v = sorted((x for x in videos(ids) if x["tarih"] >= esik), key=lambda x: -x["izlenme"])
    return [x["id"] for x in v[:adet]]


def ara(terim, gun, dil=None, bolge=None, sure=None, adet=50):
    """İzlenmeye göre video kimlikleri. Önce API; arama kotası (günde 100 istek) dolunca yt-dlp."""
    global YEDEK
    if not YEDEK:
        basla = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=gun)).strftime("%Y-%m-%dT%H:%M:%SZ")
        q = dict(part="id", q=terim, type="video", order="viewCount", publishedAfter=basla, maxResults=min(adet, 50))
        if sure: q["videoDuration"] = sure
        if dil: q["relevanceLanguage"] = dil
        if bolge: q["regionCode"] = bolge
        ids = []
        try:
            while len(ids) < adet:
                r = api("search", **q)
                ids += [i["id"]["videoId"] for i in r.get("items", [])]
                if not r.get("nextPageToken"):
                    break
                q["pageToken"] = r["nextPageToken"]
            return ids[:adet]
        except KotaDoldu:
            if not ytdlp():
                raise
            YEDEK = True
            print("not: API arama kotası dolu, aramalar yt-dlp ile yapılıyor", file=sys.stderr)
    return _yedek_ara(terim, gun, dil, sure, adet)


def chunks(xs, n=50):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def seconds(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def videos(ids):
    out = []
    for part in chunks(list(ids)):
        r = api("videos", part="snippet,statistics,contentDetails", id=",".join(part), maxResults=50)
        for it in r.get("items", []):
            out.append({
                "id": it["id"],
                "baslik": it["snippet"]["title"],
                "kanal": it["snippet"]["channelTitle"],
                "kanal_id": it["snippet"]["channelId"],
                "tarih": it["snippet"]["publishedAt"][:10],
                "ses_dili": (it["snippet"].get("defaultAudioLanguage") or "")[:2].lower(),
                "izlenme": int(it.get("statistics", {}).get("viewCount", 0)),
                "sure_sn": seconds(it["contentDetails"].get("duration")),
                "kapak": (it["snippet"].get("thumbnails", {}).get("high") or it["snippet"].get("thumbnails", {}).get("default", {})).get("url"),
            })
    return out


def dilde(vids, dil):
    """Sesi başka dilde olduğu bilinen videoları eler (arama dil süzgeci yalnız öneridir). Dili yazılmamış video kalır."""
    return [v for v in vids if not dil or v["ses_dili"] in ("", "zx", "un", dil[:2].lower())]


def channels(ids):
    out = {}
    for part in chunks(list(ids)):
        r = api("channels", part="snippet,statistics,contentDetails", id=",".join(part), maxResults=50)
        for it in r.get("items", []):
            out[it["id"]] = {
                "ad": it["snippet"]["title"],
                "acilis": it["snippet"]["publishedAt"][:10],
                "abone": int(it["statistics"].get("subscriberCount", 0)),
                "video_sayisi": int(it["statistics"].get("videoCount", 0)),
                "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"],
            }
    return out


def resolve_channel(handle_or_id):
    s = handle_or_id.strip().rstrip("/").split("/")[-1]
    if s.startswith("UC") and len(s) == 24:
        return s
    r = api("channels", part="id", forHandle=s if s.startswith("@") else "@" + s)
    items = r.get("items") or []
    if not items:
        sys.exit(f"Kanal bulunamadı: {handle_or_id}")
    return items[0]["id"]


def upload_ids(uploads_playlist, limit=200):
    ids, token = [], None
    while len(ids) < limit:
        p = {"part": "contentDetails", "playlistId": uploads_playlist, "maxResults": 50}
        if token:
            p["pageToken"] = token
        r = api("playlistItems", **p)
        ids += [it["contentDetails"]["videoId"] for it in r.get("items", [])]
        token = r.get("nextPageToken")
        if not token:
            break
    return ids[:limit]


def long_videos(channel_id, son=40, min_sn=181):
    ch = channels([channel_id])[channel_id]
    vids = [v for v in videos(upload_ids(ch["uploads"], limit=son * 3)) if v["sure_sn"] >= min_sn]
    return ch, vids[:son]


def median(xs):
    return statistics.median(xs) if xs else 0


def table(rows, cols):
    w = {c: max(len(str(c)), *(len(str(r.get(c, ""))) for r in rows)) if rows else len(c) for c in cols}
    print(" | ".join(str(c).ljust(w[c]) for c in cols))
    print("-|-".join("-" * w[c] for c in cols))
    for r in rows:
        print(" | ".join(str(r.get(c, "")).ljust(w[c]) for c in cols))
