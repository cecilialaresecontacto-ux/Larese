"""Portada "Envíos del mes" en fondo bordo con fotos reales de pedidos (post 1080x1350 e historia 1080x1920).

Las fotos van con los datos de los clientes desenfocados (foto-envio.jpg ya viene tapada).
Uso (desde la raíz del repo): python3 portada-envios/armar.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

cp = g.cp
AQUI = os.path.join(RAIZ, "portada-envios")
FOTOS = ["foto-cajas.jpg", "foto-caja-verde.jpg", "foto-envio.jpg",
         "foto-caja-blanca.jpg", "foto-caja-tsi.jpg", "foto-caja-etiquetas.jpg"]
GIROS = [3, -2, 4, -3, 2, -4]


def frase_font(tam):
    ff = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), int(tam))
    ff.set_variation_by_name("Bold Italic")
    return ff


def polaroid(ruta, ancho, alto, borde, giro):
    foto = ImageOps.fit(Image.open(os.path.join(AQUI, ruta)).convert("RGB"), (ancho, alto), Image.LANCZOS)
    marco = Image.new("RGBA", (ancho + 2 * borde, alto + 2 * borde), (255, 255, 255, 255))
    marco.paste(foto, (borde, borde))
    sombra = Image.new("RGBA", (marco.width + 60, marco.height + 60), (0, 0, 0, 0))
    sombra.paste(Image.new("RGBA", marco.size, (0, 0, 0, 120)), (30, 38))
    from PIL import ImageFilter as F
    sombra = sombra.filter(F.GaussianBlur(16))
    sombra.alpha_composite(marco, (30, 30))
    return sombra.rotate(giro, resample=Image.BICUBIC, expand=True)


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
    g.espaciado(d, cx, y, "DICIEMBRE 2026 · PEDIDOS EN CAMINO", fl, g.ROSADO, m["linea"] * 0.36)
    y += cp.alto_linea(fl) + m["titulo"] * 0.12
    ft = g.cinzel(m["titulo"], "Bold")
    for r in ["ENVÍOS", "DEL MES"]:
        cp.txt(d, cx, y, r, ft, g.CREMA, esp=m["titulo"] * 0.02)
        y += cp.alto_linea(ft, 0.98)
    ff = frase_font(m["frase"])
    y += m["frase"] * 0.3
    for r in ["Gracias por confiar en nosotros", "¡Así salen tus pedidos!"]:
        cp.txt(d, cx, y, r, ff, g.ROSADO)
        y += cp.alto_linea(ff, 1.05)
    # grilla de fotos tipo polaroid, apenas giradas
    zona0, zona1 = y + m["gap"], m["zona_fin"]
    cols, filas = m["grilla"]
    celda_w = (W - 80) / cols
    celda_h = (zona1 - zona0) / filas
    alto = int(celda_h * 0.86) - 2 * m["borde"]
    ancho = min(int(celda_w * 0.88) - 2 * m["borde"], int(alto * m.get("aspecto", 0.8)))
    for i, ruta in enumerate(FOTOS):
        f, c = divmod(i, cols)
        pol = polaroid(ruta, ancho, alto, m["borde"], GIROS[i])
        px = 40 + celda_w * (c + 0.5)
        py = zona0 + celda_h * (f + 0.5)
        img.alpha_composite(pol, (int(px - pol.width / 2), int(py - pol.height / 2)))
    g.boton_blanco(img, cx, m["cta_y"], "Pedí el tuyo por WhatsApp", m["cta"])
    g.pie(img, m["pie_y"], m["pie"])
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    pieza(1080, 1350, dict(top=52, logo=170, linea=19, titulo=84, frase=34, gap=10, zona_fin=1140, borde=10, grilla=(3, 2),
                           cta=27, cta_y=1150, pie=21, pie_y=1268), "portada-envios-post.png")
    pieza(1080, 1920, dict(top=200, logo=220, linea=23, titulo=100, frase=40, gap=20, zona_fin=1640, borde=12, grilla=(2, 3), aspecto=1.55,
                           cta=32, cta_y=1650, pie=25, pie_y=1770), "portada-envios-historia.png")


def lamina(ruta, n, salida, W=1080, H=1350):
    """Una foto sola, grande, para el carrusel que sigue a la portada."""
    img = Image.new("RGBA", (W, H), cp.FONDO + (255,))  # fondo blanco, como pidió la dueña
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", 150)
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), 50))
    fl = cp.fuente(19, "Medium")
    g.espaciado(d, cx, 50 + logo.height + 28, "ENVÍOS DEL MES · DICIEMBRE 2026", fl, cp.GRIS, 7)
    fw, fh = Image.open(os.path.join(AQUI, ruta)).size
    esc = min(880 / fw, 960 / fh)  # la foto entera, sin recortar
    pol = polaroid(ruta, int(fw * esc), int(fh * esc), 18, GIROS[n] * 0.6)
    img.alpha_composite(pol, (int(cx - pol.width / 2), int(700 - pol.height / 2)))
    cp.pie(img, 1262, 21, cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    # comprobantes de envío (nombres, RUC, proveedores y precios tapados)
    GUIAS = ["foto-guia-1.jpg", "foto-guia-2.jpg", "foto-guia-3.jpg", "foto-guia-4.jpg"]
    NUEVAS = ["foto-caja-ladrillo.jpg", "foto-tropikalys.jpg"]
    for i, ruta in enumerate(FOTOS + GUIAS + NUEVAS):
        lamina(ruta, i % len(GIROS), f"envio-{i + 1:02d}.png")


TODAS = FOTOS + ["foto-guia-1.jpg", "foto-guia-2.jpg", "foto-guia-3.jpg", "foto-guia-4.jpg",
                 "foto-caja-ladrillo.jpg", "foto-tropikalys.jpg"]


def collage_blanco(W, H, m, salida, fotos=None):
    """Todas las fotos juntas en una sola pieza con fondo blanco y la tipografía de la marca."""
    img = Image.new("RGBA", (W, H), cp.FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", m["logo"])
    y = m["top"]
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["cursiva"] * 0.35
    fc = cp.fuente(m["cursiva"], "Cursiva")
    cp.txt(d, cx, y, "Gracias por confiar en nosotros", fc, cp.COLOR_DEFECTO)
    y += cp.alto_linea(fc, 1.12)
    ft = cp.fuente(m["titulo"], "Bold")
    cp.txt(d, cx, y, m.get("titulo_txt", "ENVÍOS DEL MES"), ft, cp.TEXTO)
    y += cp.alto_linea(ft, 1.0)
    fd = cp.fuente(m["detalle"], "Medium")
    cp.txt(d, cx, y, m.get("detalle_txt", "DICIEMBRE 2026 · ASÍ SALEN TUS PEDIDOS"), fd, cp.COLOR_DEFECTO, esp=m["detalle"] * 0.12)
    y += cp.alto_linea(fd) + m["gap"]
    if m.get("diagonal"):  # dos fotos grandes en diagonal, un poco superpuestas, sin recortarlas
        a = fotos or TODAS
        zona = m["zona_fin"] - y
        ah = int(zona * 0.64) - 2 * m["borde"]
        aw = int(ah * 0.75)
        p1 = polaroid(a[0], aw, ah, m["borde"], 4)
        p2 = polaroid(a[1], aw, ah, m["borde"], -4)
        img.alpha_composite(p1, (int(cx - p1.width * 0.86), int(y)))
        img.alpha_composite(p2, (int(cx - p2.width * 0.14), int(m["zona_fin"] - p2.height)))
        cols, filas = 1, 1
    else:
        cols, filas = m["grilla"]
    zona1 = m["zona_fin"]
    celda_w = (W - 60) / cols
    celda_h = (zona1 - y) / filas
    for i, ruta in enumerate([] if m.get("diagonal") else (fotos or TODAS)):
        f, c = divmod(i, cols)
        aw = int(celda_w * 0.9) - 2 * m["borde"]
        ah = int(celda_h * 0.9) - 2 * m["borde"]
        pol = polaroid(ruta, aw, ah, m["borde"], GIROS[i % len(GIROS)] * 0.7)
        px = 30 + celda_w * (c + 0.5)
        py = y + celda_h * (f + 0.5)
        img.alpha_composite(pol, (int(px - pol.width / 2), int(py - pol.height / 2)))
    cp.boton(img, cx, m["cta_y"], "¡Pedí el tuyo por WhatsApp!", m["cta"], cp.GRANATE)
    cp.pie(img, m["pie_y"], m["pie"], cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    collage_blanco(1080, 1350, dict(top=40, logo=140, cursiva=46, titulo=64, detalle=19, gap=14, grilla=(4, 3),
                                    zona_fin=1150, borde=7, cta=25, cta_y=1165, pie=20, pie_y=1268),
                   "envios-juntos-post.png")
    collage_blanco(1080, 1920, dict(top=170, logo=180, cursiva=56, titulo=80, detalle=23, gap=20, grilla=(3, 4),
                                    zona_fin=1640, borde=9, cta=30, cta_y=1665, pie=24, pie_y=1775),
                   "envios-juntos-historia.png")

    # solo las dos últimas fotos (caja a Caacupé y Tropikalys Karma), una al lado de la otra
    DOS = ["foto-caja-ladrillo.jpg", "foto-tropikalys.jpg"]
    collage_blanco(1080, 1350, dict(top=50, logo=150, cursiva=50, titulo=70, detalle=20, gap=20, grilla=(2, 1), titulo_txt="ENVÍO DE HOY",
                                    detalle_txt="21 DE DICIEMBRE · ASÍ SALEN TUS PEDIDOS",
                                    zona_fin=1150, borde=12, cta=26, cta_y=1165, pie=20, pie_y=1268),
                   "envio-de-hoy-post.png", DOS)
    collage_blanco(1080, 1920, dict(top=180, logo=190, cursiva=60, titulo=86, detalle=24, gap=30, diagonal=True, titulo_txt="ENVÍO DE HOY",
                                    detalle_txt="21 DE DICIEMBRE · ASÍ SALEN TUS PEDIDOS",
                                    zona_fin=1640, borde=14, cta=30, cta_y=1665, pie=24, pie_y=1775),
                   "envio-de-hoy-historia.png", DOS)


def abanico_blanco(W, H, m, salida, fotos):
    """Tres fotos grandes superpuestas (la primera adelante), sin recortarlas, con fondo blanco.
    m["pos"]: por foto (x centro, y centro como fracción de la zona, alto como fracción de la zona, giro)."""
    img = Image.new("RGBA", (W, H), cp.FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", m["logo"])
    y = m["top"]
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["cursiva"] * 0.35
    fc = cp.fuente(m["cursiva"], "Cursiva")
    cp.txt(d, cx, y, "Gracias por confiar en nosotros", fc, cp.COLOR_DEFECTO)
    y += cp.alto_linea(fc, 1.12)
    ft = cp.fuente(m["titulo"], "Bold")
    cp.txt(d, cx, y, m["titulo_txt"], ft, cp.TEXTO)
    y += cp.alto_linea(ft, 1.0)
    fd = cp.fuente(m["detalle"], "Medium")
    cp.txt(d, cx, y, m["detalle_txt"], fd, cp.COLOR_DEFECTO, esp=m["detalle"] * 0.12)
    y += cp.alto_linea(fd) + m["gap"]
    alto = m["zona_fin"] - y
    for i in reversed(range(len(fotos))):  # la primera queda adelante
        ruta = fotos[i]
        px, fy, fh, giro = m["pos"][i]
        im = Image.open(os.path.join(AQUI, ruta))
        ah = int(alto * fh) - 2 * m["borde"]
        aw = int(ah * im.width / im.height)
        p = polaroid(ruta, aw, ah, m["borde"], giro)
        img.alpha_composite(p, (int(px - p.width / 2), int(y + alto * fy - p.height / 2)))
    cp.boton(img, cx, m["cta_y"], "¡Pedí el tuyo por WhatsApp!", m["cta"], cp.GRANATE)
    cp.pie(img, m["pie_y"], m["pie"], cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


def envio_22dic():
    tres = ["foto-22dic-1.jpg", "foto-22dic-3.jpg", "foto-22dic-2.jpg"]
    txt = dict(titulo_txt="ENVÍOS DE HOY", detalle_txt="22 DE DICIEMBRE · ASÍ SALEN TUS PEDIDOS")
    abanico_blanco(1080, 1350, dict(top=34, logo=120, cursiva=40, titulo=62, detalle=18, gap=4, zona_fin=1180, borde=12,
                                    pos=[(540, 0.5, 0.97, 0), (830, 0.53, 0.7, -4), (250, 0.53, 0.7, 4)],
                                    cta=25, cta_y=1192, pie=20, pie_y=1282, **txt),
                   "envios-22dic-post.png", tres)
    abanico_blanco(1080, 1920, dict(top=140, logo=170, cursiva=54, titulo=84, detalle=23, gap=10, zona_fin=1660, borde=14,
                                    pos=[(540, 0.5, 0.7, -2), (800, 0.75, 0.52, 5), (285, 0.26, 0.52, -5)],
                                    cta=30, cta_y=1680, pie=24, pie_y=1790, **txt),
                   "envios-22dic-historia.png", tres)


def mosaico_blanco(W, H, m, salida, fotos):
    """Una foto grande a la izquierda y dos apiladas a la derecha, sin superponerse ni recortarlas."""
    img = Image.new("RGBA", (W, H), cp.FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", m["logo"])
    y = m["top"]
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["cursiva"] * 0.35
    fc = cp.fuente(m["cursiva"], "Cursiva")
    cp.txt(d, cx, y, "Gracias por confiar en nosotros", fc, cp.COLOR_DEFECTO)
    y += cp.alto_linea(fc, 1.12)
    ft = cp.fuente(m["titulo"], "Bold")
    cp.txt(d, cx, y, m["titulo_txt"], ft, cp.TEXTO)
    y += cp.alto_linea(ft, 1.0)
    fd = cp.fuente(m["detalle"], "Medium")
    cp.txt(d, cx, y, m["detalle_txt"], fd, cp.COLOR_DEFECTO, esp=m["detalle"] * 0.12)
    y += cp.alto_linea(fd) + m["gap"]
    zona = m["zona_fin"] - y
    b, sep = m["borde"], m["sep"]
    ims = [Image.open(os.path.join(AQUI, r)) for r in fotos]
    # alto de cada foto (con marco) para que todo entre en la zona
    hg = zona - 2 * b
    hc = (zona - sep) / 2 - 2 * b
    wg = hg * ims[0].width / ims[0].height
    wc = max(hc * ims[1].width / ims[1].height, hc * ims[2].width / ims[2].height)
    total = wg + wc + 4 * b + sep
    if total > W - 2 * m["margen"]:  # achica todo en proporción si no entra a lo ancho
        k = (W - 2 * m["margen"] - 4 * b - sep) / (wg + wc)
        hg, hc, wg, wc = hg * k, hc * k, wg * k, wc * k
        total = wg + wc + 4 * b + sep
    x0 = (W - total) / 2
    alto_der = 2 * (hc + 2 * b) + sep
    alto_izq = hg + 2 * b
    y_izq = y + (zona - alto_izq) / 2
    y_der = y + (zona - alto_der) / 2
    cajas = [(x0, y_izq, wg, hg),
             (x0 + wg + 2 * b + sep, y_der, wc, hc),
             (x0 + wg + 2 * b + sep, y_der + hc + 2 * b + sep, wc, hc)]
    for ruta, im, (bx, by, bw, bh) in zip(fotos, ims, cajas):
        ah = int(bh)
        aw = int(ah * im.width / im.height)
        p = polaroid(ruta, aw, ah, b, 0)
        # polaroid agrega 30 px de sombra alrededor
        img.alpha_composite(p, (int(bx + (bw - aw) / 2 - 30), int(by - 30)))
    cp.boton(img, cx, m["cta_y"], "¡Pedí el tuyo por WhatsApp!", m["cta"], cp.GRANATE)
    cp.pie(img, m["pie_y"], m["pie"], cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


def envio_22dic_mosaico():
    tres = ["foto-22dic-1.jpg", "foto-22dic-3.jpg", "foto-22dic-2.jpg"]
    txt = dict(titulo_txt="ENVÍOS DE HOY", detalle_txt="22 DE DICIEMBRE · ASÍ SALEN TUS PEDIDOS")
    mosaico_blanco(1080, 1350, dict(top=34, logo=120, cursiva=40, titulo=62, detalle=18, gap=6, zona_fin=1172, borde=10,
                                    sep=22, margen=30, cta=25, cta_y=1192, pie=20, pie_y=1282, **txt),
                   "envios-22dic-post.png", tres)
    dos_y_una_blanco(1080, 1920, dict(top=120, logo=160, cursiva=52, titulo=82, detalle=22, gap=16, zona_fin=1660, borde=12,
                                      sep=24, margen=40, cta=30, cta_y=1685, pie=24, pie_y=1792, **txt),
                     "envios-22dic-historia.png", ["foto-22dic-1.jpg", "foto-22dic-3.jpg", "foto-22dic-2h.jpg"])


def dos_y_una_blanco(W, H, m, salida, fotos):
    """Dos fotos verticales arriba y una horizontal abajo, sin superponerse ni recortarlas (para historia)."""
    img = Image.new("RGBA", (W, H), cp.FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", m["logo"])
    y = m["top"]
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["cursiva"] * 0.35
    fc = cp.fuente(m["cursiva"], "Cursiva")
    cp.txt(d, cx, y, "Gracias por confiar en nosotros", fc, cp.COLOR_DEFECTO)
    y += cp.alto_linea(fc, 1.12)
    ft = cp.fuente(m["titulo"], "Bold")
    cp.txt(d, cx, y, m["titulo_txt"], ft, cp.TEXTO)
    y += cp.alto_linea(ft, 1.0)
    fd = cp.fuente(m["detalle"], "Medium")
    cp.txt(d, cx, y, m["detalle_txt"], fd, cp.COLOR_DEFECTO, esp=m["detalle"] * 0.12)
    y += cp.alto_linea(fd) + m["gap"]
    zona = m["zona_fin"] - y
    b, sep, mg = m["borde"], m["sep"], m["margen"]
    ims = [Image.open(os.path.join(AQUI, r)) for r in fotos]
    ancho = W - 2 * mg
    r1, r2, r3 = (i.width / i.height for i in ims)
    # fila de arriba: dos fotos del mismo alto que llenan el ancho; abajo, una que llena el ancho
    ha = (ancho - sep - 4 * b) / (r1 + r2)
    hb = (ancho - 2 * b) / r3
    k = min(1, (zona - sep - 4 * b) / (ha + hb))
    ha, hb = ha * k, hb * k
    alto_tot = ha + hb + 4 * b + sep
    yy = y + (zona - alto_tot) / 2
    wa1, wa2, wb = ha * r1, ha * r2, hb * r3
    xa = (W - (wa1 + wa2 + 4 * b + sep)) / 2
    for ruta, aw, ah, px, py in [(fotos[0], wa1, ha, xa, yy),
                                 (fotos[1], wa2, ha, xa + wa1 + 2 * b + sep, yy),
                                 (fotos[2], wb, hb, (W - wb - 2 * b) / 2, yy + ha + 2 * b + sep)]:
        p = polaroid(ruta, int(aw), int(ah), b, 0)
        img.alpha_composite(p, (int(px - 30), int(py - 30)))
    cp.boton(img, cx, m["cta_y"], "¡Pedí el tuyo por WhatsApp!", m["cta"], cp.GRANATE)
    cp.pie(img, m["pie_y"], m["pie"], cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


def una_arriba_dos_abajo(W, H, m, salida, fotos):
    """Historia: una foto horizontal arriba a todo el ancho; abajo una vertical y una horizontal."""
    img = Image.new("RGBA", (W, H), cp.FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", m["logo"])
    y = m["top"]
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["cursiva"] * 0.35
    fc = cp.fuente(m["cursiva"], "Cursiva")
    cp.txt(d, cx, y, "Gracias por confiar en nosotros", fc, cp.COLOR_DEFECTO)
    y += cp.alto_linea(fc, 1.12)
    ft = cp.fuente(m["titulo"], "Bold")
    cp.txt(d, cx, y, m["titulo_txt"], ft, cp.TEXTO)
    y += cp.alto_linea(ft, 1.0)
    fd = cp.fuente(m["detalle"], "Medium")
    cp.txt(d, cx, y, m["detalle_txt"], fd, cp.COLOR_DEFECTO, esp=m["detalle"] * 0.12)
    y += cp.alto_linea(fd) + m["gap"]
    zona = m["zona_fin"] - y
    b, sep, mg = m["borde"], m["sep"], m["margen"]
    ims = [Image.open(os.path.join(AQUI, r)) for r in fotos]
    r0, r1, r2 = (i.width / i.height for i in ims)
    ancho = W - 2 * mg
    hb = (ancho - sep - 4 * b) / (r1 + r2)
    # la de arriba ocupa todo el alto que sobra (sin pasarse del ancho)
    h0 = min((ancho - 2 * b) / r0, zona - sep - 4 * b - hb)
    yy = y + (zona - (h0 + hb + 4 * b + sep)) / 2
    w0, w1, w2 = h0 * r0, hb * r1, hb * r2
    xb = (W - (w1 + w2 + 4 * b + sep)) / 2
    for ruta, aw, ah, px, py in [(fotos[0], w0, h0, (W - w0 - 2 * b) / 2, yy),
                                 (fotos[1], w1, hb, xb, yy + h0 + 2 * b + sep),
                                 (fotos[2], w2, hb, xb + w1 + 2 * b + sep, yy + h0 + 2 * b + sep)]:
        p = polaroid(ruta, int(aw), int(ah), b, 0)
        img.alpha_composite(p, (int(px - 30), int(py - 30)))
    cp.boton(img, cx, m["cta_y"], "¡Pedí el tuyo por WhatsApp!", m["cta"], cp.GRANATE)
    cp.pie(img, m["pie_y"], m["pie"], cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


def envio_28dic():
    txt = dict(titulo_txt="ENVÍOS DE HOY", detalle_txt="ASÍ VIAJAN TUS PEDIDOS · A TODO PARAGUAY")
    mosaico_blanco(1080, 1350, dict(top=34, logo=120, cursiva=40, titulo=62, detalle=18, gap=6, zona_fin=1172, borde=10,
                                    sep=22, margen=30, cta=25, cta_y=1192, pie=20, pie_y=1282, **txt),
                   "envios-28dic-post.png",
                   ["foto-28dic-paquete.jpg", "foto-28dic-boleta.jpg", "foto-28dic-tickets.jpg"])
    una_arriba_dos_abajo(1080, 1920, dict(top=120, logo=160, cursiva=52, titulo=82, detalle=22, gap=16, zona_fin=1660,
                                          borde=12, sep=24, margen=40, cta=30, cta_y=1685, pie=24, pie_y=1792, **txt),
                         "envios-28dic-historia.png",
                         ["foto-28dic-paquete.jpg", "foto-28dic-boleta.jpg", "foto-28dic-tickets.jpg"])


def ventas_exitosas():
    """Portada "Ventas exitosas de los últimos días": 9 fotos de pedidos y clientas en grilla 3x3."""
    nueve = ["foto-22dic-1-tachada.jpg", "foto-28dic-paquete.jpg", "foto-cliente-hawas.jpg",
             "foto-cliente-norma.jpg", "foto-22dic-3-tachada.jpg", "foto-cliente-yaguaron.jpg",
             "foto-caja-ladrillo.jpg", "foto-28dic-boleta.jpg", "foto-22dic-2-tachada.jpg"]
    txt = dict(titulo_txt="VENTAS EXITOSAS", detalle_txt="DE LOS ÚLTIMOS DÍAS · GRACIAS POR ELEGIRNOS")
    collage_blanco(1080, 1350, dict(top=40, logo=140, cursiva=46, titulo=70, detalle=19, gap=14, grilla=(3, 3),
                                    zona_fin=1150, borde=8, cta=25, cta_y=1165, pie=20, pie_y=1268, **txt),
                   "ventas-exitosas-post.png", nueve)
    collage_blanco(1080, 1920, dict(top=170, logo=180, cursiva=56, titulo=86, detalle=23, gap=20, grilla=(3, 3),
                                    zona_fin=1640, borde=10, cta=30, cta_y=1665, pie=24, pie_y=1775, **txt),
                   "ventas-exitosas-historia.png", nueve)
