"""Kuzenin üç kelime listesi (Word) → veri/listeler.json

Sıra kararı: YDS Common Vocab → Akındil Verb Set → Alp HC (temelden ileriye).
Akındil'de eş anlam grupları dosyada işaretli değil; sınırlar elle belirlendi (GRUP_BASLARI).
"""
import json
import re
import subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parent
LISTE_DIR = KOK / "listeler"

# Akındil: her eş anlam grubunun ilk maddesinin sırası (0'dan; dosyadaki madde sırası)
GRUP_BASLARI = [
    0, 6, 11, 18, 25, 30, 38, 44, 51,                         # set 1
    57, 64, 69, 76, 82, 86, 96, 102,                          # set 2
    107, 112, 116, 121, 126, 133, 136, 141, 146, 152, 162,    # set 3
    169, 176, 182, 188, 193, 198, 204, 209, 215,              # set 4
    221, 230, 237, 243, 248, 255, 259, 262, 266,              # set 5
    270, 274, 278, 281, 287, 294, 298, 304, 309, 314,         # set 6
    318, 321, 325, 327, 331, 337, 342, 347, 352, 359,         # set 7
    364, 369, 375, 378, 383, 390, 396, 399, 401, 406, 408, 413,  # set 8
]
YAZIM = {"fufil": "fulfil"}            # dosyadaki yazım hataları
# Parantezi seçenekte cevabı ele veren maddeler (tr2en'de tek parantezli şık olurdu)
EN_DUZELT = {"split (up)": "split up", "back (up)": "back up"}
ATLA = {("b", "Fiiller", "widespread")}  # dosyanın kendisi "fiil değildir" diyor; sıfatlarda zaten var
B_BOLUM = {None: "Fiiller", "2.": "İsimler", "3.": "Sıfatlar", "4.": "Zarflar", "5.": "Phrasal verb'ler"}
C_BOLUM = {1: "Fiiller", 2: "İsimler", 3: "Sıfatlar", 4: "Zarflar", 7: "Phrasal verb'ler"}  # anlamın durduğu sütun
BOLUM_TUR = {"Fiiller": "f", "İsimler": "i", "Sıfatlar": "s", "Zarflar": "z", "Phrasal verb'ler": "ph"}


def md(dosya):
    return subprocess.run(["zsh", "-lc", f"markitdown '{dosya}'"], capture_output=True, text=True, check=True).stdout


def kucuk_en(s):
    s = s.strip().strip("*").strip()
    s = re.sub(r"\s+", " ", s)
    s = s[0].lower() + s[1:] if s[:1].isupper() and not s[1:2].isupper() else s
    w = s.split(" ", 1)
    w[0] = YAZIM.get(w[0].lower(), w[0])
    s = " ".join(w)
    return EN_DUZELT.get(s, s)


def tr_duzelt(s):
    """Her anlam öbeğinin ilk harfini küçült (Türkçe kurallarıyla), boşlukları toparla."""
    s = re.sub(r"\s+", " ", s.strip().strip("*").strip())
    s = re.sub(r"(^|[,;]\s*)-\s+", r"\1", s)   # '- olduğunu öne sürmek' → 'olduğunu öne sürmek'
    def kucult(m):
        b = m.group(2)
        k = {"I": "ı", "İ": "i"}.get(b, b.lower())
        return m.group(1) + k
    return re.sub(r"(^|[,;]\s*)([A-ZÇĞİÖŞÜÂÎÛ])(?=[a-zçğıöşüâîû])", kucult, s)


def akindil():
    ogeler, bolum = [], None
    for l in md(LISTE_DIR / "akindil-verb-set.docx").splitlines():
        l = l.strip()
        m = re.match(r"^\*\*VERB SET (\d+)\*\*$", l)
        if m:
            bolum = f"Verb set {m[1]}"; continue
        m = re.match(r"^\*\*(.+?):\*\*\s*(.*)$", l)
        if m:
            ogeler.append({"en": kucuk_en(m[1]), "tr": tr_duzelt(m[2]), "b": bolum, "pos": "f" if " " not in m[1].strip() else "ph"})
    assert len(ogeler) == 417, len(ogeler)
    g = -1
    for i, o in enumerate(ogeler):
        if i in GRUP_BASLARI:
            g += 1
        o["g"] = g
    return ogeler


def tablo_satirlari(metin):
    for l in metin.splitlines():
        l = l.strip()
        if l.startswith("|") and "---" not in l:
            yield [c.strip().strip("*").strip() for c in l.strip("|").split("|")], l
        else:
            yield None, l


def common():
    ogeler, bolum = [], None
    for hucre, l in tablo_satirlari(md(LISTE_DIR / "yds-common-vocab.docx")):
        if hucre is None:
            m = re.match(r"^\*\*(\d+\.)\*\*$", l)
            if m:
                bolum = m[1]
            continue
        dolu = [c for c in hucre if c]
        if len(dolu) >= 2:
            b = B_BOLUM[bolum]
            ogeler.append({"en": kucuk_en(dolu[0]), "tr": tr_duzelt(dolu[1]), "b": b, "pos": BOLUM_TUR[b]})
    assert len(ogeler) == 207, len(ogeler)
    return ogeler


def alp():
    ogeler = []
    for hucre, l in tablo_satirlari(md(LISTE_DIR / "alp-hc-yeni-liste.docx")):
        if hucre is None:
            continue
        idx = [i for i, c in enumerate(hucre) if c]
        if len(idx) >= 2:
            b = C_BOLUM[idx[1]]
            ogeler.append({"en": kucuk_en(hucre[idx[0]]), "tr": tr_duzelt(hucre[idx[1]]), "b": b, "pos": BOLUM_TUR[b]})
    assert len(ogeler) == 313, len(ogeler)
    return ogeler


def main():
    listeler = [
        {"id": "b", "ad": "YDS Common Vocab", "kisa": "Common Vocab", "ogeler": common()},
        {"id": "a", "ad": "Akındil Verb Set", "kisa": "Akındil", "ogeler": akindil()},
        {"id": "c", "ad": "Alp HC Yeni Liste", "kisa": "Alp HC", "ogeler": alp()},
    ]
    for L in listeler:
        L["ogeler"] = [o for o in L["ogeler"] if (L["id"], o["b"], o["en"]) not in ATLA]
    (KOK / "listeler.json").write_text(json.dumps(listeler, ensure_ascii=False, indent=1))
    for L in listeler:
        print(L["ad"], len(L["ogeler"]), sorted({o["b"] for o in L["ogeler"]}))
    print("Akındil grup sayısı:", len({o["g"] for o in listeler[1]["ogeler"]}))


if __name__ == "__main__":
    main()
