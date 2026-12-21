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
FOTOS = ["foto-cajas.jpg", "foto-envio.jpg"]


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
    # dos fotos tipo polaroid, apenas giradas
    zona0, zona1 = y + m["gap"], m["zona_fin"]
    alto = int((zona1 - zona0) * 0.92)
    ancho = int(alto * 0.56)
    a = polaroid(FOTOS[0], ancho, alto, m["borde"], 4)
    b = polaroid(FOTOS[1], ancho, alto, m["borde"], -4)
    yc = (zona0 + zona1) / 2
    img.alpha_composite(a, (int(cx - m["sep"] - a.width / 2), int(yc - a.height / 2)))
    img.alpha_composite(b, (int(cx + m["sep"] - b.width / 2), int(yc - b.height / 2)))
    g.boton_blanco(img, cx, m["cta_y"], "Pedí el tuyo por WhatsApp", m["cta"])
    g.pie(img, m["pie_y"], m["pie"])
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    pieza(1080, 1350, dict(top=52, logo=170, linea=19, titulo=84, frase=34, gap=20, zona_fin=1130, borde=14,
                           sep=235, cta=27, cta_y=1150, pie=21, pie_y=1268), "portada-envios-post.png")
    pieza(1080, 1920, dict(top=200, logo=220, linea=23, titulo=100, frase=40, gap=30, zona_fin=1630, borde=16,
                           sep=245, cta=32, cta_y=1650, pie=25, pie_y=1770), "portada-envios-historia.png")
