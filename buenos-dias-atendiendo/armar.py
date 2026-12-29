import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'herramientas', 'pieza-fondo-blanco', 'scripts'))
import crear_pieza as cp
from PIL import Image, ImageDraw, ImageFilter

GRANATE = cp.hex_a_rgb("#420A10")
OSCURO = cp.hex_a_rgb("#341816")

def lienzo(fmt):
    W = 1080
    foto = Image.open(os.path.join(AQUI, "foto.jpg")).convert("RGB")
    k = W / foto.width
    H = 1350 if fmt == "post" else 1920
    fy1 = 0.865 if fmt == "post" else 0.87
    y1 = int(foto.height * fy1)
    alto = round(H / k)                 # filas de foto que entran sin estirar
    y0 = max(0, y1 - alto)
    parte = foto.crop((0, y0, foto.width, y1))
    parte = parte.resize((W, round(parte.height * k)), Image.LANCZOS)
    extra = H - parte.height
    if extra <= 0:
        return parte.crop((0, 0, W, H))
    # se estira solo la pared (arriba de las tapas) para hacer lugar al texto
    corte = round(foto.height * 0.25 * k)
    pared = parte.crop((0, 0, W, corte)).resize((W, corte + extra), Image.BICUBIC)
    img = Image.new("RGB", (W, H))
    img.paste(pared, (0, 0))
    img.paste(parte.crop((0, corte, W, parte.height)), (0, corte + extra))
    return img

def velo(img, hasta):
    """Velo crema suave arriba para que el texto se lea sobre la pared."""
    W, H = img.size
    a = Image.linear_gradient("L").resize((1, hasta)).transpose(Image.FLIP_TOP_BOTTOM)
    a = a.point(lambda v: int(v * 0.62)).resize((W, hasta))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    capa.paste(Image.new("RGBA", (W, hasta), (247, 238, 226, 255)), (0, 0), a)
    img.alpha_composite(capa)

BLANCO = (255, 255, 255)

def txt_blanco(img, cx, y, t, f, esp=0):
    """Texto blanco con una sombra suave para que se lea sobre la foto."""
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cp.txt(ImageDraw.Draw(capa), cx, y + 2, t, f, (40, 20, 15), esp=esp)
    capa = capa.filter(ImageFilter.GaussianBlur(5))
    capa.putalpha(capa.split()[3].point(lambda v: min(255, int(v * 1.6))))
    img.alpha_composite(capa)
    cp.txt(ImageDraw.Draw(img), cx, y, t, f, BLANCO, esp=esp)

def armar(fmt):
    img = lienzo(fmt).convert("RGBA")
    h = fmt == "historia"
    velo(img, 640 if h else 330)
    W = img.width
    d = ImageDraw.Draw(img)
    cx = W / 2
    y = 170 if h else 40
    logo = cp.logo_mascara("texto", 330 if h else 220)
    img.paste(Image.new("RGB", logo.size, GRANATE), (int(cx - logo.width / 2), y), logo)
    y += logo.height + (40 if h else 14)
    fc = cp.fuente(150 if h else 96, "Cursiva")
    cp.txt(d, cx, y, "Buenos días", fc, OSCURO)
    y += cp.alto_linea(fc, 0.98)
    ft = cp.fuente(64 if h else 44, "Bold")
    cp.txt(d, cx, y, "YA ESTAMOS ATENDIENDO", ft, OSCURO, esp=2)
    y += cp.alto_linea(ft, 1.0) + (30 if h else 14)
    if h:
        fl = cp.fuente(30, "SemiBold"); fh = cp.fuente(46, "Medium")
        for etiqueta, hora in (("PEDIDOS MAYORISTAS", "hasta las 14:00"), ("DECANTS", "hasta las 18:00")):
            txt_blanco(img, cx, y, etiqueta, fl, esp=4)
            y += cp.alto_linea(fl, 1.05)
            txt_blanco(img, cx, y, hora, fh)
            y += cp.alto_linea(fh, 1.0) + 18
        y += 14
        cp.boton(img, cx, y, "Escribinos al 0972 736 002", 40, GRANATE)
    else:
        fh = cp.fuente(28, "Medium")
        txt_blanco(img, cx, y, "Mayoristas hasta las 14:00  ·  Decants hasta las 18:00", fh)
        y += cp.alto_linea(fh, 1.0) + 6
        fl = cp.fuente(24, "SemiBold")
        txt_blanco(img, cx, y, "WHATSAPP 0972 736 002", fl, esp=4)
    img.convert("RGB").save(os.path.join(AQUI, f"buenos-dias-{fmt}.png"))

for f in ("post", "historia"):
    armar(f)
