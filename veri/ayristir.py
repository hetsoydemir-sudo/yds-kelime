"""PDF'teki 9 tabloyu satır satır ayrıştırır → veri/ham.json

Sütunlar sayfa başlığındaki "Sıra" satırının x konumlarından bulunur; her satır
"Sıra" sütununda bir sayıyla başlar, bir sonraki satıra kadar olan sözcükler o
satıra aittir (çok satırlı hücreler böylece birleşir).
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

KOK = Path(__file__).resolve().parent
TABLOLAR = {
    "1. Kelimeler": 1, "2. Fiiller": 2, "3. Edatlı fiiller": 3, "4. Phrasal verb’ler": 4,
    "5. Edat alan sıfat ve isimler": 5, "6. Edatlar ve çok sözcüklü edatlar": 6,
    "7. Bağlaçlar ve geçiş ifadeleri": 7, "8. Eşdizimler": 8, "9. Fiil tamamlama kalıpları": 9,
}
KAYNAK_RE = re.compile(r"^(\d{4}) (.+?) · S\.(\d+)(?:[–-](\d+))?(?:-([A-E]))?\s*(.*)$")


def sayfa_tablosu(words):
    ust = " ".join(w[4] for w in words if w[1] < 45)
    for ad, no in TABLOLAR.items():
        if ust.endswith(ad):
            return no
    return None


def main():
    d = pymupdf.open(KOK / "kaynak.pdf")
    satirlar = []
    for pi, p in enumerate(d):
        words = p.get_text("words")
        tno = sayfa_tablosu(words)
        if not tno:
            continue
        bas = [w for w in words if w[4] == "Sıra"]
        if not bas:
            continue
        hy = bas[0][1]
        hx = {}
        for w in words:
            if abs(w[1] - hy) < 2 and w[4] in ("Sıra", "İngilizce", "Tür", "Türkçe", "İşlev", "Toplam", "Örnek"):
                hx.setdefault(w[4], w[0])
        govde = [w for w in words if w[1] > hy + 15 and w[1] < p.rect.height - 40]
        # satır başları
        basl = sorted({round(w[1], 1) for w in govde if w[0] < hx["İngilizce"] - 2 and w[4].isdigit()})
        for i, y0 in enumerate(basl):
            y1 = basl[i + 1] if i + 1 < len(basl) else 1e9
            ws = [w for w in govde if y0 - 1 <= w[1] < y1 - 1]
            ws.sort(key=lambda w: (round(w[1]), w[0]))
            sira = [w for w in ws if w[0] < hx["İngilizce"] - 2]
            ing_son = hx.get("Tür", hx["Türkçe"]) - 2
            ing = [w[4] for w in ws if hx["İngilizce"] - 2 <= w[0] < ing_son]
            tur = [w[4] for w in ws if "Tür" in hx and hx["Tür"] - 2 <= w[0] < hx["Türkçe"] - 2]
            trk_son = hx.get("İşlev", hx["Toplam"] - 6) - 2
            trk = [w[4] for w in ws if hx["Türkçe"] - 2 <= w[0] < trk_son]
            isl = [w[4] for w in ws if "İşlev" in hx and hx["İşlev"] - 2 <= w[0] < hx["Toplam"] - 8]
            say = [w for w in ws if hx["Toplam"] - 8 <= w[0] < hx["Örnek"] - 3]
            kay = {}
            for w in ws:
                if w[0] >= hx["Örnek"] - 3:
                    kay.setdefault(round(w[1]), []).append(w[4])
            sayilar = [w[4] for w in sorted(say, key=lambda w: w[0]) if round(w[1]) == round(y0)]
            if len(sayilar) != 6 or not all(s.isdigit() for s in sayilar):
                print("UYARI sayılar", pi + 1, tno, sira and sira[0][4], ing, sayilar, file=sys.stderr)
                continue
            kaynaklar = []
            for _, parca in sorted(kay.items()):
                metin = " ".join(parca)
                m = KAYNAK_RE.match(metin)
                kaynaklar.append({
                    "ham": metin,
                    "yil": m and m[1], "oturum": m and f"{m[1]} {m[2]}", "soru": m and int(m[3]),
                    "secenek": m and m[5], "etiket": m and m[6],
                } if m else {"ham": metin})
            toplam, kok, dogru, celd, bel, otur = map(int, sayilar)
            satirlar.append({
                "tablo": tno, "sira": int(sira[0][4]), "en": " ".join(ing),
                "tur": " ".join(tur) or None, "tr": " ".join(trk), "islev": " ".join(isl) or None,
                "toplam": toplam, "kok": kok, "dogru": dogru, "celdirici": celd,
                "oturum_sayisi": otur, "kaynaklar": kaynaklar, "sayfa": pi + 1,
            })
    (KOK / "ham.json").write_text(json.dumps(satirlar, ensure_ascii=False, indent=0))
    from collections import Counter
    c = Counter(s["tablo"] for s in satirlar)
    print(sorted(c.items()), len(satirlar))


if __name__ == "__main__":
    main()
