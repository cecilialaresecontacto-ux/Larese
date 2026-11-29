#!/usr/bin/env python3
"""
Pasa la historia "Black Friday · Todos los decants" (1080x1920) a post de feed (1080x1350).

Toma de la historia el logo, la tarjeta con los perfumes y la píldora de WhatsApp,
los reacomoda en 4:5 sobre blanco y vuelve a dibujar la cuadrícula inclinada por detrás.

Uso: python3 historia_a_post.py decants-hasta-01-12.png decants-hasta-01-12-post.png
     python3 historia_a_post.py decants-ultimo-dia.png decants-ultimo-dia-post.png decants-ultimo-dia-frascos.png
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
W, H = 1080, 1350
LINEA = (50, 25, 24)
TXT_ENVIOS = (132, 102, 102)


def quitar_lineas_viejas(historia, proteger=None):
    """Borra los tramos rectos, finos y oscuros de la cuadrícula vieja (también los que pasan
    por las sombras de los frascos), sin tocar la etiqueta del Chanel ni la tarjeta."""
    rgb = np.asarray(historia)
    a = rgb.astype(int)
    oscuro = (a.sum(axis=2) < 420).astype(np.uint8) * 255
    fino = cv2.subtract(oscuro, cv2.morphologyEx(oscuro, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)))
    claro = cv2.blur((a.sum(axis=2) > 600).astype(np.float32), (21, 21)) > 0.45
    fino[~claro] = 0
    fino[400:600, 40:230] = 0          # etiqueta del Coco Mademoiselle
    fino[1040:1230, 190:330] = 0       # recuadros de 5 ml y 10 ml
    if proteger is not None:           # frascos agregados (el logo dorado del Libre parece una línea)
        fino[np.asarray(proteger) > 0] = 0
    segs = cv2.HoughLinesP(fino, 1, np.pi / 360, threshold=30, minLineLength=18, maxLineGap=6)
    banda = np.zeros_like(fino)
    for x1, y1, x2, y2 in (segs.reshape(-1, 4) if segs is not None else []):
        cv2.line(banda, (int(x1), int(y1)), (int(x2), int(y2)), 255, 9)
    # dos tramos que quedan pegados al borde de abajo de la tarjeta, en su sombra
    for p, q in [((200, 1360), (187, 1448)), ((617, 1422), (609, 1462))]:
        cv2.line(banda, p, q, 255, 9)
        cv2.line(fino, p, q, 255, 5)
    fino[cv2.dilate(oscuro, np.ones((3, 3), np.uint8)) == 0] = 0
    mascara = cv2.bitwise_and(cv2.dilate(fino, np.ones((3, 3), np.uint8), iterations=2), banda)
    out = cv2.inpaint(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mascara, 5, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))


def recortar_grupo(historia, forzar=None):
    """Tarjeta + perfumes + decants, sin las líneas finas de la cuadrícula ni el logo/píldora/números."""
    historia = quitar_lineas_viejas(historia, forzar)
    a = np.asarray(historia).astype(int)
    no_blanco = (a.sum(axis=2) < 738).astype(np.uint8) * 255
    grueso = cv2.morphologyEx(no_blanco, cv2.MORPH_OPEN, np.ones((11, 11), np.uint8))
    grueso = cv2.dilate(grueso, np.ones((3, 3), np.uint8), iterations=2)
    for x0, y0, x1, y1 in [(370, 200, 720, 320),     # logo
                           (260, 1662, 830, 1920),    # píldora y pie
                           (60, 1520, 240, 1640),     # número 30
                           (825, 1464, 990, 1640)]:   # número 1 (y su círculo, si lo tiene)
        grueso[y0:y1, x0:x1] = 0
    if forzar is not None:                       # frascos agregados: su forma completa entra entera
        grueso[np.asarray(forzar) > 0] = 255
    # rellenar huecos (textos claros dentro de la tarjeta, recuadros de "5 ml", etiqueta del Chanel)
    relleno = grueso.copy()
    borde = np.zeros((relleno.shape[0] + 2, relleno.shape[1] + 2), np.uint8)
    alto, ancho = relleno.shape
    for x, y in [(0, 0), (ancho - 1, 0), (0, alto - 1), (ancho - 1, alto - 1), (ancho // 2, alto - 1), (ancho // 2, 0)]:
        if relleno[y, x] == 0:
            cv2.floodFill(relleno, borde, (x, y), 128)
    grueso[relleno == 0] = 255
    alfa = Image.fromarray(grueso).filter(ImageFilter.GaussianBlur(0.8))
    rgba = historia.convert("RGBA")
    rgba.putalpha(alfa)
    return rgba.crop(alfa.point(lambda v: 255 if v > 20 else 0).getbbox())


def cuadricula():
    """Lienzo blanco con la cuadrícula inclinada; todo lo demás se pega encima."""
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    ang = np.radians(7.8)
    c, s = np.cos(ang), np.sin(ang)
    cx, cy = W / 2, H / 2

    def rot(x, y):
        x, y = x - cx, y - cy
        return (cx + x * c - y * s, cy + x * s + y * c)

    for k in range(-4, 5):
        x = cx + k * 345 + 40
        d.line([rot(x, -900), rot(x, H + 900)], fill=LINEA, width=4)
    for k in range(-4, 5):
        y = cy + k * 450 + 60
        d.line([rot(-900, y), rot(W + 900, y)], fill=LINEA, width=4)
    return img


def main(entrada, salida, frascos=None):
    historia = Image.open(entrada).convert("RGB")
    post = cuadricula()

    logo = historia.crop((385, 228, 695, 298))
    grupo = recortar_grupo(historia, Image.open(frascos).convert("L") if frascos else None)
    pildora = historia.crop((278, 1671, 803, 1754))
    m_pildora = Image.new("L", pildora.size, 0)
    ImageDraw.Draw(m_pildora).rounded_rectangle((0, 0, pildora.width - 1, pildora.height - 1),
                                                radius=pildora.height // 2, fill=255)

    esc = 0.70
    grupo = grupo.resize((int(grupo.width * esc), int(grupo.height * esc)), Image.LANCZOS)
    k = 0.82
    logo = logo.resize((int(logo.width * k), int(logo.height * k)), Image.LANCZOS)
    pildora = pildora.resize((int(pildora.width * k), int(pildora.height * k)), Image.LANCZOS)
    m_pildora = m_pildora.resize(pildora.size, Image.LANCZOS)

    y = 46
    m_logo = Image.fromarray(((np.asarray(logo).astype(int).sum(axis=2) < 700) * 255).astype(np.uint8))
    m_logo = m_logo.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    fondo_logo = Image.new("L", logo.size, 0)
    ImageDraw.Draw(fondo_logo).rounded_rectangle((0, 0, logo.width - 1, logo.height - 1), radius=14, fill=255)
    post.paste((255, 255, 255), ((W - logo.width) // 2, y), fondo_logo)   # el logo va sobre blanco
    post.paste(logo, ((W - logo.width) // 2, y), m_logo)
    y += logo.height + 4
    post.paste(grupo, ((W - grupo.width) // 2, y), grupo)
    y += grupo.height + 6
    post.paste(pildora, ((W - pildora.width) // 2, y), m_pildora)
    y += pildora.height + 34
    d = ImageDraw.Draw(post)
    f = ImageFont.truetype(str(AQUI.parent / "fuentes/PlayfairDisplay-Italic.woff"), 30)
    caja = d.textbbox((W / 2, y), "Envíos a todo Paraguay", font=f, anchor="mm")
    d.rounded_rectangle((caja[0] - 14, caja[1] - 8, caja[2] + 14, caja[3] + 8), radius=12, fill=(255, 255, 255))
    d.text((W / 2, y), "Envíos a todo Paraguay", font=f, fill=TXT_ENVIOS, anchor="mm")

    post.save(salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
