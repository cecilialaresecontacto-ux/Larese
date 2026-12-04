#!/usr/bin/env python3
"""Rayhaan (lobo): frasco negro delante de la caja negra, así que va con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "rayhaan-lobo.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(427, 136, 516, 247), radius=4 * E, fill=255)   # tapa
d.rounded_rectangle(s(349, 246, 592, 539), radius=6 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "rayhaan-lobo-recorte.png"))
print(out.size)
