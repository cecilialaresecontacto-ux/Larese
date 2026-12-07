#!/usr/bin/env python3
"""Versión en español del anuncio de Bidâya "Overdose" (inspirado en Valentino) con el logo de LARESE STORE.

Borra los títulos en portugués (inpaint de OpenCV), los escribe en español en Playfair Display
cursiva con los mismos colores (granate y dorado), y arma el post (1080x1350) y la historia
(1080x1920) extendiendo el fondo arriba (logo larese) y abajo (pie de WhatsApp y envíos).
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "..")
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_pieza as cp  # noqa: E402

VINO = (98, 10, 12)
DORADO = (168, 104, 30)
GRANATE = (66, 10, 16)

im = Image.open(os.path.join(AQUI, "original.jpg")).convert("RGB")
a = np.array(im)
W, H = im.size

# --- borrar los títulos en portugués ---
mascara = np.zeros((H, W), np.uint8)
gris = a.astype(int).sum(2)
for (x0, y0, x1, y1) in [(82, 80, 622, 305), (738, 80, 1180, 300)]:
    zona = gris[y0:y1, x0:x1]
    mascara[y0:y1, x0:x1] = (zona < np.median(zona) - 45).astype(np.uint8) * 255
mascara = cv2.dilate(mascara, np.ones((5, 5), np.uint8), iterations=3)
limpio = cv2.inpaint(a, mascara, 12, cv2.INPAINT_TELEA)
limpio[20:1210, 619:634] = a[20:1210, 619:634]  # la línea dorada del medio queda como en el original
img = Image.fromarray(limpio).convert("RGBA")
d = ImageDraw.Draw(img)

fi = ImageFont.truetype(os.path.join(RAIZ, "herramientas", "fuentes-extra", "PlayfairDisplay-Italic.ttf"), 96)
fi.set_variation_by_name("SemiBold Italic")


def linea(cx, base, partes):
    """Escribe una línea centrada en cx sobre la línea de base, con tramos de distinto color."""
    total = sum(d.textlength(t, font=fi) for t, _ in partes)
    x = cx - total / 2
    for t, c in partes:
        d.text((x, base), t, font=fi, fill=c, anchor="ls")
        x += d.textlength(t, font=fi)


IZQ, DER = 348, 958
linea(IZQ, 178, [("Si no podés", VINO)])
linea(IZQ, 272, [("tener ", VINO), ("ese", DORADO)])
linea(DER, 178, [("Podés", VINO)])
linea(DER, 272, [("tener ", VINO), ("este", DORADO)])

base = img.convert("RGB").resize((1080, 1080), Image.LANCZOS)


def extender(alto, arriba):
    """Pone la foto en un lienzo de 1080 x alto estirando la parte de arriba y el piso."""
    lienzo = Image.new("RGB", (1080, alto))
    tira = base.crop((0, 0, 1080, 24)).resize((1080, 1), Image.BOX).resize((1080, arriba), Image.BILINEAR)
    lienzo.paste(tira.filter(ImageFilter.GaussianBlur(3)), (0, 0))
    lienzo.paste(base, (0, arriba))
    abajo_y = arriba + base.height
    falta = alto - abajo_y
    piso = base.crop((0, base.height - 30, 1080, base.height)).resize((1080, 1), Image.BOX)
    lienzo.paste(piso.resize((1080, falta), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)), (0, abajo_y))
    m = Image.new("L", (1080, alto), 0)
    md = ImageDraw.Draw(m)
    md.rectangle((0, abajo_y - 24, 1080, abajo_y + 24), fill=255)
    md.rectangle((0, arriba - 18, 1080, arriba + 18), fill=255)
    lienzo = Image.composite(lienzo.filter(ImageFilter.GaussianBlur(8)), lienzo, m.filter(ImageFilter.GaussianBlur(14)))
    return lienzo.convert("RGBA"), abajo_y


def armar(alto, arriba, logo_ancho, logo_y, pie_y, salida, boton_y=None):
    lienzo, _ = extender(alto, arriba)
    if boton_y:
        cp.boton(lienzo, 540, boton_y, "¡Pedí el tuyo!", 34, GRANATE)
    logo = cp.logo_mascara("texto", logo_ancho)
    lienzo.alpha_composite(cp.capa_color(logo, GRANATE), (int(540 - logo.width / 2), logo_y))
    cp.pie(lienzo, pie_y, 27, GRANATE)
    lienzo.convert("RGB").save(os.path.join(AQUI, salida))


armar(1350, 120, 170, 30, 1350 - 120, "bidaya-overdose-post.png")
armar(1920, 400, 220, 170, 1920 - 200, "bidaya-overdose-historia.png", boton_y=1560)
print("listo")
