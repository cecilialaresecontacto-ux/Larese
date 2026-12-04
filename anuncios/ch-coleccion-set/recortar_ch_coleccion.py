#!/usr/bin/env python3
"""Estuche Carolina Herrera (5 perfumes): se recorta la caja negra entera, con su borde.

Se guarda como PNG con un margen transparente para que la pieza la ponga completa
(sin margen la trata como foto con fondo y le recorta los costados).
"""
import os

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "ch-coleccion-set.jpg")).convert("RGB")
caja = im.crop((21, 237, 883, 807))
M = 24
out = Image.new("RGBA", (caja.width + 2 * M, caja.height + 2 * M), (0, 0, 0, 0))
mask = Image.new("L", caja.size, 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, caja.width - 1, caja.height - 1), radius=6, fill=255)
out.paste(caja, (M, M), mask)
out.save(os.path.join(AQUI, "ch-coleccion-set-recorte.png"))
print(out.size)
