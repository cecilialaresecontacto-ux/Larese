#!/usr/bin/env python3
"""Qimmah: foto con agua y caja detrás, así que el frasco va con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "qimmah.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(41, 83, 194, 279), radius=4 * E, fill=255)    # tapa calada dorada
d.rounded_rectangle(s(43, 274, 190, 386), radius=6 * E, fill=255)   # frasco verde
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "qimmah-recorte.png"))
print(out.size)
