"""Portada de reel "¿Qué dicen nuestros clientes?" en el estilo bordo de la marca
(como las piezas de precio mayorista): fondo granate, título Cinzel crema, frascos con
borde blanco tipo sticker, píldora crema y botón blanco.
Uso: python3 portada-clientes/armar_bordo.py
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-granate"))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_granate as cg  # noqa: E402
import crear_pieza as cp  # noqa: E402

W, H = 1080, 1920
PRODUCTOS = ["raneen/producto.png", "asad-polar/producto.png", "supremacy-collectors/producto.png"]
BURBUJA = (247, 236, 228)


def estrella(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def burbuja(img, x0, y0, x1, y1, cola_izq):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), radius=44, fill=BURBUJA)
    if cola_izq:
        d.polygon([(x0 + 60, y1 - 4), (x0 + 30, y1 + 42), (x0 + 120, y1 - 4)], fill=BURBUJA)
    else:
        d.polygon([(x1 - 60, y1 - 4), (x1 - 30, y1 + 42), (x1 - 120, y1 - 4)], fill=BURBUJA)
    fq = cp.fuente(120, "Serif")
    d.text((x0 + 32, y0 - 16), "“", font=fq, fill=cg.GRANATE)
    cy = (y0 + y1) / 2 + 4
    for i in range(3):
        x = x0 + 190 + i * 60
        d.ellipse((x - 14, cy - 14, x + 14, cy + 14), fill=(150, 104, 104))


def armar():
    img = cg.fondo_granate(W, H)
    d = ImageDraw.Draw(img)
    cx = W / 2

    y = 205
    logo = cp.logo_mascara("texto", 250)
    img.alpha_composite(cp.capa_color(logo, cg.CREMA), (int(cx - logo.width / 2), y))
    y += logo.height + 55

    f = cp.fuente(34, "Medium")
    cg.espaciado(d, cx, y, "¿QUÉ DICEN", f, cg.ROSADO, 34 * 0.42)
    y += cp.alto_linea(f) + 18
    ft = cg.cinzel(138)
    for linea in ("NUESTROS", "CLIENTES?"):
        cp.txt(d, cx, y, linea, ft, cg.CREMA)
        y += cp.alto_linea(ft) * 1.0
    fi = ImageFont.truetype(os.path.join(cg.EXTRA, "PlayfairDisplay-Italic.ttf"), 50)
    cp.txt(d, cx, y + 4, "Gracias por confiar en nosotros", fi, cg.CREMA)
    y += cp.alto_linea(fi) + 40
    for i in range(5):
        estrella(d, cx + (i - 2) * 70, y + 26, 26, cg.ROSADO)
    y += 95

    burbuja(img, 150, y, 560, y + 122, cola_izq=True)
    burbuja(img, 520, y + 150, 930, y + 272, cola_izq=False)
    y += 330

    alto = 250
    for ruta, x in zip(PRODUCTOS, (cx - 255, cx, cx + 255)):
        p = cg.cargar(os.path.join(AQUI, "..", ruta))
        p = p.resize((int(p.width * alto / p.height), alto), Image.LANCZOS)
        s = cg.sticker(p, 9)
        img.alpha_composite(s, (int(x - s.width / 2), int(y - 27)))
    cg.pildora(img, cx, y + alto + 6, "Clientes felices", 30, giro=-4)
    y += alto + 90

    y = cg.boton_blanco(img, cx, y, "Mirá sus opiniones", 38) + 45
    cg.pie(img, y, 30)
    print("termina en y =", int(y + 60))
    img.convert("RGB").save(os.path.join(AQUI, "portada-clientes-bordo.png"))


if __name__ == "__main__":
    armar()
