"""API anahtarları takılı ve çalışıyor mu? Anahtarın kendisini asla yazdırmaz.
Kullanım: python anahtar.py"""
import json, os, sys, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import _yt


def dene(url, baslik):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", **baslik}), timeout=20) as r:
            return json.load(r), ""
    except urllib.error.HTTPError as e:
        g = e.read().decode("utf-8", "ignore")
        if "quota" in g.lower():
            return {}, "tamam ama günlük kota dolu"
        if "has not been used" in g or "SERVICE_DISABLED" in g:
            return None, "YouTube Data API v3 etkinleştirilmemiş"
        return None, f"reddedildi (kod {e.code}): anahtar eksik kopyalanmış, kısıtlanmış ya da silinmiş olabilir"
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        return None, f"siteye ulaşılamadı ({type(e).__name__})"


yt, ses = _yt.ortam("YOUTUBE_API_KEY"), _yt.ortam("AI33_API_KEY")
if not yt:
    print("YouTube : YOK      references/00-kurulum.md, 1. anahtar")
else:
    r, h = dene(_yt.API + "videoCategories?part=snippet&regionCode=US", {"X-goog-api-key": yt})
    print("YouTube :", "HATA     " + h if r is None else "TAMAM    " + h)
if not ses:
    print("AI33    : YOK      references/00-kurulum.md, 2. anahtar (yalnız seslendirme için gerekir)")
else:
    r, h = dene("https://api.ai33.pro/v1/credits", {"xi-api-key": ses})
    ok = r is not None and "credits" in r
    print("AI33    :", f"TAMAM    kalan kredi {r['credits']:,}" if ok else "HATA     " + (h or "beklenmeyen cevap"))
