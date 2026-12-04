#!/usr/bin/env python3
"""L'Eau d'Issey Pour Homme Intense: foto ambientada, frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "issey-intense.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(407, 212, 801, 596), radius=4 * E, fill=255)    # tapa
d.rounded_rectangle(s(401, 588, 809, 1206), radius=12 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "issey-intense-recorte.png"))
print(out.size)
