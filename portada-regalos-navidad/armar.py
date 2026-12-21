"""Portada "¿No sabés qué regalar?" en fondo bordo con los kits de Navidad (post 1080x1350 y historia/reel 1080x1920).

Uso (desde la raíz del repo): python3 portada-regalos-navidad/armar.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

cp = g.cp
AQUI = os.path.join(RAIZ, "portada-regalos-navidad")

# (foto, x relativa, base relativa dentro de la zona, alto relativo, giro). Se dibujan en este orden (atrás -> adelante).
KITS = [
    ("light-blue-125-bordo/producto.png", 0.27, 0.50, 0.50, 6),
    ("212-vip-black-set/producto.png", 0.73, 0.50, 0.50, -6),
    ("light-blue-50-bordo/producto.png", 0.19, 0.99, 0.46, -4),
    ("light-blue-75-bordo/producto.png", 0.81, 0.99, 0.46, 4),
    ("devotion-ph-set-bordo/producto.png", 0.50, 1.00, 0.56, 0),
]


# historia: más alto, en tres filas
KITS_H = [
    ("light-blue-125-bordo/producto.png", 0.27, 0.40, 0.40, 5),
    ("212-vip-black-set/producto.png", 0.73, 0.40, 0.40, -5),
    ("light-blue-50-bordo/producto.png", 0.24, 0.995, 0.38, -4),
    ("light-blue-75-bordo/producto.png", 0.76, 0.995, 0.38, 4),
    ("devotion-ph-set-bordo/producto.png", 0.50, 0.74, 0.44, 0),
]


def frase_font(tam):
    ff = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), int(tam))
    ff.set_variation_by_name("Bold Italic")
    return ff


def collage(img, x0, x1, g0, g1, borde, kits=KITS, ancho_max=0.42):
    W = x1 - x0
    H = g1 - g0
    for foto, rx, rb, rh, giro in kits:
        prod = g.cargar(os.path.join(RAIZ, foto))
        alto = H * rh
        esc = min(alto / prod.height, W * ancho_max / prod.width)
        prod = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
        st = g.sticker(prod, borde)
        if giro:
            st = st.rotate(giro, resample=Image.BICUBIC, expand=True)
        cx = x0 + W * rx
        base = g0 + H * rb
        img.alpha_composite(st, (int(cx - st.width / 2), int(base - st.height + borde * 3)))


def pieza(W, H, m, salida):
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, m["top"] - 20, 230, m["top"] + 220, 3), (W - 230, m["top"] - 20, W - 30, m["top"] + 220, 3)])
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", m["logo"])
    y = m["top"]
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["linea"] * 1.5
    fl = cp.fuente(m["linea"], "Medium")
    g.espaciado(d, cx, y, "NAVIDAD 2026 · KITS DE REGALO", fl, g.ROSADO, m["linea"] * 0.36)
    y += cp.alto_linea(fl) + m["titulo"] * 0.12
    ft = g.cinzel(m["titulo"], "Bold")
    for r in ["¿NO SABÉS", "QUÉ REGALAR?"]:
        cp.txt(d, cx, y, r, ft, g.CREMA, esp=m["titulo"] * 0.02)
        y += cp.alto_linea(ft, 0.98)
    ff = frase_font(m["frase"])
    y += m["frase"] * 0.3
    for r in ["Te mostramos las mejores opciones", "de regalo para esta Navidad"]:
        cp.txt(d, cx, y, r, ff, g.ROSADO)
        y += cp.alto_linea(ff, 1.05)
    collage(img, 40, W - 40, y + m["gap"], m["zona_fin"], m["borde"], m.get("kits", KITS), m.get("ancho_max", 0.42))
    fin = g.boton_blanco(img, cx, m["cta_y"], m.get("cta_txt", "Deslizá y elegí el tuyo"), m["cta"])
    g.pie(img, m["pie_y"], m["pie"])
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    pieza(1080, 1350, dict(top=52, logo=170, linea=19, titulo=84, frase=34, gap=40, zona_fin=1110, borde=8,
                           cta=27, cta_y=1150, pie=21, pie_y=1268), "portada-regalos-post.png")
    pieza(1080, 1920, dict(top=200, logo=220, linea=23, titulo=100, frase=40, gap=50, zona_fin=1610, borde=10,
                           cta=32, cta_y=1650, pie=25, pie_y=1770,
                           kits=KITS_H, ancho_max=0.56, cta_txt="Mirá todos los kits"), "portada-regalos-historia.png")
