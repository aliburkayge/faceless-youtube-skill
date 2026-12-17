"""Script ile bitmiş videonun transkriptini kelime kelime karşılaştır.
Kullanım: python metin_kiyas.py script.txt transkript.txt [--esik 95]
Transkript: Whisper çıktısı (düz metin; zaman damgaları otomatik atılır)."""
import argparse, difflib, re, sys

p = argparse.ArgumentParser()
p.add_argument("script")
p.add_argument("transkript")
p.add_argument("--esik", type=float, default=95.0)
a = p.parse_args()


def words(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"\[[^\]]*\]", " ", t)                  # [0:12] zaman damgaları, [serious] etiketleri
    t = re.sub(r"\d+:\d+(:\d+)?([.,]\d+)?\s*-->.*", " ", t)  # srt satırları
    return re.findall(r"[\w'’]+", t.lower())


s, w = words(a.script), words(a.transkript)
sm = difflib.SequenceMatcher(None, s, w, autojunk=False)
oran = sm.ratio() * 100
print(f"Benzerlik: %{oran:.1f}  (script {len(s)} kelime, transkript {len(w)} kelime)  eşik %{a.esik:.0f}")
sorun = 0
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        continue
    a_, b_ = " ".join(s[i1:i2]), " ".join(w[j1:j2])
    if op == "delete" and i2 - i1 >= 4:
        print(f"ATLANDI   : {a_[:120]}"); sorun += 1
    elif op == "insert" and j2 - j1 >= 4:
        print(f"FAZLA/TEKRAR: {b_[:120]}"); sorun += 1
    elif op == "replace" and max(i2 - i1, j2 - j1) >= 2:
        print(f"DEĞİŞTİ   : '{a_[:60]}' → '{b_[:60]}'"); sorun += 1
print(f"\n{sorun} dikkat noktası. Rakam ve bileşik kelime farkları çoğu zaman Whisper yazımıdır; şüpheliyi dinle.")
sys.exit(0 if oran >= a.esik else 1)
