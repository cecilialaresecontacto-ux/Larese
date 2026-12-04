#!/usr/bin/env python3
"""Hawas Black: foto ambientada oscura (lluvia, frutas), frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "hawas-black.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(518, 180, 735, 292), radius=30 * E, fill=255)   # tapa de cuerda
d.rectangle(s(548, 285, 704, 372), fill=255)                          # cuello
d.rounded_rectangle(s(406, 366, 848, 946), radius=70 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "hawas-black-recorte.png"))
print(out.size)
