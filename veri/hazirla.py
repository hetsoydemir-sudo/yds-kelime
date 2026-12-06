"""ham.json → site/data.json (kartlar + gerçek YDS şık setleri)

Seçim: Tablo 1–2'den en az 3 oturumda geçen ya da doğrudan sorulmuş (DÖ) maddeler,
Tablo 3–9'un tamamı. Öncelik: şık olarak geçme ağırlıklı puan × oturum yaygınlığı,
doğrudan sorulanlara ek puan.
"""
import collections
import hashlib
import json
import math
import re
from pathlib import Path

KOK = Path(__file__).resolve().parent
SITE = KOK.parent / "docs"

ISLEV = {  # PDF'teki işlev → kart kategorileri
    "ekleme": ["Ekleme"], "olumsuz ekleme": ["Ekleme"], "seçenek": ["Seçenek"], "alternatif": ["Seçenek"],
    "karşıtlık": ["Karşıtlık"], "karşıtlık (zıtlık)": ["Karşıtlık"], "karşıtlık (rağmen)": ["Karşıtlık"],
    "tercih/karşıtlık": ["Karşıtlık"], "zaman": ["Zaman"], "neden": ["Neden"], "sonuç": ["Sonuç"],
    "koşul": ["Koşul"], "koşul (olumsuz)": ["Koşul"], "koşul/önlem": ["Koşul"], "amaç": ["Amaç"],
    "karşılaştırma": ["Karşılaştırma"], "benzerlik": ["Benzerlik"], "benzetme": ["Benzerlik"],
    "tarz/benzetme": ["Benzerlik"], "örnekleme": ["Örnek / açıklama"], "açıklama": ["Örnek / açıklama"],
    "vurgu": ["Vurgu"], "açıklama/vurgu": ["Örnek / açıklama", "Vurgu"], "özet": ["Özet"], "genelleme": ["Özet"],
    "sıralama": ["Sıralama"], "neden/koşul": ["Neden", "Koşul"], "koşul + karşıtlık": ["Koşul", "Karşıtlık"],
    "seçenek/koşul": ["Seçenek", "Koşul"], "zaman/koşul": ["Zaman", "Koşul"], "sonuç/sıralama": ["Sonuç", "Sıralama"],
    "zaman/karşıtlık": ["Zaman", "Karşıtlık"], "sonuç/zaman": ["Sonuç", "Zaman"], "yer": ["Zaman"],
}

# Bağlacın arkasından ne gelir? c = tam cümle (özne+fiil), n = isim/-ing, z = bağlayıcı zarf
# (iki ayrı cümleyi bağlar: ". However, ..."), e = eşit öğeleri bağlar (and/but/or…)
YAPI = {}
for w in ["when", "than", "because", "if", "although", "while", "since", "whether", "unless", "after", "given that",
          "before", "though", "so that", "once", "as long as", "provided that", "whereas", "even if", "even though",
          "until", "as if", "whenever", "as soon as", "by the time", "as though", "in order that", "in case",
          "now that", "seeing that", "wherever", "in that", "only if", "so ... that", "such ... that", "till", "as"]:
    YAPI[w] = "c"
for w in ["however", "therefore", "thus", "moreover", "as a result", "for example", "for instance", "in fact",
          "in other words", "instead", "on the contrary", "otherwise", "besides", "furthermore", "in addition",
          "on the other hand", "even so", "in turn", "in the end", "indeed", "likewise", "hence", "at the same time",
          "nonetheless", "still", "accordingly", "as a consequence", "in general", "in particular", "nevertheless",
          "that is", "by contrast", "similarly", "after all", "consequently", "in the same way", "in contrast",
          "meanwhile", "conversely", "first of all", "in short", "thereby", "above all", "all the same",
          "afterwards", "alternatively", "as a matter of fact", "eventually", "finally", "in brief", "namely",
          "notwithstanding", "overall", "subsequently", "what is more"]:
    YAPI[w] = "z"
for w in ["and", "or", "but", "so", "yet", "nor", "both ... and", "not only ... but also", "either ... or",
          "neither ... nor", "whether ... or", "as well as", "rather than", "as ... as"]:
    YAPI[w] = "e"
for w in ["in order to", "so as to"]:
    YAPI[w] = "v"  # + fiil (yalın)
# Tablo 6'dan, bağlaçlarla karışan isim alan edatlar (although ↔ despite gibi)
EDAT_N = ["despite", "in spite of", "because of", "due to", "owing to", "thanks to", "during", "instead of",
          "in addition to", "as a result of", "regardless of", "apart from", "according to", "prior to",
          "in terms of", "on account of", "as opposed to", "in comparison with/to", "unlike", "like",
          "throughout", "without", "in case of", "by means of", "except for", "along with", "rather than"]

KOLOK_FIIL = {"make", "do", "take", "have", "play", "pose", "draw", "raise", "pay", "conduct", "reach", "meet",
              "set", "gain", "cause", "carry", "run", "give", "keep", "face", "follow", "bear", "place", "put",
              "lose", "catch", "hold", "break", "come", "pass", "solve", "reduce", "provide", "adopt", "address",
              "fill", "bridge", "learn", "find", "spend", "save", "tell", "commit", "achieve", "perform",
              "undergo", "attract", "express", "suffer", "launch", "shed", "lend", "exert", "strike", "seek",
              "establish", "boost", "play", "pose", "lead", "fall", "get", "go", "see", "change"}
EDATLAR = {"on", "in", "at", "of", "to", "for", "with", "from", "about", "into", "by", "against", "as", "over",
           "through", "between", "among", "upon", "towards", "toward", "onto", "under", "after", "like", "beyond"}
PARCACIK = {"out", "up", "down", "off", "on", "in", "away", "back", "over", "through", "around", "about",
            "along", "across", "forward", "apart", "aside", "together", "behind", "by", "into"}


KOLOK_FIIL |= {"serve", "process", "increase", "speak", "answer", "become", "implement", "produce", "pave",
               "receive", "share", "yield", "collect", "show", "stay"}
PARCACIK |= {"ahead", "after"}
ISLEV["yer"] = ["Yer"]
# Tablo 6: bağlaçlarla karışan tek sözcüklü edatlar (çok sözcüklülerin hepsi zaten isim alır)
EDAT_TEK = {"despite", "during", "like", "unlike", "without", "throughout", "since", "after", "before", "until",
            "following", "upon", "considering", "including", "regarding", "concerning", "except", "amid", "via", "per"}
YAPI.update({"thereby": "n", "whereby": "c"})
for _w in ("than", "as ... as", "albeit"):
    YAPI.pop(_w, None)
# Tablo 3'te YDS'de edilgen kullanılan fiiller: ipucu "be known ___"
EDILGEN = {"base on": "be based", "know as": "be known", "involve in": "be involved",
           "characterise/characterize by": "be characterised", "manifest in": "be manifested",
           "comprise of": "be comprised", "aim at": "be aimed", "compose of": "be composed",
           "diagnose with": "be diagnosed", "reflect in": "be reflected", "credit with": "be credited",
           "obsess with": "be obsessed", "preoccupy with": "be preoccupied", "root in": "be rooted",
           "target at": "be targeted", "know for": "be known"}
# Tablo 9: fiil kalıbı → başka hangi tamamlayıcılar da dilbilgisel olarak doğru (çeldirici yapılmaz)
T9_HAVUZ = ["to do", "doing", "that", "sb to do", "sb do", "sb from doing"]
T9_GECERLI = {
    "need": "to do|sb to do|doing", "suggest": "that|doing", "use": "sth to do|sb to do", "try": "to do|doing",
    "allow": "sb to do|doing", "want": "to do|sb to do", "seem": "to do|that", "believe": "that|sb to do",
    "begin": "to do|doing", "find": "that|sb to do", "know": "that|sb to do", "start": "to do|doing",
    "be used": "to do|doing", "assume": "that|sb to do", "claim": "that|to do", "be likely": "to do|that",
    "continue": "to do|doing", "say": "that|to do", "be shown": "to do|that", "agree": "that|to do",
    "appear": "to do|that", "encourage": "sb to do|doing", "mean": "that|to do|doing", "prove": "that|to do",
    "require": "sb to do|that|doing", "get": "sb to do|to do", "be known": "to do|that", "be believed": "to do|that",
    "hear": "that|sb do", "be expected": "to do|that", "decide": "to do|that", "feel": "that|sb do",
    "see": "that|sb do", "be said": "to do|that", "propose": "that|doing|to do", "suppose": "that|sb to do",
    "expect": "to do|sb to do|that", "prefer": "to do|doing|sb to do", "wish": "to do|that|sb to do",
    "learn": "to do|that", "acknowledge": "that|doing", "consider": "doing|that|sb to do",
    "discourage": "sb from doing|doing", "hope": "to do|that", "intend": "to do|doing|sb to do",
    "notice": "that|sb do", "report": "that|doing", "stop": "doing|sb from doing|to do", "ask": "sb to do|to do|that",
    "be reported": "to do|that", "be unlikely": "to do|that", "recommend": "doing|that|sb to do", "teach": "sb to do|that",
    "be thought": "to do|that", "be considered": "to do|that", "be found": "to do|that", "be required": "to do",
}
T9_DUZEN = {"it is thought that": ["it is thought", "that"], "point out that": ["point out", "that"],
            "spend time doing": ["spend time", "doing"], "make it possible to do": ["make it possible", "to do"],
            "have difficulty (in) doing": ["have difficulty", "(in) doing"]}
# Tablo 8: veride olmasa da doğru olan öbür fiiller
T8_GECERLI = {"a decision": "make|take|reach", "harm": "cause|do", "damage": "cause|do", "emphasis": "put|place|lay",
              "the risk (of)": "reduce|increase|run|pose", "the risk": "reduce|increase|run|pose",
              "awareness": "raise|increase", "information": "provide|share|process|give|collect",
              "a language": "learn|speak", "a question": "raise|answer|ask|pose", "the needs": "meet|serve",
              "results": "produce|yield|get|obtain", "time": "take|spend|save", "a goal": "achieve|set|reach",
              "attention": "pay|draw|attract", "a role (in)": "play|have", "an impact (on)": "have|make",
              "an effect (on)": "have", "data": "collect|gather|analyse", "the chance (of)": "increase|reduce",
              "a problem": "solve|cause|face|pose", "a threat": "pose|face"}
DUZELT_TR = {
    "1|nervous|sıfat": "gergin, tedirgin; sinir (sistemi) ile ilgili",
    "1|interested|sıfat": "ilgilenen, ilgi duyan",
    "5|interested in|": "-e ilgi duyan, ile ilgilenen",
    "7|in case|koşul/önlem": "-mesi ihtimaline karşı, olur da ... diye",
    "7|although|karşıtlık (zıtlık)": "-mesine rağmen, -dığı halde",
    "7|though|karşıtlık (zıtlık)": "-mesine rağmen; yine de",
    "8|native speaker|": "anadili o dil olan kişi",
    "8|highly likely|": "çok muhtemel",
}
CIKAR = {"8|take ~ into account|", "8|get rid of|"}


# Listede edilgen ya da ikinci yazımla geçen, destede başka biçimde duran kalıplar
LISTE_ESDEGER = {"exposed to": "expose to", "composed of": "compose of", "count upon": "count on", "rest upon": "rest on",
                 "faced with": "face"}
# Alp HC ve Common Vocab'da öğretmenin yan yana koyduğu eş anlamlılar: birbirine çeldirici olmasın
KARISTIRMA = [["corroborate", "substantiate"], ["counteract", "offset"], ["run into", "come up against"],
              ["mitigate", "lessen"], ["sort out", "iron out"], ["do away with", "phase out", "weed out"],
              ["rationale", "justification"], ["meticulous", "rigorous", "stringent"], ["marginal", "negligible"],
              ["sporadic", "intermittent"], ["scarcity", "deficiency"], ["dwindle", "shrink"],
              ["allegedly", "ostensibly", "supposedly", "apparently"]]
# Boşluk sorusunda ikisi de doğru olan parçacıklar (keep on / keep up "devam etmek")
PARCACIK_ES = {"put": {"off", "back"}, "break": {"up", "away"}}
SAF_PARCACIK = PARCACIK - EDATLAR
LISTE_TABLO = {"f": [2], "i": [1], "s": [1], "z": [1, 7], "ph": [4, 3, 8, 9, 5, 6, 7, 2]}
TUR_AD = {"i": "isim", "s": "sıfat", "z": "zarf"}


def norm(s):
    """Eşleştirme anahtarı: küçük harf, parantez/sb/sth/be atılır, İngiliz–Amerikan yazımı birleşir."""
    s = s.lower().replace("’", "'")
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"\b(sb|sth|someone|something|one's)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^be ", "", s)
    s = re.sub(r"(?<=[a-z]{3})is(e|ed|es|ing|ation|ations)\b", r"iz\1", s)    # realise→realize (raise, rise değil)
    s = re.sub(r"yse\b", "yze", s)
    s = re.sub(r"(?<=[a-z]{2})our(?=(s|ed|ing|able|ite|ful)?\b)", "or", s)  # behaviour→behavior (four, hour değil)
    return s


def varyantlar(en):
    """'depend on/upon' → depend on, depend upon"""
    out = [[]]
    for w in en.split():
        alts = w.split("/")
        out = [o + [a] for o in out for a in alts]
    v = set()
    for o in out:
        s = " ".join(o)
        v.add(norm(s))
        if "(" in s:  # 'pay attention (to)' → hem 'pay attention' hem 'pay attention to'
            v.add(norm(s.replace("(", " ").replace(")", " ")))
    return v


ONEK = re.compile(r"^((-\S+|ile|birin[ie]?|birinden|bir( şey(i|e|den)?| konuya)?)\s+)+")


def anahtar_tr(x):
    """Anlam öbeğinin karşılaştırma anahtarı: '-den kaynaklanmak' ile 'kaynaklanmak' aynıdır."""
    x = re.sub(r"\([^)]*\)", " ", x.lower())
    x = re.sub(r"\s+", " ", x.replace("...", " ").replace("…", " ")).strip()
    return ONEK.sub("", x)


def anahtarlar_tr(tr):
    return {anahtar_tr(x) for x in re.split(r"[,;]", tr) if anahtar_tr(x)}


def anlam_birlestir(parcalar, en_cok=4):
    out, yer = [], {}
    for tr in parcalar:
        for x in re.split(r"[,;]", tr):
            x = re.sub(r"^-\s+", "", x.strip()).strip()
            if not x:
                continue
            a = anahtar_tr(x) or x.lower()
            if a in yer:  # aynı anlamın ekli hali daha öğretici: 'kaynaklanmak' → '-den kaynaklanmak'
                j = yer[a]
                if x.startswith("-") and not out[j].startswith("-"):
                    out[j] = x
                continue
            yer[a] = len(out); out.append(x)
    return ", ".join(out[:en_cok])


def oturum_kisa(o):
    return o.replace("YDS/1", "YDS-1").replace("YDS/2", "YDS-2")


def main():
    ham = json.loads((KOK / "ham.json").read_text())
    listeler = json.loads((KOK / "listeler.json").read_text())
    dizin = collections.defaultdict(list)  # (tablo, tür, anahtar) → ham satırları
    for x in ham:
        for v in varyantlar(x["en"]):
            dizin[(x["tablo"], x["tur"], v)].append(x)
    zorla, yapay, oge_satir = set(), [], {}
    yapay_dizin = {}
    for L in listeler:
        for i, o in enumerate(L["ogeler"]):
            pos, anahtar = o["pos"], norm(o["en"])
            anahtar = LISTE_ESDEGER.get(anahtar, anahtar)
            denenecek = [anahtar] + sorted({LISTE_ESDEGER.get(v, v) for v in varyantlar(o["en"])} - {anahtar})
            if pos == "ph" and " " not in anahtar:
                pos = "f"
            x = None
            for t in LISTE_TABLO[pos]:
                tur = TUR_AD.get(pos) if t == 1 else None
                for a in denenecek:
                    adaylar = dizin.get((t, tur, a))
                    if adaylar:
                        x = adaylar[0]; break
                if x:
                    break
            if x is None:  # PDF'te yok: listeden yeni kart
                if (pos, anahtar) not in yapay_dizin:
                    ws = anahtar.split()
                    if pos == "f":
                        t = 2
                    elif pos in TUR_AD:
                        t = 1
                    elif any(w in SAF_PARCACIK for w in ws[1:]):
                        t = 4                      # phase out, come up against
                    elif len(ws) == 2 and ws[1] in EDATLAR:
                        t = 3                      # stare at, approve of
                    elif len(ws) >= 2 and ws[1] in PARCACIK:
                        t = 4
                    else:
                        t = 8                      # pay attention to, come to terms with
                    x = {"tablo": t, "sira": 0, "en": o["en"], "tur": TUR_AD.get(pos) if t == 1 else None, "tr": o["tr"],
                         "islev": None, "toplam": 0, "kok": 0, "dogru": 0, "celdirici": 0, "oturum_sayisi": 0, "kaynaklar": []}
                    yapay_dizin[(pos, anahtar)] = x; yapay.append(x)
                x = yapay_dizin[(pos, anahtar)]
            zorla.add(id(x))
            oge_satir[(L["id"], i)] = x
    satir_kid = {}
    kartlar, kimlikler = [], set()
    for x in ham + yapay:
        t = x["tablo"]
        # Doğrudan sorulma: kelimelerde yalnız kelime soruları (1–6) ve paragraf boşlukları (17–26);
        # 7–16 dilbilgisi sorularıdır ("have been" şıkkı "have"i kelime sorusu yapmaz)
        do = any("DÖ" in (k.get("etiket") or "") and (t > 2 or k["soru"] <= 6 or 17 <= k["soru"] <= 26)
                 for k in x["kaynaklar"])
        if t in (1, 2) and x["oturum_sayisi"] < 3 and not do and id(x) not in zorla:
            continue
        ek = x["tur"] or (x["islev"] if t == 7 else "") or ""
        kid = f"{t}|{x['en']}|{ek}"
        n = 2
        while kid in kimlikler:
            kid = f"{t}|{x['en']}|{ek}|{n}"
            n += 1
        if kid in CIKAR:
            continue
        kimlikler.add(kid)
        satir_kid[id(x)] = kid
        puan = (2 * x["dogru"] + x["celdirici"] + 0.15 * x["kok"]) ** 0.5 * (x["oturum_sayisi"] / 12) ** 0.7 if x["toplam"] else 0.0
        if do:
            puan *= 1.6
        k = {
            "id": kid, "t": t, "en": x["en"], "tr": DUZELT_TR.get(kid, x["tr"]), "n": x["toplam"], "s": x["oturum_sayisi"],
            "dc": x["dogru"], "c": x["celdirici"], "_puan": puan,
        }
        if x["tur"]:
            k["pos"] = {"isim": "i", "sıfat": "s", "zarf": "z"}[x["tur"]]
        if t == 2:
            k["pos"] = "f"
        if do:
            k["do"] = 1
        if t == 7:
            k["fn"] = ISLEV[x["islev"]]
            if x["en"] in YAPI:
                k["y"] = YAPI[x["en"]]
        if t == 6 and (x["en"] in EDAT_N or x["en"] in EDAT_TEK or " " in x["en"]):
            k["y"] = "n"
        ws = x["en"].split()
        # Edat / parçacık / kalıp boşluğu
        son = ws[-1].split("/") if len(ws) >= 2 else []
        if t in (3, 5) and son and all(e in EDATLAR for e in son):
            kok = EDILGEN.get(x["en"]) or " ".join(ws[:-1]).split("/")[0]
            k["gap"] = [kok, son[0]]
            if len(son) > 1:
                k["alt"] = son[1:]
        elif t == 4 and len(ws) >= 2:
            par = [w for w in ws[1:] if w in PARCACIK]
            if par and x["en"] not in ("get rid of", "give rise to"):
                i = ws.index(par[0], 1)
                k["gap"] = [(" ".join(ws[:i]) + " ___ " + " ".join(ws[i + 1:])).strip(), par[0]]
        elif t == 8 and len(ws) >= 2 and ws[0] in KOLOK_FIIL:
            nesne = " ".join(ws[1:])
            k["gap"] = ["___ " + nesne, ws[0]]
            ek_alt = set(T8_GECERLI.get(nesne, "").split("|")) - {"", ws[0]}
            if ek_alt:
                k["alt"] = sorted(ek_alt)
        elif t == 9 and x["en"] != "help (sb) (to) do":
            if x["en"] in T9_DUZEN:
                k["gap"] = T9_DUZEN[x["en"]]
            else:
                m = re.match(r"^(.+?)\s+((?:sb |sth )?(?:from )?(?:to do|doing|do|that))$", x["en"])
                if m:
                    k["gap"] = [m[1], m[2]]
            if "gap" in k:
                ek_alt = set(T9_GECERLI.get(k["gap"][0], "").split("|")) - {"", k["gap"][1]}
                if ek_alt:
                    k["alt"] = sorted(ek_alt)
        kartlar.append(k)

    kokler = collections.defaultdict(set)
    for k in kartlar:
        if "gap" in k:
            kokler[(k["t"], k["gap"][0])].add(k["gap"][1])
    for k in kartlar:
        if "gap" in k:
            diger = (kokler[(k["t"], k["gap"][0])] | set(k.get("alt", []))) - {k["gap"][1]}
            if diger:
                k["alt"] = sorted(diger)
    for k in kartlar:
        if k["t"] == 4 and "gap" in k:
            fiil = k["gap"][0].split()[0]
            if fiil in PARCACIK_ES and k["gap"][0] == fiil + " ___" and k["gap"][1] in PARCACIK_ES[fiil]:
                diger = (PARCACIK_ES[fiil] | set(k.get("alt", []))) - {k["gap"][1]}
                if diger:
                    k["alt"] = sorted(diger)
    yazilis = collections.defaultdict(list)
    for k in kartlar:
        if k["t"] in (6, 7):
            yazilis[k["en"]].append(k)
    for en, grup in yazilis.items():
        if len({k.get("y") for k in grup}) > 1 or (len(grup) > 1 and any("y" in k for k in grup) and len({k.get("y") for k in grup}) > 1):
            for k in grup:
                if "y" in k:
                    k["ya"] = 1  # "since + …" gibi: hem cümle hem isim alabilir → yapı sorusu sorulmaz
        fns = sorted({f for k in grup for f in k.get("fn", [])})
        if len([k for k in grup if "fn" in k]) > 1:
            for k in grup:
                if "fn" in k:
                    k["fa"] = fns

    # öncelik sırası: tablo grubuna göre ayrı sıralar
    for k in kartlar:
        k["_g"] = "k" if k["t"] in (1, 2) else ("b" if k["t"] in (6, 7) else "p")
    for g in "kbp":
        grup = sorted([k for k in kartlar if k["_g"] == g], key=lambda k: -k["_puan"])
        for i, k in enumerate(grup):
            k["r"] = i
    for k in kartlar:
        k["g"] = k.pop("_g")
        k["p"] = round(k.pop("_puan"), 2)

    # gerçek şık setleri (soru 1–6 kelime/phrasal, 17–26 boşluk doldurma parçası)
    q = collections.defaultdict(lambda: collections.defaultdict(list))
    by_id = {}
    for x in ham:
        for k in x["kaynaklar"]:
            et = k.get("etiket") or ""
            if k.get("secenek") and "DÖ" in et and (k["soru"] <= 6 or 17 <= k["soru"] <= 26):
                q[(k["oturum"], k["soru"])][k["secenek"]].append((x, "DC" in et))
    secili = {(c["t"], c["en"]): c["id"] for c in kartlar}
    KT = {c["id"]: c for c in kartlar}
    setler = []
    for (otur, soru), harfler in sorted(q.items()):
        if len(harfler) < 4:
            continue
        sec, dogru = [], None
        for L in sorted(harfler):
            # en uzun / en özgül madde (come, with, come down with → come down with)
            x, dc = max(harfler[L], key=lambda a: (len(a[0]["en"]), a[0]["tablo"]))
            kid = secili.get((x["tablo"], x["en"]))
            if not kid:
                break
            sec.append(kid)
            if dc:
                dogru = kid
        else:
            turler = {(KT[kid]["t"], KT[kid].get("pos")) for kid in sec}
            if dogru and len(turler) == 1:
                setler.append({"o": oturum_kisa(otur), "q": soru, "ids": sec, "L": "".join(sorted(harfler)), "a": dogru})
            else:
                print("set atlandı", otur, soru, sorted(turler))

    KT = {c["id"]: c for c in kartlar}
    anlamlar, liste_en, liste_cikti = collections.defaultdict(list), collections.defaultdict(list), []
    esler, egrup = collections.defaultdict(list), collections.defaultdict(set)
    for L in listeler:
        bolumler, gorulen = [], set()
        gruplar = collections.defaultdict(list)
        for i, o in enumerate(L["ogeler"]):
            kid = satir_kid.get(id(oge_satir[(L["id"], i)]))
            if not kid:
                print("UYARI: listede eşleşmeyen", L["id"], o["en"]); continue
            tr = o["tr"]
            # 'be exposed to' → 'expose to' gibi başka biçimle eşleştiyse anlamın hangi biçime ait olduğu yazılır
            if norm(o["en"]).split()[0] != norm(KT[kid]["en"]).split()[0] and not anahtarlar_tr(tr) <= anahtarlar_tr(KT[kid]["tr"]):
                tr = f"({o['en']}) {tr}"
            anlamlar[kid].append(tr)
            liste_en[kid].append(o["en"])
            if "g" in o:
                gruplar[o["g"]].append((kid, o["tr"], o["en"]))
            if kid in gorulen:
                continue
            gorulen.add(kid)
            if not bolumler or bolumler[-1]["ad"] != o["b"]:
                bolumler.append({"ad": o["b"], "ids": []})
            bolumler[-1]["ids"].append(kid)
        for g, uyeler in gruplar.items():
            kimlik = list(dict.fromkeys(kid for kid, _, _ in uyeler))
            if len(kimlik) < 2:
                continue
            bicim = {}
            for k2, _, en2 in uyeler:
                bicim.setdefault(k2, en2)
            for kid in kimlik:
                kendi_tr = next(tr for k2, tr, _ in uyeler if k2 == kid)
                diger = [bicim[k2] for k2 in kimlik if k2 != kid]
                if all(e["en"] != diger for e in esler[kid]):
                    esler[kid].append({"tr": kendi_tr, "en": diger})
                egrup[kid].add(g)
        liste_cikti.append({"id": L["id"], "ad": L["ad"], "kisa": L["kisa"], "bolumler": bolumler})
    # elle belirlenen eş anlam kümeleri (yalnız çeldirici dışlama)
    en_dizin = collections.defaultdict(list)
    for c in kartlar:
        for v in varyantlar(c["en"]):
            en_dizin[v].append(c["id"])
    for j, kume in enumerate(KARISTIRMA):
        for w in kume:
            kids = en_dizin.get(norm(w))
            if not kids:
                print("UYARI: KARISTIRMA kartı yok:", w); continue
            for kid in kids:
                egrup[kid].add(1000 + j)
    for kid, parcalar in anlamlar.items():
        k = KT[kid]
        ltr = anlam_birlestir(parcalar)
        # Liste maddesinin parantezli kısmı kartta yoksa ('stop (from)' → stop) ya da liste anlamı tablodakiyle
        # hiç örtüşmüyorsa ve kelime sınavda sık geçtiyse, tablodaki temel anlam başa gelir
        parantez = any(w not in k["en"].split() for en in liste_en[kid] for p_ in re.findall(r"\(([^)]*)\)", en) for w in p_.split())
        if k["n"] and (parantez or (k["n"] >= 3 and not (anahtarlar_tr(ltr) & anahtarlar_tr(k["tr"])))):
            ltr = anlam_birlestir([k["tr"]] + parcalar)
        if ltr != k["tr"]:
            k["ltr"] = ltr
    for kid, es in esler.items():
        KT[kid]["es"] = es
    for kid, g in egrup.items():
        KT[kid]["eg"] = sorted(g)
    for L in liste_cikti:
        print("liste", L["ad"], sum(len(b["ids"]) for b in L["bolumler"]), "kart")
    print("listeden yeni kart (PDF'te yok):", len(yapay), "| PDF'ten listeyle eklenen:",
          sum(1 for x in ham if id(x) in zorla and x["tablo"] in (1, 2) and x["oturum_sayisi"] < 3))

    print("Cümle içi: cümleli kart", cumleleri_ekle(KT))
    veri = {"kartlar": kartlar, "setler": setler, "listeler": liste_cikti}
    metin = json.dumps(veri, ensure_ascii=False, separators=(",", ":"))
    surum = hashlib.sha1(metin.encode()).hexdigest()[:8]
    (SITE / "data.json").write_text(metin)
    print("kart", len(kartlar), "set", len(setler), "boyut KB", len(metin) // 1024, "sürüm", surum)
    print(collections.Counter(k["t"] for k in kartlar))
    print("DÖ", sum("do" in k for k in kartlar), "gap", collections.Counter(k["t"] for k in kartlar if "gap" in k))
    for g in "kbp":
        grup = sorted([k for k in kartlar if k["g"] == g], key=lambda k: k["r"])
        print(g, len(grup), " · ".join(k["en"] for k in grup[:60]))


def cumleleri_ekle(KT):
    """Cümle içi: denetlenmiş cümle dosyaları (adları veri/cumle_denetlenen.txt'de) karta ex olarak eklenir.
    ex = {o: [öğretme en, tr], s: [soru en (----), tr, cevap, [[şık, kart kimliği|null] ×4]], n: not}; {…} işaretli parça."""
    liste = KOK / "cumle_denetlenen.txt"
    if not liste.exists():
        return 0
    n = 0
    for satir in liste.read_text(encoding="utf-8").splitlines():
        ad = satir.split("#")[0].strip()
        if not ad:
            continue
        for g in json.loads((KOK / "cumleler" / f"{ad}.json").read_text(encoding="utf-8")):
            k = KT.get(g["id"])
            if k is None:
                raise SystemExit(f"cümle dosyasında olmayan kart: {g['id']} ({ad})")
            ex = {"o": [g["o"]["en"], g["o"]["tr"]], "s": [g["s"]["en"], g["s"]["tr"], g["s"]["a"], g["s"]["d"]]}
            if g.get("not"):
                ex["n"] = g["not"]
            k["ex"] = ex
            n += 1
    return n


if __name__ == "__main__":
    main()
