#!/usr/bin/env python3
"""
Cambia la fecha de la historia "Black Friday · Todos los decants" (19 al 30 de noviembre)
para que diga que sigue hasta el 01/12. Borra los textos viejos (inpainting) y escribe
los nuevos con la misma letra, inclinación y color.

Uso: python3 cambiar_fecha.py original-19-al-30.png decants-hasta-01-12.png
     python3 cambiar_fecha.py original-19-al-30.png decants-ultimo-dia.png ultimo-dia
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
POPPINS = AQUI.parent.parent / "herramientas/pieza-fondo-blanco/assets/fonts/Poppins-Medium.ttf"
JOST = AQUI.parent / "fuentes/Jost-Medium.woff"
INTER = str(AQUI.parent / "fuentes/Inter-Medium.otf")

CREMA = (252, 229, 218)     # texto del óvalo
DORADO = (153, 121, 87)     # línea "DEL 19 AL 30 DE NOVIEMBRE"
CAFE = (50, 25, 24)         # números del calendario


def borrar(img, poligono, condicion, dilatar=4):
    """Inpainting de los píxeles que cumplen `condicion` dentro del polígono."""
    a = np.asarray(img)
    zona = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(zona, [np.array(poligono, np.int32)], 255)
    m = (condicion(a.astype(int)) & (zona > 0)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=dilatar)
    bgr = cv2.cvtColor(a, cv2.COLOR_RGB2BGR)
    out = cv2.inpaint(bgr, m, 7, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))


def texto_girado(img, texto, fuente, color, centro, grados, espaciado=0):
    """Escribe `texto` centrado en `centro`, girado `grados` (positivo = baja hacia la derecha)."""
    d0 = ImageDraw.Draw(img)
    anchos = [d0.textlength(c, font=fuente) for c in texto]
    total = sum(anchos) + espaciado * (len(texto) - 1)
    alto = int(fuente.size * 1.6)
    capa = Image.new("RGBA", (int(total + 40), alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x = 20
    for c, w in zip(texto, anchos):
        d.text((x, alto / 2), c, font=fuente, fill=color + (255,), anchor="lm")
        x += w + espaciado
    capa = capa.rotate(-grados, resample=Image.BICUBIC, expand=True)
    base = img.convert("RGBA")
    base.alpha_composite(capa, (int(centro[0] - capa.width / 2), int(centro[1] - capa.height / 2)))
    return base.convert("RGB")


def main(entrada, salida, texto_ovalo="hasta 01/12", texto_linea="HASTA EL 01 DE DICIEMBRE", marcar_1=False):
    img = Image.open(entrada).convert("RGB")

    # 1) óvalo: "19 al 30" -> "hasta 01/12"
    img = borrar(img, [(768, 716), (975, 742), (972, 802), (766, 778)],
                 lambda a: a.sum(axis=2) > 330)
    # el trazo interior del óvalo pasa justo debajo del "1": se recupera del original
    o = np.asarray(Image.open(entrada).convert("RGB"))
    n = np.asarray(img).copy()
    yy, xx = np.mgrid[0:n.shape[0], 0:n.shape[1]]
    trazo = (xx >= 745) & (xx <= 815) & (yy <= 805) & (yy > 769 + 0.5 * (xx - 760))
    n[trazo] = o[trazo]
    img = Image.fromarray(n)
    img = texto_girado(img, texto_ovalo, ImageFont.truetype(str(POPPINS), 43), CREMA,
                       (868, 760), 6.5)

    # 2) línea dorada: "DEL 19 AL 30 DE NOVIEMBRE" -> "HASTA EL 01 DE DICIEMBRE"
    img = borrar(img, [(182, 1258), (662, 1322), (656, 1365), (176, 1300)],
                 lambda a: (a[..., 0] > 75) & (a[..., 0] - a[..., 2] > 22), dilatar=3)
    img = texto_girado(img, texto_linea, ImageFont.truetype(str(JOST), 29), DORADO,
                       (420, 1310), 7.96, espaciado=7)

    # 3) calendario: 29 -> 30 y 30 -> 1 (las líneas de la grilla quedan por encima)
    original = np.asarray(Image.open(entrada).convert("RGB"))
    caja = (78, 1530, 222, 1632)
    img = rehacer_numero(img, original, caja, "30")
    # el 30 está sobre un recuadro blanco sin líneas: se borra y se escribe el 1
    img = borrar(img, [(830, 1502), (975, 1502), (975, 1600), (830, 1600)],
                 lambda a: a.sum(axis=2) < 600, dilatar=2)
    ImageDraw.Draw(img).text((902, 1550), "1", font=ImageFont.truetype(INTER, 118), fill=CAFE, anchor="mm")
    if marcar_1:
        circulo_a_mano(img, (901, 1554), 64, 72)
    img.save(salida)


def circulo_a_mano(img, centro, rx, ry):
    """Círculo con dos vueltas un poco corridas, como marcado con fibra (mismo estilo del óvalo)."""
    d = ImageDraw.Draw(img)
    cx, cy = centro
    for k, (dx, dy, ex, ey) in enumerate([(0, 0, 0, 0), (5, -4, 8, 4)]):
        t = np.linspace(0.15, 2 * np.pi + 0.5, 240)
        r = 1 + 0.035 * np.sin(3 * t + k)
        pts = [(cx + dx + (rx + ex) * r[i] * np.cos(t[i]), cy + dy + (ry + ey) * r[i] * np.sin(t[i])) for i in range(len(t))]
        d.line(pts, fill=CAFE, width=5 - k, joint="curve")


def rehacer_numero(img, original, caja, nuevo):
    """Borra el número de la caja (deja blanco), vuelve a dibujar encima las líneas de la grilla
    que pasaban por ahí y escribe el número nuevo debajo de esas líneas."""
    x0, y0, x1, y1 = caja
    orig = original.astype(int)
    oscuro = orig.sum(axis=2) < 600

    # detectar las líneas de la grilla que entran y salen de la caja (a 25 px del borde)
    lineas = []
    for lado in ("h", "v"):
        if lado == "h":
            pts_a = [y for y in range(y0 - 60, y1 + 60) if oscuro[y, x0 - 25]]
            pts_b = [y for y in range(y0 - 60, y1 + 60) if oscuro[y, x1 + 25]]
            if pts_a and pts_b:
                lineas.append(((x0 - 25, np.mean(pts_a)), (x1 + 25, np.mean(pts_b)), len(pts_a)))
        else:
            pts_a = [x for x in range(x0 - 60, x1 + 60) if oscuro[y0 - 25, x]]
            pts_b = [x for x in range(x0 - 60, x1 + 60) if oscuro[y1 + 25, x]]
            if pts_a and pts_b:
                lineas.append(((np.mean(pts_a), y0 - 25), (np.mean(pts_b), y1 + 25), len(pts_a)))

    d = ImageDraw.Draw(img)
    d.rectangle(caja, fill=(255, 255, 255))
    f = ImageFont.truetype(INTER, 118)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.text((cx, cy), nuevo, font=f, fill=CAFE, anchor="mm")
    for (p, q, grosor) in lineas:
        d.line((p, q), fill=CAFE, width=max(3, int(round(grosor))))
    return img


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "ultimo-dia":
        main(sys.argv[1], sys.argv[2], "último día", "ÚLTIMO DÍA: MARTES 01/12", marcar_1=True)
    else:
        main(sys.argv[1], sys.argv[2])
