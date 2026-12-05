"""Recorte de Versace Crystal Emerald, estuche (caja + productos) sobre fondo blanco: se quita el blanco conectado al borde."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

im = Image.open("crystal-emerald-set.jpg").convert("RGB")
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
m = m.filter(ImageFilter.MinFilter(3)).resize((W, H), Image.LANCZOS)
# los pomos blancos se confunden con el fondo: se agregan a mano
mano = Image.new("L", (W * E, H * E), 0)
dm = ImageDraw.Draw(mano)
for pomo in ([(23, 425), (215, 425), (212, 500), (200, 700), (192, 810), (180, 815), (180, 880),
              (170, 888), (70, 888), (62, 880), (62, 815), (48, 810), (40, 700), (30, 520)],
             [(233, 425), (427, 425), (424, 520), (410, 700), (400, 810), (390, 815), (390, 880),
              (380, 888), (283, 888), (275, 880), (275, 815), (265, 810), (250, 700), (240, 520)]):
    dm.polygon([(x * E, y * E) for x, y in pomo], fill=255)
mano = mano.resize((W, H), Image.LANCZOS)
m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(mano))).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(m)
out = out.crop(out.getbbox())
out.save("crystal-emerald-set-recorte.png")
print(out.size)
