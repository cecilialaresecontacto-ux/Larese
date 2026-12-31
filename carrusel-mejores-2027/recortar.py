"""Recorta los frascos de fotos/ a recortes/ (rembg, se queda con las piezas grandes)."""
import os, sys
from rembg import remove, new_session
from PIL import Image
import numpy as np
from scipy import ndimage
AQUI = os.path.dirname(os.path.abspath(__file__))
ses = new_session("isnet-general-use") if "--isnet" in sys.argv else None
for n in [a for a in sys.argv[1:] if not a.startswith("--")]:
    im = Image.open(os.path.join(AQUI, "fotos", n + ".jpg")).convert("RGB")
    if im.width < 1200:
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    out = remove(im, session=ses) if ses else remove(im)
    a = np.array(out)[:, :, 3]
    lab, k = ndimage.label(a > 40)
    s = ndimage.sum(np.ones_like(a), lab, range(1, k + 1))
    keep = np.isin(lab, [i + 1 for i, v in enumerate(np.atleast_1d(s)) if v > s.max() * 0.03])
    out.putalpha(Image.fromarray(np.where(keep, a, 0).astype("uint8")))
    out = out.crop(out.getbbox())
    out.save(os.path.join(AQUI, "recortes", n + ".png"))
    print(n, out.size)
