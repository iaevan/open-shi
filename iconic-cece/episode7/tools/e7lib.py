"""Shared drawing helpers for the Episode Seven engines.  Frames are float32 BGR in 0..1 (OpenCV order); colours are given as RGB 0..255 tuples and converted with bgr01().
Text, easing, noise, paper, soft shapes, blending.  No video, no I/O except fonts."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from e7common import FONTS, W, H, INK, CREAM, GOLD, PLUM, MAG

# ------------------------------------------------------------------------------------------------ colour
def bgr01(c): return np.array([c[2], c[1], c[0]], np.float32) / 255
def hexrgb(h): h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
def lerp(a, b, t): return a + (b - a) * t
def mix(c0, c1, t): return tuple(lerp(np.float32(x), np.float32(y), t) for x, y in zip(c0, c1))

# ------------------------------------------------------------------------------------------------ easing (scalars)
def clamp(x, a=0.0, b=1.0): return min(b, max(a, x))
def ramp(t, a, b): return 1.0 if b <= a and t >= a else 0.0 if b <= a else clamp((t - a) / (b - a))
def sstep(x): x = clamp(x); return x * x * (3 - 2 * x)
def sm5(x): x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def eio(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, s=1.70158): x = clamp(x); c = s + 1; return 1 + c * (x - 1) ** 3 + s * (x - 1) ** 2        # overshoots, settles at 1
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ss_np(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

# ------------------------------------------------------------------------------------------------ fonts and text
_F = {}
def font(name, size):
    """name = file stem in $ICONIC_WORK/fonts; 'Cinzel_Variable:600' sets a variable font's weight axis"""
    key = (name, int(round(size)))
    if key not in _F:
        stem, _, axis = name.partition(":"); f = ImageFont.truetype(f"{FONTS}/{stem}.ttf", int(round(size)))
        if axis: f.set_variation_by_axes([float(axis)])
        _F[key] = f
    return _F[key]

_T = {}
def text_mask(s, fname, size, track=0.0, pad=8, S=2):
    """float32 alpha (h, w) of one line of text, drawn at S x and reduced; also (ascent, width).  track in em."""
    key = (s, fname, size, track, pad)
    if key in _T: return _T[key]
    f = font(fname, size * S); asc, desc = f.getmetrics(); sp = track * size * S
    wd = int(sum(f.getlength(c) for c in s) + sp * (len(s) - 1)) if track else int(f.getlength(s))
    im = Image.new("L", (wd + 2 * pad * S, asc + desc + 2 * pad * S), 0); d = ImageDraw.Draw(im); x = pad * S
    if track:
        for c in s: d.text((x, pad * S), c, font=f, fill=255); x += f.getlength(c) + sp
    else: d.text((x, pad * S), s, font=f, fill=255)
    a = np.asarray(im.resize((im.width // S, im.height // S), Image.LANCZOS)).astype(np.float32) / 255
    _T[key] = (a, asc / S + pad, wd / S); return _T[key]

def blend(frame, x0, y0, A, col, alpha=1.0):
    """composite colour col (BGR01 3-vector or HxWx3 image) through alpha A (h, w) at integer (x0, y0); clipped to the frame"""
    h, w = A.shape[:2]; fh, fw = frame.shape[:2]
    x1, y1 = max(0, x0), max(0, y0); x2, y2 = min(fw, x0 + w), min(fh, y0 + h)
    if x2 <= x1 or y2 <= y1: return
    a = (A[y1 - y0:y2 - y0, x1 - x0:x2 - x0] * alpha)[..., None]; sub = frame[y1:y2, x1:x2]
    c = col if np.ndim(col) == 1 else col[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    sub[:] = sub * (1 - a) + c * a

def put_text(frame, s, fname, size, x, y_base, color, alpha=1.0, track=0.0, anchor="l", dy=0.0, dx=0.0, clip=None, mult=False):
    """text with its baseline at y_base; anchor l/c/r on x; clip=(y0, y1, fade) hides what is outside a band; color is an RGB tuple or a BGR01 vector"""
    a, asc, wd = text_mask(s, fname, size, track)
    xx = x - wd / 2 - 8 if anchor == "c" else x - 8 if anchor == "l" else x - wd - 8
    yy = y_base - asc + dy; xx += dx; ix, iy = int(math.floor(xx)), int(math.floor(yy)); fy = yy - iy; fx = xx - ix
    if fy > .01 or fx > .01:
        a = cv2.warpAffine(a, np.float32([[1, 0, fx], [0, 1, fy]]), (a.shape[1] + 1, a.shape[0] + 1))
    if clip is not None:
        ys = np.arange(a.shape[0], dtype=np.float32) + iy; y0, y1, fd = clip; m = np.clip((ys - y0) + 1, 0, 1) * np.clip((y1 - ys) / fd, 0, 1); a = a * m[:, None]
    col = color.astype(np.float32) if isinstance(color, np.ndarray) else bgr01(color)             # an ndarray is already BGR01; a tuple is RGB 0..255
    if mult:                                                                           # multiply ink onto the page (overprint)
        h, w = a.shape; x1, y1 = max(0, ix), max(0, iy); x2, y2 = min(frame.shape[1], ix + w), min(frame.shape[0], iy + h)
        if x2 > x1 and y2 > y1:
            A = (a[y1 - iy:y2 - iy, x1 - ix:x2 - ix] * alpha)[..., None]; sub = frame[y1:y2, x1:x2]; sub[:] = sub * (1 - A) + sub * col * A
    else: blend(frame, ix, iy, a, col, alpha)
    return wd

def text_width(s, fname, size, track=0.0): return text_mask(s, fname, size, track)[2]

def text_image(s, fname, size, track=0.0, pad=8):
    """alpha mask (float32) of text, tight, for use as a stamp/sprite; returns (alpha, asc, width)"""
    return text_mask(s, fname, size, track, pad)

# ------------------------------------------------------------------------------------------------ noise and paper
_N = {}
def fbm(h, w, seed, scales=((8, 1.0), (24, .5), (64, .25)), octave_base=None):
    """smooth value noise in 0..1, sum of upsampled random grids; deterministic by seed"""
    key = (h, w, seed, scales)
    if key in _N: return _N[key]
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); tot = 0
    for cells, amp in scales:
        g = rng.random((max(2, h // cells + 2), max(2, w // cells + 2))).astype(np.float32)
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp; tot += amp
    out = np.clip(out / tot, 0, 1); _N[key] = out; return out

def vignette(h, w, k=.3, p=1.8, cy=.5):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * cy) / (h / 2)) ** 2)
    return (1 - k * np.clip(r - .35, 0, 1.3) ** p)[..., None].astype(np.float32)

def paper(h, w, base, seed=3, mottle=.05, fibre=.03, laid=0.0):
    """a paper sheet (BGR01): base colour (RGB tuple) with low-frequency mottle, fibre grain and optional laid lines"""
    b = bgr01(base); m = fbm(h, w, seed, ((40, 1.0), (140, .8), (7, .35))) - .5
    rng = np.random.default_rng(seed + 1); fib = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), .7)
    img = b[None, None, :] * (1 + mottle * 2 * m[..., None]) + fibre * fib[..., None] * np.array([1, 1, 1], np.float32) * .6
    if laid:
        ys = np.arange(h, dtype=np.float32)[:, None]; img = img * (1 - laid * (.5 + .5 * np.sin(ys * 2 * np.pi / 6.5))[..., None] * (.6 + .4 * m[..., None] * 2))
    return np.clip(img, 0, 1).astype(np.float32)

# ------------------------------------------------------------------------------------------------ shapes
def aa_poly(shape, pts, S=1, value=1.0, mask=None, rot=None):
    """antialiased polygon mask (float32 0..1); pts in pixels (N,2); drawn with 3 fractional bits for sub-pixel placement"""
    h, w = shape[:2]; m = np.zeros((h, w), np.uint8) if mask is None else mask
    p = np.round(np.asarray(pts, np.float64) * 8).astype(np.int32)
    cv2.fillPoly(m, [p], int(255 * value), lineType=cv2.LINE_AA, shift=3); return m

def poly_mask(h, w, pts, ss=2):
    big = np.zeros((h * ss, w * ss), np.uint8); cv2.fillPoly(big, [np.round(np.asarray(pts, np.float64) * ss * 8).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=3)
    return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def ellipse_mask(h, w, cx, cy, rx, ry, rot=0.0, ss=2):
    big = np.zeros((h * ss, w * ss), np.uint8)
    cv2.ellipse(big, (int(round(cx * ss * 8)), int(round(cy * ss * 8))), (int(round(rx * ss * 8)), int(round(ry * ss * 8))), rot, 0, 360, 255, -1, cv2.LINE_AA, 3)
    return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def rrect_mask(h, w, x0, y0, x1, y1, r, ss=2):
    big = np.zeros((h * ss, w * ss), np.uint8); X0, Y0, X1, Y1, R = [int(round(v * ss)) for v in (x0, y0, x1, y1, r)]
    cv2.rectangle(big, (X0 + R, Y0), (X1 - R, Y1), 255, -1); cv2.rectangle(big, (X0, Y0 + R), (X1, Y1 - R), 255, -1)
    for cx, cy in ((X0 + R, Y0 + R), (X1 - R, Y0 + R), (X0 + R, Y1 - R), (X1 - R, Y1 - R)): cv2.circle(big, (cx, cy), R, 255, -1, cv2.LINE_AA)
    return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def line_mask(h, w, p0, p1, th, ss=2, cap=True):
    big = np.zeros((h * ss, w * ss), np.uint8)
    cv2.line(big, (int(round(p0[0] * ss * 8)), int(round(p0[1] * ss * 8))), (int(round(p1[0] * ss * 8)), int(round(p1[1] * ss * 8))), 255, max(1, int(round(th * ss))), cv2.LINE_AA, 3)
    return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def fill(frame, mask, color, alpha=1.0):
    """composite a flat colour through a full-frame mask"""
    a = (mask * alpha)[..., None]; frame[:] = frame * (1 - a) + bgr01(color) * a

def mult_fill(frame, mask, color, alpha=1.0):
    a = (mask * alpha)[..., None]; frame[:] = frame * (1 - a) + frame * bgr01(color) * a

def to8(f): return np.clip(f * 255 + .5, 0, 255).astype(np.uint8)
def from8(u): return u.astype(np.float32) / 255

def load_img(path, flags=cv2.IMREAD_COLOR):
    im = cv2.imread(path, flags)
    if im is None: raise FileNotFoundError(path)
    return im

def fit_cover(img, w, h, fx=.5, fy=.5):
    """resize an image (float or uint8) to cover w x h, cropping about the focus point (fx, fy)"""
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih); nw, nh = int(math.ceil(iw * s)), int(math.ceil(ih * s))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x0 = int(round((nw - w) * fx)); y0 = int(round((nh - h) * fy)); return r[y0:y0 + h, x0:x0 + w]

def warp_view(src, cx, cy, zoom, out_w=W, out_h=H, rot=0.0, border=cv2.BORDER_REFLECT, interp=cv2.INTER_LINEAR):
    """view of a larger image: centre (cx, cy) in source pixels, zoom = output pixels per source pixel"""
    c, s = math.cos(rot) * zoom, math.sin(rot) * zoom
    M = np.float32([[c, -s, out_w / 2 - (c * cx - s * cy)], [s, c, out_h / 2 - (s * cx + c * cy)]])
    return cv2.warpAffine(src, M, (out_w, out_h), flags=interp, borderMode=border)

def grain(h, w, seed, amt=.025):
    rng = np.random.default_rng(seed); return rng.normal(0, amt, (h, w, 1)).astype(np.float32)
