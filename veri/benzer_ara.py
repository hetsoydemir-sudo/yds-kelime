"""Cümle dosyalarında birbirine çok benzeyen cümleleri (aynı durum / aynı iddia) bulur.

Kullanım (depo kökünden):
  python3 -I veri/benzer_ara.py veri/cumleler/NN.json      # NN'deki cümleleri diğer tüm dosyalarla karşılaştırır
  python3 -I veri/benzer_ara.py                             # tüm dosyalar birbiriyle (özet)
Ölçüler: (1) içerik sözcüklerinin (kök: ilk 5 harf) Jaccard benzerliği, eşik 0,30; (2) "ikili": art arda gelen içerik
kökü çiftlerinden ortak olanların sayısı, eşik 3 — uzun cümlelerde aynı iddiayı (Jaccard'ın kaçırdığı) yakalar
("teachers reported a noticeable ---- in pupils' concentration"). Kartın kendi sözcüğü sayılmaz.
"""
import glob, json, re, sys

DOLGU = set("""a an the of in on at to for from by with about as into than then that this these those which who whom whose what when where
while because although though since so such and or but not no nor if unless whether many much more most some any all each every other
another both either neither its it their they them he she his her we our you your i my me be is are was were been being have has had do does
did can could may might will would shall should must also only even still very often usually several few one two three first new one's
there here how why after before during over under between among through without within up out down off""".split())


def kokdizi(metin, haric):
    s = re.sub(r"[{}]|----", " ", metin.lower())
    return [w[:5] for w in re.findall(r"[a-z]+", s) if len(w) > 2 and w not in DOLGU and w[:5] not in haric]


def kokler(metin, haric):
    return set(kokdizi(metin, haric))


def ikililer(metin, haric):
    d = kokdizi(metin, haric)
    return set(zip(d, d[1:]))


def yukle(yol):
    out = []
    for c in json.load(open(yol, encoding="utf-8")):
        haric = {w[:5] for w in re.findall(r"[a-z]+", c["id"].split("|")[1].lower())}
        for ad in ("o", "s"):
            out.append((yol.rsplit("/", 1)[-1], c["id"], ad, c[ad]["en"], kokler(c[ad]["en"], haric),
                        ikililer(c[ad]["en"], haric)))
    return out


def benzerlik(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


dosyalar = sorted(glob.glob("veri/cumleler/*.json"))
hedef = sys.argv[1] if len(sys.argv) > 1 else None
ESIK = 0.30
ESIK_IKILI = 3
tum = [x for f in dosyalar for x in yukle(f)]
if hedef:
    yeni = yukle(hedef)
    ad = hedef.rsplit("/", 1)[-1]
    eski = [x for x in tum if x[0] != ad]
    bulunan = 0
    for y in yeni:
        en = max(eski, key=lambda e: benzerlik(y[4], e[4]))
        b = benzerlik(y[4], en[4])
        ik = max(eski, key=lambda e: len(y[5] & e[5]))
        n = len(y[5] & ik[5])
        if b >= ESIK or n >= ESIK_IKILI:
            bulunan += 1
            print(f"{b:.2f}  {y[1]} {y[2]}: {y[3]}\n      ~ {en[0]} {en[1]} {en[2]}: {en[3]}")
            if n >= ESIK_IKILI and ik is not en:
                print(f"  ikili={n} ~ {ik[0]} {ik[1]} {ik[2]}: {ik[3]}")
            elif n >= ESIK_IKILI:
                print(f"  (ikili={n})")
            print()
    print(f"{ad}: {bulunan} benzer cümle (Jaccard eşiği {ESIK}, ortak ikili eşiği {ESIK_IKILI})")
else:
    ciftler = []
    for i, x in enumerate(tum):
        for y in tum[i + 1:]:
            if x[1] != y[1]:
                b = benzerlik(x[4], y[4])
                n = len(x[5] & y[5])
                if b >= ESIK or n >= ESIK_IKILI:
                    ciftler.append((b, n, x, y))
    ciftler.sort(key=lambda t: -(t[0] + 0.1 * t[1]))
    for b, n, x, y in ciftler[:40]:
        print(f"{b:.2f} ikili={n}  {x[0]} {x[1]} {x[2]}: {x[3]}\n      ~ {y[0]} {y[1]} {y[2]}: {y[3]}\n")
    print(f"toplam {len(tum)} cümle, {len(ciftler)} benzer çift (Jaccard ≥ {ESIK} ya da ortak ikili ≥ {ESIK_IKILI})")
