"""Anuncio de Navidad: varios perfumes y kits en una pieza de fondo blanco.

Uso: python3 anuncio-navidad/armar.py   (desde la raíz del repo)
Sale anuncio-navidad/anuncio-navidad-post.png y anuncio-navidad-historia.png
"""
import os
import sys

from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402

AQUI = os.path.join(RAIZ, "anuncio-navidad")

# (foto, nombre, detalle)  · fotos de las piezas de Navidad anteriores
PRODUCTOS = [
    ("irresistible-navidad/foto.jpg", "Irresistible", "Givenchy · Set"),
    ("jadore-navidad/jadore.png", "J'adore", "Dior · EDP"),
    ("linterdit-navidad/foto.jpg", "L'Interdit", "Givenchy · Set"),
    ("dylan-blue-navidad/foto.jpg", "Dylan Blue", "Versace · Set"),
    ("invictus-navidad/invictus.png", "Invictus", "Rabanne · Set"),
    ("y-ysl-navidad/foto.jpg", "Y", "Yves Saint Laurent · EDP"),
]

TEXTOS = dict(
    cursiva="Ya está llegando la Navidad",
    titulo="REGALOS DE NAVIDAD",
    bajada="Perfumes y kits para regalar o autorregalarte",
    cta="¡Pedí el tuyo!",
)

# medidas por formato
F = {
    "post": dict(w=1080, h=1350, logo_w=210, logo_y=52, cur=56, tit=88, baj=25, cols=3,
                 grid=(372, 1118), nom=28, det=19, cta=32, pie=24, pie_y=60),
    "historia": dict(w=1080, h=1920, logo_w=250, logo_y=170, cur=66, tit=100, baj=30, cols=2,
                     grid=(515, 1505), nom=36, det=24, cta=40, pie=30, pie_y=190),
}


def armar(fmt):
    m = F[fmt]
    w, h = m["w"], m["h"]
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    cx = w / 2
    g0, g1 = m["grid"]
    cp.marca_de_agua(img, (g0 + g1) / 2)

    logo = cp.logo_mascara("texto", m["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), m["logo_y"]))
    d = ImageDraw.Draw(img)
    y = m["logo_y"] + logo.height + m["cur"] * 0.25
    fc = cp.fuente(m["cur"], "Cursiva")
    cp.txt(d, cx, y, TEXTOS["cursiva"], fc, cp.GRIS)
    y += cp.alto_linea(fc, 0.85)
    ft = cp.fuente(m["tit"], "Bold")
    while cp.ancho_txt(d, TEXTOS["titulo"], ft) > w - 110:
        ft = cp.fuente(ft.size - 2, "Bold")
    cp.txt(d, cx, y, TEXTOS["titulo"], ft, cp.TEXTO)
    y += cp.alto_linea(ft, 0.9)
    fb = cp.fuente(m["baj"], "Medium")
    cp.txt(d, cx, y, TEXTOS["bajada"].upper(), fb, cp.GRIS, esp=m["baj"] * 0.04)

    # grilla de productos
    cols = m["cols"]
    filas = (len(PRODUCTOS) + cols - 1) // cols
    x0, x1 = w * 0.05, w * 0.95
    cw = (x1 - x0) / cols
    ch = (g1 - g0) / filas
    fn = cp.fuente(m["nom"], "SemiBold")
    fd = cp.fuente(m["det"], "Medium")
    alto_txt = cp.alto_linea(fn, 1.0) + cp.alto_linea(fd, 1.1)
    for i, (foto, nombre, detalle) in enumerate(PRODUCTOS):
        c, f = i % cols, i // cols
        bx0, by0 = x0 + c * cw, g0 + f * ch
        prod, _ = cp.cargar_producto(os.path.join(RAIZ, foto))
        caja = (bx0 + cw * 0.06, by0 + ch * (0.04 if cols == 3 else 0.09), bx0 + cw * 0.92, by0 + ch - alto_txt - ch * 0.06)
        cp.pegar_producto(img, prod, True, caja)
        d = ImageDraw.Draw(img)
        ty = by0 + ch - alto_txt
        cp.txt(d, bx0 + cw / 2, ty, nombre.upper(), fn, cp.TEXTO, esp=m["nom"] * 0.04)
        cp.txt(d, bx0 + cw / 2, ty + cp.alto_linea(fn, 1.0), detalle.upper(), fd, cp.GRIS, esp=m["det"] * 0.08)

    # botón y pie
    r = m["pie"] * 1.05
    pie_y = h - m["pie_y"] - 2 * r
    cta_y = (g1 + pie_y) / 2 - (cp.alto_linea(cp.fuente(m["cta"], "SemiBold")) + m["cta"] * 0.9) / 2 - m["pie"] * 0.3
    cp.boton(img, cx, cta_y, TEXTOS["cta"], m["cta"], cp.GRANATE)
    cp.pie(img, pie_y, m["pie"], cp.GRANATE)
    salida = os.path.join(AQUI, f"anuncio-navidad-{fmt}.png")
    img.convert("RGB").save(salida)
    print(salida)


if __name__ == "__main__":
    for fmt in F:
        armar(fmt)
