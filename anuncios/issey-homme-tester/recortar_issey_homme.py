#!/usr/bin/env python3
"""L'Eau d'Issey Pour Homme (tester): foto ambientada, frasco con máscara a mano (sin la caja)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "issey-homme-tester.jpg")).convert("RGB")
W, H = im.size
E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(591, 447, 837, 694), radius=3 * E, fill=255)    # tapa
d.rounded_rectangle(s(591, 688, 836, 1162), radius=8 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "issey-homme-recorte.png"))
print(out.size)
