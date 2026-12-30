"""Treatment library for Episode Seven (second cut): the real photographs and the real clips, put through the four print languages.
Everything is computed from the supplied pictures; nothing is generated or redrawn.  A "plate" is a big image (a little larger than the frame, so a camera can drift over it) built once;
a frame is then a cheap view of the plate plus whatever is animated (a reveal field, a light, an ink pass).

  Glass    leaded stained glass cut from a photograph (Voronoi pieces, grisaille features, lead came, backlight), with pieces that assemble and later clear to the true photograph
  Carve    the woodcut of the photograph (wood7.carve) and a multi-colour reduction print of it
  Silk     flat-ink separations of a photograph (one ink per tone band, each pulled with its own registration)
  Half     one-ink and four-ink halftone of a photograph (half7 screens)
  Video    the same looks applied to a clip frame by frame (glass pieces, ink bands, dots)
  wipe()   the transitions: ink roll, dot iris, squeegee bars, glass shards
  kin_*    kinetic type that arrives on a spoken word
"""
import math, os, sys
import numpy as np, cv2
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, FPS, PH, CLIPS_SRC
from e7lib import *

# ------------------------------------------------------------------------------------------------ pictures
_PIC = {}
def pic(pid):
    """the supplied still as float32 BGR 0..1 (full resolution, cached)"""
    if pid not in _PIC:
        if len(_PIC) > 5: _PIC.pop(next(iter(_PIC)))
        ext = "png" if pid.startswith("HA") else "jpg"
        _PIC[pid] = cv2.imread(f"{PH}/{pid}.{ext}").astype(np.float32) / 255
    return _PIC[pid]

def _win(pid, fx, fy, fw, w, h):
    """the source window (x0, y0, cw, ch in pixels) a crop uses: a window may reach a little past the picture's edge (reflected there), so a face can sit off-centre"""
    ih, iw = pic(pid).shape[:2]; cw = min(fw * iw, 1.25 * iw); ch = cw * h / w
    if ch > 1.25 * ih: ch = 1.25 * ih; cw = ch * w / h
    x0 = float(np.clip(fx * iw - cw / 2, -.07 * cw, iw - cw + .07 * cw)); y0 = float(np.clip(fy * ih - ch / 2, -.05 * ch, ih - ch + .05 * ch)); return x0, y0, cw, ch
def crop(pid, fx, fy, fw, w, h, flip=False):
    """a w x h crop of a still: centre (fx, fy) and width fw as fractions of the image; resampled with area/cubic filtering"""
    im = pic(pid); ih, iw = im.shape[:2]; x0, y0, cw, ch = _win(pid, fx, fy, fw, w, h); s = w / cw
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    src = im if s >= 1 else cv2.resize(im, (int(iw * s * 1.0) + 1, int(ih * s * 1.0) + 1), interpolation=cv2.INTER_AREA)
    if s < 1: M = np.float32([[1, 0, -x0 * s], [0, 1, -y0 * s]])
    out = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_CUBIC if s >= 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out[:, ::-1].copy() if flip else out

def luma(img): return (.114 * img[..., 0] + .587 * img[..., 1] + .299 * img[..., 2]).astype(np.float32)
def clahe(g, clip=2.0, grid=(4, 4)):
    return cv2.createCLAHE(clipLimit=clip, tileGridSize=grid).apply(np.clip(g * 255 + .5, 0, 255).astype(np.uint8)).astype(np.float32) / 255
def hsv_adj(img, s_mul=1.0, s_add=0.0, v_mul=1.0, v_pow=1.0, v_add=0.0):
    h = cv2.cvtColor(np.clip(img, 0, 1), cv2.COLOR_BGR2HSV)
    h[..., 1] = np.clip(h[..., 1] * s_mul + s_add, 0, 1); h[..., 2] = np.clip((h[..., 2] ** v_pow) * v_mul + v_add, 0, 1)
    return cv2.cvtColor(h, cv2.COLOR_HSV2BGR)

# ------------------------------------------------------------------------------------------------ stained glass from a picture
RAMPS = {   # BGR ramps from dark to light
    "cathedral": np.array([(.30, .08, .12), (.34, .09, .46), (.43, .13, .70), (.20, .50, .94), (.31, .76, .95), (.84, .93, .98)], np.float32),      # indigo, plum, ruby-magenta, amber, gold, pale
    "jewel": np.array([(.25, .06, .08), (.50, .20, .10), (.38, .12, .62), (.16, .55, .90), (.35, .80, .90), (.86, .94, .98)], np.float32),             # cobalt in the shadows
}
class Glass:
    """pieces = a jittered hex field of glass cut to the canvas (smaller where the picture has detail); each piece's brightness picks its glass from a cathedral ramp, nudged toward the picture's own hue,
    the picture's dark features are painted on as grisaille, and lead came runs between the pieces.  Lit from behind.  Animated through per-piece amounts:
        assemble(p)  pieces arrive one after another (a weld flash as each settles)         clear(p)  pieces turn to the true photograph, radiating from a focus point, and the came thins away
    restyle(img) re-colours the same pieces from another picture of the same size, so a clip can be run through it frame by frame."""
    def __init__(self, img, size=40, seed=3, focus=(.5, .4), grisaille=1.0, sat=1.35, palette="cathedral", mixown=.3, came=1.0, fine=0):
        h, w = img.shape[:2]; self.h, self.w = h, w; rng = np.random.default_rng(seed); self.sat, self.palette, self.mixown, self.grisaille = sat, palette, mixown, grisaille
        step = size; rows = int(h / (step * .866)) + 3; cols = int(w / step) + 3; pts = []
        for r in range(rows):
            for c in range(cols):
                pts.append(((c + (.5 if r % 2 else 0) - 1) * step + rng.uniform(-.34, .34) * step, (r - 1) * step * .866 + rng.uniform(-.34, .34) * step))
        if fine:                                                                                                     # more, smaller pieces where the picture has detail (eyes, lips, edges), as a glazier would
            gx = cv2.Sobel(cv2.GaussianBlur(luma(img), (0, 0), 3), cv2.CV_32F, 1, 0); gy = cv2.Sobel(cv2.GaussianBlur(luma(img), (0, 0), 3), cv2.CV_32F, 0, 1)
            det = cv2.GaussianBlur(np.hypot(gx, gy), (0, 0), 14); det = np.clip(det / (np.percentile(det, 97) + 1e-6), 0, 1)
            for r in range(int(h / (fine * .866)) + 1):
                for c in range(int(w / fine) + 1):
                    x_ = (c + (.5 if r % 2 else 0)) * fine + rng.uniform(-.3, .3) * fine; y_ = r * fine * .866 + rng.uniform(-.3, .3) * fine
                    if 0 <= x_ < w and 0 <= y_ < h and rng.random() < det[int(y_), int(x_)] ** 1.1 * .9: pts.append((x_, y_))
        pts = np.array(pts, np.float32); self.n = len(pts); self.pts = pts
        yy, xx = np.mgrid[0:h, 0:w]; q = np.stack([xx.ravel(), yy.ravel()], 1).astype(np.float32)
        _, lab = cKDTree(pts).query(q, workers=-1); self.lab = lab.reshape(h, w).astype(np.int32)
        self.cnt = np.bincount(self.lab.ravel(), minlength=self.n).astype(np.float32) + 1e-6
        b = ((self.lab != np.roll(self.lab, 1, 0)) | (self.lab != np.roll(self.lab, 1, 1))).astype(np.uint8)
        self.lead = np.clip(cv2.GaussianBlur(cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 + 2 * came) | 1,) * 2)).astype(np.float32), (0, 0), .7) * 1.25, 0, 1)
        self.tex = fbm(h, w, seed + 5, ((5, 1.0), (22, .5))); self.rv = rng.uniform(.9, 1.08, self.n).astype(np.float32); self.rj = rng.uniform(-3, 3, self.n).astype(np.float32)
        fx, fy = focus; d = np.hypot((self.pts[:, 0] / w - fx) * (w / h), self.pts[:, 1] / h - fy); self.dist = (d / (d.max() + 1e-6)).astype(np.float32)
        self.rnd = rng.random(self.n).astype(np.float32); self.order = (self.dist * .55 + self.rnd * .45).astype(np.float32)
        self.restyle(img)
    def _mean(self, ch): return (np.bincount(self.lab.ravel(), weights=ch.ravel(), minlength=self.n) / self.cnt).astype(np.float32)
    def restyle(self, img, norm=None):
        lab = self.lab; self.photo = img.astype(np.float32); g = luma(img)
        mean = np.stack([self._mean(img[..., k]) for k in range(3)], 1)
        lg = .45 * g + .55 * clahe(g, 3.0, (6, 6)); lum = np.clip(self._mean(lg), 0, 1)
        lo, hi = norm if norm else (float(np.percentile(lum, 3)), float(np.percentile(lum, 98))); lum = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1) ** .9
        rp = RAMPS[self.palette]; pos = np.linspace(0, 1, len(rp)); gmap = np.stack([np.interp(lum, pos, rp[:, k]) for k in range(3)], 1).astype(np.float32)
        hsv = cv2.cvtColor(mean[None], cv2.COLOR_BGR2HSV)[0]; hsv[:, 1] = np.clip(hsv[:, 1] * self.sat + .12, 0, 1); hsv[:, 2] = np.clip(.2 + .8 * hsv[:, 2], 0, 1)
        own = cv2.cvtColor(hsv[None].astype(np.float32), cv2.COLOR_HSV2BGR)[0]
        cell = gmap * (1 - self.mixown) + own * gmap.mean(1, keepdims=True).clip(.25, 1) / own.mean(1, keepdims=True).clip(.2, 1) * self.mixown
        self.cell = np.clip(cell * self.rv[:, None], 0, 1).astype(np.float32)
        gm = self._mean(g); gl_ = cv2.GaussianBlur(g, (0, 0), 7)
        paint = np.clip(np.maximum((gm[lab] - g) * 3.0, (gl_ - g) * 4.2), 0, 1) * self.grisaille                      # the painter's grisaille: features darker than their surroundings
        self.paint = cv2.GaussianBlur(paint, (0, 0), .9)
        self.glass = (self.cell[lab] * (1 - .85 * self.paint[..., None]) * (.88 + .22 * self.tex[..., None])).astype(np.float32)
    def frame(self, assemble=1.0, clear=0.0, light=1.0, glow=1.0, warm=0.0, back=None):
        """BGR float frame.  assemble 0..1, clear 0..1, light = backlight strength, warm tints the light toward gold"""
        lab = self.lab; a_pix = fl = cpix = None
        if assemble < 1.0:
            q = self.order * .62; u = np.clip((assemble - q) / .38, 0, 1); a_c = u * u * (3 - 2 * u); flash = np.clip(1 - np.abs(u - .9) / .1, 0, 1) * (u > 0)
            a_pix = a_c[lab]; fl = flash[lab]
        if clear > 0:
            q = np.clip(self.dist * .6 + self.rnd * .25, 0, 1); cc = np.clip((clear * 1.25 - q) / .25, 0, 1); cc = cc * cc * (3 - 2 * cc); cpix = cc[lab][..., None]
        L = self.lead[..., None]; img = self.glass * light
        if warm: img = img * (1 + warm * np.array([-.25, .0, .22], np.float32)) + warm * .02
        if fl is not None: img = img + fl[..., None] * .55 * light * np.array([.7, .9, 1.0], np.float32)
        img = img * (1 - L * .97)
        if cpix is not None: img = img * (1 - cpix) + self.photo * cpix                                          # cleared pieces are the true photograph, with no came
        if a_pix is not None:
            base = back if back is not None else np.zeros_like(img) + np.array([.02, .012, .02], np.float32)
            img = base * (1 - a_pix[..., None]) + img * a_pix[..., None]
        br = np.clip(img - .55, 0, None); s = cv2.resize(br, (self.w // 4, self.h // 4), interpolation=cv2.INTER_AREA)
        b1 = cv2.resize(cv2.GaussianBlur(s, (0, 0), 6), (self.w, self.h), interpolation=cv2.INTER_LINEAR); b2 = cv2.resize(cv2.GaussianBlur(s, (0, 0), 18), (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        return np.clip(img + glow * (.55 * b1 + .45 * b2), 0, 1.6)

def tone_glass(img, k=.9):
    """filmic shoulder for backlit glass so the brightest panes bloom to white without flattening hue"""
    return np.clip(img * (1 + img / 5.0) / (1 + img * k * .6), 0, 1)

# ------------------------------------------------------------------------------------------------ ink on paper: shared pieces
def edge(x, e=.03): return np.clip(x / (2 * e) + .5, 0, 1)
def roll_field(h, w, seed, direction="x", rag=.22):
    """0..1 order of arrival for a rolled impression: ragged along the leading edge.  direction x (left to right), y (top to bottom), r (from the centre)"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); nz = fbm(h, w, seed, ((50, 1.0), (14, .5)))
    base = xx / w if direction == "x" else yy / h if direction == "y" else np.hypot((xx - w / 2) / w, (yy - h / 2) / h) * 1.6
    return (base * .8 + rag * nz).astype(np.float32)
def reveal_k(order, p, soft=.045):
    p = p * 1.32 - .1; return np.clip((p - order) / soft, 0, 1)

class Reduction:
    """a multi-colour linocut of a photograph, printed in passes: three flat colour plates (bands of tone with a hand-cut edge), then the black key block carved from the tone
    (wood7.carve).  Each pass rolls on over laid paper with ink starvation and its own registration error, which settles."""
    def __init__(self, img, pal, key_ink=(24, 14, 20), seed=1, pitch=7.0, angle=35, bands=(.86, .58, .30), paper_tone=(244, 236, 216), outline=2.0):
        from wood7 import carve, laid_paper
        h, w = img.shape[:2]; self.h, self.w = h, w; g = clahe(luma(img), 3.0, (8, 8)); tone = np.clip(g / .84, 0, 1) ** .52; t = cv2.GaussianBlur(tone, (0, 0), 2.0)
        nz = fbm(h, w, seed + 7, ((9, 1.0), (3, .5))) - .5; self.paper = laid_paper(h, w, seed=3, tone=paper_tone) if False else paper_img(h, w, paper_tone)
        key = carve(tone, pitch=pitch, angle=angle, seed=seed, warp=1.2, solid=.03, white=.93, outline=outline, outline_th=.20, iso=.15, iso_k=5, taper=.6)
        masks = [edge(b - t + .05 * nz, .03).astype(np.float32) for b in bands] + [key.astype(np.float32)]
        sp = fbm(h, w, seed + 11, ((3, 1.0), (9, .5), (40, .35)))
        self.cols = [bgr01(c) for c in pal] + [bgr01(key_ink)]
        self.cov = [m * np.clip(1 - .5 * np.clip((sp - .72) * 5, 0, 1), 0, 1) * (.93 + .07 * fbm(h, w, seed + 13 + i, ((20, 1.0),))) for i, m in enumerate(masks)]
        self.order = [roll_field(h, w, seed + 20 + i, ["x", "y", "x", "r"][i % 4]) for i in range(4)]
        rr = np.random.default_rng(seed); self.reg = [(int(rr.integers(-5, 6)), int(rr.integers(-4, 5))) for _ in range(4)]
    def frame(self, passes, settle=1.0, tint=None):
        img = self.paper.copy()
        for k in range(4):
            p = passes[k] if k < len(passes) else 1.0
            if p <= 0: continue
            r = reveal_k(self.order[k], p); dx, dy = self.reg[k]; s = 1.0 - settle
            cov = self.cov[k]
            if s > 1e-3 or True:
                ox, oy = int(round(dx * (s * 1.0 + .25))), int(round(dy * (s * 1.0 + .25))); cov = np.roll(np.roll(cov, oy, 0), ox, 1)
            a = (cov * r)[..., None]; img = img * (1 - a) + self.cols[k] * a
        return img

_PP = {}
def paper_img(h, w, tone=(244, 236, 216), seed=3):
    k = (h, w, tone, seed)
    if k not in _PP: _PP[k] = paper(h, w, tone, seed=seed, mottle=.05, fibre=.035, laid=.05)
    return _PP[k]

class Silk:
    """flat-ink separations of a photograph: the screen bed (first ink) and one ink per tone band, nested, then a key ink for the dark features.  Each pass is pulled with a squeegee sweep and its own registration error."""
    def __init__(self, img, inks, thr=(.30, .50, .70, .86), key=None, seed=1, sigma=2.4, detail=1.0, bed_texture=.03):
        h, w = img.shape[:2]; self.h, self.w = h, w; g = clahe(luma(img), 2.0, (5, 5)); gs = cv2.GaussianBlur(g, (0, 0), sigma)
        nz = fbm(h, w, seed + 3, ((7, 1.0), (2, .6))) - .5
        self.cols = [bgr01(c) for c in inks]; self.masks = [np.ones((h, w), np.float32)] + [edge(gs - t_ + .012 * nz, .012).astype(np.float32) for t_ in thr[:len(inks) - 1]]
        det = np.clip((cv2.GaussianBlur(g, (0, 0), 6) - g) * 5.0 * detail, 0, 1); self.key = edge(det - .5, .18).astype(np.float32) if key is not None else None
        self.kcol = bgr01(key) if key is not None else None
        self.bed = (1 + bed_texture * (fbm(h, w, seed + 5, ((4, 1.0), (30, .6))) - .5))[..., None].astype(np.float32)
        rr = np.random.default_rng(seed); self.reg = [(int(rr.integers(-6, 7)), int(rr.integers(-5, 6))) for _ in range(len(inks) + 1)]
        self.order = [roll_field(h, w, seed + 30 + i, ["y", "x", "y", "x", "y", "x"][i % 6], rag=.1) for i in range(len(inks) + 1)]
    def frame(self, passes=None, settle=1.0):
        n = len(self.cols); img = np.zeros((self.h, self.w, 3), np.float32)
        for k in range(n + (1 if self.key is not None else 0)):
            p = 1.0 if passes is None else (passes[k] if k < len(passes) else 1.0)
            if p <= 0: continue
            m = self.masks[k] if k < n else self.key; col = self.cols[k] if k < n else self.kcol
            dx, dy = self.reg[k]; s = 1.0 - settle
            if k > 0: m = np.roll(np.roll(m, int(round(dy * (s + .15))), 0), int(round(dx * (s + .15))), 1)
            r = reveal_k(self.order[k], p, .03) if k > 0 else np.ones_like(m)
            a = (m * r)[..., None]; img = img * (1 - a) + col * a if k > 0 else np.broadcast_to(col, img.shape).copy()
        return img * self.bed

def silk_video(frame, inks, thr=(.28, .46, .66, .84), key=(20, 10, 22), sigma=2.0, off=1):
    """a clip frame as a screen print: the same bands, no animation, with a one-pixel registration slip per ink"""
    g = clahe(luma(frame), 2.0, (4, 4)); gs = cv2.GaussianBlur(g, (0, 0), sigma); out = np.broadcast_to(bgr01(inks[0]), frame.shape).copy()
    for k, t_ in enumerate(thr[:len(inks) - 1]):
        m = edge(gs - t_, .012); m = np.roll(np.roll(m, k % 2 * off, 0), (k // 2) * off, 1)[..., None]; out = out * (1 - m) + bgr01(inks[k + 1]) * m
    det = np.clip((cv2.GaussianBlur(g, (0, 0), 5) - g) * 5.0, 0, 1); m = edge(det - .5, .18)[..., None]; return out * (1 - m) + bgr01(key) * m

def half_cmyk(img, lat_set, swell=1.0, paper_col=(247, 240, 224), reg=0):
    """four-ink halftone of a picture on newsprint: cyan, magenta, yellow, black at their own screen angles; swell scales every dot"""
    import half7 as hf
    c = 1 - img[..., 2]; m = 1 - img[..., 1]; y = 1 - img[..., 0]; k = np.minimum(np.minimum(c, m), y) * .85; c, m, y = c - k * .7, m - k * .7, y - k * .7
    out = hf.newsprint(img.shape[1], img.shape[0]); cols = [bgr01((0, 160, 210)), bgr01((205, 30, 120)), bgr01((250, 214, 40)), bgr01((34, 22, 40))]
    for cov, lat, col in zip((c, m, y, k), lat_set, cols):
        ink = hf.dots(np.clip(cov, 0, 1), lat, swell); hf.mul(out, ink, col, .96)
    return np.clip(out, 0, 1)
def cmyk_lattices(w, h, pitch=13):
    import half7 as hf
    return [hf.Lat(w, h, pitch, 15), hf.Lat(w, h, pitch, 75), hf.Lat(w, h, pitch, 0), hf.Lat(w, h, pitch, 45)]

# ------------------------------------------------------------------------------------------------ the clips
class Clip:
    """a supplied clip read frame by frame (sequential reads are cheap; a jump seeks)"""
    def __init__(self, name):
        self.path = f"{CLIPS_SRC}/{name}_16x9.mp4"; self.cap = cv2.VideoCapture(self.path); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 29.97; self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.pos = -1; self.last = None
    def get(self, t):
        i = int(np.clip(round(t * self.fps), 0, self.n - 1))
        if i == self.pos and self.last is not None: return self.last
        if i != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = self.cap.read()
        if not ok: f = self.last if self.last is not None else np.zeros((1080, 1920, 3), np.uint8)
        self.pos = i; self.last = f; return f
    def getf(self, t, w=W, h=H):
        f = self.get(t)
        if f.shape[1] != w or f.shape[0] != h: f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
        return f.astype(np.float32) / 255

# ------------------------------------------------------------------------------------------------ transitions
_WP = {}
def _wp(key, fn):
    if key not in _WP:
        if len(_WP) > 10: _WP.pop(next(iter(_WP)))
        _WP[key] = fn()
    return _WP[key]
def wipe(A, B, p, kind="ink", seed=1):
    """A -> B at progress p (0..1).  ink: a rolled impression with a dark edge; dots: halftone dots swell and merge; bars: squeegee bars slide down; shards: glass pieces turn over; flash: a gold flash; push: B pushes A"""
    if p <= 0: return A
    if p >= 1: return B
    h, w = A.shape[:2]
    if kind == "ink":
        o = _wp(("ink", h, w, seed), lambda: roll_field(h, w, seed, "x", .3)); m = reveal_k(o, p, .06); e = (m * (1 - m) * 4)[..., None]
        return (A * (1 - m[..., None]) + B * m[..., None]) * (1 - .55 * e)
    if kind == "dots":
        import half7 as hf
        lat = _wp(("lat", h, w), lambda: hf.Lat(w, h, 30, 45)); d = _wp(("dd", h, w), lambda: np.clip(np.hypot((lat.cx - w / 2) / w, (lat.cy - h / 2) / h) * 1.5, 0, 1).astype(np.float32))
        r = np.clip(p * 1.75 - d * .75, 0, 1.2) * .76; m = np.clip((r - lat.d) / (1.2 / lat.pitch) + .5, 0, 1)[..., None]; return A * (1 - m) + B * m
    if kind == "bars":
        n = 14; out = A.copy(); bw = w // n + 1
        for i in range(n):
            u = sstep(clamp((p - i / n * .42) / .58)); s_ = int(h * (1 - u)); x0, x1 = i * bw, min(w, (i + 1) * bw)
            if s_ < h: out[s_:, x0:x1] = B[:h - s_, x0:x1]
        return out
    if kind == "shards":
        lab, dl, lead = _wp(("sh", h, w, seed), lambda: _shards(h, w, seed)); u = np.clip((p * 1.5 - dl) / .5, 0, 1); u = (u * u * (3 - 2 * u))[..., None]
        mid = (u * (1 - u) * 4)
        return (A * (1 - u) + B * u) * (1 - .8 * lead * (mid > .02)) + mid * .25 * np.array([.5, .8, 1.0], np.float32)
    if kind == "flash":
        a = sstep(clamp((p - .35) / .3)); f = np.sin(p * math.pi) ** 2 * .9; return (A * (1 - a) + B * a) * (1 - f * .3) + f * np.array([.45, .78, 1.0], np.float32) * .55
    if kind == "push":
        s_ = int(w * eio(p)); out = np.empty_like(A); out[:, :w - s_] = A[:, s_:]; out[:, w - s_:] = B[:, :s_]; return out
    return B if p > .5 else A
def _shards(h, w, seed):
    rng = np.random.default_rng(seed); n = 120; pts = np.stack([rng.uniform(0, w, n), rng.uniform(0, h, n)], 1).astype(np.float32)
    sh, sw = h // 2, w // 2; yy, xx = np.mgrid[0:sh, 0:sw]; q = np.stack([xx.ravel() * 2, yy.ravel() * 2], 1).astype(np.float32)
    _, lab = cKDTree(pts).query(q, workers=-1); lab = lab.reshape(sh, sw)
    dl = (rng.random(n) * .5 + np.hypot((pts[:, 0] - w / 2) / w, (pts[:, 1] - h / 2) / h) * .9).astype(np.float32); dl /= dl.max() * 1.05
    b = ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).astype(np.uint8); b = cv2.dilate(b, np.ones((2, 2), np.uint8)).astype(np.float32)
    up = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_NEAREST)
    return None, up(dl[lab]), up(b)[..., None]

# ------------------------------------------------------------------------------------------------ kinetic type
def put_mask(frame, A, cx, cy, col, alpha=1.0, scale=1.0, rot=0.0, shadow=None):
    """composite a small alpha mask A centred at (cx, cy), scaled and rotated, through colour col (BGR01); shadow = (dx, dy, BGR01 colour, alpha)"""
    h, w = A.shape[:2]
    if abs(scale - 1) > 1e-3 or abs(rot) > 1e-3:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, scale); nw, nh = int(w * scale * 1.1 + 40), int(h * scale * 1.1 + 40); M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        A = cv2.warpAffine(A, M, (nw, nh), flags=cv2.INTER_LINEAR); h, w = A.shape[:2]
    if shadow:
        if shadow[3] >= .85:     # a strong shadow also gets a soft dark halo, so thin letters hold on a bright ground
            sg = max(3.0, h * .09); pad = int(sg * 3); Ap = cv2.copyMakeBorder(A, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
            Ah = np.clip(cv2.GaussianBlur(Ap, (0, 0), sg) * 2.2, 0, 1); blend(frame, int(cx - w / 2 - pad + shadow[0] * .5), int(cy - h / 2 - pad + shadow[1] * .5), Ah, shadow[2], .62 * alpha)
        blend(frame, int(cx - w / 2 + shadow[0]), int(cy - h / 2 + shadow[1]), A, shadow[2], shadow[3] * alpha)
    blend(frame, int(round(cx - w / 2)), int(round(cy - h / 2)), A, col, alpha)

def kin(frame, text, fname, size, cx, cy, col, t, t0, t1=1e9, mode="slam", track=0.0, shadow=None, rot=0.0, out=.22):
    """a word or line that arrives on a spoken word.  slam: lands from 1.3x with a hard ease; rise: floats up and fades in; pop: overshoots; type: letter by letter; wipe: revealed left to right; leaves over `out` seconds after t1"""
    u = t - t0
    if u < 0 or t > t1 + out: return
    a_out = 1.0 - ramp(t, t1, t1 + out); A, asc, wd = text_mask(text, fname, size, track, pad=10); h_, w_ = A.shape
    if mode == "type":
        n = int(clamp(u / (.05 * max(len(text), 1) * 1.0 + 1e-3)) * len(text)); sub, _, _ = text_mask(text[:max(n, 0)], fname, size, track, pad=10) if n > 0 else (None, 0, 0)
        if sub is None: return
        A = np.zeros_like(A); A[:, :sub.shape[1]] = sub[:, :w_]; put_mask(frame, A, cx - (w_ - sub.shape[1]) / 2 * 0, cy, col, a_out, shadow=shadow); return
    if mode == "wipe":
        k = np.clip((np.arange(w_, dtype=np.float32) - (clamp(u / .45) * (w_ + 40) - 40)) / -26.0, 0, 1); A = A * k[None, :]; put_mask(frame, A, cx, cy, col, a_out, shadow=shadow, rot=rot); return
    if mode == "slam": s = 1 + .30 * (1 - eout(clamp(u / .16))); al = clamp(u / .06)
    elif mode == "pop": s = .6 + .4 * back(clamp(u / .28)); al = clamp(u / .08)
    else: s = 1.0; al = clamp(u / .35)
    dy = (1 - eout(clamp(u / .4))) * 26 if mode == "rise" else 0
    put_mask(frame, A, cx, cy + dy, col, al * a_out, scale=s, rot=rot, shadow=shadow)

def grade(img, lift=0.0, gain=1.0, gamma=1.0, vig=0.0, warm=0.0):
    out = np.clip(img * gain + lift, 0, None) ** gamma
    if warm: out = out * (1 + warm * np.array([-.12, .0, .1], np.float32))
    if vig: out = out * vignette(img.shape[0], img.shape[1], vig, 1.6)
    return out

# ------------------------------------------------------------------------------------------------ where the faces are (centre x, centre y and width of the face, as fractions of each still's width and height)
# found with a frontal-face detector on each still and checked against a gridded contact sheet; the few it missed were placed by eye (marked)
FACE = {"D01": (.400, .271, .193), "D02": (.520, .253, .264), "D03": (.353, .294, .239), "D04": (.450, .364, .269), "D06": (.455, .299, .217),
        "H01": (.453, .300, .210), "H02": (.432, .212, .268), "H03": (.457, .144, .177), "H04": (.468, .276, .107), "H06": (.500, .223, .143), "H08": (.526, .328, .125),
        "H10": (.506, .248, .215), "H11": (.468, .149, .139), "H12": (.434, .184, .125), "H13": (.598, .293, .190), "HA02": (.464, .241, .125),
        "H05": (.535, .18, .13), "H07": (.475, .25, .075), "H09": (.50, .30, .13), "H14": (.46, .33, .34), "HA01": (.47, .145, .10)}      # the last five read off gridded crops
def fcrop(pid, face=.40, w=W, h=H, dx=0.0, dy=0.0, flip=False):
    """a w x h crop with the face filling `face` of the frame width (centred; dx, dy shift in frame widths/heights)"""
    fx, fy, fw = FACE[pid]; ih, iw = pic(pid).shape[:2]; cw = fw / face; ch = cw * iw * h / w / ih
    return crop(pid, fx - dx * cw, fy - dy * ch, cw, w, h, flip)

def face_pos(pid, face=.40, dx=0.0, dy=0.0, w=W, h=H):
    """where the face lands in the frame (x, y as fractions) for an fcrop with these arguments"""
    fx, fy, fw = FACE[pid]; ih, iw = pic(pid).shape[:2]; cw = fw / face; ch = cw * iw * h / w / ih
    x0, y0, cw_, ch_ = _win(pid, fx - dx * cw, fy - dy * ch, cw, w, h); return (fx * iw - x0) / cw_, (fy * ih - y0) / ch_
