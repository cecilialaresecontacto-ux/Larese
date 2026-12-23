"""Carrusel bordo de joyas para las fiestas: portada + una lámina por joya. Fotos enteras con borde blanco."""
import os, sys
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-granate"))
import crear_granate as g
cp = g.cp

TAM = {"post": (1080, 1350), "historia": (1080, 1920)}


def foto(ruta, ancho_max, alto_max, borde):
    im = Image.open(os.path.join(AQUI, ruta)).convert("RGBA")
    k = min(ancho_max / im.width, alto_max / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return g.sticker(im, borde)


def lamina(fmt, linea, titulo, bajada, ruta, pildora, cta, salida, tam_tit=1.0, flecha=False):
    W, H = TAM[fmt]
    h = fmt == "historia"
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, H * 0.05, W * 0.22, H * 0.2, 3), (W * 0.78, H * 0.05, W - 30, H * 0.2, 3),
                    (20, H * 0.55, 110, H * 0.8, 2), (W - 110, H * 0.55, W - 20, H * 0.8, 2)])
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", 220 if h else 170)
    y = 200 if h else 44
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), int(y)))
    y += logo.height + (34 if h else 22)
    fl = cp.fuente(26 if h else 20, "Medium")
    g.espaciado(d, cx, y, linea.upper(), fl, g.ROSADO, (26 if h else 20) * 0.3)
    y += cp.alto_linea(fl) + (18 if h else 10)
    ft = g.cinzel((96 if h else 78) * tam_tit, "Bold")
    for r in titulo:
        cp.txt(d, cx, y, r, ft, g.CREMA)
        y += cp.alto_linea(ft, 1.0)
    fc = cp.fuente(54 if h else 42, "Cursiva")
    cp.txt(d, cx, y + 4, bajada, fc, g.ROSADO)
    y += cp.alto_linea(fc, 1.05) + (36 if h else 18)
    fin = (1500 if h else 1150)
    p = foto(ruta, W - (120 if h else 150), fin - y - (60 if h else 40), 10 if h else 9)
    py = y + (fin - y - (40 if h else 30) - p.height) / 2
    img.alpha_composite(p, (int(cx - p.width / 2), int(py)))
    g.pildora(img, cx, py + p.height - (22 if h else 18), pildora.upper(), 26 if h else 21, -3)
    g.boton_blanco(img, cx, 1570 if h else 1172, cta + (" »" if flecha else ""), 32 if h else 26)
    g.pie(img, 1690 if h else 1268, 26 if h else 21)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    for fmt in ("post", "historia"):
        lamina(fmt, "Joyas · Edición fiestas", ["NO TE QUEDES", "SIN TUS JOYAS"], "que resaltarán en estas fiestas",
               "juntas.jpg", "Deslizá »", "Deslizá para ver las disponibles", f"joyas-{fmt}-01.png", flecha=True)
        lamina(fmt, "Disponible", ["AROS DORADOS"], "brillo que no pasa desapercibido",
               "aros.jpg", "Aros", "Pedí los tuyos por WhatsApp", f"joyas-{fmt}-02.png", tam_tit=0.95)
        lamina(fmt, "Disponible", ["COLLAR ROSARIO"], "con perlas y Virgen de Guadalupe",
               "collar.jpg", "Collar", "Pedí el tuyo por WhatsApp", f"joyas-{fmt}-03.png", tam_tit=0.9)
        lamina(fmt, "Disponible", ["PULSERA DE PERLAS"], "con cristales, ajustable",
               "pulsera.jpg", "Pulsera", "Pedí la tuya por WhatsApp", f"joyas-{fmt}-04.png", tam_tit=0.8)


def portada_juntas(fmt, salida):
    """Una sola portada con las tres fotos: la de todas juntas arriba y aros + collar abajo, sin superponerse."""
    W, H = TAM[fmt]
    h = fmt == "historia"
    img = g.fondo_granate(W, H)
    g.brillos(img, [(30, H * 0.04, W * 0.2, H * 0.17, 3), (W * 0.8, H * 0.04, W - 30, H * 0.17, 3)])
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", 210 if h else 150)
    y = 150 if h else 32
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), int(y)))
    y += logo.height + (30 if h else 16)
    fl = cp.fuente(25 if h else 18, "Medium")
    g.espaciado(d, cx, y, "JOYAS · EDICIÓN FIESTAS", fl, g.ROSADO, (25 if h else 18) * 0.3)
    y += cp.alto_linea(fl) + (14 if h else 6)
    ft = g.cinzel(64 if h else 62, "Bold")
    for r in ["NO TE QUEDES SIN TUS JOYAS"]:
        cp.txt(d, cx, y, r, ft, g.CREMA)
        y += cp.alto_linea(ft, 1.0)
    fc = cp.fuente(50 if h else 38, "Cursiva")
    cp.txt(d, cx, y + 2, "que resaltarán en estas fiestas", fc, g.ROSADO)
    y += cp.alto_linea(fc, 1.05) + (30 if h else 14)
    fin = 1535 if h else 1150
    sep = 26 if h else 18
    b = 10 if h else 8
    ancho = W - (90 if h else 70)
    zona = fin - y
    ims = {k: Image.open(os.path.join(AQUI, k + ".jpg")).convert("RGBA") for k in ("juntas", "aros", "collar")}
    rj = ims["juntas"].width / ims["juntas"].height
    ra, rc = ims["aros"].width / ims["aros"].height, ims["collar"].width / ims["collar"].height
    # arriba: juntas a lo ancho; abajo: aros y collar del mismo alto llenando el ancho
    hj = ancho / rj
    hb = (ancho - sep) / (ra + rc)
    k = min(1, (zona - sep - 6 * b) / (hj + hb))
    hj, hb = hj * k, hb * k
    def pegar(nombre, ww, hh, x, yy, pil, giro):
        im = ims[nombre].resize((int(ww), int(hh)), Image.LANCZOS)
        s = g.sticker(im, b)
        img.alpha_composite(s, (int(x - 3 * b), int(yy - 3 * b)))
        g.pildora(img, x + ww / 2, yy + hh - 4, pil, 24 if h else 18, giro)
    y0 = y + (zona - (hj + hb + sep + 2 * b)) / 2
    wj = hj * rj
    pegar("juntas", wj, hj, cx - wj / 2, y0, "TODAS", -3)
    y1 = y0 + hj + sep + 2 * b
    wa, wc = hb * ra, hb * rc
    x1 = cx - (wa + wc + sep) / 2
    pegar("aros", wa, hb, x1, y1, "AROS", 3)
    pegar("collar", wc, hb, x1 + wa + sep, y1, "COLLAR", -2)
    g.boton_blanco(img, cx, 1570 if h else 1180, "Deslizá para ver las disponibles »", 32 if h else 26)
    g.pie(img, 1690 if h else 1272, 26 if h else 21)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)
