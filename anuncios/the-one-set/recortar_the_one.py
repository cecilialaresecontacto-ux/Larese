#!/usr/bin/env python3
"""Estuche The One: los productos están delante de una caja casi blanca, así que se recortan con
máscaras a mano (frasco, crema y mini de viaje) y se deja la caja afuera."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "dg-the-one-set.jpg")).convert("RGBA")
W, H = im.size
E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
# frasco
d.rounded_rectangle(s(549, 862, 841, 1042), radius=9 * E, fill=255)   # vidrio
d.rectangle(s(643, 850, 749, 864), fill=255)                          # anillo dorado
d.rectangle(s(651, 826, 742, 852), fill=255)                          # cuello
d.rectangle(s(586, 778, 806, 829), fill=255)                          # tapa
# crema (tubo que se angosta hacia abajo + tapa)
d.polygon(s(872, 646, 1011, 646, 1009, 760, 1005, 900, 999, 962, 982, 991, 899, 991, 896, 960,
            892, 845, 887, 760, 881, 700), fill=255)
d.rounded_rectangle(s(906, 985, 972, 1042), radius=5 * E, fill=255)
# mini de viaje
d.rounded_rectangle(s(1037, 583, 1101, 1042), radius=6 * E, fill=255)
m = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
im.putalpha(m)
im = im.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
im.save(os.path.join(AQUI, "the-one-recorte.png"))
print(im.size)
