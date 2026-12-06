"""Cümle üretimini partilere böler (girdi: veri/cumle_kartlari.json; çıktı: veri/cumle_girdi/<dalga>-NN.json).

Sıra, kuzenin Cümle içi modunda yeni kartlarla karşılaşacağı sıradır: uygulamanın kendi yeniKartlar() fonksiyonu
bütün havuz kartları cümleliymiş gibi tarayıcıda çalıştırılır (4 karttan 3'ü listelerden, 1'i çekirdek desteden).
Zaten yazılmış kartlar (veri/cumleler/*.json) atlanır.

Kullanım (yerel sunucu açık olmalı):
    .venv/bin/python -I veri/cumle_partiler.py dalga1 500 50     # ilk 500 kart, 50'şerlik partiler
    .venv/bin/python -I veri/cumle_partiler.py dalga2 0 60       # 0 = kalan hepsi
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

KOK = pathlib.Path(__file__).resolve().parent
ad, adet, boy = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
URL = sys.argv[4] if len(sys.argv) > 4 else "http://localhost:8765/"

kartlar = {k["id"]: k for k in json.loads((KOK / "cumle_kartlari.json").read_text(encoding="utf-8"))}
yazilmis = set()
for f in (KOK / "cumleler").glob("*.json"):
    yazilmis |= {g["id"] for g in json.loads(f.read_text(encoding="utf-8"))}

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True)
    p = b.new_page()
    p.goto(URL)
    p.wait_for_function("typeof KARTLAR !== 'undefined' && KARTLAR.length > 0 && LISTELER.length > 0")
    sira = p.evaluate("""(ids) => {
      const havuz = new Set(ids);
      for (const k of KARTLAR) if (havuz.has(k.id)) k.ex = {};
      S.cm = {}; S.settings.mod = 'cumle'; CUMLE_SAY = havuz.size;
      return yeniKartlar(havuz.size).map(k => k.id);
    }""", list(kartlar))
    b.close()

assert len(sira) == len(kartlar), (len(sira), len(kartlar))
kalan = [i for i in sira if i not in yazilmis]
secilen = kalan[: adet or len(kalan)]
# Parti içinde benzer türler yan yana (tutarlılık için), partiler sıraya göre
yer = {i: n for n, i in enumerate(secilen)}
secilen.sort(key=lambda i: (kartlar[i]["t"], yer[i]))
(KOK / "cumle_girdi").mkdir(exist_ok=True)
partiler = [secilen[i:i + boy] for i in range(0, len(secilen), boy)]
for n, parti in enumerate(partiler, 1):
    (KOK / "cumle_girdi" / f"{ad}-{n:02d}.json").write_text(
        json.dumps([kartlar[i] for i in parti], ensure_ascii=False, indent=1), encoding="utf-8")
tur = {}
for i in secilen:
    tur[kartlar[i]["tur"]] = tur.get(kartlar[i]["tur"], 0) + 1
print(f"{len(secilen)} kart ({len(yazilmis)} zaten yazılmış atlandı), {len(partiler)} parti: {ad}-01 … {ad}-{len(partiler):02d}")
print("türler:", tur)
