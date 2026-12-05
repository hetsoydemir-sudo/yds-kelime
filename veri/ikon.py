"""Uygulama ikonları: lacivert zemin, krem serif "Aa", ince çizgi."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SITE = Path(__file__).resolve().parent.parent / "docs"
N = 1024
img = Image.new("RGB", (N, N), "#27467a")
d = ImageDraw.Draw(img)
# hafif dikey ton geçişi
for y in range(N):
    t = y / N
    r, g, b = int(0x2d - 10 * t), int(0x4f - 14 * t), int(0x86 - 18 * t)
    d.line([(0, y), (N, y)], fill=(r, g, b))
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", 470)
yazi = "Aa"
x0, y0, x1, y1 = d.textbbox((0, 0), yazi, font=f)
d.text(((N - (x1 - x0)) / 2 - x0, (N - (y1 - y0)) / 2 - y0 - 40), yazi, font=f, fill="#f4efe4")
d.rounded_rectangle([N * 0.30, N * 0.735, N * 0.70, N * 0.735 + 22], radius=11, fill="#9fb4dc")
for s in (180, 192, 512):
    img.resize((s, s), Image.LANCZOS).save(SITE / f"ikon-{s}.png", optimize=True)
print("tamam")
