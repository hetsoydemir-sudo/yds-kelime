"""Cümle içi cümlelerinin biçim denetimi (anlam denetimini ajanlar ve insan yapar).

Kullanım:
    .venv/bin/python -I veri/cumle_denetle.py [parti.json ...]   (dosya verilmezse veri/cumleler/*.json)
    --ozet   yalnız toplamları yaz
HATA: düzeltilmeden yayına girmez. UYARI: gözle bakılır, çoğu zaman doğrudur (düzensiz fiil, uzun cümle…).
Çıkış kodu: hata varsa 1.
"""
import collections
import json
import pathlib
import re
import sys

KOK = pathlib.Path(__file__).resolve().parent
KARTLAR = {k["id"]: k for k in json.loads((KOK / "cumle_kartlari.json").read_text(encoding="utf-8"))}
KONULAR = set("eğitim ekonomi tarih toplum psikoloji hukuk siyaset kent göç nüfus medya kültür sanat çalışma dil felsefe antropoloji coğrafya".split())
YER_TUTUCU = {"sb", "sth", "do", "doing", "be", "...", "…", "one's", "oneself"}
DUZENSIZ = {
    "lead": "led", "make": "made", "take": "took taken", "think": "thought", "bring": "brought", "break": "broke broken",
    "find": "found", "give": "gave given", "go": "went gone", "come": "came", "keep": "kept", "hold": "held", "draw": "drew drawn",
    "fall": "fell fallen", "pay": "paid", "spend": "spent", "lose": "lost", "meet": "met", "become": "became", "grow": "grew grown",
    "rise": "rose risen", "arise": "arose arisen", "seek": "sought", "teach": "taught", "buy": "bought", "catch": "caught",
    "choose": "chose chosen", "know": "knew known", "show": "shown", "write": "wrote written", "see": "saw seen",
    "begin": "began begun", "build": "built", "deal": "dealt", "feel": "felt", "leave": "left", "mean": "meant", "run": "ran",
    "say": "said", "sell": "sold", "send": "sent", "speak": "spoke spoken", "stand": "stood", "understand": "understood",
    "win": "won", "undergo": "underwent undergone", "undertake": "undertook undertaken", "withstand": "withstood",
    "bear": "bore borne", "freeze": "froze frozen", "overcome": "overcame", "foresee": "foresaw foreseen", "have": "has had",
    "do": "does did done", "tell": "told", "get": "got gotten", "drive": "drove driven", "forget": "forgot forgotten",
    "shrink": "shrank shrunk shrunken", "overtake": "overtook overtaken", "undertake": "undertook undertaken", "withdraw": "withdrew withdrawn",
    "hide": "hid hidden", "lie": "lay lain", "light": "lit", "shake": "shook shaken", "sink": "sank sunk", "spread": "spread",
    "strike": "struck", "swear": "swore sworn", "tear": "tore torn", "throw": "threw thrown", "wear": "wore worn",
    "fight": "fought", "feed": "fed", "flee": "fled", "forbid": "forbade forbidden", "hang": "hung", "lay": "laid",
    "lend": "lent", "ride": "rode ridden", "shoot": "shot", "sleep": "slept", "steal": "stole stolen", "stick": "stuck",
    "eat": "ate eaten", "drink": "drank drunk", "sing": "sang sung", "swim": "swam swum", "fly": "flew flown",
    "hear": "heard", "sit": "sat", "bind": "bound", "dig": "dug", "wake": "woke woken", "weave": "wove woven",
}
DUZENSIZ_GECMIS = {f for v in DUZENSIZ.values() for f in v.split()}
SAYI = re.compile(r"\b\d{2,}\s*(%|percent|per cent)|\b\d+(\.\d+)?\s*(%|percent|per cent)")


def bas_kelime(en):
    """Kartın ilk anlamlı sözcüğü: 'be able to do' → able, 'play a role (in)' → play."""
    sade = re.sub(r"\([^)]*\)", " ", en.lower())
    for w in sade.replace("/", " / ").split():
        w = w.strip(".,")
        if w and w not in YER_TUTUCU and w != "/":
            return w.split("/")[0]
    return sade.split()[0]


def bicimleri(w):
    """Bir sözcüğün tanınacak biçimleri (kök ve düzensiz biçimler)."""
    kok = w[: max(3, len(w) - 2)] if len(w) > 4 else w
    ek = [w[:-1] + "i"] if len(w) > 2 and w.endswith("y") and w[-2] not in "aeiou" else []  # deny → denied, rely → relies
    if len(w) == 4 and w.endswith("e"): ek.append(w[:-1] + "ing")  # gaze → gazing, care → caring
    return [kok] + ek + DUZENSIZ.get(w, "").split()


def icerir(metin, w):
    kelimeler = re.findall(r"[a-zA-Z'-]+", metin.lower())  # tireli sözcükler (well-being) bütün kalır
    kelimeler += [p for k in kelimeler if "-" in k for p in k.split("-")]
    return any(any(k.startswith(b) for b in bicimleri(w)) for k in kelimeler)


def isaretler(metin):
    parca, derin, bas = [], 0, 0
    for i, c in enumerate(metin):
        if c == "{":
            if derin: return None
            derin, bas = 1, i + 1
        elif c == "}":
            if not derin: return None
            derin = 0; parca.append(metin[bas:i])
    return None if derin else parca


def kelime_say(metin):
    return len(metin.replace("{", "").replace("}", "").replace("----", "X").split())


# -ed ile biten yalın fiiller (geçmiş zaman sanılmasın)
ED_YALIN = set("need feed proceed exceed succeed seed breed bleed speed shed embed weed heed".split())
ING_YALIN = set("bring sing ring spring string swing sting cling fling wring thing king".split())


# Yalın ve geçmiş biçimi aynı olan fiiller (set out, put aside…): ikisiyle de uyumlu sayılır. lay: lay (yalın) / lie'nin geçmişi.
AYNI_BICIM = set("set put split cut let hit cost shut spread quit read burst cast hurt broadcast forecast upset bet lay".split())
# Edilgen ya da 'be' ile kurulan boşlukta (are made up of, were put down to) zamanı 'be' biçimi taşır.
BE_CEKIM = {"is": "s", "are": "yalın", "am": "yalın", "be": "yalın", "was": "ed", "were": "ed", "been": "ed", "being": "ing"}


def cekim(f):
    w = f.lower().split()[0] if f.split() else f.lower()
    if w in BE_CEKIM: return BE_CEKIM[w]
    if w in AYNI_BICIM: return "yalın/ed"
    if w.endswith("ing") and w not in ING_YALIN: return "ing"
    if (w.endswith("ed") and w not in ED_YALIN) or w in DUZENSIZ_GECMIS: return "ed"
    if w.endswith("s") and not w.endswith(("ss", "us", "is")): return "s"
    return "yalın"


def denetle(girdi, hatalar, uyarilar, gorulen_cumle):
    k = KARTLAR.get(girdi.get("id"))
    kid = girdi.get("id")
    H = lambda m: hatalar.append((kid, m))
    U = lambda m: uyarilar.append((kid, m))
    if not k:
        H("kimlik havuzda yok"); return
    o, s = girdi.get("o"), girdi.get("s")
    if not isinstance(o, dict) or not isinstance(s, dict):
        H("o ya da s eksik"); return
    bas = bas_kelime(k["en"])
    cift = k["t"] == 7 and ("..." in k["en"] or "…" in k["en"])
    # Öğretme cümlesi
    for alan in ("en", "tr"):
        p = isaretler(o.get(alan, ""))
        if p is None: H(f"o.{alan}: süslü ayraçlar dengesiz")
        elif not 1 <= len(p) <= 3 or not all(x.strip() for x in p): H(f"o.{alan}: işaretli parça sayısı {len(p)} (1–3 olmalı)")
    if "----" in o.get("en", ""): H("o.en: boşluk var")
    n = kelime_say(o.get("en", ""))
    if n > 22 or n < 4: H(f"o.en: {n} kelime")
    elif n > 16 or n < 6: U(f"o.en: {n} kelime (6–16 hedef)")
    p = isaretler(o.get("en", "")) or []
    if p and not icerir(" ".join(p), bas): U(f"o.en: işaretli parçada '{bas}' görünmüyor: {p}")
    # Soru cümlesi
    sen = s.get("en", "")
    if "{" in sen or "}" in sen: H("s.en: işaret var")
    bosluk = len(re.findall(r"(?<!-)----(?!-)", sen))
    if bosluk != (2 if cift else 1) or re.search(r"-----", sen): H(f"s.en: boşluk sayısı {bosluk} (beklenen {2 if cift else 1})")
    n = kelime_say(sen)
    if n > 42 or n < 14: H(f"s.en: {n} kelime")
    elif n > 35 or n < 20: U(f"s.en: {n} kelime (20–35 hedef)")
    a = (s.get("a") or "").strip()
    if not a: H("s.a boş")
    if cift and a.count(" / ") != 1: H(f"s.a çift bağlaç biçiminde değil: {a!r}")
    if a and not icerir(a, bas): U(f"s.a '{a}' içinde '{bas}' görünmüyor")
    if sen.startswith("----") and a and not a[0].isupper(): U("cümle başındaki cevap büyük harfle başlamıyor")
    d = s.get("d")
    if not isinstance(d, list) or len(d) != 4 or not all(isinstance(x, list) and len(x) == 2 for x in d):
        H("s.d: 4 adet [biçim, kimlik] olmalı"); d = []
    bicimler = [str(x[0]).strip() for x in d]
    if len({b.lower() for b in bicimler} | {a.lower()}) != len(bicimler) + 1: H(f"s.d: tekrar eden ya da cevapla aynı şık: {bicimler}")
    adaylar = {x["id"] for x in k.get("aday", [])}
    for (f, did), b in zip(d, bicimler):
        if not b: H("s.d: boş şık")
        if cift and b.count(" / ") != 1: H(f"s.d: çift bağlaç biçiminde değil: {b!r}")
        if k["bicim"] == "kelime":
            if did is None and not cift: H(f"s.d: '{b}' kimliksiz (aday listesinden seçilmeli)")
            elif did is not None and did not in adaylar: H(f"s.d: '{b}' ({did}) aday listesinde yok")
        else:
            if did is not None: H(f"s.d: parça şıkkında kimlik olmamalı ({did})")
            liste = [x.lower() for x in k.get("aday_parca", [])]
            if k["t"] == 6 and b.lower() not in liste: H(f"s.d: '{b}' edat aday listesinde yok")
            if k["t"] == 8 and not any(icerir(b, x) for x in liste): U(f"s.d: '{b}' fiil aday listesinde görünmüyor")
        if b and re.search(r"\b" + re.escape(b.lower()) + r"\b", sen.lower().replace("----", "")) and len(b) > 3: U(f"s.d: '{b}' cümlede de geçiyor")
    if a and (k["t"] in (2, 3, 4, 9) or (k["t"] == 8 and k["bicim"] == "parca")):
        c = cekim(a)
        uyar_mi = lambda x, y: x == y or ("yalın/ed" in (x, y) and {x, y} <= {"yalın", "ed", "yalın/ed"})
        farkli = [b for b in bicimler if b and not uyar_mi(cekim(b), c)]
        if farkli: U(f"çekim uyumu: cevap '{a}' ({c}), farklı: {farkli}")
    p = isaretler(s.get("tr", ""))
    if p is None: H("s.tr: süslü ayraçlar dengesiz")
    elif not 1 <= len(p) <= 3: H(f"s.tr: işaretli parça sayısı {len(p)}")
    for alan, x in (("o", o), ("s", s)):
        if not x.get("tr", "").strip(): H(f"{alan}.tr boş")
        if x.get("konu") not in KONULAR: U(f"{alan}.konu '{x.get('konu')}' listede yok")
        if SAYI.search(x.get("en", "")): U(f"{alan}.en: yüzde/kesin sayı var (uydurma istatistik olmasın)")
    if o.get("konu") == s.get("konu"): U("iki cümle aynı konuda")
    # Not
    nt = girdi.get("not", "")
    if not isinstance(nt, str): H("not metin değil")
    elif k["t"] == 7 and not nt.strip(): H("bağlaçta not zorunlu")
    elif len(nt) > 260: H(f"not {len(nt)} karakter")
    elif len(nt) > 160: U(f"not {len(nt)} karakter (160 hedef)")
    # Tekrar
    for c in (o.get("en", ""), sen):
        anahtar = re.sub(r"[^a-z ]", "", c.lower().replace("{", "").replace("}", ""))
        if anahtar in gorulen_cumle: H(f"aynı cümle {gorulen_cumle[anahtar]} kartında da var")
        gorulen_cumle[anahtar] = kid


def main(argv):
    ozet = "--ozet" in argv
    dosyalar = [pathlib.Path(a) for a in argv if not a.startswith("--")] or sorted((KOK / "cumleler").glob("*.json"))
    hatalar, uyarilar, gorulen, gorulen_cumle = [], [], collections.Counter(), {}
    toplam = 0
    for f in dosyalar:
        try:
            veri = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"HATA {f}: JSON okunamadı: {e}"); return 1
        if not isinstance(veri, list):
            print(f"HATA {f}: dizi değil"); return 1
        for g in veri:
            toplam += 1
            gorulen[g.get("id")] += 1
            denetle(g, hatalar, uyarilar, gorulen_cumle)
    for kid, n in gorulen.items():
        if n > 1: hatalar.append((kid, f"{n} kez var"))
    if not ozet:
        for kid, m in hatalar: print(f"HATA  {kid}: {m}")
        for kid, m in uyarilar: print(f"uyarı {kid}: {m}")
    konular = collections.Counter()
    for f in dosyalar:
        for g in json.loads(f.read_text(encoding="utf-8")):
            for x in ("o", "s"):
                konular[(g.get(x) or {}).get("konu")] += 1
    print(f"\n{len(dosyalar)} dosya, {toplam} kart (havuzun %{100 * len(gorulen) / len(KARTLAR):.0f}'i), "
          f"{len(hatalar)} hata, {len(uyarilar)} uyarı")
    print("konular:", ", ".join(f"{k} {n}" for k, n in konular.most_common()))
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
