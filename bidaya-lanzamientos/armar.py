"""Anuncio "Nuevos lanzamientos Bidaya Parfums" en el estilo bordo de la marca:
los 5 frascos de Bidaya arriba y, debajo de cada uno, una tarjeta "Inspirado en" con el original.

Uso: python3 bidaya-lanzamientos/armar.py   (desde la raíz del repo)
Sale bidaya-lanzamientos/bidaya-lanzamientos-post.png y -historia.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

cp = g.cp
AQUI = os.path.join(RAIZ, "bidaya-lanzamientos")
REC = os.path.join(AQUI, "recortes")

# (recorte bidaya, nombre, recorte inspiración, línea 1, línea 2)
PARES = [
    ("fluffy-pink", "Fluffy Pink", "kayali", "KAYALI", "Vanilla 28"),
    ("bad-angel", "Bad Angel", "miss-dior", "MISS DIOR", "Dior"),
    ("be-jealous", "Be Jealous", "prada", "PARADOXE", "Prada"),
    ("overdose", "Overdose", "valentino", "BORN IN ROMA", "Valentino Intense"),
    ("bloody-hell", "Bloody Hell", "interdit-elixir", "L'INTERDIT", "Elixir · Givenchy"),
]

LINEA = "Nuevos lanzamientos"
TITULO = "BIDAYA PARFUMS"
FRASE = "5 fragancias árabes inspiradas en los grandes"
CTA = "Link en la bio para comprar"

F = {
    "post": dict(w=1080, h=1350, logo_w=150, logo_y=42, linea=19, tit=70, frase=27,
                 fila1=(308, 628), nom=15, fila2=(668, 1050), ins=12, inom=16, idet=12,
                 cta=25, cta_y=1095, pie=19, pie_y=1200, borde=6),
    "historia": dict(w=1080, h=1920, logo_w=200, logo_y=170, linea=24, tit=84, frase=32,
                     fila1=(480, 985), nom=17, fila2=(1045, 1450), ins=14, inom=19, idet=14,
                     cta=30, cta_y=1500, pie=23, pie_y=1615, borde=7),
}


def encajar(prod, w, h):
    esc = min(w / prod.width, h / prod.height)
    return prod.resize((max(1, int(prod.width * esc)), max(1, int(prod.height * esc))), Image.LANCZOS)


def armar(fmt):
    m = F[fmt]
    W, H = m["w"], m["h"]
    img = g.fondo_granate(W, H)
    g.brillos(img, [(25, H * 0.03, W * 0.2, H * 0.17, 3), (W * 0.8, H * 0.03, W - 25, H * 0.17, 3)])
    d = ImageDraw.Draw(img)
    cx = W / 2

    # encabezado
    logo = cp.logo_mascara("texto", m["logo_w"])
    img.alpha_composite(cp.capa_color(logo, g.CREMA), (int(cx - logo.width / 2), m["logo_y"]))
    y = m["logo_y"] + logo.height + m["linea"] * 1.4
    f = cp.fuente(m["linea"], "Medium")
    g.espaciado(d, cx, y, LINEA.upper(), f, g.ROSADO, m["linea"] * 0.4)
    y += cp.alto_linea(f) + m["tit"] * 0.1
    ft = g.cinzel(m["tit"])
    cp.txt(d, cx, y, TITULO, ft, g.CREMA, esp=m["tit"] * 0.03)
    y += cp.alto_linea(ft, 1.0) + m["frase"] * 0.1
    ff = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), m["frase"])
    ff.set_variation_by_name("Bold Italic")
    cp.txt(d, cx, y, FRASE, ff, g.ROSADO)

    x0, x1 = W * 0.035, W * 0.965
    cw = (x1 - x0) / len(PARES)
    giros = [-3, 2, -2, 3, -2]

    # fila 1: frascos Bidaya con borde de sticker y píldora con el nombre
    a0, a1 = m["fila1"]
    alto_pild = m["nom"] * 2.2
    for i, (rb, nombre, _, _, _) in enumerate(PARES):
        pcx = x0 + cw * (i + 0.5)
        prod = encajar(Image.open(os.path.join(REC, rb + ".png")).convert("RGBA"), cw * 0.8, a1 - a0 - alto_pild)
        st = g.sticker(prod, m["borde"])
        pad = m["borde"] * 3
        base = a1 - alto_pild
        img.alpha_composite(st, (int(pcx - st.width / 2), int(base - st.height + pad)))
        g.pildora(img, pcx, base + m["nom"] * 0.7, nombre.upper(), m["nom"], giros[i], ancho_max=cw - 8)

    # fila 2: tarjetas "Inspirado en"
    b0, b1 = m["fila2"]
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for i in range(len(PARES)):
        cx0 = x0 + cw * i + cw * 0.05
        dc.rounded_rectangle([cx0, b0, cx0 + cw * 0.9, b1], radius=int(cw * 0.08),
                             fill=(255, 255, 255, 14), outline=g.CREMA + (150,), width=2)
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    fi = cp.fuente(m["ins"], "SemiBold")
    fn = g.cinzel(m["inom"], "Bold")
    fdt = ImageFont.truetype(os.path.join(g.EXTRA, "PlayfairDisplay-Italic.ttf"), m["idet"])
    for i, (_, _, ri, l1, l2) in enumerate(PARES):
        pcx = x0 + cw * (i + 0.5)
        yy = b0 + m["ins"] * 1.3
        g.espaciado(d, pcx, yy, "INSPIRADO EN", fi, g.ROSADO, m["ins"] * 0.2)
        yy += cp.alto_linea(fi) + m["inom"] * 0.35
        # nombre en una o dos líneas para que entre en la tarjeta
        partes = [l1]
        if d.textlength(l1, font=fn) > cw * 0.84 and " " in l1:
            partes = l1.split(" ", 1)
        for p in partes:
            cp.txt(d, pcx, yy, p, fn, g.CREMA)
            yy += cp.alto_linea(fn, 1.0)
        cp.txt(d, pcx, yy + 2, l2, fdt, g.ROSADO)
        yy += cp.alto_linea(fdt) + m["idet"] * 0.8
        prod = encajar(Image.open(os.path.join(REC, ri + ".png")).convert("RGBA"), cw * 0.84, b1 - yy - m["borde"] * 3)
        st = g.sticker(prod, max(3, m["borde"] - 2))
        img.alpha_composite(st, (int(pcx - st.width / 2), int(b1 - st.height + m["borde"] * 0.5)))
        d = ImageDraw.Draw(img)

    g.boton_blanco(img, cx, m["cta_y"], CTA, m["cta"])
    g.pie(img, m["pie_y"], m["pie"])
    salida = os.path.join(AQUI, f"bidaya-lanzamientos-{fmt}.png")
    img.convert("RGB").save(salida)
    print(salida)


if __name__ == "__main__":
    for fmt in F:
        armar(fmt)
