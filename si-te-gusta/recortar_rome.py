#!/usr/bin/env python3
"""Recorta el frasco de Rome Paradox (foto con fondo beige en degradé) con una máscara dibujada a mano."""
import os
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "rome-paradox.png")).convert("RGBA")
m = Image.new("L", im.size, 0)
d = ImageDraw.Draw(m)
d.rounded_rectangle((624, 441, 871, 658), radius=8, fill=255)                 # tapa
d.rectangle((651, 650, 849, 708), fill=255)                                    # aro plateado
d.polygon([(560, 700), (934, 700), (957, 722), (952, 1640),                    # cuerpo
           (547, 1640), (537, 722)], fill=255)
d.ellipse((547, 1612, 952, 1668), fill=255)                                    # base curva
d.ellipse((537, 696, 957, 730), fill=255)                                      # hombro curvo
m = m.filter(ImageFilter.GaussianBlur(1.6))
im.putalpha(m)
im = im.crop(m.getbbox())
im.save(os.path.join(AQUI, "rome-paradox-recorte.png"))
print(im.size)
