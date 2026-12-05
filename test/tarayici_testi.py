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
        ctx.close()
    b.close()

print("HATALAR:", hatalar or "yok")
