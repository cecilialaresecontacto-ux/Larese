"""Portada "Ventas exitosas de los últimos días" sin fotos, fondo bordo (post e historia).
Uso: python3 portada-envios/ventas_bordo.py
"""
import os
import sys

from PIL import ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

cp = g.cp
AQUI = os.path.dirname(os.path.abspath(__file__))


def portada(W, H, salida):
    h = H > 1500
    img = g.fondo_granate(W, H)
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", 230 if h else 190)
    y = 230 if h else 110
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), y))
    y += logo.height + (200 if h else 130)
    f = cp.fuente(30 if h else 26, "Medium")
    g.espaciado(d, cx, y, "LARESE STORE · DICIEMBRE 2026", f, g.ROSADO, f.size * 0.42)
    y += cp.alto_linea(f) + (60 if h else 40)
    ft = g.cinzel(150 if h else 128)
    for linea in ("VENTAS", "EXITOSAS"):
        cp.txt(d, cx, y, linea, ft, g.CREMA, esp=ft.size * 0.03)
        y += cp.alto_linea(ft, 1.0)
    ff = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), 70 if h else 60)
    ff.set_variation_by_name("Bold Italic")
    y += 10
    cp.txt(d, cx, y, "de los últimos días", ff, g.ROSADO)
    y += cp.alto_linea(ff) + (70 if h else 50)
    d.line((cx - 120, y, cx + 120, y), fill=g.ROSADO, width=2)
    y += 60 if h else 45
    fm = cp.fuente(38 if h else 32, "Light")
    for r in ("Gracias por confiar en nosotros", "y elegirnos cada día 💗".replace(" 💗", "")):
        cp.txt(d, cx, y, r, fm, g.CREMA)
        y += cp.alto_linea(fm, 1.2)
    y += 70 if h else 55
    y = g.boton_blanco(img, cx, y, "Deslizá y mirá sus pedidos", 40 if h else 34) + (60 if h else 45)
    g.pie(img, y, 28 if h else 24)
    g.brillos(img, [(40, 200, 220, 520, 3), (W - 220, 200, W - 40, 520, 3),
                    (40, H - 520, 200, H - 160, 2), (W - 200, H - 520, W - 40, H - 160, 2)], semilla=11)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    portada(1080, 1350, "ventas-exitosas-bordo-post.png")
    portada(1080, 1920, "ventas-exitosas-bordo-historia.png")
