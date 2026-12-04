#!/usr/bin/env python3
"""Hawas Tropical: foto ambientada (higo, coco, menta), frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "hawas-tropical.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(133, 146, 219, 183), radius=6 * E, fill=255)   # tapa
d.rectangle(s(141, 178, 211, 228), fill=255)                         # cuello blanco
d.rounded_rectangle(s(86, 223, 266, 479), radius=30 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "hawas-tropical-recorte.png"))
print(out.size)
