"""Woodcut engine for Episode Seven, Chapter 2 ("Finding a Place to Speak"): seven plates, each a self-contained block print.
Method (lemo-opuscar "woodcut" grammar, written from scratch here): a tone image is drawn for each plate; carve() turns tone into a white-line cut (parallel, radial or isophote lines whose width follows the tone, tapering gouges, rough edges, solid black where the block is left uncarved),
the print is pulled on laid paper with ink starvation, a second impression in gold is registered a few pixels off, and the plate arrives by a rolled print pass on twos (12 fps) with a hard cut between plates = a new impression.
The real face is never redrawn: plate 7 re-cuts the supplied photograph, then the sheet peels back to the unaltered print."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, FPS, PH, GOLD, CREAM, PLUM, INK, PLUM_DK
from e7lib import *

PW, PHT = int(W * 1.2), int(H * 1.2)
INKC = bgr01((24, 14, 20)); GOLDC = bgr01((222, 176, 82))

def smooth_edge(x, e): return np.clip(x / (2 * e) + .5, 0, 1)

def carve(tone, pitch=10.0, angle=0.0, mode="lines", c=None, seed=1, warp=1.2, solid=.16, white=.9, taper=.55, gamma=1.0, iso=0.0, iso_k=7.0, outline=0.0, outline_th=.07):
    """tone 0..1 (1 = paper).  Returns ink coverage 0..1.  Lines are white cuts in black; their width follows tone."""
    h, w = tone.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nl = fbm(h, w, seed, ((110, 1.0), (34, .45))); nh = fbm(h, w, seed + 1, ((14, 1.0), (4, .5)))
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    if mode == "radial": cx, cy = c if c else (w / 2, h / 2); u = np.hypot(xx - cx, yy - cy) / pitch
    else: u = (xx * ca + yy * sa) / pitch
    if iso > 0:
        tb = cv2.GaussianBlur(tone, (0, 0), 7); u = u * (1 - iso) + tb * iso_k * (1 if mode != "radial" else 1) + (xx * ca + yy * sa) / pitch * 0
    u = u + warp * (nl - .5) * 2.2
    cdist = np.abs(u - np.floor(u) - .5) * 2                                        # 0 at the middle of a cut, 1 at the middle of a ridge
    wd = np.clip((tone - solid) / max(white - solid, 1e-3), 0, 1) ** gamma
    wd = wd * (1 + taper * (nh - .5) * 2) * (1 - .22 * (nl - .5))
    wd = np.where(tone >= white + .02, 1.2, wd); e = 1.4 / pitch * 2
    ink = np.clip((cdist - wd) / e + .5, 0, 1)
    if outline > 0:                                                               # the bold keyline of the cut: where the drawn tone changes
        t1 = cv2.GaussianBlur(tone, (0, 0), 1.6); gx = cv2.Sobel(t1, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(t1, cv2.CV_32F, 0, 1, ksize=3)
        g = np.hypot(gx, gy); k = np.clip((g - outline_th) / .12, 0, 1); k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(1 + outline) | 1,) * 2))
        ink = np.maximum(ink, k * (.85 + .15 * nh))
    # rough the edge a little, like a knife that wanders
    dx = (fbm(h, w, seed + 2, ((12, 1.0), (4, .6))) - .5) * 2.4; dy = (fbm(h, w, seed + 3, ((12, 1.0), (4, .6))) - .5) * 2.4
    return cv2.remap(ink.astype(np.float32), (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

_paper = {}
def laid_paper(h, w, seed=3, tone=(244, 236, 216)):
    k = (h, w, seed, tone)
    if k not in _paper: _paper[k] = paper(h, w, tone, seed=seed, mottle=.05, fibre=.035, laid=.05)
    return _paper[k]

def pull(ink, pap, gold=None, seed=1, reg=(4, 3), ink_col=INKC, gold_col=GOLDC, starve=.5):
    """one or two impressions on paper: gold first (offset by the misregistration), then black"""
    h, w = ink.shape; img = pap.copy()
    sp = fbm(h, w, seed + 11, ((3, 1.0), (9, .5), (40, .35)))
    if gold is not None:
        gm = np.roll(np.roll(gold, reg[1], 0), reg[0], 1) * np.clip(1 - starve * np.clip((sp - .70) * 5, 0, 1), 0, 1)
        gm = gm * (.9 + .1 * fbm(h, w, seed + 5, ((30, 1.0),))); a = (gm * .93)[..., None]; img = img * (1 - a) + (gold_col * (.92 + .1 * (sp[..., None] - .5))) * a
    a = ink * np.clip(1 - starve * np.clip((sp - .74) * 6, 0, 1), 0, 1) * (.94 + .06 * fbm(h, w, seed + 13, ((20, 1.0),)))
    img = img * (1 - a[..., None]) + ink_col * a[..., None]
    return img.astype(np.float32)

# ------------------------------------------------------------------------------------------------ drawing helpers (tone images: 1 = white)
def T_(h=PHT, w=PW, v=1.0): return np.full((h, w), v, np.float32)
def poly(t, pts, v): cv2.fillPoly(t, [np.round(np.asarray(pts, np.float32) * 8).astype(np.int32)], float(v), cv2.LINE_AA, 3)
def ell(t, cx, cy, rx, ry, v, ang=0): cv2.ellipse(t, (int(cx * 8), int(cy * 8)), (int(rx * 8), int(ry * 8)), ang, 0, 360, float(v), -1, cv2.LINE_AA, 3)
def rect(t, x0, y0, x1, y1, v): cv2.rectangle(t, (int(x0), int(y0)), (int(x1), int(y1)), float(v), -1, cv2.LINE_AA)
def lin(t, p0, p1, th, v): cv2.line(t, (int(p0[0] * 8), int(p0[1] * 8)), (int(p1[0] * 8), int(p1[1] * 8)), float(v), int(th), cv2.LINE_AA, 3)

def text_tone(t, s, fname, size, cx, base_y, v, track=0.0):
    a, asc, wd = text_mask(s, fname, size, track, pad=4)
    x0 = int(cx - wd / 2 - 4); y0 = int(base_y - asc); h_, w_ = a.shape; X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(t.shape[1], x0 + w_), min(t.shape[0], y0 + h_)
    sub = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; t[Y0:Y1, X0:X1] = t[Y0:Y1, X0:X1] * (1 - sub) + v * sub

def p_skyline(seed=4):
    rng = np.random.default_rng(seed); t = T_(v=.5); h, w = t.shape
    sky = np.linspace(.22, .82, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32); t[:] = sky
    ell(t, 1620, 300, 120, 120, 1.0); ell(t, 1665, 280, 108, 108, .30)               # a thin moon
    base = h - 150; x = -20; bld = []
    while x < w:
        bw = int(rng.integers(90, 210)); bh = int(rng.integers(260, 720)) if rng.random() < .7 else int(rng.integers(160, 320)); bld.append((x, bw, bh)); x += bw + int(rng.integers(0, 12))
    lit = None
    for k, (x, bw, bh) in enumerate(bld):
        rect(t, x, base - bh, x + bw, base, .06)
        if k % 5 == 2: poly(t, [(x + bw * .5, base - bh - 90), (x + bw * .35, base - bh), (x + bw * .65, base - bh)], .06)          # a spire
        cols = max(2, bw // 34); rows = max(3, bh // 52)
        for r in range(rows):
            for c in range(cols):
                if rng.random() < .30:
                    wx = x + 16 + c * (bw - 32) / cols; wy = base - bh + 26 + r * 52; rect(t, wx, wy, wx + 12, wy + 20, 1.0)
        if k == len(bld) // 2 + 1: lit = (x + bw * .3, base - bh * .55, 34, 54)
    rect(t, 0, base, w, h, .12)
    for i in range(0, w, 160): lin(t, (i, base + 60), (i + 80, base + 60), 6, .9)                    # road dashes
    gold = np.zeros_like(t)
    if lit: x, y, ww, hh = lit; rect(t, x, y, x + ww, y + hh, 1.0); rect(gold, x - 22, y - 22, x + ww + 22, y + hh + 22, 1.0); lin(t, (x - 22, y - 22), (x - 22, y + hh + 22), 5, .06); lin(t, (x + ww + 22, y - 22), (x + ww + 22, y + hh + 22), 5, .06)
    gx = cv2.GaussianBlur(gold, (0, 0), 1.0)
    return t, gx, dict(lit=(lit[0] + lit[2] / 2, lit[1] + lit[3] / 2))

def p_notebook(seed=6):
    t = T_(v=.42); h, w = t.shape; rng = np.random.default_rng(seed)
    # desk (wood grain through carve) and a notebook, slightly rotated
    page = np.array([[560, 230], [1700, 190], [1760, 1010], [620, 1060]], np.float32); poly(t, page + np.array([14, 18], np.float32), .08); poly(t, page, .98)
    for k in range(10):                                                              # ruled lines
        y = 330 + k * 66; lin(t, (610 + k * 4, y), (1710 + k * 4, y - 8), 4, .55)
    for k in range(6):                                                              # handwriting: loops and strokes (no words)
        y = 330 + k * 132; x = 650; pts = []
        while x < 1560:
            L = int(rng.integers(22, 70)); a = rng.uniform(-.2, .2)
            pts.append((x, y + 40 * math.sin(x * .05) * 0 + rng.uniform(-8, 8))); x += L + 8
            if rng.random() < .22: x += 38
        for i in range(len(pts) - 1):
            (xa, ya), (xb, yb) = pts[i], pts[i + 1]; cv2.ellipse(t, (int((xa + xb) / 2 * 8), int(ya * 8)), (int((xb - xa) / 2 * 8), int(24 * 8)), 0, 180, 360 if i % 2 else 540, .05, 4, cv2.LINE_AA, 3) if False else lin(t, (xa, ya + 10), (xb, ya - 16 + 26 * (i % 2)), 5, .06)
    lin(t, (620, 190), (640, 1060), 14, .12)                                          # binding
    # the pen across the page, gold nib
    pen = np.array([[1020, 860], [1660, 330], [1700, 360], [1090, 930]], np.float32); poly(t, pen + np.array([18, 22], np.float32), .08); poly(t, pen, .12)
    poly(t, [(1010, 850), (1090, 930), (1000, 985)], .35); gold = np.zeros_like(t); poly(gold, [(1010, 850), (1090, 930), (1000, 985)], 1.0)
    lin(t, (1100, 905), (1650, 400), 6, .85)                                          # highlight on the barrel
    return t, gold, dict(focus=(1010, 900))

def p_stage(seed=8):
    t = T_(v=.05); h, w = t.shape; gold = np.zeros_like(t); cx = w // 2 + 40
    cone = [(cx - 70, -20), (cx + 70, -20), (cx + 560, h - 150), (cx - 560, h - 150)]; poly(t, cone, .78); poly(gold, cone, .9)
    ell(t, cx, h - 150, 560, 96, .88); ell(gold, cx, h - 150, 560, 96, 1.0)
    # stool and mic stand, black in the light
    ell(t, cx - 140, h - 520, 140, 36, .04); lin(t, (cx - 220, h - 500), (cx - 270, h - 190), 18, .04); lin(t, (cx - 140, h - 490), (cx - 140, h - 170), 18, .04); lin(t, (cx - 60, h - 500), (cx - 10, h - 190), 18, .04)
    lin(t, (cx - 270, h - 300), (cx - 20, h - 300), 10, .04); ell(t, cx + 150, h - 170, 120, 26, .04)
    lin(t, (cx + 150, h - 170), (cx + 150, h - 640), 14, .04); lin(t, (cx + 150, h - 640), (cx + 90, h - 740), 12, .04); ell(t, cx + 82, h - 770, 38, 54, .04, 35); ell(t, cx + 82, h - 770, 28, 44, .45, 35)
    return t, gold, dict()

def p_mic(seed=9):
    t = T_(v=.10); h, w = t.shape; gold = np.zeros_like(t); cx, cy = w // 2 - 160, h // 2 - 150
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); R = 330
    r = np.hypot(xx - cx, yy - cy); sph = np.clip(1 - (r / R) ** 2, 0, 1)
    nx_, ny_ = (xx - cx) / R, (yy - cy) / R; light = np.clip(-.55 * nx_ - .6 * ny_ + .55 * np.sqrt(sph), 0, 1)
    tone = .10 + .85 * light ** 1.2; m = (r < R).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8); t[:] = t * (1 - m) + tone * m
    mesh = ((np.abs(((xx + yy) / 38) % 1 - .5) < .12) | (np.abs(((xx - yy) / 38) % 1 - .5) < .12)).astype(np.float32); t[:] = t - .42 * mesh * m * (t > .05)
    ring = np.exp(-((r - R) / 7) ** 2); t[:] = np.maximum(t, 0) * (1 - ring) + .06 * ring; t[:] = np.where(np.abs(r - (R + 30)) < 12, .88, t)
    poly(t, [(cx - 190, cy + R * .80), (cx + 190, cy + R * .80), (cx + 120, cy + R * 1.06), (cx - 120, cy + R * 1.06)], .30); poly(t, [(cx - 120, cy + R * 1.06), (cx + 120, cy + R * 1.06), (cx + 92, h + 40), (cx - 92, h + 40)], .16)
    poly(t, [(cx - 176, cy + R * .86), (cx - 100, cy + R * .86), (cx - 80, h + 40), (cx - 120, h + 40)], .55); lin(t, (cx - 190, cy + R * .80), (cx + 190, cy + R * .80), 8, .9); lin(t, (cx - 118, cy + R * 1.06), (cx + 118, cy + R * 1.06), 8, .9)
    g = ((r > R - 70) & (r < R) & (nx_ < -.1) & (ny_ < .0)).astype(np.float32); gold[:] = cv2.GaussianBlur(g, (0, 0), 1.2)
    return t, gold, dict(c=(cx, cy), R=R)

def p_room(seed=12):
    rng = np.random.default_rng(seed); t = T_(v=.92); h, w = t.shape; gold = np.zeros_like(t)
    # light from the stage at the top: radial rays in the paper
    rows = 6; ys = np.linspace(330, h + 80, rows)
    for r, y in enumerate(ys):
        s = .55 + r * .30; n = int(14 - r * 1.2) + 6; x0 = w / 2 - (n / 2) * 190 * s
        for c in range(n + 1):
            x = x0 + c * 190 * s + (60 * s if r % 2 else 0) + rng.uniform(-10, 10); hy = y + rng.uniform(-10, 10); sw = 74 * s; hr = 40 * s
            poly(t, [(x - sw, hy + 260 * s), (x - sw, hy + 90 * s), (x - sw * .6, hy + 40 * s), (x, hy + 24 * s), (x + sw * .6, hy + 40 * s), (x + sw, hy + 90 * s), (x + sw, hy + 260 * s)], .07)
            ell(t, x, hy - 14 * s, hr * .9, hr * 1.15, .07)
            if rng.random() < .2: ell(t, x + hr * .5, hy - 14 * s - hr * 1.05, hr * .45, hr * .4, .07)
            lin(t, (x - hr * .5, hy - 36 * s), (x - hr * .2, hy - 6 * s), max(2, int(3 * s)), .55)           # a carved highlight along each head
    gold[:] = (np.clip(1 - np.linspace(0, 1, h)[:, None] * 1.0, 0, 1) * np.ones((1, w), np.float32))
    return t, gold, dict()

def p_name(seed=2):
    t = T_(v=1.0); h, w = t.shape; cx = w // 2
    rect(t, 70, 70, w - 70, h - 70, .0); rect(t, 100, 100, w - 100, h - 100, 1.0)
    for k in range(5): lin(t, (140, 150 + k * 12), (w - 140, 150 + k * 12), 3, .0)
    tt = T_(v=1.0); text_tone(tt, "MS. PAT", "AlfaSlabOne_Regular", 470, cx, h // 2 + 180, 0.0)
    mk = (tt < .5).astype(np.float32); inner = np.where(mk > 0, .21, 1.0).astype(np.float32); t[:] = np.minimum(t, np.where(mk > 0, inner, t))
    gold = T_(v=0.0)
    for k in range(4): lin(gold, (160, h // 2 + 250 + k * 14), (w - 160, h // 2 + 250 + k * 14), 4, 1.0)
    return t, gold, dict(mask=mk)

def p_photo(photo_id="H05", seed=14):
    """the supplied photograph, re-cut: a head-and-shoulders crop of the original, tone lifted so the face carries the light"""
    im = cv2.imread(f"{PH}/{photo_id}.jpg"); ih, iw = im.shape[:2]
    pw, ph = 880, 1190; fx, top, cw = FACE.get(photo_id, (.55, .03, .64)); crop_w = int(iw * cw); crop_h = int(crop_w * ph / pw)
    x0 = int(np.clip(fx * iw - crop_w / 2, 0, iw - crop_w)); y0 = int(top * ih); crop = im[y0:y0 + crop_h, x0:x0 + crop_w]; crop = cv2.resize(crop, (pw, ph), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    cl = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(5, 7)); g8 = cl.apply((g * 255).astype(np.uint8)).astype(np.float32) / 255
    tone = np.clip((g8 - .05) / .80, 0, 1) ** .62
    return tone, crop
FACE = {"H05": (.55, .03, .44), "H01": (.52, .02, .50), "H10": (.50, .07, .52), "H03": (.55, .01, .46), "H14": (.50, .02, .80)}

class Plate:
    """one block print: static colour print on paper, a blank sheet, a reveal field, a camera path"""
    def __init__(self, kind, **kw):
        self.kind = kind; self.kw = kw; pap = laid_paper(PHT, PW, seed=3); self.paper = pap
        if kind == "skyline": tone, gold, info = p_skyline(); ink = carve(tone, pitch=11, angle=0, seed=4, warp=1.4, solid=.14, white=.9, outline=3, outline_th=.18)
        elif kind == "notebook": tone, gold, info = p_notebook(); ink = carve(tone, pitch=12, angle=-8, seed=6, warp=1.0, solid=.12, white=.9, outline=3, outline_th=.16)
        elif kind == "stage": tone, gold, info = p_stage(); ink = carve(tone, pitch=11, angle=90, mode="radial", c=(PW // 2 + 40, -40), seed=8, warp=.8, solid=.1, white=.92, outline=2, outline_th=.22)
        elif kind == "mic": tone, gold, info = p_mic(); ink = carve(tone, pitch=9, mode="radial", c=info["c"], seed=9, warp=.9, solid=.12, white=.92, outline=3, outline_th=.18, iso=.55, iso_k=9)
        elif kind == "room": tone, gold, info = p_room(); ink = carve(tone, pitch=12, angle=0, mode="radial", c=(PW // 2, -200), seed=12, warp=1.0, solid=.1, white=.86, outline=2, outline_th=.2)
        elif kind == "name": tone, gold, info = p_name(); ink = carve(tone, pitch=13, angle=78, seed=2, warp=1.4, solid=.1, white=.97, outline=0)
        elif kind == "photo":
            tone, crop = p_photo(kw.get("photo", "H05")); self.crop = crop; hh, ww = tone.shape; big = np.ones((PHT, PW), np.float32); ox, oy = (PW - ww) // 2, (PHT - hh) // 2
            ink_small = carve(tone, pitch=6.6, angle=38, seed=14, warp=1.3, solid=.12, white=.95, outline=2.2, outline_th=.10, iso=.18, iso_k=6, taper=.6)
            ink = np.zeros((PHT, PW), np.float32); ink[oy:oy + hh, ox:ox + ww] = ink_small; self.rect = (ox, oy, ww, hh)
            gold = np.zeros((PHT, PW), np.float32)
            # the paper plate mark: the sheet is wider than the cut
        self.info = info if kind != "photo" else dict(rect=self.rect)
        self.ink = ink.astype(np.float32); self.gold = gold.astype(np.float32); self.print = pull(self.ink, pap, self.gold, seed=hash(kind) % 997)
        # the reveal field: a print pass rolling in from the left with a ragged edge
        rng = np.random.default_rng(5); xs = np.linspace(0, 1, PW, dtype=np.float32)[None, :]; ys = np.linspace(0, 1, PHT, dtype=np.float32)[:, None]
        self.order = (xs * .82 + ys * .10 + .22 * fbm(PHT, PW, 21, ((50, 1.0), (14, .5)))).astype(np.float32)

    def reveal(self, p):
        p = p * 1.28 - .08; k = np.clip((p - self.order) / .045, 0, 1); return k[..., None]

    def frame(self, t, dur, cam=None, p_reveal=None, gold_on=1.0):
        """t seconds into the shot; cam = (cx, cy, zoom) in plate pixels"""
        pr = ramp(t, .15, 1.9) if p_reveal is None else p_reveal; pr = math.floor(pr * 12 * 1.9) / (12 * 1.9) if pr < 1 else 1.0
        cx, cy, z = cam or (PW / 2, PHT / 2, .84)
        img = self.paper * (1 - self.reveal(pr)) + self.print * self.reveal(pr)
        v = warp_view(img, cx, cy, z, border=cv2.BORDER_REFLECT)
        return v

# ------------------------------------------------------------------------------------------------ the name block (flip) and the peel
def block_front(h=H, w=W):
    """the wooden block, face up, with the mirrored letters inked"""
    tone, gold, info = p_name(); mk = info["mask"]; mk = np.ascontiguousarray(mk[:, ::-1])
    gr = fbm(PHT, PW, 42, ((200, 1.0), (30, .4)))
    base = np.dstack([.50 + .10 * gr, .66 + .12 * gr, .84 + .10 * gr]).astype(np.float32) * (.88 + .24 * cv2.resize(fbm(PHT // 30, PW, 44, ((60, 1.0), (12, .5))), (PW, PHT)))[..., None]
    inkm = cv2.GaussianBlur(mk, (0, 0), 1.0)
    img = base * (1 - inkm[..., None] * .96) + INKC * inkm[..., None] * .96
    # carved lines inside the raised letters: pale gouge lines
    yy, xx = np.mgrid[0:PHT, 0:PW].astype(np.float32); cut = (np.abs(((xx * .2 + yy) / 14) % 1 - .5) < .09 + .05 * np.sin(xx * .01)).astype(np.float32) * inkm
    return img * (1 - cut[..., None] * .8) + base * cut[..., None] * .8

def flip(front, back, th, w=W, h=H):
    """a card turned about its vertical axis: front until 90 degrees, then the back (already un-mirrored)"""
    c = math.cos(th); face = front if th < math.pi / 2 else back; sx = max(abs(c), .002)
    out = np.zeros((h, w, 3), np.float32) + .05; M = np.float32([[sx, 0, w / 2 * (1 - sx)], [0, 1, 0]])
    cardw = cv2.warpAffine(face, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(.05, .05, .05))
    sh = 1 - .55 * (1 - abs(c)) ** 1.2 * .8; return cardw * (.4 + .6 * abs(c)) ** .5 * sh

def peel(top, under, p, w=W, h=H, ang=24):
    """the printed sheet is peeled back from the lower-right corner along a diagonal to show the print beneath"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a = math.radians(ang); nx, ny = math.cos(a), math.sin(a)
    s = (xx * nx + yy * ny); smax = w * nx + h * ny; front = smax * (1 - p) ; d = s - front       # d > 0: already peeled away
    R = 60.0; t = np.clip(d / R, 0, 1)
    k_top = (d < 0).astype(np.float32)
    shade = 1 - .22 * np.exp(-np.clip(-d, 0, None) / 90.0)
    out = under.copy()
    shadow = np.exp(-np.clip(d, 0, None) / 70.0) * (d > 0) * .5; out = out * (1 - shadow[..., None])
    res = np.where(k_top[..., None] > 0, top * shade[..., None], out)
    edge = np.exp(-np.abs(d) / 5.0) * .8; res = res + edge[..., None] * .25
    # the curl: a narrow band of the back of the sheet (blank paper), lit like a cylinder
    band = (d >= 0) & (d < R * 2.2); u = np.clip(d / (R * 2.2), 0, 1); cyl = .78 + .22 * np.sin(u * math.pi) ; back = np.array([.90, .93, .96], np.float32) * cyl[..., None]
    res = np.where(band[..., None], back * (1 - .1 * u[..., None]), res)
    return res
