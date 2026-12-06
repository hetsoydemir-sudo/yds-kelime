"""Partideki her tek kelimelik kart için, o kelimeyi içeren ayrı (çok kelimeli) kartları listeler.
Kullanım: python3 -I kalip_ara.py veri/cumle_girdi/NN.json   (depo kökünden)"""
import json, re, sys

kartlar = json.load(open("docs/data.json", encoding="utf-8"))["kartlar"]
cok = [k for k in kartlar if " " in k["en"].strip()]
kelimeler = lambda s: set(re.findall(r"[a-z]+", s.lower()))
for c in json.load(open(sys.argv[1], encoding="utf-8")):
    en = c["id"].split("|")[1]
    if " " in en.strip():
        continue
    es = [k["id"] for k in cok if en.lower() in kelimeler(k["en"])]
    if es:
        print(f"{c['id']}: {', '.join(es[:12])}{' …' if len(es) > 12 else ''}")
