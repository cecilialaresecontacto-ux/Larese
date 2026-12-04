"""Recorte de Lattafa Mayar Cherry Intense (caja + frasco) sobre fondo blanco: se quita el blanco conectado al borde."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

im = Image.open("mayar-cherry.jpg").convert("RGB")
W, H = im.size
E = 4
big = im.resize((W * E, H * E), Image.LANCZOS)
g = np.asarray(big.convert("L"))
cand = Image.fromarray(((g < 246) * 255).astype(np.uint8)).convert("RGB").copy()
for p in [(0, 0), (W * E - 1, 0), (0, H * E - 1), (W * E - 1, H * E - 1)]:
    if cand.getpixel(p) == (0, 0, 0):
        ImageDraw.floodfill(cand, p, (1, 254, 3), thresh=10)
fondo = np.all(np.asarray(cand) == (1, 254, 3), axis=-1)
m = Image.fromarray(((~fondo) * 255).astype(np.uint8))
m = m.filter(ImageFilter.MinFilter(3)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(m)
out = out.crop(out.getbbox())
out.save("mayar-cherry-recorte.png")
print(out.size)
