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
