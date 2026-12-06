# YDS Kelime Defteri

YDS 2020–2026 sınavlarında (12 oturum, 960 soru) çıkan kelime ve kalıplarla aralıklı tekrar çalışması.
iPhone/iPad'de ana ekrana eklenip çevrimdışı çalışan tek sayfalık bir web uygulaması.

- **Uygulama:** `docs/` (GitHub Pages buradan yayınlanır)
- **Veri:** `veri/ayristir.py` kaynak PDF'i `veri/ham.json`'a, `veri/hazirla.py` onu `docs/data.json`'a çevirir.
  Kaynak PDF ve ham tablo depoda yoktur.
- **Listeler:** `veri/listeler.py` üç Word listesini `veri/listeler.json`'a çevirir; uygulamada "Listelerim" olarak
  ayrıca çalışılır ve yeni kartlar önce bunlardan gelir. Word dosyaları depoda yoktur.
- **Ortam:** `uv venv --python 3.14 && uv pip install -r requirements.txt`. VS Code'da sunucu, test ve yayın
  "Tasks: Run Task" altında hazır.
- **Modlar:** Klasik ve Cümle içi çalışma modlarının her birinin kendi tekrar takvimi vardır. Ayrıca takvime yazmayan
  alıştırmalar: Bağlaç ustası, Eş anlam, Eşleştirme, Zorlandıklarım.
- **Algoritma:** FSRS-5 (varsayılan ağırlıklar). İlk tekrarlar çoktan seçmeli; kendini puanlama kartı
  ancak 3 başarılı tekrardan sonra gelir. "Zaten biliyorum" kartı 90 gün sonraya atar, bir kısmı yoklanır.
- **Test:** `.venv/bin/python -I test/tarayici_testi.py <ekran-klasörü>` (yerel sunucu: `cd docs && python3 -m http.server 8765`)
- **Yayın:** `./yayinla.sh "not"` — sw.js sürümünü günceller, açık uygulamalar "Yeni sürüm hazır" der.
  İlerleme tarayıcı deposunda durur; güncelleme onu silmez.

Kelime listesi ve sıklıklar: Enes Özdemir, *YDS İngilizce 2020–2026 Kelime ve Kalıp Tabloları*.
