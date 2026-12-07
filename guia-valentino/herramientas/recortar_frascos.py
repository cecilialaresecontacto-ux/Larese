#!/usr/bin/env python3
"""Recorta los frascos Valentino (sin fondo y sin caja) desde las fotos de la tienda.
Uso: python3 herramientas/recortar_frascos.py  -> recortes/*.png"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ.parent / "black-friday-extendido"))
from crear_historia_favoritos import recortar  # noqa: E402

import numpy as np
from PIL import Image

# archivo, recorte horizontal (0-1) para dejar afuera la caja o los otros frascos,
# y si el lado derecho quedó cortado por la caja (en el video ese lado sale de cuadro)
FRASCOS = {
    "donna": ("combo-donna.jpg", 372 / 1200, 700 / 1200, False),
    "green-stravaganza": ("green.jpg", 0.0, 1.0, False),
    "intense": ("intense.webp", 0.0, 0.40, True),
    "uomo-edt": ("uomo.jpg", 0.0, 0.365, True),
    "yellow-dream": ("yellow.jpg", 0.0, 0.38, True),
}


def sacar_borde(im, sacar=6):
    """El borde derecho está cortado por la caja: se saca la línea de la caja. En el video ese lado queda
    fuera de cuadro, así que no se nota."""
    return im.crop((0, 0, im.width - sacar, im.height))


def completar_derecha(im, sacar=6):
    """Los frascos son simétricos: rellena el borde derecho cortado con el izquierdo espejado."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    alfa = a[..., 3] > 40
    arriba = alfa[: int(h * 0.08)]                       # la tapa está centrada
    xs = np.where(arriba.any(axis=0))[0]
    cx = (xs.min() + xs.max()) / 2
    izq = np.where(alfa.any(axis=0))[0].min()
    ancho = int(round(2 * (cx - izq))) + 1
    corte = w - sacar                                    # lo que queda del borde (con la línea de la caja) se rehace
    out = np.zeros((h, max(ancho, w), 4), np.uint8)
    out[:, :corte] = a[:, :corte]
    for x in range(corte, out.shape[1]):
        xm = int(round(2 * cx - x))
        if 0 <= xm < w:
            out[:, x] = a[:, xm]
    return Image.fromarray(out)
(RAIZ / "recortes").mkdir(exist_ok=True)
for nombre, (archivo, x0, x1, espejar) in FRASCOS.items():
    r = recortar(RAIZ / "fotos" / archivo, x0, x1, umbral=12)
    if espejar:
        r = sacar_borde(r)
    r.save(RAIZ / "recortes" / f"{nombre}.png")
    print(nombre, r.size)
