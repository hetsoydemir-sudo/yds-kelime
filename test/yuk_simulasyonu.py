"""60 günlük kullanım simülasyonu: günlük tekrar/yeni kart yükü makul mü?"""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True)
    p = b.new_page(); p.goto("http://localhost:8765/"); p.wait_for_function("KARTLAR.length > 0")
    sonuc = p.evaluate("""() => {
      const gercek = Date.now; const t0 = new Date('2026-12-06T10:00:00').getTime();
      localStorage.clear(); durumYukle(); S.hosgeldin = 1;
      const satirlar = [];
      for (let gun = 0; gun < 84; gun++) {
        let saat = t0 + gun * 864e5;
        Date.now = () => saat;
        const o = bugunOzet();
        const q = kuyrukKur();
        let tekrar = 0, yeni = 0, cevap = 0;
        while (q.length && cevap < 2000) {
          const it = q.shift(); saat += 20000;
          const k = KART.get(it.id); const c = S.cards[k.id];
          if (it.tur === 'tanis') {
            bugun().n++; yeni++;
            if (Math.random() < 0.15) { biliniyorIsaretle(k.id); continue; }
            S.cards[k.id] = { st: 'n', u: saat }; q.splice(Math.min(3, q.length), 0, { id: k.id, tur: 'soru' }); continue;
          }
          cevap++; if (c && c.st === 'r') tekrar++;
          if (c && c.st === 'k') { S.cards[k.id] = { ...c, due: gunBasi(saat) + 120 * 864e5 }; continue; }
          const g = Math.random() < 0.85 ? 3 : 1;
          const { n } = planla(c && c.s ? c : null, g, saat); S.cards[k.id] = n;
          if (n.st === 'l') q.splice(Math.min(3, q.length), 0, { id: k.id, tur: 'soru' });
        }
        satirlar.push([gun, o.vadeli.length, o.limit, yeni, cevap]);
      }
      Date.now = gercek;
      const cek = KARTLAR.filter(k => cekirdekMi(k) && basladi(S.cards[k.id])).length;
      return { satirlar, cek, ogr: KARTLAR.filter(k => ogrenildi(S.cards[k.id])).length, kap: Math.round(kapsama() * 100) };
    }""")
    print("gün | vadeli tekrar | yeni limit | yeni | toplam cevap")
    for s in sonuc["satirlar"]:
        if s[0] % 7 == 0 or s[0] > 77: print(*s, sep=" | ")
    print("çekirdekte başlanan:", sonuc["cek"], "oturan:", sonuc["ogr"], "kapsama %", sonuc["kap"])
    b.close()
