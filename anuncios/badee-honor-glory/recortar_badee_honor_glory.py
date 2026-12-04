#!/usr/bin/env python3
"""Badee Al Oud Honor & Glory (Lattafa): frasco blanco, recortado con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "badee-honor-glory.jpg")).convert("RGB")
W, H = im.size
E = 3


def s(*v):
    return [x * E for x in v]


m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
d.rounded_rectangle(s(386, 340, 637, 514), radius=24 * E, fill=255)   # tapa
d.rectangle(s(429, 505, 594, 556), fill=255)                          # cuello
d.rounded_rectangle(s(307, 551, 714, 1134), radius=30 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "badee-honor-glory-recorte.png"))
print(out.size)
