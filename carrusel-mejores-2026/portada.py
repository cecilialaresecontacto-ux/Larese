"""Portada del Top 15: título grande y los 15 frascos en tres filas, como una foto de grupo.

python3 carrusel-mejores-2026/portada.py salida.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_pieza as cp  # noqa: E402
import crear_granate as g  # noqa: E402

W, H = 1080, 1350
FILAS = [  # atrás, medio, adelante: (frascos, alto, base_y)
    (["eau-essentielle", "starry-nights", "purple-glow", "q-intense", "tropikalys-karma"], 178, 712),
    (["shiyaaka-snow", "million-gold", "eladaria", "angham", "cedrus-blanc"], 180, 903),
    (["hawas-diva", "club-de-nuit-woman", "la-belle", "million-red", "extradose"], 185, 1097),
]


def main(salida, filas=FILAS, linea="TOP 15 DE LARESE STORE", boton="Deslizá y descubrí las 15", formato="post"):
    H = 1920 if formato == "historia" else 1350
    dy = 170 if formato == "historia" else 0  # zona segura de historias
    if formato == "historia":
        filas = [(f[0], f[1] * 1.35, f[2] * 1.47 - 95) + tuple(f[3:]) for f in filas]
    img = g.fondo_granate(W, H)
    # resplandor cálido detrás de los frascos
    luz = Image.new("L", (W, H), 0)
    ImageDraw.Draw(luz).ellipse((90, 560 + dy, 990, 1200 + dy * 2.6), fill=120)
    luz = luz.filter(ImageFilter.GaussianBlur(120))
    capa = Image.new("RGBA", (W, H), (190, 70, 70, 0))
    capa.putalpha(luz)
    img.alpha_composite(capa)

    d = ImageDraw.Draw(img)
    cx = W / 2
    m = cp.logo_mascara("texto", 190)
    img.alpha_composite(cp.capa_color(m, (255, 255, 255), 1.0), (int(cx - m.width / 2), 48 + dy))
    f = cp.fuente(24, "Medium")
    g.espaciado(d, cx, 140 + dy, linea, f, g.ROSADO, 8)
    y = 185 + dy
    for linea in ["LAS MEJORES", "FRAGANCIAS"]:
        ft = g.cinzel(98)
        cp.txt(d, cx, y, linea, ft, g.CREMA, esp=2)
        y += cp.alto_linea(ft) * 0.98
    cp.txt(d, cx, y - 10, "del 2026", cp.fuente(92, "Cursiva"), g.ROSADO)

    for fila in filas:
        nombres, alto, base = fila[:3]
        margen = fila[3] if len(fila) > 3 else 40
        n = len(nombres)
        ancho = W - 2 * margen
        col = ancho / n
        for i, nom in enumerate(nombres):
            im = Image.open(os.path.join(AQUI, "recortes", nom + ".png")).convert("RGBA")
            esc = min(alto / im.height, (col * 1.05) / im.width)
            im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.LANCZOS)
            st = g.sticker(im, 6)
            pad = 18
            x = margen + col * (i + 0.5) - st.width / 2
            img.alpha_composite(st, (int(x), int(base - st.height + pad)))
        # repisa fina debajo de cada fila
        rep = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(rep)
        for k in range(int(ancho)):
            t = abs(k / ancho - 0.5) * 2
            dr.point((margen + k, base + 6), fill=g.ROSADO + (int(150 * (1 - t ** 2)),))
        img.alpha_composite(rep)

    if formato == "historia":
        g.boton_blanco(img, cx, 1590, boton, 34)
        g.pie(img, 1705, 28)
    else:
        g.boton_blanco(img, cx, 1162, boton, 32)
        g.pie(img, 1270, 26)
    img.convert("RGB").save(salida)


LOTE3 = [
    (["million-gold", "q-intense", "angham"], 285, 838, 150),
    (["million-red", "extradose"], 305, 1095, 250),
]

LOTE4 = [
    (["angel", "atheeri", "khamrah-mira"], 285, 838, 150),
    (["euphoria", "scandal-absolu"], 305, 1095, 220),
]

LOTE5 = [
    (["yara", "si-passione", "for-her-intense"], 285, 838, 150),
    (["crystal-emerald", "fame-intense"], 305, 1095, 230),
]

LOTE6 = [
    (["plush-pear", "black-opium-red", "light-blue"], 270, 838, 150),
    (["love-hibiscus", "linterdit"], 290, 1095, 230),
]

LOTE7 = [
    (["si-intense", "purple-melancholia", "libre-santal"], 275, 838, 150),
    (["irresistible", "maleka"], 290, 1095, 230),
]

LOTE8 = [
    (["flora-orchid", "divine-couture", "vie-est-belle"], 275, 838, 150),
    (["paradoxe-intense", "chance-splendide"], 290, 1095, 220),
]

LOTE9 = [
    (["libre-le-parfum", "bomba-intensa", "goddess-amber"], 275, 838, 150),
    (["miss-dior", "her-parfum"], 290, 1095, 220),
]

LOTE10 = [
    (["devotion", "libre-rojo", "vie-elixir"], 280, 838, 150),
    (["vendetta-donna", "bal-dafrique"], 280, 1095, 220),
]

LOTE11 = [
    (["valaya", "coco-crush", "miss-dior-essence", "pink-pp"], 235, 830, 60),
    (["gg-jasmine", "interdit-elixir", "pure-musc-blanc", "power-of-you"], 245, 1095, 60),
]

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "lote11":
        main(sys.argv[1], LOTE11, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote10":
        main(sys.argv[1], LOTE10, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote9":
        main(sys.argv[1], LOTE9, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote8":
        main(sys.argv[1], LOTE8, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote7":
        main(sys.argv[1], LOTE7, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote6":
        main(sys.argv[1], LOTE6, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote5":
        main(sys.argv[1], LOTE5, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote4":
        main(sys.argv[1], LOTE4, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "lote3":
        main(sys.argv[1], LOTE3, "TOP 2026 DE LARESE STORE", "Deslizá y descubrí cada uno")
    else:
        main(sys.argv[1])
