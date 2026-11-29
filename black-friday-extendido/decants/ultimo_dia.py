#!/usr/bin/env python3
"""
Historia "Black Friday · Todos los decants" en versión ÚLTIMO DÍA (martes 01/12):
- usa cambiar_fecha.py para la línea dorada y el calendario (30 y 1 marcado),
- cambia el óvalo chico por uno más grande con "último día" en letra más grande,
- suma Givenchy Gentleman EDP y YSL Libre EDP a los perfumes de la pieza.

Uso: python3 ultimo_dia.py original-19-al-30.png decants-ultimo-dia.png
"""
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent))
import cambiar_fecha as cf                      # noqa: E402
from crear_historia_favoritos import recortar   # noqa: E402

CREMA = cf.CREMA


def ovalo_a_mano(img, centro, rx, ry, giro, color, grosor=4):
    """Óvalo con tres vueltas apenas corridas, como trazado a mano (igual al de la pieza)."""
    d = ImageDraw.Draw(img)
    cx, cy = centro
    g = math.radians(giro)
    vueltas = [(0, 0, 0, 0, 0.0), (6, -5, 10, 6, 1.3), (-4, 4, -6, -4, 2.6)]
    for k, (dx, dy, ex, ey, fase) in enumerate(vueltas):
        t = np.linspace(-0.35, 2 * math.pi + 0.15, 400)
        r = 1 + 0.03 * np.sin(2 * t + fase)
        xs = (rx + ex) * r * np.cos(t)
        ys = (ry + ey) * r * np.sin(t)
        pts = [(cx + dx + x * math.cos(g) - y * math.sin(g), cy + dy + x * math.sin(g) + y * math.cos(g))
               for x, y in zip(xs, ys)]
        d.line(pts, fill=color, width=grosor if k == 0 else grosor - 1, joint="curve")


def sombra(img, cx, y, ancho, alto, opacidad=80):
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse((cx - ancho / 2, y - alto / 2, cx + ancho / 2, y + alto / 2),
                                 fill=(0, 0, 0, opacidad))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(alto * 0.5)))


def frasco(img, ruta, alto, cx, base, giro, mascara=None):
    p = recortar(ruta, 0.0, 1.0, umbral=10)
    p = p.resize((int(p.width * alto / p.height), alto), Image.LANCZOS)
    p = p.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    sombra(img, cx, base - 4, p.width * 1.1, 40)
    p = p.rotate(giro, resample=Image.BICUBIC, expand=True)
    pos = (int(cx - p.width / 2), int(base - p.height))
    img.alpha_composite(p, pos)
    if mascara is not None:                       # forma del frasco, para armar el post después
        mascara.paste(255, pos, p.getchannel("A").point(lambda v: 255 if v > 30 else 0))


def main(entrada, salida):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base.png"
        cf.main(entrada, str(base), texto_ovalo="", texto_linea="ÚLTIMO DÍA: MARTES 01/12", marcar_1=True)
        img = Image.open(base).convert("RGB")

    # 1) borrar el óvalo chico entero (trazos y texto color crema)
    img = cf.borrar(img, [(704, 668), (1040, 690), (1040, 838), (704, 812)],
                    lambda a: a.sum(axis=2) > 330, dilatar=3)

    # 2) óvalo más redondo con "último día" en dos renglones, más grande
    img = img.convert("RGBA")
    ovalo_a_mano(img, (868, 772), 150, 104, 6.5, CREMA + (255,), grosor=5)
    f = ImageFont.truetype(str(cf.POPPINS), 70)
    g = math.radians(6.5)
    for texto, dy in [("último", -36), ("día", 40)]:
        cx = 868 - dy * math.sin(g)
        cy = 772 + dy * math.cos(g)
        img = cf.texto_girado(img.convert("RGB"), texto, f, CREMA, (cx, cy), 6.5)

    # 3) perfumes nuevos: Gentleman arriba a la derecha, Libre abajo junto a los decants
    img = img.convert("RGBA")
    formas = Image.new("L", img.size, 0)
    frasco(img, AQUI / "gentleman-edp.png", 350, 885, 640, -9, formas)
    frasco(img, AQUI / "../libre-edp.png", 305, 400, 1655, 7, formas)
    img.convert("RGB").save(salida)
    formas.save(Path(salida).with_name(Path(salida).stem + "-frascos.png"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
