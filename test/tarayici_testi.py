"""Uçtan uca tarayıcı testi (iPhone/iPad görünümü). Kullanım:
    .venv/bin/python -I test/tarayici_testi.py <ekran-goruntusu-klasoru> [url]
"""
import json
import random
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CIKTI = Path(sys.argv[1]); CIKTI.mkdir(parents=True, exist_ok=True)
URL = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8765/"
IPHONE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
hatalar = []


def sayfa_ac(b, w=390, h=844, ua=IPHONE_UA, gecis=True):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, is_mobile=True, has_touch=True, user_agent=ua, locale="tr-TR")
    if gecis:
        ctx.add_init_script("sessionStorage.setItem('yds.tarayici','1')")
    p = ctx.new_page()
    p.on("pageerror", lambda e: hatalar.append(f"pageerror: {e}"))
    p.on("console", lambda m: m.type == "error" and hatalar.append(f"console: {m.text}"))
    return ctx, p


def foto(p, ad):
    p.wait_for_timeout(450)  # giriş animasyonları bitsin
    p.screenshot(path=str(CIKTI / f"{ad}.png"))


def cevapla(p, limit=200, foto_tipler=None):
    """Çalışma ekranında rastgele ama gerçekçi cevaplar verir; görülen soru tiplerini döndürür."""
    gorulen = {}
    for _ in range(limit):
        p.wait_for_timeout(120)
        if p.locator(".ozet").count():
            return gorulen
        tip = p.locator(".soru-tipi").first.inner_text() if p.locator(".soru-tipi").count() else "?"
        anahtar = tip.split("·")[0].strip()
        if foto_tipler is not None and anahtar not in gorulen:
            foto(p, f"tip-{len(gorulen):02d}")
        gorulen[anahtar] = gorulen.get(anahtar, 0) + 1
        if p.locator("[data-ac]").count():
            p.locator("[data-ac]").click(); p.wait_for_timeout(80)
        if p.locator("[data-ogren]").count():
            (p.locator("[data-biliyorum]") if random.random() < 0.2 else p.locator("[data-ogren]")).click()
        elif p.locator("[data-goster]").count():
            p.locator("[data-goster]").click(); p.wait_for_timeout(80)
            p.locator(f"[data-g='{random.choice([1, 2, 3, 3, 4])}']").click()
        elif p.locator(".secenek").count():
            ops = p.locator(".secenek")
            dogru_mu = random.random() < 0.75
            # doğru şıkkı bul (veri üzerinden değil, deneme yanılma ile: rastgele tıkla)
            ops.nth(random.randrange(ops.count())).click()
            p.wait_for_timeout(150)
            if p.locator("[data-devam]").count():
                p.locator("[data-devam]").first.click()
        else:
            foto(p, "beklenmeyen")
            raise RuntimeError("Beklenmeyen ekran: " + p.inner_text("#app")[:200])
    return gorulen


with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True)

    # 1) iOS Safari sekmesi → kurulum ekranı
    ctx, p = sayfa_ac(b, gecis=False)
    p.goto(URL); p.wait_for_selector(".kurulum"); foto(p, "01-kurulum"); ctx.close()

    # 2) Karşılama → tema → eleme
    ctx, p = sayfa_ac(b)
    p.goto(URL); p.wait_for_selector(".kurulum"); foto(p, "02-karsilama")
    p.evaluate("KORUMA_MS = 0")  # robot insandan hızlı tıklar; çift dokunma koruması 8. bölümde ayrıca sınanıyor
    p.click("[data-tema='kagit']")
    p.click("[data-eleme]"); p.wait_for_selector(".eleme-kart"); foto(p, "03-eleme")
    p.click("[data-surukle]"); p.wait_for_timeout(100); foto(p, "04-eleme-anlam")
    for i in range(30):
        p.click("[data-sag]" if i % 3 else "[data-sol]"); p.wait_for_timeout(230)
    # sürükleme hareketi
    kutu = p.locator("[data-surukle]").bounding_box()
    p.mouse.move(kutu["x"] + kutu["width"] / 2, kutu["y"] + 200); p.mouse.down()
    p.mouse.move(kutu["x"] + kutu["width"] / 2 + 60, kutu["y"] + 200, steps=5); foto(p, "05-eleme-surukle")
    p.mouse.move(kutu["x"] + kutu["width"] / 2 + 160, kutu["y"] + 200, steps=5); p.mouse.up(); p.wait_for_timeout(300)
    p.click("[data-geri]"); p.wait_for_timeout(200)
    sayac = p.inner_text(".eleme-sayac"); print("eleme sayacı:", sayac.replace("\n", " "))
    p.click("[data-kapat]"); p.wait_for_selector(".ana"); foto(p, "06-ana")

    # 3) Çalışma oturumu
    p.click("[data-calis]"); p.wait_for_selector(".calis")
    tipler = cevapla(p, foto_tipler=True)
    print("soru tipleri:", tipler)
    foto(p, "07-tur-ozet")
    durum = p.evaluate("JSON.parse(localStorage.getItem('yds.v1'))")
    st = {}
    for c in durum["cards"].values():
        st[c.get("st")] = st.get(c.get("st"), 0) + 1
    print("kart durumları:", st, "bugün:", list(durum["days"].values()))
    # turu bitirip devam
    if p.locator("[data-devam]").count():
        p.click("[data-devam]"); cevapla(p, limit=400)
    p.click("[data-ana]"); p.wait_for_selector(".ana"); foto(p, "08-ana-sonra")

    # 4) Bağlaç ustası
    p.click("[data-usta]"); p.wait_for_selector(".calis"); foto(p, "09-usta")
    t2 = cevapla(p, limit=80); print("usta tipleri:", t2); foto(p, "10-usta-ozet")
    p.click("[data-ana]")

    # 4b) Listelerim: liste ekranı, arama, listeye göre eleme ve çalışma
    p.wait_for_selector(".listelerim"); foto(p, "12-ana-listelerim")
    ilk_yeniler = p.evaluate("yeniKartlar(8).map(k => (k.ls ? 'L:' : '') + k.en)")
    print("ilk 8 yeni kart (L: liste):", ilk_yeniler)
    p.click("[data-liste='a']"); p.wait_for_selector(".liste-ekran"); foto(p, "13-liste-akindil")
    toplam = p.locator(".kelime-satir").count()
    p.fill("[data-ara]", "katlan"); p.wait_for_timeout(150)
    gorunen = p.locator(".kelime-satir:visible")
    print("aramada 'katlan': görünen", gorunen.count(), "/", toplam, gorunen.all_inner_texts()[:4])
    assert 0 < gorunen.count() < 10, "arama satırları gizlemiyor"
    foto(p, "14-liste-arama")
    p.fill("[data-ara]", "qqqq"); p.wait_for_timeout(100)
    assert p.locator("[data-sonuc-yok]").is_visible() and p.locator(".kelime-satir:visible").count() == 0
    p.fill("[data-ara]", ""); p.wait_for_timeout(100)
    assert p.locator(".kelime-satir:visible").count() == toplam
    p.click("[data-l-eleme]"); p.wait_for_selector(".eleme-kart")
    print("liste elemesi başlığı:", p.inner_text(".calis-ust .etiket"))
    for i in range(6):
        p.click("[data-sag]" if i % 2 else "[data-sol]"); p.wait_for_timeout(230)
    p.click("[data-kapat]"); p.wait_for_selector(".liste-ekran")
    p.click("[data-l-calis]"); p.wait_for_selector(".calis")
    if p.locator("[data-ac]").count():
        p.click("[data-ac]"); p.wait_for_timeout(150); foto(p, "15-liste-tanis-acik")
    tl = cevapla(p, limit=60); print("liste oturumu tipleri:", tl)
    p.click("[data-ana]"); p.wait_for_selector(".liste-ekran"); foto(p, "16-liste-sonra")
    ld = p.evaluate("listeDurum('a')"); print("akındil durumu:", ld)
    if ld["bil"]:
        p.click("[data-filtre='bil']"); p.wait_for_timeout(100)
        print("'elendi' süzgeci:", p.locator(".kelime-satir:visible").count(), "satır (beklenen", ld["bil"], ")")
        assert p.locator(".kelime-satir:visible").count() == ld["bil"]
        foto(p, "17-liste-suzgec"); p.click("[data-filtre='bil']")
    p.click("[data-geri-ana]"); p.wait_for_selector(".ana")

    # 5) Ayarlar ve temalar
    p.click("[data-ayar]"); p.wait_for_selector(".sayfa"); p.wait_for_timeout(400); foto(p, "11-ayarlar")
    for t in ["kagit", "kar", "erik", "gece", "murekkep", "ametist"]:
        p.click(f"[data-tema='{t}']")
    p.click(".sayfa [data-kapat]")
    for t in ["kagit", "kar", "erik", "gece", "murekkep", "ametist"]:
        p.evaluate(f"S.settings.theme='{t}'; temaUygula('{t}'); kaydet(true); goster('ana')")
        p.wait_for_timeout(450); foto(p, f"tema-{t}-ana")
        p.evaluate("goster('calis', {ekstra: 3})"); p.wait_for_timeout(450); foto(p, f"tema-{t}-kart")
        p.evaluate("OT=null; goster('ana')")

    # 6) FSRS ve yedek birleştirme kontrolleri
    r = p.evaluate("""() => {
      const now = Date.now();
      const a = planla(null, 3, now, false), b = planla(a.n, 3, now + 3*864e5, false), c = planla(b.n, 1, now + 12*864e5, false);
      return {ilk: a.etiket, ikinci: b.etiket, unutma: c.etiket, s: [a.n.s, b.n.s, c.n.s].map(x => +x.toFixed(2)),
              etiketler: [1,2,3,4].map(g => planla(null, g, now, false).etiket)};
    }""")
    print("FSRS:", r)
    kod = p.evaluate("koda()")
    once = p.evaluate("Object.keys(S.cards).length")
    p.evaluate("(k) => { localStorage.removeItem('yds.v1'); durumYukle(); S.hosgeldin=1; return iceAktar(k); }", kod)
    p.wait_for_timeout(300)
    sonra = p.evaluate("Object.keys(S.cards).length")
    print("yedek kod uzunluğu:", len(kod), "kart sayısı önce/sonra:", once, sonra)
    ctx.close()

    # 7) iPad ve yatay iPhone
    ipad_ua = IPHONE_UA.replace("iPhone; CPU iPhone OS", "iPad; CPU OS")
    for ad, w, h, ua in [("ipad-dikey", 820, 1180, ipad_ua), ("ipad-yatay", 1180, 820, ipad_ua), ("iphone-yatay", 844, 390, IPHONE_UA), ("iphone-se", 375, 667, IPHONE_UA)]:
        ctx, p = sayfa_ac(b, w, h, ua)
        p.goto(URL); p.wait_for_selector(".kurulum")
        p.click("[data-basla]"); p.wait_for_selector(".ana"); foto(p, f"{ad}-ana")
        p.click("[data-calis]"); p.wait_for_selector(".calis")
        foto(p, f"{ad}-kart-kapali")
        p.click("[data-kart]"); p.wait_for_timeout(200); foto(p, f"{ad}-kart")
        alt = p.locator(".alt .btn").first.bounding_box()
        print(ad, "karar düğmesi ekranda mı:", alt["y"] + alt["height"] <= h, f"(alt kenar {alt['y'] + alt['height']:.0f} / {h})")
        ctx.close()

    # 8) Çift dokunma ve mantık kontrolleri (koruma açık, gerçek süreler)
    ctx, p = sayfa_ac(b)
    p.goto(URL); p.wait_for_selector(".kurulum"); p.click("[data-basla]"); p.wait_for_selector(".ana")
    p.dblclick("[data-calis]"); p.wait_for_timeout(500)
    r = p.evaluate("({cevap: OT.cevap, kartlar: Object.keys(S.cards).length, ac: !!document.querySelector('[data-ac]')})")
    print("'Çalışmaya başla' çift dokunma:", r); assert r["cevap"] == 0 and r["kartlar"] == 0 and r["ac"]
    p.dblclick("[data-ac]"); p.wait_for_timeout(500)
    r = p.evaluate("({kartlar: Object.values(S.cards).map(c => c.st), karar: !!document.querySelector('[data-ogren]')})")
    print("'Anlamını göster' çift dokunma:", r); assert r["kartlar"] == [] and r["karar"]
    p.click("[data-ogren]"); p.wait_for_timeout(450)
    n1 = p.evaluate("bugun().n")
    p.click("[data-kapat]"); p.wait_for_selector(".ana"); p.wait_for_timeout(400)
    p.click("[data-calis]"); p.wait_for_selector(".calis")
    r = p.evaluate("({n: bugun().n, ilk: OT.q[0], tn: Object.entries(S.cards).filter(([i, c]) => c.tn).map(([i]) => i)})")
    print("yarım kalan tanışma:", r, "önce n =", n1)
    assert r["n"] == n1 and r["ilk"]["tur"] == "soru" and r["ilk"]["id"] in r["tn"]
    p.wait_for_timeout(450); p.click("[data-kapat]"); p.wait_for_selector(".ana")
    p.evaluate("goster('eleme')"); p.wait_for_selector(".eleme-kart"); p.wait_for_timeout(300)
    p.dblclick("[data-sag]"); p.wait_for_timeout(500)
    r = p.evaluate("ELEME.gecmis.length"); print("elemede çift dokunma, karar sayısı:", r); assert r == 1
    p.click("[data-kapat]"); p.wait_for_selector(".ana")
    r = p.evaluate("""() => {
      // 1) Yanlış sonra doğru: '1 g' denen kart bugün yeniden gelmesin
      const k = KARTLAR.find(x => !S.cards[x.id]); const t = Date.now();
      const a = planla(null, 1, t, false).n, b = planla(a, 3, t + 6e4, false);
      S.cards[k.id] = b.n; const bugunGelir = bugunVadeli().some(x => x.id === k.id); delete S.cards[k.id];
      // 2) Çeldiriciler: aynı eş anlam grubundan ya da listede yan yana duran kart çıkmasın
      let ihlal = 0, deneme = 0;
      for (const x of KARTLAR.filter(x => x.eg || x.lp)) for (let i = 0; i < 4; i++) { deneme++; for (const y of cevreden(x, 4)) if (esMi(x, y) || listedeYakin(x, y)) ihlal++; }
      // 3) Listeden gelen yeni kartta 'Diğer anlamları' satırı olmasın
      const yapay = KARTLAR.filter(x => !x.n && x.ltr && ikinciAnlam(x)).length;
      return { etiket: b.etiket, bugunGelir, ihlal, deneme, yapay, esli: KARTLAR.filter(x => x.es).length };
    }""")
    print("mantık kontrolleri:", r); assert not r["bugunGelir"] and r["ihlal"] == 0 and r["yapay"] == 0
    p.evaluate("guncelleme = { ad: 'Yenile', f: () => {} }; toast('Kopyalandı')"); p.wait_for_timeout(3400)
    r = p.inner_text("#toast"); print("güncelleme bildirimi geri geldi mi:", r.replace("\n", " ")); assert "Yeni sürüm" in r
    # Eş anlamlı kartı aç: satırlar ve görünüm
    p.evaluate("goster('calis', {ekstra: 1})"); p.wait_for_timeout(300)
    print("çalışma ekranında güncelleme bildirimi gizli mi:", not p.locator("#toast.acik").count()); assert not p.locator("#toast.acik").count()
    p.evaluate("""() => { guncelleme = null; const k = KART.get('2|suggest|'); OT = { mod: 'normal', liste: 'a', q: [{ id: k.id, tur: 'tanis' }], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0 }; ekran = 'calis'; siradaki(); }""")
    p.wait_for_timeout(400); p.click("[data-ac]"); p.wait_for_timeout(300); foto(p, "18-es-anlamlilar")
    print("suggest kartı:", p.inner_text(".kart").replace("\n", " | ")[:400])
    ctx.close()
    b.close()

print("HATALAR:", hatalar or "yok")
