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


def oturum_kisa(o):
    return o.replace("YDS/1", "YDS-1").replace("YDS/2", "YDS-2")


def main():
    ham = json.loads((KOK / "ham.json").read_text())
    kartlar, kimlikler = [], set()
    for x in ham:
        t = x["tablo"]
        # Doğrudan sorulma: kelimelerde yalnız kelime soruları (1–6) ve paragraf boşlukları (17–26);
        # 7–16 dilbilgisi sorularıdır ("have been" şıkkı "have"i kelime sorusu yapmaz)
        do = any("DÖ" in (k.get("etiket") or "") and (t > 2 or k["soru"] <= 6 or 17 <= k["soru"] <= 26)
                 for k in x["kaynaklar"])
        if t in (1, 2) and x["oturum_sayisi"] < 3 and not do:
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
        puan = (2 * x["dogru"] + x["celdirici"] + 0.15 * x["kok"]) ** 0.5 * (x["oturum_sayisi"] / 12) ** 0.7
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

    veri = {"kartlar": kartlar, "setler": setler}
    metin = json.dumps(veri, ensure_ascii=False, separators=(",", ":"))
    surum = hashlib.sha1(metin.encode()).hexdigest()[:8]
    (SITE / "data.json").write_text(metin)
    print("kart", len(kartlar), "set", len(setler), "boyut KB", len(metin) // 1024, "sürüm", surum)
    print(collections.Counter(k["t"] for k in kartlar))
    print("DÖ", sum("do" in k for k in kartlar), "gap", collections.Counter(k["t"] for k in kartlar if "gap" in k))
    for g in "kbp":
        grup = sorted([k for k in kartlar if k["g"] == g], key=lambda k: k["r"])
        print(g, len(grup), " · ".join(k["en"] for k in grup[:60]))


if __name__ == "__main__":
    main()
