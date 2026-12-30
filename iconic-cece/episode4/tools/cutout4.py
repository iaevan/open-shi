"""cutout4.py: cut B. Smith out of the supplied studio photo (light grey seamless background) with colour-line matting, no model download, no generated pixels.
  1. the background is modelled per pixel (a smooth surface fitted to the pixels far from her),  2. confident foreground / background from the colour distance to that surface,
  3. in the unknown band: alpha = projection of (pixel - background) on (nearest confident foreground colour - background)  (dark locs and orange wool are far from light grey, so this holds),
  4. only the connected subject is kept, the table at the bottom is cropped by the caller.     usage: python3 cutout4.py <photo> <out.png>"""
import sys
import cv2, numpy as np
from scipy import ndimage as ndi
def cutout(path):
    im = cv2.imread(path, cv2.IMREAD_COLOR) if not path.endswith(".webp") else cv2.cvtColor(np.array(__import__("PIL.Image", fromlist=["Image"]).open(path).convert("RGB")), cv2.COLOR_RGB2BGR)
    I = im.astype(np.float32); h, w = I.shape[:2]
    # 1. background surface: quadratic fit on the top strip + side strips (confidently not her)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); m0 = np.zeros((h, w), bool); m0[:int(h * .06), :] = True; m0[:int(h * .30), :int(w * .12)] = True; m0[:int(h * .30), int(w * .88):] = True
    A = np.stack([np.ones_like(xx), xx / w, yy / h, (xx / w) ** 2, (yy / h) ** 2, xx * yy / (w * h)], -1)[m0]; B = np.zeros_like(I)
    for c in range(3): coef = np.linalg.lstsq(A, I[..., c][m0], rcond=None)[0]; B[..., c] = np.stack([np.ones_like(xx), xx / w, yy / h, (xx / w) ** 2, (yy / h) ** 2, xx * yy / (w * h)], -1) @ coef
    d = np.sqrt(((I - B) ** 2).sum(-1))
    # 2. confident regions
    fg = d > 70; bg = d < 14
    fg = ndi.binary_opening(fg, iterations=2); lab, n = ndi.label(fg); sizes = ndi.sum(fg, lab, range(1, n + 1)); fg = lab == (1 + int(np.argmax(sizes)))
    fg = ndi.binary_fill_holes(fg)
    # 3. colour-line alpha in the band between
    _, idx = ndi.distance_transform_edt(~fg, return_indices=True); F = I[idx[0], idx[1]]
    num = ((I - B) * (F - B)).sum(-1); den = ((F - B) ** 2).sum(-1) + 1e-6; alpha = np.clip(num / den, 0, 1)
    band = ndi.binary_dilation(fg, iterations=6) & ~ndi.binary_erosion(fg, iterations=3)
    a = np.where(fg & ~band, 1.0, np.where(band, alpha, 0.0)).astype(np.float32)
    a = np.where(bg & ~fg, 0.0, a); a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = np.clip((a - 0.18) / 0.72, 0, 1); a = cv2.GaussianBlur(a, (0, 0), 0.9)
    # 4. foreground colour: replace the edge band's colour with the nearest confident foreground colour (no grey fringe)
    core = ndi.binary_erosion(fg, iterations=4); _, i2 = ndi.distance_transform_edt(~core, return_indices=True); Fc = I[i2[0], i2[1]]
    edge = ndi.binary_dilation(a > 0.02, iterations=2) & ~ndi.binary_erosion(a > 0.98, iterations=4); out = I.copy(); out[edge] = Fc[edge]
    rgba = np.dstack([out, a * 255]).clip(0, 255).astype(np.uint8); return rgba
if __name__ == "__main__":
    r = cutout(sys.argv[1]); cv2.imwrite(sys.argv[2], r); print("wrote", sys.argv[2], r.shape)
