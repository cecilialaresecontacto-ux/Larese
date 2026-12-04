#!/usr/bin/env python3
"""Tharwah Silver (Lattafa Pride): frasco negro con tapa esfera, recortado con máscara a mano.

Hojas de menta y astillas de madera tapan las esquinas de abajo: se rellenan copiando el
mismo borde liso del frasco desde más arriba.
"""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "tharwah-silver.jpg")).convert("RGB")
W, H = im.size



def degrade(w, h, n=24, lado=None):
    """Máscara que entra suave arriba (y hacia el centro del frasco) para que no se note la unión."""
    g = Image.new("L", (w, h), 255)
    px = g.load()
    for y in range(h):
        for x in range(w):
            k = min(1, y / n)
            if lado == "izq":
                k *= min(1, (w - 1 - x) / n)
            elif lado == "der":
                k *= min(1, x / n)
            px[x, y] = int(255 * k)
    return g


p = im.crop((386, 830, 518, 945))
im.paste(p, (386, 930), degrade(*p.size, lado="izq"))   # esquina inferior izquierda
p = im.crop((770, 830, 864, 945))
im.paste(p, (770, 930), degrade(*p.size, lado="der"))   # esquina inferior derecha

E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
d.ellipse([519 * E, 163 * E, 737 * E, 381 * E], fill=255)                   # tapa esfera
d.rectangle([553 * E, 330 * E, 701 * E, 398 * E], fill=255)                 # collar
d.rounded_rectangle([390 * E, 396 * E, 860 * E, 1042 * E], radius=14 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "tharwah-silver-recorte.png"))
print(out.size)
