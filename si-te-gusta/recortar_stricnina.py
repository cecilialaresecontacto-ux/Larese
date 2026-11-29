#!/usr/bin/env python3
"""Stricnina: la foto trae el reflejo del frasco pegado abajo. Se corta en la base del frasco
y se le agrega un margen blanco para que el recorte automático funcione."""
import os
import sys

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
from crear_pieza import cargar_producto  # noqa: E402

im = Image.open(os.path.join(AQUI, "vcanto-stricnina.png")).convert("RGB")
im = im.crop((0, 0, im.width, 978))
lienzo = Image.new("RGB", (im.width, im.height + 20), (255, 255, 255))
lienzo.paste(im, (0, 0))
tmp = os.path.join(AQUI, "_tmp_stricnina.png")
lienzo.save(tmp)
prod, ok = cargar_producto(tmp)
os.remove(tmp)
if not ok:
    raise SystemExit("No se pudo recortar")
prod.save(os.path.join(AQUI, "vcanto-stricnina-recorte.png"))
print(prod.size)
