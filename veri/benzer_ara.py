"""Cümle dosyalarında birbirine çok benzeyen cümleleri (aynı durum / aynı iddia) bulur.

Kullanım (depo kökünden):
  python3 -I veri/benzer_ara.py veri/cumleler/NN.json      # NN'deki cümleleri diğer tüm dosyalarla karşılaştırır
  python3 -I veri/benzer_ara.py                             # tüm dosyalar birbiriyle (özet)
Ölçü: içerik sözcüklerinin (kök: ilk 5 harf) Jaccard benzerliği; kartın kendi sözcüğü sayılmaz. Eşik 0,30.
"""
import glob, json, re, sys

DOLGU = set("""a an the of in on at to for from by with about as into than then that this these those which who whom whose what when where
while because although though since so such and or but not no nor if unless whether many much more most some any all each every other
another both either neither its it their they them he she his her we our you your i my me be is are was were been being have has had do does
did can could may might will would shall should must also only even still very often usually several few one two three first new one's
there here how why after before during over under between among through without within up out down off""".split())


def kokler(metin, haric):
    s = re.sub(r"[{}]|----", " ", metin.lower())
    return {w[:5] for w in re.findall(r"[a-z]+", s) if len(w) > 2 and w not in DOLGU and w[:5] not in haric}


def yukle(yol):
    out = []
    for c in json.load(open(yol, encoding="utf-8")):
        haric = {w[:5] for w in re.findall(r"[a-z]+", c["id"].split("|")[1].lower())}
        for ad in ("o", "s"):
            out.append((yol.rsplit("/", 1)[-1], c["id"], ad, c[ad]["en"], kokler(c[ad]["en"], haric)))
    return out


def benzerlik(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


dosyalar = sorted(glob.glob("veri/cumleler/*.json"))
hedef = sys.argv[1] if len(sys.argv) > 1 else None
ESIK = 0.30
tum = [x for f in dosyalar for x in yukle(f)]
if hedef:
    yeni = yukle(hedef)
    ad = hedef.rsplit("/", 1)[-1]
    eski = [x for x in tum if x[0] != ad]
    bulunan = 0
    for y in yeni:
        en = max(eski, key=lambda e: benzerlik(y[4], e[4]))
        b = benzerlik(y[4], en[4])
        if b >= ESIK:
            bulunan += 1
            print(f"{b:.2f}  {y[1]} {y[2]}: {y[3]}\n      ~ {en[0]} {en[1]} {en[2]}: {en[3]}\n")
    print(f"{ad}: {bulunan} benzer cümle (eşik {ESIK})")
else:
    ciftler = []
    for i, x in enumerate(tum):
        for y in tum[i + 1:]:
            if x[1] != y[1]:
                b = benzerlik(x[4], y[4])
                if b >= ESIK:
                    ciftler.append((b, x, y))
    ciftler.sort(key=lambda t: -t[0])
    for b, x, y in ciftler[:40]:
        print(f"{b:.2f}  {x[0]} {x[1]} {x[2]}: {x[3]}\n      ~ {y[0]} {y[1]} {y[2]}: {y[3]}\n")
    print(f"toplam {len(tum)} cümle, {len(ciftler)} benzer çift (eşik {ESIK})")
