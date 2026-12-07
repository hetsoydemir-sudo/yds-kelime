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


def cevapla(p, limit=200, foto_tipler=None, onek="tip-"):
    """Çalışma ekranında rastgele ama gerçekçi cevaplar verir; görülen soru tiplerini döndürür."""
    gorulen = {}
    for _ in range(limit):
        p.wait_for_timeout(120)
        if p.locator(".ozet").count():
            return gorulen
        tip = p.locator(".soru-tipi").first.inner_text() if p.locator(".soru-tipi").count() else "?"
        anahtar = tip.split("·")[0].strip()
        if foto_tipler is not None and anahtar not in gorulen:
            foto(p, f"{onek}{len(gorulen):02d}")
        gorulen[anahtar] = gorulen.get(anahtar, 0) + 1
        if p.locator("[data-ac]").count():
            p.locator("[data-ac]").click(); p.wait_for_timeout(80)
        if p.locator("[data-ogren]").count():
            (p.locator("[data-biliyorum]") if random.random() < 0.2 else p.locator("[data-ogren]")).click()
        elif p.locator(".kaydir-kart").count():
            if random.random() < 0.3:
                p.locator(".kaydir-kart [data-anlam]").click(); p.wait_for_timeout(60)
            p.locator(random.choice(["[data-sag]", "[data-sag]", "[data-zor]", "[data-sol]"])).click()
            p.wait_for_timeout(260)
            if p.locator("[data-devam]").count():
                p.locator("[data-devam]").first.click()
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

    # 4) Modlar ekranı ve alıştırmalar
    p.click("[data-modlar]"); p.wait_for_selector(".modlar"); foto(p, "09-modlar")
    print("modlar:", p.inner_text(".modlar").replace("\n", " | ")[:500])
    cumle_say = p.evaluate("CUMLE_SAY"); print("cümleli kart:", cumle_say)
    assert p.locator("[data-mod='cumle']").is_disabled() == (cumle_say == 0), "Cümle içi seçilebilirliği cümle sayısına uymuyor"
    p.click("[data-alis='usta']"); p.wait_for_selector(".calis"); foto(p, "10-usta")
    t2 = cevapla(p, limit=80); print("usta tipleri:", t2); foto(p, "10b-usta-ozet")
    p.click("[data-ana]"); p.wait_for_selector(".modlar")
    # Eş anlam + şıkların anlamı
    p.click("[data-alis='es']"); p.wait_for_selector(".secenek"); foto(p, "19-esanlam")
    p.locator(".secenek").nth(0).click(); p.wait_for_timeout(400)
    if not p.locator(".secenek.yanlis").count():
        p.locator(".secenek").nth(1).click(); p.wait_for_timeout(250)
    gor = p.locator(".sec-anlam:visible").count(); print("şık anlamları görünen:", gor); assert gor >= 3, "şık anlamları açılmadı"
    foto(p, "20-sik-anlamlari")
    p.click("[data-devam]")
    t3 = cevapla(p, limit=80, foto_tipler=True, onek="es-"); print("eş anlam tipleri:", t3)
    foto(p, "21-esanlam-ozet")
    # Takıldıkların satırından yıldızlama
    if p.locator(".takilan [data-yildiz]").count():
        p.locator(".takilan [data-yildiz]").first.click(); p.wait_for_timeout(100)
        assert p.locator(".takilan [data-yildiz]").first.get_attribute("aria-pressed") == "true"
    p.click("[data-ana]"); p.wait_for_selector(".modlar")
    # Eşleştirme: bir yanlış eşleşme, sonra hepsi doğru
    p.click("[data-alis='eslestir']"); p.wait_for_selector(".es-oge"); foto(p, "23-eslestir")
    yanlis_yapildi = False
    for _ in range(8):
        if p.locator(".ozet").count(): break
        ids = p.evaluate("[...document.querySelectorAll('.es-oge[data-taraf=en]:not(.tamam)')].map(b => b.dataset.id)")
        if not ids: p.wait_for_timeout(700); continue
        if not yanlis_yapildi and len(ids) > 1:
            p.click(f".es-oge[data-taraf=en][data-id={json.dumps(ids[0])}]"); p.click(f".es-oge[data-taraf=tr][data-id={json.dumps(ids[1])}]")
            p.wait_for_timeout(120); foto(p, "24-eslestir-yanlis"); p.wait_for_timeout(500); yanlis_yapildi = True
        for j, i in enumerate(ids):
            p.click(f".es-oge[data-taraf=en][data-id={json.dumps(i)}]"); p.click(f".es-oge[data-taraf=tr][data-id={json.dumps(i)}]")
            if j == 1 and _ == 0: foto(p, "23b-eslestir-yarim")
        p.wait_for_timeout(900)
    p.wait_for_selector(".ozet"); foto(p, "25-eslestir-ozet")
    r = p.evaluate("({cevap: OT.cevap, dogru: OT.dogru, takilan: OT.takilan.length, top: OT.top})"); print("eşleştirme:", r)
    assert r["cevap"] == r["top"] and r["takilan"] == 2 and r["dogru"] == r["top"] - 2
    a = p.evaluate("bugun().a || 0"); print("alıştırma cevapları (seri sayacı a):", a); assert a >= r["top"]
    ilerleme = p.evaluate("document.querySelector('.ilerleme i')?.style.width"); print("eşleştirme ilerleme çubuğu:", ilerleme)
    p.click("[data-ana]"); p.wait_for_selector(".modlar")
    # Yıldız: çalışma ekranının üst çubuğundan aç/kapa/aç
    p.evaluate("goster('calis', {ekstra: 3})"); p.wait_for_selector("[data-yildiz]")
    kid = p.evaluate("OT.q[0].id")
    bas = p.evaluate("(id) => yildizli(id)", kid)  # takıldıklarından yıldızlanmış olabilir
    for beklenen in [not bas, bas, not bas]:
        p.click(".calis-ust [data-yildiz]"); p.wait_for_timeout(80)
        assert p.evaluate("(id) => yildizli(id)", kid) == beklenen
    foto(p, "26-yildiz")
    p.click("[data-kapat]"); p.wait_for_selector(".ana")
    p.click("[data-modlar]"); p.wait_for_selector(".modlar"); foto(p, "27-modlar-sonra")
    p.click("[data-alis='zor']"); p.wait_for_selector(".calis")
    t4 = cevapla(p, limit=60); print("zorlandıklarım tipleri:", t4); foto(p, "28-zor-ozet")
    p.click("[data-ana]"); p.wait_for_selector(".modlar")
    # Kaydırarak tekrar: sağa sürükle = bildim, sola düğme (bakmadan) = anlam + Devam; takvim değişmez
    takvim_once = p.evaluate("JSON.stringify(H())")
    p.click("[data-alis='kaydir']"); p.wait_for_selector(".kaydir-kart"); foto(p, "22-kaydir")
    kutu = p.locator(".kaydir-kart [data-anlam]").bounding_box()
    x, y = kutu["x"] + kutu["width"] / 2, kutu["y"] + kutu["height"] / 2
    p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + 70, y, steps=5); foto(p, "22b-kaydir-surukle")
    p.mouse.move(x + 170, y, steps=5); p.mouse.up(); p.wait_for_timeout(450)
    r = p.evaluate("({mod: OT.mod, cevap: OT.cevap, dogru: OT.dogru})"); print("kaydırarak tekrar, sürükleme sonrası:", r)
    assert r == {"mod": "kaydir", "cevap": 1, "dogru": 1}, "sağa sürükleme 'bildim' sayılmadı"
    p.click("[data-sol]"); p.wait_for_timeout(200)
    assert p.locator("[data-devam]").count() == 1 and "bekliyor" not in p.get_attribute(".kaydir-kart [data-anlam]", "class"), "bakmadan bilemedim: anlam açılmadı"
    p.click("[data-devam]")
    t5 = cevapla(p, limit=60); print("kaydırarak tekrar tipleri:", t5); foto(p, "22c-kaydir-ozet")
    assert p.evaluate("JSON.stringify(H())") == takvim_once, "Kaydırarak tekrar takvimi değiştirdi"
    p.click("[data-ana]"); p.wait_for_selector(".modlar"); p.click("[data-geri-ana]")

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

    # 6a) Ayrı hafıza: Cümle içi kendi kartlarıyla çalışır, Klasik'e dokunmaz; fren iki modun toplamına bakar
    # Veride cümle yoksa (yayından önce) 40 karta sahte cümle konur
    p.evaluate("""() => {
      window._ornek = [];
      if (CUMLE_SAY) return;
      const ornek = KARTLAR.filter(k => cekirdekMi(k) && !S.cards[k.id]).slice(0, 40);
      ornek.forEach(k => { k.ex = { o: [`We saw the {${k.en}} there.`, 'Orada {onu} gördük.'], s: ['In many towns, people ---- it every day before work.', 'Pek çok kasabada insanlar bunu her gün {yapar}.', k.en, [['alpha', null], ['beta', null], ['gamma', null], ['delta', null]]] }; });
      CUMLE_SAY = ornek.length; window._ornek = ornek.map(k => k.id);
    }""")
    klasik_once = p.evaluate("JSON.stringify(S.cards)")
    p.evaluate("goster('modlar')"); p.wait_for_selector(".modlar")
    p.click("[data-mod='cumle']"); p.wait_for_selector(".ana"); foto(p, "29-ana-cumle-ici")
    assert p.evaluate("document.querySelector('.mod-etiket').textContent") == "Cümle içi"
    p.click("[data-calis]"); p.wait_for_selector(".calis")
    assert p.locator(".cumle mark.vurgu").count() >= 1, "Cümle içi tanışma cümleyle başlamadı"
    foto(p, "31-cumle-tanis")
    tc = cevapla(p, limit=60); print("Cümle içi soru tipleri:", tc)  # tur 20 cevap; tanışmalar da adım sayılır
    assert "işaretli kelimenin anlamı?" in tc, "cümlede anlam sorusu gelmedi"
    r = p.evaluate("""(once) => ({ klasikAyni: JSON.stringify(S.cards) === once, cm: Object.keys(S.cm).length,
      hepsiCumleli: Object.keys(S.cm).every(id => KART.get(id).ex), cn: bugun().cn, n: bugun().n })""", klasik_once)
    print("hafıza ayrımı:", r); assert r["klasikAyni"] and r["cm"] > 0 and r["hepsiCumleli"] and r["cn"] > 0
    p.click("[data-ana]"); p.wait_for_selector(".ana")
    r = p.evaluate("""() => {
      const once = bugunOzet().limit, yedek = JSON.stringify(S.cards), t = Date.now();
      KARTLAR.filter(k => !S.cards[k.id] && !k.ex).slice(0, 80).forEach(k => { S.cards[k.id] = { st: 'r', s: 5, d: 5, due: t - 1000, last: t - 5 * 864e5, u: t }; });
      const sonra = bugunOzet().limit;
      S.cards = JSON.parse(yedek);
      return { once, sonra, mod: modAd() };
    }""")
    print("ortak fren (Cümle içi yeni sınırı, Klasik'te 80 tekrar birikince):", r); assert r["sonra"] < r["once"]
    # 6b) Cümle içi ekranları: cümlede anlam, YDS biçiminde boşluk (doğru/yanlış), cümleli çevir
    kid = p.evaluate("KARTLAR.find(k => k.ex && k.ex.n && k.t === 1)?.id || KARTLAR.find(k => k.ex).id")
    kur = """([id, tip]) => { clearTimeout(OT?.zaman); const k = KART.get(id);
      OT = { mod: 'normal', q: [{ id, tur: 'soru' }, { id, tur: 'soru' }], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [] };
      ekran = 'calis'; soruEkran(k, tip); }"""
    for tip in ("canlam", "cbosluk"):
        for durum in ("dogru", "yanlis"):
            p.evaluate(kur, [kid, tip]); p.wait_for_timeout(150)
            if tip == "cbosluk":
                assert p.locator(".c-bosluk").count() >= 1 and p.locator(".secenek").count() == 5, "boşluk sorusu eksik"
                assert p.locator(".secenek .harf").first.inner_text() == "A"
            # Doğru şık: veriden
            dogru_metin = p.evaluate("(tip) => { const k = KART.get(OT.q[0].id); return tip === 'cbosluk' ? k.ex.s[2] : anlam(k); }", tip)
            metinler = p.locator(".secenek .sec-metin").evaluate_all("es => es.map(e => e.firstChild.textContent)")
            j = metinler.index(dogru_metin)
            p.locator(".secenek").nth(j if durum == "dogru" else (j + 1) % len(metinler)).click(); p.wait_for_timeout(250)
            zaman = p.evaluate("OT.zaman ?? null"); p.evaluate("clearTimeout(OT.zaman)")
            assert p.locator(".c-bilgi .cumle-tr mark.vurgu").count() >= 1, f"{tip} {durum}: çeviri yok"
            if tip == "cbosluk":
                assert p.locator(".c-bosluk").count() == 0 and not p.locator(".cumle-blok .ses.bekle").count(), "boşluk dolmadı"
                dolu = p.locator("[data-cumle] mark.vurgu").all_inner_texts()
                cevap = p.evaluate("(id) => KART.get(id).ex.s[2]", kid)
                assert dolu == cevap.split(" / "), f"boşluk cevapla dolmadı: {dolu} / {cevap}"
                assert p.locator(".c-not").count() == 1, "not görünmedi"
                if durum == "dogru":
                    assert zaman is None, "boşluk sorusunda kendiliğinden geçiş kuruldu"
            foto(p, f"32-{tip}-{durum}")
    # Çift boşluklu bağlaç (whether … or gibi) varsa: iki boşluk iki parçayla dolar
    cift = p.evaluate("KARTLAR.find(k => k.ex && k.ex.s[2].includes(' / '))?.id || null")
    if cift:
        p.evaluate(kur, [cift, "cbosluk"]); p.wait_for_timeout(150)
        assert p.locator(".c-bosluk").count() == 2, "çift bağlaçta iki boşluk yok"
        cevap = p.evaluate("(id) => KART.get(id).ex.s[2]", cift)
        metinler = p.locator(".secenek .sec-metin").evaluate_all("es => es.map(e => e.firstChild.textContent)")
        p.locator(".secenek").nth(metinler.index(cevap)).click(); p.wait_for_timeout(200); p.evaluate("clearTimeout(OT.zaman)")
        assert p.locator("[data-cumle] mark.vurgu").all_inner_texts() == cevap.split(" / "), "çift boşluk dolmadı"
        foto(p, "32b-cift-baglac")
    # Yanlışta seçilen şık ve anlamı bilgi kutusunda; harfle (A–E) cevap
    p.evaluate(kur, [kid, "cbosluk"]); p.wait_for_timeout(150)
    yanlis_harf = p.evaluate("'abcde'[[...document.querySelectorAll('.secenek .sec-metin')].findIndex(e => e.firstChild.textContent !== KART.get(OT.q[0].id).ex.s[2])]")
    p.keyboard.press(yanlis_harf); p.wait_for_timeout(200); p.evaluate("clearTimeout(OT.zaman)")
    assert p.locator(".secenek.yanlis").count() == 1 and "Senin seçtiğin" in p.inner_text(".c-bilgi"), "harfle cevap ya da seçilen şık bilgisi yok"
    # Yoklama (elenmiş kart) Cümle içi'nde cümlede anlam sorusuyla gelir
    p.evaluate("""(id) => { clearTimeout(OT?.zaman); S.cm[id] = { st: 'k', due: Date.now() - 1000, u: Date.now() };
      OT = { mod: 'normal', q: [{ id, tur: 'soru' }, { id, tur: 'soru' }], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [] }; ekran = 'calis'; siradaki(); }""", kid)
    p.wait_for_timeout(150)
    ust = p.inner_text(".soru-tipi"); print("Cümle içi yoklama:", ust)
    assert ust.startswith("yoklama") and p.locator(".cumle").count() == 1, "yoklama cümleyle gelmedi"
    p.evaluate("(id) => { delete S.cm[id]; }", kid)
    p.evaluate(kur, [kid, "ccevir"]); p.wait_for_timeout(150)
    assert p.locator(".kaydir-kart .cumle-blok").count() == 1 and p.locator(".cumle-tr").count() == 0, "cümleli kaydırma kartı eksik"
    p.click(".kaydir-kart [data-anlam]"); p.wait_for_timeout(150)
    assert p.locator(".cumle-tr").count() == 1 and p.locator("[data-sag], [data-sol], [data-zor]").count() == 3, "cümleli kaydırma kartında çeviri/düğmeler eksik"
    foto(p, "33-ccevir")
    p.click("[data-sag]"); p.wait_for_timeout(400)
    planli = p.evaluate("(id) => (S.cm[id]?.due || 0) > Date.now()", kid)
    print("kaydırma kartı (Cümle içi, bildim) planlandı:", planli); assert planli, "bildim sonrası kart planlanmadı"
    p.evaluate(kur, [kid, "ccevir"]); p.wait_for_timeout(150)
    p.click("[data-sol]"); p.wait_for_timeout(200)
    assert p.locator("[data-devam]").count() == 1 and p.locator(".cumle-tr").count() == 1, "bakmadan bilemedim: anlam ve Devam görünmedi"
    foto(p, "33b-ccevir-bilemedim")
    p.click("[data-devam]"); p.wait_for_timeout(200)
    p.evaluate("(id) => { clearTimeout(OT?.zaman); delete S.cm[id]; }", kid)
    p.evaluate("OT = null; goster('ana')"); p.wait_for_selector(".ana")
    p.evaluate("goster('modlar')"); p.wait_for_selector(".modlar"); foto(p, "30-modlar-cumle-secili")
    p.click("[data-mod='klasik']"); p.wait_for_selector(".ana")
    assert p.evaluate("document.querySelector('.mod-etiket').textContent") == "Klasik"
    # Klasik modda cümle görünmez (cümleli kartlarda: tanışma, soru tipleri, soru ekranı)
    r = p.evaluate("""() => { const ks = KARTLAR.filter(x => x.ex).slice(0, 40); let tip = 0, ekr = 0;
      const durumlar = [undefined, { st: 'l', reps: 1, ok: 1 }, { st: 'r', reps: 5, ok: 4, s: 12 }, { st: 'k' }];
      for (const k of ks) for (const c of durumlar) for (let i = 0; i < 4; i++) if (CUMLE_TIP.has(soruTipiSec(k, c, 'normal'))) tip++;
      for (const k of ks.slice(0, 10)) for (const tur of ['tanis', 'soru']) {
        OT = { mod: 'normal', q: [{ id: k.id, tur }, { id: k.id, tur: 'soru' }], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [] };
        ekran = 'calis'; siradaki(); clearTimeout(OT.zaman); if (document.querySelector('.cumle, .cumle-tr')) ekr++; }
      OT = null; return { kart: ks.length, tip, ekr }; }""")
    print("Klasik modda cümle:", r); assert r["kart"] > 0 and r["tip"] == 0 and r["ekr"] == 0, "Klasik modda cümle göründü"
    p.evaluate("if (_ornek.length) { _ornek.forEach(id => delete KART.get(id).ex); CUMLE_SAY = 0; } goster('ana')")

    # 6) FSRS ve yedek birleştirme kontrolleri
    r = p.evaluate("""() => {
      const now = Date.now();
      const a = planla(null, 3, now, false), b = planla(a.n, 3, now + 3*864e5, false), c = planla(b.n, 1, now + 12*864e5, false);
      return {ilk: a.etiket, ikinci: b.etiket, unutma: c.etiket, s: [a.n.s, b.n.s, c.n.s].map(x => +x.toFixed(2)),
              etiketler: [1,2,3,4].map(g => planla(null, g, now, false).etiket)};
    }""")
    print("FSRS:", r)
    kod = p.evaluate("koda()")
    say = "[Object.keys(S.cards).length, Object.keys(S.cm).length, Object.values(S.yz).filter(y => y.v).length]"
    once = p.evaluate(say)
    p.evaluate("(k) => { localStorage.removeItem('yds.v1'); durumYukle(); S.hosgeldin=1; return iceAktar(k); }", kod)
    p.wait_for_timeout(300)
    sonra = p.evaluate(say)
    assert once == sonra, "yedekten dönüşte kart/hafıza/yıldız sayısı değişti"
    print("yedek kod uzunluğu:", len(kod), "kart sayısı önce/sonra:", once, sonra)
    ctx.close()

    # 7) iPad ve yatay iPhone
    ipad_ua = IPHONE_UA.replace("iPhone; CPU iPhone OS", "iPad; CPU OS")
    for ad, w, h, ua in [("ipad-dikey", 820, 1180, ipad_ua), ("ipad-yatay", 1180, 820, ipad_ua), ("iphone-yatay", 844, 390, IPHONE_UA), ("iphone-se", 375, 667, IPHONE_UA)]:
        ctx, p = sayfa_ac(b, w, h, ua)
        p.goto(URL); p.wait_for_selector(".kurulum")
        p.click("[data-basla]"); p.wait_for_selector(".ana"); foto(p, f"{ad}-ana")
        p.click("[data-modlar]"); p.wait_for_selector(".modlar"); foto(p, f"{ad}-modlar"); p.click("[data-geri-ana]"); p.wait_for_selector(".ana")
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
    r = p.evaluate("""() => {
      let az = 0, ele = 0, ikinci = 0, n = 0;
      const havuz = esHavuz();
      for (const k of havuz) for (const tip of ['es', 'es2', 'es', 'es2']) {
        const s = soruKur(k, tip); n++;
        if (s.secenekler.length !== 5 || s.secenekler.filter(o => o.d).length !== 1) az++;
        const h = esNorm(k.en);
        const dogru = s.secenekler.find(o => o.d).m;
        for (const e of tip === 'es' ? s.ipucu : [dogru]) { const m = esNorm(e); if (m.includes(h) || h.includes(m)) ele++; }
        const esKart = esKelimeler(k).flatMap(e => EN_KART.get(esNorm(e)) || []);
        for (const o of s.secenekler) if (!o.d && esKart.some(x => x.id !== o.x.id && (anlamOrtak(tumAnlam(x), tumAnlam(o.x)) || esMi(x, o.x)))) ikinci++;
      }
      return { havuz: havuz.length, soru: n, eksik: az, eleVeren: ele, ikinciDogru: ikinci };
    }""")
    print("eş anlam soruları:", r); assert r["havuz"] > 300 and r["eksik"] == 0 and r["eleVeren"] == 0 and r["ikinciDogru"] == 0
    p.evaluate("guncelleme = { ad: 'Yenile', f: () => {} }; toast('Kopyalandı')"); p.wait_for_timeout(3400)
    r = p.inner_text("#toast"); print("güncelleme bildirimi geri geldi mi:", r.replace("\n", " ")); assert "Yeni sürüm" in r
    # Cevaptan sonra şıkka dokunma: anlamlar açılır, geçiş durur; kendiliğinden geçişten hemen sonraki dokunuş yeni soruyu cevaplamaz
    p.evaluate("S.ipucu = { ...(S.ipucu || {}), sik: 1 }; goster('alistirma', 'es')"); p.wait_for_selector(".secenek"); p.wait_for_timeout(450)
    dogru_i = "() => [...document.querySelectorAll('.secenek .sec-metin')].findIndex(e => e.firstChild.textContent === KART.get(OT.q[0].id).en)"
    i = p.evaluate(dogru_i); assert i >= 0
    p.locator(".secenek").nth(i).click(); once = p.evaluate("OT.cevap")
    p.wait_for_timeout(450); p.locator(".secenek").nth((i + 1) % 5).click(); p.wait_for_timeout(900)
    r = p.evaluate("({cevap: OT.cevap, kilit: !!document.querySelector('.secenekler.kilit'), acik: document.querySelectorAll('.sec-anlam:not(.gizli)').length, devam: !!document.querySelector('.alt .btn[data-devam]')})")
    print("cevaptan sonra şıkka dokunma:", r); assert r["cevap"] == once and r["kilit"] and r["acik"] >= 3 and r["devam"]
    p.click(".alt .btn[data-devam]"); p.wait_for_selector(".secenekler:not(.kilit)"); p.wait_for_timeout(450)
    i = p.evaluate(dogru_i); p.locator(".secenek").nth(i).click(); once = p.evaluate("OT.cevap")
    p.wait_for_function("!document.querySelector('.secenekler.kilit')", timeout=3000)  # kendiliğinden geçti
    p.locator(".secenek").nth(0).click(); p.wait_for_timeout(300)
    r = p.evaluate("({cevap: OT.cevap, kilit: !!document.querySelector('.secenekler.kilit'), sure: korumaSuresi})")
    print("kendiliğinden geçişten hemen sonra dokunma:", r); assert r["cevap"] == once and not r["kilit"] and r["sure"] == 900
    p.wait_for_timeout(700); p.locator(".secenek").nth(0).click(); p.wait_for_timeout(100)
    assert p.evaluate("OT.cevap") == once + 1, "koruma süresi geçince cevap alınmadı"
    p.evaluate("clearTimeout(OT.zaman)"); p.click("[data-kapat]"); p.wait_for_timeout(300)
    # Bağlaç işlev/yapı sorusunda cevaptan sonra Türkçe karşılık görünür (kuzenin geri bildirimi)
    for tip in ("islev", "yapi"):
        p.evaluate("""(tip) => { const k = KART.get('7|although|karşıtlık (zıtlık)'); OT = { mod: 'usta', q: [{ id: k.id, tur: 'soru' }, { id: k.id, tur: 'soru' }], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0, takilan: [] }; ekran = 'calis'; soruEkran(k, tip); }""", tip)
        p.wait_for_timeout(450); p.locator(".secenek").first.click(); p.wait_for_timeout(200)
        r = p.inner_text(".bb-anlam") if p.locator(".bb-anlam").count() else ""
        print(f"bağlaç {tip} sonrası:", r); assert "rağmen" in r
        p.evaluate("clearTimeout(OT.zaman)")
    p.wait_for_timeout(450); p.click("[data-kapat]"); p.wait_for_timeout(300)
    # Eş anlamlı kartı aç: satırlar ve görünüm
    p.evaluate("goster('calis', {ekstra: 1})"); p.wait_for_timeout(300)
    print("çalışma ekranında güncelleme bildirimi gizli mi:", not p.locator("#toast.acik").count()); assert not p.locator("#toast.acik").count()
    p.evaluate("""() => { guncelleme = null; const k = KART.get('2|suggest|'); OT = { mod: 'normal', liste: 'a', q: [{ id: k.id, tur: 'tanis' }], cevap: 0, dogru: 0, yeni: 0, bas: Date.now(), turBas: 0 }; ekran = 'calis'; siradaki(); }""")
    p.wait_for_timeout(400); p.click("[data-ac]"); p.wait_for_timeout(300); foto(p, "18-es-anlamlilar")
    print("suggest kartı:", p.inner_text(".kart").replace("\n", " | ")[:400])
    ctx.close()
    b.close()

print("HATALAR:", hatalar or "yok")
