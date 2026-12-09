"""Agranda la foto hacia arriba y abajo (estirando el fondo, sin IA) para que entren los 6 frascos en el recuadro."""
import sys
from PIL import Image, ImageFilter
src = Image.open("foto.jpg").convert("RGB")
W, H = src.size
for nombre, ratio in [("foto-post.jpg", 1.48), ("foto-historia.jpg", 1.18)]:
    H2 = int(W / ratio)
    pad = H2 - H
    t, b = pad // 2, pad - pad // 2
    out = Image.new("RGB", (W, H2))
    # arriba: franja superior estirada y desenfocada
    arriba = src.crop((0, 0, W, 12)).resize((W, t + 40)).filter(ImageFilter.GaussianBlur(18))
    out.paste(arriba, (0, 0))
    abajo = src.crop((0, H - 12, W, H)).resize((W, b + 40)).filter(ImageFilter.GaussianBlur(18))
    out.paste(abajo, (0, H2 - b - 40))
    # foto original con bordes fundidos
    mask = Image.new("L", (W, H), 255)
    from PIL import ImageDraw
    d = ImageDraw.Draw(mask)
    for i in range(30):
        v = int(255 * i / 30)
        d.line((0, i, W, i), fill=v)
        d.line((0, H - 1 - i, W, H - 1 - i), fill=v)
    out.paste(src, (0, t), mask)
    out.save(nombre, quality=95)
