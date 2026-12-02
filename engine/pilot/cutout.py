"""White-background removal for sticker sprites: flood-fill near-white from the border, keep main components, soft edge, crop."""
import os, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
P = os.path.dirname(os.path.abspath(__file__)); SRC = f"{P}/gen/chars"; DST = f"{P}/sprites"; os.makedirs(DST, exist_ok=True)
for f in sorted(glob.glob(f"{SRC}/*.jpg")):
    im = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    # whiteness: distance from pure white
    d = np.sqrt(((255 - im) ** 2).sum(-1))
    bgcand = d < 38
    lab, n = nd.label(bgcand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    # keep largest component(s) only (removes stray quote marks etc.)
    fl, fn = nd.label(fg)
    if fn > 1:
        sizes = nd.sum(fg, fl, range(1, fn + 1)); big = sizes.max()
        keep = [i + 1 for i, s in enumerate(sizes) if s > 0.08 * big]
        fg = np.isin(fl, keep)
    fg = nd.binary_fill_holes(fg)
    fg = nd.binary_erosion(fg, iterations=1)
    alpha = nd.gaussian_filter(fg.astype(np.float32), 0.9)
    # crop
    ys, xs = np.where(alpha > 0.05); pad = 6
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(alpha.shape[0], ys.max() + pad), max(0, xs.min() - pad), min(alpha.shape[1], xs.max() + pad)
    rgba = np.dstack([im, alpha * 255]).astype(np.uint8)[y0:y1, x0:x1]
    name = os.path.basename(f)[:-4]
    Image.fromarray(rgba, "RGBA").save(f"{DST}/{name}.png")
    print(name, rgba.shape[1], rgba.shape[0])
