#!/usr/bin/env python3
"""L'Eau d'Issey Pour Homme Sport: foto ambientada, frasco con máscara a mano (sin la caja)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "issey-sport.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
s = lambda *v: [x * E for x in v]
ImageDraw.Draw(m).rounded_rectangle(s(245, 73, 371, 381), radius=3 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "issey-sport-recorte.png"))
print(out.size)
