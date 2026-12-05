# YDS Kelime Defteri

YDS 2020–2026 sınavlarında (12 oturum, 960 soru) çıkan kelime ve kalıplarla aralıklı tekrar çalışması.
iPhone/iPad'de ana ekrana eklenip çevrimdışı çalışan tek sayfalık bir web uygulaması.

- **Uygulama:** `docs/` (GitHub Pages buradan yayınlanır)
- **Veri:** `veri/ayristir.py` kaynak PDF'i `veri/ham.json`'a, `veri/hazirla.py` onu `docs/data.json`'a çevirir.
  Kaynak PDF ve ham tablo depoda yoktur.
- **Algoritma:** FSRS-5 (varsayılan ağırlıklar). İlk tekrarlar çoktan seçmeli; kendini puanlama kartı
  ancak 3 başarılı tekrardan sonra gelir. "Zaten biliyorum" kartı 90 gün sonraya atar, bir kısmı yoklanır.
- **Test:** `.venv/bin/python -I test/tarayici_testi.py <ekran-klasörü>` (yerel sunucu: `cd docs && python3 -m http.server 8765`)
- **Yayın:** `./yayinla.sh "not"` — sw.js sürümünü günceller, açık uygulamalar "Yeni sürüm hazır" der.
  İlerleme tarayıcı deposunda durur; güncelleme onu silmez.

Kelime listesi ve sıklıklar: Enes Özdemir, *YDS İngilizce 2020–2026 Kelime ve Kalıp Tabloları*.
