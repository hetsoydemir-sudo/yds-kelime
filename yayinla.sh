#!/bin/zsh
# Veriyi yeniden üretir, sw.js sürümünü dosyaların özetine göre günceller, GitHub'a gönderir.
# Kullanım: ./yayinla.sh "değişiklik notu"
set -e
cd "$(dirname "$0")"
[[ -f veri/ham.json ]] && .venv/bin/python -I veri/hazirla.py >/dev/null
SURUM=$(cat docs/index.html docs/style.css docs/app.js docs/data.json docs/manifest.webmanifest | shasum | cut -c1-10)
sed -i '' -E "s/^const SURUM = 'yds-[^']*';/const SURUM = 'yds-${SURUM}';/" docs/sw.js
git add -A
git commit -q -m "${1:-Güncelleme}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "Değişiklik yok"; exit 0; }
git push -q
echo "Yayınlandı: sürüm ${SURUM}"
