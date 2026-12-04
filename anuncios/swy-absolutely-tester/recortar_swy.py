#!/usr/bin/env python3
"""Stronger With You Absolutely: foto publicitaria con fondo naranja, frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "swy-absolutely.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.ellipse(s(413, 193, 667, 447), fill=255)                           # tapa esférica
d.rounded_rectangle(s(409, 372, 667, 525), radius=18 * E, fill=255)  # aro
d.rounded_rectangle(s(251, 530, 821, 1186), radius=70 * E, fill=255) # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "swy-recorte.png"))
print(out.size)
