"""Cümle içi modunun kart havuzunu (çekirdek 1250 ∪ listeler) ve kart başına çeldirici adaylarını çıkarır.

Adaylar uygulamanın kendi süzgeçleriyle seçilir (anlam örtüşmesi, eş anlam grubu, listede yan yana duran kelimeler),
bu yüzden betik sayfayı tarayıcıda açıp hesabı orada yapar. Yerel sunucu açık olmalı:
    cd docs && ../.venv/bin/python -I -m http.server 8765
Çıktı: veri/cumle_kartlari.json  (cümle üretim ajanlarının girdisi; veri/cumle_rehberi.md ile birlikte okunur)
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

KOK = pathlib.Path(__file__).resolve().parent
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765/"

JS = r"""() => {
  const havuzMu = k => cekirdekMi(k) || !!k.ls;
  const esSet = k => new Set(esKelimeler(k).map(esNorm));
  const uygun = (k, x) => x.id !== k.id && x.en !== k.en && x.tr !== k.tr && (!k.pos || x.pos === k.pos)
    && !anlamOrtak(tumAnlam(x), tumAnlam(k)) && !esMi(k, x) && !listedeYakin(k, x)
    && !esSet(k).has(esNorm(x.en)) && !esSet(x).has(esNorm(k.en));
  const kisa = x => {
    const o = { id: x.id, en: x.en, anlam: anlam(x) };
    if (x.fn) o.islev = x.fn; if (x.y) o.yapi = YAPI[x.y].ad;
    return o;
  };
  const tekil = xs => { const gor = new Set(); return xs.filter(x => { const n = x.en.toLowerCase(); if (gor.has(n)) return false; gor.add(n); return true; }); };
  const havuz = KARTLAR.filter(havuzMu);
  return havuz.map(k => {
    const o = { id: k.id, en: k.en, anlam: anlam(k), tur: tur(k), t: k.t };
    const ik = ikinciAnlam(k); if (ik) o.diger_anlamlar = ik;
    if (k.fn) o.islev = k.fn;
    if (k.y) o.yapi = YAPI[k.y].ad;
    if (k.gap) o.bosluk = { kok: k.gap[0], parca: k.gap[1] };
    if (k.alt) o.diger_dogrular = k.alt;
    const es = esKelimeler(k); if (es.length) o.yakin_anlamlilar = es.slice(0, 8);
    o.cekirdek = cekirdekMi(k);
    o.listeler = k.ls || [];
    // Boşluk biçimi: edatlar ve fiil kısmı boş bırakılan eşdizimler parça seçenekli; diğerleri kartın kendisi
    if (k.t === 6) {
      o.bicim = 'parca';
      o.aday_parca = tekil(KARTLAR.filter(x => x.t === 6 && havuzMu(x) && uygun(k, x))).map(x => x.en).filter(e => !(k.alt || []).includes(e)).slice(0, 14);
    } else if (k.t === 8 && k.gap) {
      o.bicim = 'parca';
      o.aday_parca = T8_FIIL.filter(f => f !== k.gap[1] && !(k.alt || []).includes(f)).slice(0, 16);
    } else {
      o.bicim = 'kelime';
      // Bağlaçta aynı işlev + aynı yapı ikinci doğru olur (although ↔ while): aday bile olmasın
      const ayniBaglac = x => k.t === 7 && x.y === k.y && (x.fn || []).some(f => (k.fn || []).includes(f));
      let xs = KARTLAR.filter(x => x.t === k.t && uygun(k, x) && !ayniBaglac(x));
      xs.sort((a, b) => (havuzMu(b) - havuzMu(a)) || Math.abs(a.r - k.r) - Math.abs(b.r - k.r));
      xs = tekil(xs);
      o.aday = xs.slice(0, k.t === 7 ? 24 : 16).map(kisa);
    }
    return o;
  });
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True)
    p = b.new_page()
    p.goto(URL)
    p.wait_for_function("typeof KARTLAR !== 'undefined' && KARTLAR.length > 0 && LISTELER.length > 0")
    kartlar = p.evaluate(JS)
    b.close()

kartlar.sort(key=lambda k: (k["t"], k["id"]))
(KOK / "cumle_kartlari.json").write_text(json.dumps(kartlar, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
az = [k["id"] for k in kartlar if k["bicim"] == "kelime" and len(k["aday"]) < 8 or k["bicim"] == "parca" and len(k["aday_parca"]) < 6]
print(len(kartlar), "kart;", sum(k["bicim"] == "parca" for k in kartlar), "parça biçimli; adayı az olan:", len(az), az[:20])
