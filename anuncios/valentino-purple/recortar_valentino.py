#!/usr/bin/env python3
"""Born in Roma Purple Melancholia: foto ambientada oscura, frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "valentino-purple.jpg")).convert("RGB")
W, H = im.size
E = 8
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([v * E for v in (
    112, 44, 156, 44, 157, 90, 162, 95, 164, 112, 177, 118, 191, 134, 203, 154, 206, 175,
    206, 294, 199, 309, 76, 309, 69, 294, 69, 175, 72, 155, 84, 134, 98, 118, 107, 112,
    109, 95, 111, 90)], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "valentino-recorte.png"))
print(out.size)
