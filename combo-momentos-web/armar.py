"""Combo "Un perfume para cada momento" (día, oficina, noche) en fondo bordo, sin precios, para la página web.

Uso: python3 combo-momentos-web/armar.py   (desde la raíz del repo)
Con "precio" como argumento arma solo el feed con precio: python3 combo-momentos-web/armar.py precio 190000
Sale combo-momentos-web/combo-momentos-web.png (banner 1920x800) y combo-momentos-post.png (1080x1350) y combo-momentos-historia.png (1080x1920).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

cp = g.cp
AQUI = os.path.join(RAIZ, "combo-momentos-web")

PRODUCTOS = [  # foto, momento (píldora), detalle
    ("carrusel-momentos/recortes/bright-crystal.png", "Día", "Versace · Bright Crystal"),
    ("jadore-navidad/jadore.png", "Oficina", "Dior · J'adore"),
    ("carrusel-momentos/recortes/interdit.png", "Noche", "Givenchy · L'Interdit"),
]
LINEA = "Combo"
TITULO = ["UN PERFUME PARA", "CADA MOMENTO"]
FRASE = "Día, oficina y noche"
CTA = "Pedí tu combo"


def frase_font(tam):
    ff = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), int(tam))
    ff.set_variation_by_name("Bold Italic")
    return ff


def productos(img, x0, x1, g0, g1, nom, det, borde):
    cw = (x1 - x0) / len(PRODUCTOS)
    ch = g1 - g0
    fd = cp.fuente(det, "Medium")
    alto_txt = nom * 2.6 + cp.alto_linea(fd, 1.2)
    giros = [-3, 2, -2]
    for i, (foto, momento, detalle) in enumerate(PRODUCTOS):
        prod, _ = cp.cargar_producto(os.path.join(RAIZ, foto))
        bw, bh = cw * 0.84, ch - alto_txt - ch * 0.04
        esc = min(bw / prod.width, bh / prod.height)
        prod = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
        st = g.sticker(prod, borde)
        pad = borde * 3
        pcx = x0 + cw * (i + 0.5)
        base = g0 + ch * 0.03 + bh
        img.alpha_composite(st, (int(pcx - st.width / 2), int(base - st.height + pad)))
        g.pildora(img, pcx, base + nom * 0.5, momento.upper(), nom, giros[i], ancho_max=cw - 6)
        d = ImageDraw.Draw(img)
        g.espaciado(d, pcx, base + nom * 1.85, detalle.upper(), fd, g.ROSADO, det * 0.18)


def encabezado(img, cx, y, logo_w, linea, tit, frase):
    d = ImageDraw.Draw(img)
    logo = cp.logo_mascara("texto", logo_w)
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), int(y)))
    y += logo.height + linea * 1.6
    f = cp.fuente(linea, "Medium")
    g.espaciado(d, cx, y, LINEA.upper(), f, g.ROSADO, linea * 0.38)
    y += cp.alto_linea(f) + tit * 0.1
    ft = g.cinzel(tit)
    for r in TITULO:
        cp.txt(d, cx, y, r, ft, g.CREMA, esp=tit * 0.02)
        y += cp.alto_linea(ft, 1.0)
    ff = frase_font(frase)
    y += frase * 0.15
    cp.txt(d, cx, y, FRASE, ff, g.ROSADO)
    return y + cp.alto_linea(ff)


def web():
    W, H = 1920, 800
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, 40, 260, 200, 3), (W - 300, H - 220, W - 40, H - 50, 3)])
    cx = W * 0.25
    y = encabezado(img, cx, 120, 190, 22, 74, 40)
    g.boton_blanco(img, cx, y + 40, CTA, 28)
    capa = Image.new("RGBA", (int(W / 2), H), (0, 0, 0, 0))  # pie centrado en la mitad izquierda
    g.pie(capa, y + 150, 21)
    img.alpha_composite(capa)
    productos(img, W * 0.48, W * 0.98, 70, 745, 22, 16, 8)
    salida = os.path.join(AQUI, "combo-momentos-web.png")
    img.convert("RGB").save(salida)
    print(salida)


def post():
    W, H = 1080, 1350
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, H * 0.06, W * 0.2, H * 0.2, 3), (W * 0.8, H * 0.06, W - 30, H * 0.2, 3)])
    y = encabezado(img, W / 2, 50, 180, 21, 80, 38)
    productos(img, W * 0.04, W * 0.96, y + 30, 1140, 21, 15, 8)
    g.boton_blanco(img, W / 2, 1175, CTA, 27)
    g.pie(img, 1268, 21)
    salida = os.path.join(AQUI, "combo-momentos-post.png")
    img.convert("RGB").save(salida)
    print(salida)


def post_precio(precio=190000):
    """Feed 1080x1350 con el precio del combo ("Los 3 por Gs. ...")."""
    W, H = 1080, 1350
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, H * 0.06, W * 0.2, H * 0.2, 3), (W * 0.8, H * 0.06, W - 30, H * 0.2, 3)])
    y = encabezado(img, W / 2, 50, 180, 21, 80, 38)
    productos(img, W * 0.04, W * 0.96, y + 20, 1020, 21, 15, 8)
    d = ImageDraw.Draw(img)
    f = cp.fuente(19, "Medium")
    g.espaciado(d, W / 2, 1030, "LOS 3 POR", f, g.ROSADO, 7)
    fp = cp.fuente(64, "SemiBold")
    cp.txt(d, W / 2, 1058, cp.guaranies(precio), fp, g.CREMA)
    g.boton_blanco(img, W / 2, 1180, CTA, 27)
    g.pie(img, 1270, 21)
    salida = os.path.join(AQUI, "combo-momentos-post-precio.png")
    img.convert("RGB").save(salida)
    print(salida)


def historia():
    W, H = 1080, 1920
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, H * 0.15, W * 0.2, H * 0.27, 3), (W * 0.8, H * 0.15, W - 30, H * 0.27, 3)])
    y = encabezado(img, W / 2, 330, 230, 26, 92, 46)
    productos(img, W * 0.03, W * 0.97, y + 60, 1560, 25, 17, 10)
    g.boton_blanco(img, W / 2, 1600, CTA, 32)
    g.pie(img, 1720, 26)
    salida = os.path.join(AQUI, "combo-momentos-historia.png")
    img.convert("RGB").save(salida)
    print(salida)


def tienda():
    """Imagen 4:5 para la página del producto: frascos grandes, un poco superpuestos."""
    W, H = 1080, 1350
    img = g.fondo_granate(W, H)
    g.brillos(img, [(20, 20, 200, 120, 3), (W - 200, 20, W - 20, 120, 3)])
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", 170)
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), 48))
    y = 48 + logo.height + 26
    f = cp.fuente(20, "Medium")
    g.espaciado(d, cx, y, "COMBO", f, g.ROSADO, 8)
    y += cp.alto_linea(f) + 6
    ft = g.cinzel(64)
    cp.txt(d, cx, y, "DÍA · OFICINA · NOCHE", ft, g.CREMA, esp=1)
    y += cp.alto_linea(ft, 1.0) + 4
    ff = frase_font(34)
    cp.txt(d, cx, y, "Un perfume para cada momento", ff, g.ROSADO)
    # frascos: (foto, momento, detalle, alto, centro x, base y, orden de dibujo)
    base = 1150
    items = [
        (PRODUCTOS[1], 760, 540, base - 40),   # J'adore atrás, al centro
        (PRODUCTOS[0], 500, 240, base),        # Bright Crystal adelante a la izquierda
        (PRODUCTOS[2], 670, 860, base),        # L'Interdit adelante a la derecha
    ]
    giros = {"Día": -3, "Oficina": 2, "Noche": -2}
    pills = []
    for (foto, momento, detalle), alto, pcx, by in items:
        prod, _ = cp.cargar_producto(os.path.join(RAIZ, foto))
        esc = alto / prod.height
        if prod.width * esc > 410:
            esc = 410 / prod.width
        prod = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
        st = g.sticker(prod, 9)
        pad = 27
        img.alpha_composite(st, (int(pcx - st.width / 2), int(by - st.height + pad)))
        pills.append((pcx, by, momento, detalle))
    fd = cp.fuente(16, "Medium")
    for pcx, by, momento, detalle in pills:
        g.pildora(img, pcx, by + 12, momento.upper(), 24, giros[momento], ancho_max=330)
        d = ImageDraw.Draw(img)
        g.espaciado(d, pcx, by + 50, detalle.upper(), fd, g.CREMA, 3)
    g.pie(img, 1268, 21)
    salida = os.path.join(AQUI, "combo-momentos-tienda.png")
    img.convert("RGB").save(salida)
    print(salida)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "precio":
        post_precio(int(sys.argv[2]))
        sys.exit()
    web()
    post()
    historia()
    tienda()
