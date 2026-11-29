#!/usr/bin/env python3
"""
Post de feed (1080x1350) del Hollyland Lark Max 2 a partir de la imagen que mandó la dueña:
saca el texto de abajo ("LARK MAX 2 / Wireless Lavalier...") y el logo de Hollyland de arriba,
pasa la imagen a 4:5 extendiendo el fondo negro a los costados y pone el logo larese STORE
en blanco arriba, donde estaba el de Hollyland.

Uso: python3 armar_post.py original.webp lark-max-2-post.png
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
LOGO = REPO / "herramientas/pieza-fondo-blanco/assets/logo_texto_mascara.png"
W, H = 1080, 1350
ESCALA = 1.08
DESDE_Y = 40            # primera fila de la imagen (ya sin el marco) que entra en el post


def main(entrada, salida):
    im = Image.open(entrada).convert("RGB")
    im = im.crop((4, 4, im.width - 3, im.height - 5))          # sin el marco claro de la captura
    a = np.asarray(im).copy()

    # 1) borrar el texto de abajo y el logo de Hollyland de arriba
    mascara = np.zeros(a.shape[:2], np.uint8)
    for (x0, y0, x1, y1) in [(60, 1245, 620, 1440), (60, 55, 500, 185)]:
        zona = a[y0:y1, x0:x1].astype(int).sum(axis=2) > 90
        mascara[y0:y1, x0:x1][zona] = 255
    mascara = cv2.dilate(mascara, np.ones((3, 3), np.uint8), iterations=3)
    a = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mascara, 9, cv2.INPAINT_TELEA),
                     cv2.COLOR_BGR2RGB)
    im = Image.fromarray(a)

    # 2) escalar y ubicar en 4:5
    im = im.resize((round(im.width * ESCALA), round(im.height * ESCALA)), Image.LANCZOS)
    x0 = (W - im.width) // 2
    y0 = -round(DESDE_Y * ESCALA)
    b = np.asarray(im).astype(float)

    # fondo: cada fila toma el color más oscuro de los bordes de la foto, así la extensión no se nota
    borde = np.minimum(b[:, :6].mean(axis=1), b[:, -6:].mean(axis=1))
    lienzo = np.zeros((H, W, 3))
    filas = np.clip(np.arange(H) - y0, 0, b.shape[0] - 1)
    lienzo[:] = borde[filas][:, None, :]

    # pegar la foto con los costados fundidos (60 px)
    alfa = np.ones(b.shape[:2])
    f = 60
    rampa = np.linspace(0, 1, f)
    alfa[:, :f] *= rampa
    alfa[:, -f:] *= rampa[::-1]
    ys = slice(max(0, y0), min(H, y0 + b.shape[0]))
    sub = b[ys.start - y0:ys.stop - y0]
    al = alfa[ys.start - y0:ys.stop - y0][..., None]
    lienzo[ys, x0:x0 + b.shape[1]] = lienzo[ys, x0:x0 + b.shape[1]] * (1 - al) + sub * al
    post = Image.fromarray(lienzo.clip(0, 255).astype(np.uint8)).convert("RGBA")

    # 3) logo larese STORE en blanco arriba, donde estaba el de Hollyland
    logo = Image.open(LOGO).convert("L")
    ancho = 360
    logo = logo.resize((ancho, round(logo.height * ancho / logo.width)), Image.LANCZOS)
    capa = Image.new("RGBA", logo.size, (255, 255, 255, 255))
    capa.putalpha(logo)
    post.alpha_composite(capa, (x0 + round(79 * ESCALA), 46))
    post.convert("RGB").save(salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
