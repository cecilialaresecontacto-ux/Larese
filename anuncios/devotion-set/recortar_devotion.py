#!/usr/bin/env python3
"""Estuche Devotion: el frasco está pegado a la caja, así que se recorta a mano (frasco y mini)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "dg-devotion-set.jpg")).convert("RGBA")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(303, 277, 396, 437), radius=6 * E, fill=255)   # frasco
d.rounded_rectangle(s(322, 209, 372, 280), radius=2 * E, fill=255)   # tapa
d.rounded_rectangle(s(406, 223, 437, 437), radius=4 * E, fill=255)  # mini
m = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
im.putalpha(m)
im = im.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
im.save(os.path.join(AQUI, "devotion-recorte.png"))
print(im.size)
