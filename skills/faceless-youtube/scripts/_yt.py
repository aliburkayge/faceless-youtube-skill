"""Ortak YouTube Data API v3 yardımcısı (yalnız standart kütüphane).
Anahtar YOUTUBE_API_KEY ortam değişkeninden okunur."""
import json, os, re, sys, statistics, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3/"


def key():
    k = os.environ.get("YOUTUBE_API_KEY")
    if not k:
        sys.exit("YOUTUBE_API_KEY ortam değişkeni yok. Google Cloud > YouTube Data API v3 > API anahtarı.")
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
            sys.exit("Günlük API kotası doldu (Pasifik gece yarısı sıfırlanır).")
        sys.exit(f"API hatası {e.code}: {body[:300]}")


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
                "izlenme": int(it.get("statistics", {}).get("viewCount", 0)),
                "sure_sn": seconds(it["contentDetails"].get("duration")),
                "kapak": (it["snippet"].get("thumbnails", {}).get("high") or it["snippet"].get("thumbnails", {}).get("default", {})).get("url"),
            })
    return out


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
