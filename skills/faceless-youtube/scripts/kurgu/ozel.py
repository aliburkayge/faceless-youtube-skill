"""Kullanıcının kendi Blender sahnesi (referanstan çıkarılan stil için). stil.py çağırır.
Dosyada şu işlev olmalı:   def kur(s, sahne): ...  return ayar      ayar(t) her karede çağrılır."""
import importlib.util, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak

IS = ortak.json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
S = IS["sahne"]
s = ortak.kur(IS["ornek"], IS["olcek"], IS["fps"], S.get("gorunum", "Standard"), S.get("bak"))
b = importlib.util.spec_from_file_location("sahne", S["dosya"])
m = importlib.util.module_from_spec(b)
b.loader.exec_module(m)
ayar = getattr(m, S.get("islev", "kur"))(s, S)
if not callable(ayar) or not s.camera:
    raise SystemExit("kur(s, sahne) bir ayar(t) işlevi döndürmeli ve ortak.kamera(s) ile kamera kurmalı")
ortak.cizdir(s, IS["kareler"], ayar, IS["cikti"])
