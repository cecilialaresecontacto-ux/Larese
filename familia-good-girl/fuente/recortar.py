#!/usr/bin/env python3
"""Recorta los frascos de las fotos de Shopify (fondo blanco) y los guarda como PNG transparentes.

Cuando la caja queda detrás del frasco, un polígono separa el frasco de la caja; el resto del
recorte sale de quitar el fondo blanco con flood fill.

Uso: python3 recortar.py carpeta_fotos carpeta_salida
"""
import os
import sys

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFilter, ImageOps

# archivo -> (salida, caja a recortar antes (x0,y0,x1,y1) o None, polígono que encierra al frasco o None)
FRASCOS = {
    "good-girl-decant.jpg": ("good-girl.png", (0, 0, 439, 1000), None),
    "very-good-girl.jpg": ("very-good-girl.png", None, None),
    "blush-50.jpg": ("good-girl-blush.png", (0, 0, 620, 1400), None),
    "blush-elixir.jpg": ("blush-elixir.png", None, [
        (0, 0), (540, 0), (540, 377), (592, 377), (605, 400), (620, 440), (632, 480), (640, 530),
        (643, 570), (639, 620), (626, 660), (614, 690), (612, 730), (596, 810), (583, 930),
        (571, 1080), (562, 1230), (560, 1400), (0, 1400)]),
    "vgg-elixir.jpg": ("very-good-girl-elixir.png", None, [
        (0, 0), (215, 0), (215, 156), (236, 156), (242, 162), (250, 183), (257, 205), (261, 230),
        (263, 255), (260, 275), (254, 288), (248, 298), (243, 320), (239, 360), (236, 400),
        (234, 450), (232, 500), (232, 600), (0, 600)]),
}


def recortar(ruta, caja, poligono):
    im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    W, H = im.size
    # fondo: flood fill del blanco desde los bordes
    marca = (1, 254, 3)
    base = im.copy()
    for x, y in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (W // 2, H - 1),
                 (0, H // 2), (W - 1, H // 2), (W // 4, H - 1), (3 * W // 4, H - 1)]:
        if base.getpixel((x, y)) != marca and sum(base.getpixel((x, y))) > 690:
            ImageDraw.floodfill(base, (x, y), marca, thresh=12)
    fondo = np.all(np.array(base) == marca, axis=-1)
    alfa = Image.fromarray(np.where(fondo, 0, 255).astype("uint8"))
    if poligono:  # separa el frasco de la caja que tiene detrás
        k = 4  # polígono con antialias
        m = Image.new("L", (W * k, H * k), 0)
        ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in poligono], fill=255)
        m = m.resize((W, H), Image.LANCZOS)
        alfa = Image.fromarray(np.minimum(np.array(alfa), np.array(m)))
    if caja:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rectangle(caja, fill=255)
        alfa = Image.fromarray(np.minimum(np.array(alfa), np.array(m)))
    # se queda con la pieza más grande (el frasco) y rellena los huecos de brillo del vidrio
    duro = np.array(alfa) > 127
    etiquetas, n = ndimage.label(duro)
    if n > 1:
        tam = ndimage.sum(duro, etiquetas, range(1, n + 1))
        duro = etiquetas == (1 + int(np.argmax(tam)))
    # rellena huecos chicos (brillos del vidrio) pero deja vacío el espacio blanco grande entre taco y frasco
    huecos, nh = ndimage.label(ndimage.binary_fill_holes(duro) & ~duro)
    rgb0 = np.array(im).astype(int).min(axis=-1)
    for i in range(1, nh + 1):
        h_ = huecos == i
        if h_.sum() < W * H * 0.0004 or rgb0[h_].mean() < 225:
            duro |= h_
    alfa = Image.fromarray(np.minimum(np.array(alfa), np.where(duro, 255, 0)).astype("uint8"))
    alfa = Image.fromarray(np.maximum(np.array(alfa), np.where(ndimage.binary_erosion(duro, iterations=2), 255, 0)).astype("uint8"))
    # borde: saca el halo blanco del fondo original (para que no se note sobre fondos de color)
    rgb = np.array(im).astype(int)
    banda = duro & ~ndimage.binary_erosion(duro, iterations=7)
    blancuzco = rgb.min(axis=-1) > 205
    duro = duro & ~(banda & blancuzco)
    # zonas casi blancas y grises (sin color) pegadas al fondo: son restos del fondo, no del frasco
    gris = (rgb.min(axis=-1) > 200) & ((rgb.max(axis=-1) - rgb.min(axis=-1)) < 22) & duro
    zonas, nz = ndimage.label(gris)
    pegado = ndimage.binary_dilation(~duro, iterations=2)
    for i in range(1, nz + 1):
        z = zonas == i
        if (z & pegado).any():
            duro &= ~z
    duro = ndimage.binary_opening(duro, iterations=1)
    alfa = Image.fromarray(np.minimum(np.array(alfa), np.where(duro, 255, 0)).astype("uint8"))
    alfa = alfa.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out = im.convert("RGBA")
    out.putalpha(alfa)
    bb = alfa.point(lambda v: 255 if v > 40 else 0).getbbox()
    return out.crop(bb)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for f, (salida, caja, pol) in FRASCOS.items():
        recortar(os.path.join(src, f), caja, pol).save(os.path.join(dst, salida))
        print(salida)


if __name__ == "__main__":
    main()
