#!/usr/bin/env python3
"""Recorta el frasco Nishane de la foto (fondo blanco) y lo agranda con bordes suaves."""
import sys
from PIL import Image, ImageDraw, ImageFilter

src = Image.open(sys.argv[1]).convert("RGB")
out = sys.argv[2]
ESC = 4
x0, y0, x1, y1 = 326, 268, 486, 522  # caja que contiene el frasco
im = src.crop((x0, y0, x1, y1)).resize(((x1 - x0) * ESC, (y1 - y0) * ESC), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))

m = Image.new("L", im.size, 0)
d = ImageDraw.Draw(m)
def r(x, y):
    return ((x - x0) * ESC, (y - y0) * ESC)
# cuerpo de vidrio
d.rounded_rectangle([*r(330.3, 364.2), *r(481.6, 517.6)], radius=4 * ESC, fill=255)
# tapa dorada y cuello: fila por fila, de lo primero a lo último que no es blanco
import numpy as np
a = np.asarray(im).astype(int)
dif = np.abs(a - 255).sum(2)
mm = np.asarray(m).copy()
for y in range(0, (366 - y0) * ESC):
    fila = np.where(dif[y, (350 - x0) * ESC:(462 - x0) * ESC] > 40)[0]
    if len(fila) > 3:
        mm[y, fila[0] + (350 - x0) * ESC: fila[-1] + (350 - x0) * ESC + 1] = 255
m = Image.fromarray(mm)
m = m.filter(ImageFilter.GaussianBlur(1.6))
# en la tapa, los brillos casi blancos pasan a dorado claro (sobre fondo oscuro se veían como papel)
a = np.asarray(im).astype(float)
tapa = a[: (364 - y0) * ESC]
lum = tapa.mean(2, keepdims=True)
sat = tapa.max(2, keepdims=True) - tapa.min(2, keepdims=True)
peso = np.clip((lum - 200) / 40, 0, 1) * np.clip((60 - sat) / 40, 0, 1)
oro = np.array([246, 222, 160.0]) * (lum / 255)
a[: (364 - y0) * ESC] = tapa * (1 - peso) + oro * peso
im = Image.fromarray(a.clip(0, 255).astype("uint8"))
im.putalpha(m)
im.save(out)
print(im.size)
