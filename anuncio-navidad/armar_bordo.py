"""Anuncio de Navidad en fondo bordo (estilo granate de la serie de Navidad), con varios perfumes y kits.

Uso: python3 anuncio-navidad/armar_bordo.py   (desde la raíz del repo)
Sale anuncio-navidad/anuncio-navidad-bordo-post.png y anuncio-navidad-bordo-historia.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

cp = g.cp
AQUI = os.path.join(RAIZ, "anuncio-navidad")

from armar import PRODUCTOS  # noqa: E402  mismos productos que la versión blanca

LINEA = "Ya está llegando"
TITULO = "NAVIDAD"
FRASE = "Las mejores opciones para regalar\no para autorregalarte"
CTA = "Link en la bio para comprar"

F = {
    "post": dict(w=1080, h=1350, logo_w=180, logo_y=50, linea=21, tit=118, frase=36, cols=3,
                 grid_y1=1135, nom=19, det=15, cta=27, cta_y=1170, pie=21, pie_y=1268, borde=8),
    "historia": dict(w=1080, h=1920, logo_w=230, logo_y=190, linea=26, tit=140, frase=44, cols=2,
                     grid_y1=1545, nom=25, det=19, cta=32, cta_y=1575, pie=26, pie_y=1690, borde=10),
}


def armar(fmt):
    m = F[fmt]
    W, H = m["w"], m["h"]
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, H * 0.06, W * 0.2, H * 0.2, 3), (W * 0.8, H * 0.06, W - 30, H * 0.2, 3)])
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", m["logo_w"])
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), m["logo_y"]))
    y = m["logo_y"] + logo.height + m["linea"] * 1.6
    f = cp.fuente(m["linea"], "Medium")
    g.espaciado(d, cx, y, LINEA.upper(), f, g.ROSADO, m["linea"] * 0.38)
    y += cp.alto_linea(f) + m["tit"] * 0.12
    ft = g.cinzel(m["tit"])
    cp.txt(d, cx, y, TITULO, ft, g.CREMA, esp=m["tit"] * 0.02)
    y += cp.alto_linea(ft, 1.0)
    ff = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), m["frase"])
    ff.set_variation_by_name("Bold Italic")
    for renglon in FRASE.split("\n"):
        cp.txt(d, cx, y, renglon, ff, g.ROSADO)
        y += cp.alto_linea(ff) * 0.9

    # grilla de productos con borde de sticker, píldora crema con el nombre y detalle debajo
    cols = m["cols"]
    filas = (len(PRODUCTOS) + cols - 1) // cols
    g0, g1 = y + m["frase"] * 0.9, m["grid_y1"]
    x0, x1 = W * 0.05, W * 0.95
    cw, ch = (x1 - x0) / cols, (g1 - g0) / filas
    fd = cp.fuente(m["det"], "Medium")
    alto_txt = m["nom"] * 2.6 + cp.alto_linea(fd, 1.2)
    giros = [-3, 2, -2, 3, -2, 2]
    for i, (foto, nombre, detalle) in enumerate(PRODUCTOS):
        c, r = i % cols, i // cols
        bx0, by0 = x0 + c * cw, g0 + r * ch
        prod, _ = cp.cargar_producto(os.path.join(RAIZ, foto))
        bw, bh = cw * 0.86, ch - alto_txt - ch * 0.04
        esc = min(bw / prod.width, bh / prod.height)
        prod = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
        st = g.sticker(prod, m["borde"])
        pad = m["borde"] * 3
        pcx = bx0 + cw / 2
        base = by0 + ch * 0.03 + bh
        img.alpha_composite(st, (int(pcx - st.width / 2), int(base - st.height + pad)))
        g.pildora(img, pcx, base + m["nom"] * 0.5, nombre.upper(), m["nom"], giros[i % 6], ancho_max=cw - 6)
        d = ImageDraw.Draw(img)
        g.espaciado(d, pcx, base + m["nom"] * 1.85, detalle.upper(), fd, g.ROSADO, m["det"] * 0.18)

    g.boton_blanco(img, cx, m["cta_y"], CTA, m["cta"])
    g.pie(img, m["pie_y"], m["pie"])
    salida = os.path.join(AQUI, f"anuncio-navidad-bordo-{fmt}.png")
    img.convert("RGB").save(salida)
    print(salida)


if __name__ == "__main__":
    for fmt in F:
        armar(fmt)
