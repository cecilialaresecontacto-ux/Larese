import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'herramientas', 'pieza-fondo-blanco', 'scripts'))
import crear_pieza as cp
from PIL import Image, ImageDraw
import numpy as np

GRIS = (176, 140, 140)

def armar(fmt):
    W, H = 1080, (1350 if fmt == "post" else 1920)
    esc = Image.open(os.path.join(AQUI, "escena.png")).convert("RGB")
    esc = esc.resize((W, round(esc.height * W / esc.width)), Image.LANCZOS)
    # color del fondo de la escena (arriba a la izquierda) para extender en la historia
    px = np.array(esc)[:40, :40].reshape(-1, 3).mean(0).astype(int)
    img = Image.new("RGB", (W, H), tuple(px))
    if fmt == "post":
        img.paste(esc, (0, H - esc.height))
    else:
        # escena más grande, recortada a lo ancho, y arriba se estira la pared blanca de la foto
        e2 = Image.open(os.path.join(AQUI, "escena.png")).convert("RGB")
        nw = 1240; e2 = e2.resize((nw, round(e2.height * nw / e2.width)), Image.LANCZOS)
        x0 = (nw - W) // 2 + 40
        e2 = e2.crop((x0, 0, x0 + W, e2.height))
        arr = np.array(e2).astype(float)
        top = H - e2.height
        franja = arr[:30].mean(0)  # color de la pared por columna
        relleno = np.repeat(franja[None], top, 0)
        img = Image.fromarray(np.concatenate([relleno, arr], 0).clip(0, 255).astype("uint8"))
    d = ImageDraw.Draw(img)
    cx = W / 2
    y = 70 if fmt == "post" else 170
    logo = cp.logo_mascara("texto", 300 if fmt == "post" else 340)
    img.paste(Image.new("RGB", logo.size, cp.hex_a_rgb("#420A10")), (int(cx - logo.width / 2), y), logo)
    y += logo.height + (34 if fmt == "post" else 44)
    fc = cp.fuente(54 if fmt == "post" else 62, "Cursiva")
    cp.txt(d, cx, y, "Perfume · Para ella", fc, GRIS)
    y += cp.alto_linea(fc, 1.05)
    ft = cp.fuente(96 if fmt == "post" else 110, "Bold")
    cp.txt(d, cx, y, "POWER OF YOU", ft, cp.hex_a_rgb("#341816"))
    y += cp.alto_linea(ft, 1.0)
    fd = cp.fuente(30 if fmt == "post" else 34, "Medium")
    cp.txt(d, cx, y, "EMPORIO ARMANI · EAU DE PARFUM", fd, GRIS, esp=3)
    img.save(os.path.join(AQUI, f"power-of-you-mariposas-{fmt}.png"))

for f in ("post", "historia"):
    armar(f)
