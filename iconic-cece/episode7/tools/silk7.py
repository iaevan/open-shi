"""Silkscreen travel-poster engine for Episode Seven, Chapter 4 ("Bringing Her Story to the Screen").
Grammar (lemo-opuscar "silkscreen-poster", written from scratch here): a poster is a stack of flat, opaque inks (no gradients; skies are stepped bands), each ink one screen, pulled with a squeegee that reveals it from the top down with a ragged
leading edge and a small registration offset that settles to nothing; the palette can be re-inked (the same screens, new inks); posters hang as a series on one wall.
Three posters are drawn here in code: RABBIT (2017), THE MS. PAT SHOW and MS. PAT SETTLES IT.  The supplied key art and the show clip are tipped into / played inside their posters and are never redrawn."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, FPS, PH as PHOTOS, S5ART, GOLD, CREAM
from e7lib import *

PWd, PHd = 1080, 1620
PAPER = (244, 236, 216)

def M_(): return np.zeros((PHd, PWd), np.uint8)
def poly(m, pts): cv2.fillPoly(m, [np.round(np.asarray(pts, np.float32) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); return m
def ell(m, cx, cy, rx, ry, ang=0): cv2.ellipse(m, (int(cx * 8), int(cy * 8)), (int(rx * 8), int(ry * 8)), ang, 0, 360, 255, -1, cv2.LINE_AA, 3); return m
def rect(m, x0, y0, x1, y1): cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 255, -1, cv2.LINE_AA); return m
def rrect(m, x0, y0, x1, y1, r): m[:] = np.maximum(m, (rrect_mask(PHd, PWd, x0, y0, x1, y1, r, ss=2) * 255).astype(np.uint8)); return m
def txt(s, fname, size, cx, base, track=0.0, w=PWd, h=PHd):
    m = np.zeros((h, w), np.uint8); a, asc, wd = text_mask(s, fname, size, track, pad=6); x0 = int(cx - wd / 2 - 6); y0 = int(base - asc); hh, ww = a.shape
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x0 + ww), min(h, y0 + hh)
    if X1 > X0 and Y1 > Y0: m[Y0:Y1, X0:X1] = (a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * 255).astype(np.uint8)
    return m

def hexs(*h): return [hexrgb(x) for x in h]

# ------------------------------------------------------------------------------------------------ the three posters (each: layers [(name, mask, ink index)], palette(s))
def poster_rabbit():
    L = []; rng = np.random.default_rng(2)
    L.append(("sky 1", rect(M_(), 0, 0, PWd, 640), 0)); L.append(("sky 2", rect(M_(), 0, 640, PWd, 910), 1)); L.append(("sky 3", rect(M_(), 0, 910, PWd, 1090), 2)); L.append(("sky 4", rect(M_(), 0, 1090, PWd, 1250), 3))
    L.append(("sun", ell(M_(), 540, 1040, 285, 285), 4))
    far = [(0, 1180)] + [(x, 1180 - 70 * math.sin(x / 140.0) - 30 * math.sin(x / 57.0 + 1)) for x in range(0, PWd + 41, 40)] + [(PWd, PHd), (0, PHd)]; L.append(("far hills", poly(M_(), far), 5))
    near = [(0, 1330)] + [(x, 1330 - 46 * math.sin(x / 190.0 + 2) - 20 * math.sin(x / 70.0)) for x in range(0, PWd + 41, 40)] + [(PWd, PHd), (0, PHd)]; L.append(("near hill", poly(M_(), near), 6))
    r = M_(); ell(r, 540, 1222, 150, 118, -14); ell(r, 492, 1250, 112, 100); ell(r, 656, 1130, 66, 58, 8); ell(r, 668, 960, 25, 118, 10); ell(r, 612, 972, 23, 112, -8); ell(r, 398, 1245, 30, 30); ell(r, 630, 1250, 22, 66, -8)
    L.append(("rabbit", r, 6))
    st = M_()
    for _ in range(34):
        x, y, s = rng.integers(40, PWd - 40), (rng.integers(40, 150) if rng.random() < .5 else rng.integers(480, 610)), rng.integers(6, 15); poly(st, [(x, y - s * 2), (x + s * .6, y), (x, y + s * 2), (x - s * .6, y)]); poly(st, [(x - s * 2, y), (x, y - s * .6), (x + s * 2, y), (x, y + s * .6)])
    L.append(("stars", st, 7))
    L.append(("title", txt("RABBIT", "AlfaSlabOne_Regular", 196, PWd / 2, 330), 7)); L.append(("sub", txt("THE MEMOIR · 2017", "Montserrat_700Bold", 38, PWd / 2, 420, track=.34), 8))
    pals = [hexs("#2E1535", "#B2206F", "#E8803A", "#F2C14E", "#FBE6A8", "#4A2048", "#140A16", "#FAEED6", "#F2C14E"),
            hexs("#143A5C", "#2A7F9E", "#F1B24A", "#F6E3A1", "#FFF5D6", "#1B5E7A", "#0B1F2E", "#FAEED6", "#F1B24A"),
            hexs("#4B1C3A", "#D14A5A", "#F29B5C", "#F7D58A", "#FFF0C8", "#7A2A52", "#1E0E1C", "#FAEED6", "#F29B5C")]
    return dict(name="RABBIT", layers=L, pal=pals, shots={})

def poster_show():
    L = []
    L.append(("wall", rect(M_(), 0, 0, PWd, 1290), 0)); L.append(("floor", rect(M_(), 0, 1290, PWd, PHd), 1))
    L.append(("rug", ell(M_(), 540, 1480, 470, 80), 4)); L.append(("rug 2", ell(M_(), 540, 1480, 380, 52), 1))
    win = M_(); rect(win, 70, 424, 340, 834); L.append(("window frame", win, 5)); gl = M_(); rect(gl, 92, 446, 318, 812); L.append(("window glass", gl, 6))
    sun = M_(); ell(sun, 205, 684, 62, 62); L.append(("window sun", sun, 4)); bars = M_(); rect(bars, 200, 446, 210, 812); rect(bars, 92, 604, 318, 614); L.append(("mullions", bars, 5))
    lamp = M_(); rect(lamp, 950, 760, 962, 1300); poly(lamp, [(890, 590), (1020, 590), (1062, 770), (848, 770)]); ell(lamp, 956, 1310, 60, 14); L.append(("lamp", lamp, 4))
    glow = M_(); poly(glow, [(900, 600), (1010, 600), (1042, 758), (868, 758)]); L.append(("lamp glow", glow, 3))
    sofa = M_(); rrect(sofa, 150, 900, 930, 1080, 60); rrect(sofa, 120, 1010, 960, 1250, 46); rrect(sofa, 90, 960, 200, 1250, 40); rrect(sofa, 880, 960, 990, 1250, 40); L.append(("sofa", sofa, 2))
    cu = M_(); rrect(cu, 220, 1040, 500, 1180, 40); rrect(cu, 580, 1040, 860, 1180, 40); L.append(("cushions", cu, 3))
    legs = M_(); rect(legs, 140, 1250, 170, 1310); rect(legs, 910, 1250, 940, 1310); rect(legs, 120, 1190, 960, 1215); L.append(("legs and seam", legs, 7))
    L.append(("title 1", txt("THE", "Montserrat_700Bold", 48, PWd / 2, 150, track=.7), 8)); L.append(("title 2", txt("MS. PAT SHOW", "AlfaSlabOne_Regular", 106, PWd / 2, 280), 8)); L.append(("sub", txt("A FAMILY SITCOM", "Montserrat_600SemiBold", 34, PWd / 2, 350, track=.45), 4))
    pals = [hexs("#1F7A7A", "#3A1F40", "#E8803A", "#B2206F", "#F2C14E", "#FAEED6", "#7A2A52", "#140A16", "#FAEED6"),
            hexs("#7A2A52", "#142A3A", "#2A9D8F", "#F2C14E", "#FAEED6", "#F4A261", "#E76F51", "#140A16", "#FAEED6"),
            hexs("#2A3A94", "#3A1F40", "#F2C14E", "#E8803A", "#FAEED6", "#B2206F", "#6A4C93", "#140A16", "#FAEED6")]
    return dict(name="THE MS. PAT SHOW", layers=L, pal=pals, shots=dict(frame=(390, 440, 810, 722)))        # the real key art is tipped into this frame (x0, y0, x1, y1)

def poster_settles():
    L = []
    L.append(("room", rect(M_(), 0, 0, PWd, PHd), 0)); cone = M_(); poly(cone, [(470, 0), (610, 0), (1010, 1150), (70, 1150)]); L.append(("light", cone, 1))
    tv = M_(); rrect(tv, 130, 470, 950, 1050, 60); L.append(("tv", tv, 6)); bez = M_(); rrect(bez, 160, 500, 920, 960, 40); L.append(("bezel", bez, 5))
    scr = M_(); rect(scr, 200, 540, 880, 923); L.append(("screen", scr, 7))
    kn = M_(); ell(kn, 330, 1000, 20, 20); ell(kn, 400, 1000, 20, 20); rect(kn, 640, 985, 880, 1015); L.append(("knobs", kn, 4))
    bench = M_(); rect(bench, 30, 1110, 1050, 1560); L.append(("bench", bench, 2)); ledge = M_(); rect(ledge, 0, 1085, PWd, 1130); L.append(("ledge", ledge, 3))
    pan = M_()
    for i in range(4): rrect(pan, 80 + i * 245, 1190, 300 + i * 245, 1500, 26)
    L.append(("panels", pan, 6)); plate = M_(); rrect(plate, 400, 1300, 680, 1380, 14); L.append(("nameplate", plate, 4))
    g = M_(); a_ = math.radians(-24); R = lambda x, y: (905 + x * math.cos(a_) - y * math.sin(a_), 1030 + x * math.sin(a_) + y * math.cos(a_))
    poly(g, [R(-80, -40), R(80, -40), R(80, 40), R(-80, 40)]); poly(g, [R(-12, 40), R(12, 40), R(-150, 230), R(-176, 214)]); L.append(("gavel", g, 4))
    L.append(("title 1", txt("MS. PAT", "AlfaSlabOne_Regular", 190, PWd / 2, 250), 5)); L.append(("title 2", txt("SETTLES IT", "Montserrat_700Bold", 92, PWd / 2, 372, track=.22), 4))
    L.append(("plate text", txt("MS. PAT", "Montserrat_700Bold", 40, 540, 1356, track=.3), 6))
    pals = [hexs("#5A1F3A", "#7A2A52", "#B2206F", "#8A4A2A", "#F2C14E", "#FAEED6", "#140A16", "#2A9D8F", "#FAEED6"),
            hexs("#143A5C", "#1F5E85", "#E76F51", "#6A3A28", "#F6D186", "#FAEED6", "#0B1F2E", "#E9C46A", "#FAEED6"),
            hexs("#2D1B4E", "#4B2E83", "#F2C14E", "#7A4A2A", "#FFFFFF", "#FAEED6", "#140A16", "#E8803A", "#FAEED6")]
    return dict(name="MS. PAT SETTLES IT", layers=L, pal=pals, shots=dict(screen=(200, 540, 880, 923)))

class Poster:
    def __init__(self, spec):
        self.spec = spec; self.layers = spec["layers"]; self.pal = spec["pal"]; self.paper = paper(PHd, PWd, PAPER, seed=5, mottle=.04, fibre=.04)
        yy = np.arange(PHd, dtype=np.float32)[:, None] * np.ones((1, PWd), np.float32); self.y = yy
        self.edge = fbm(PHd, PWd, 51, ((60, 1.0), (16, .5))) * 55 + fbm(PHd, PWd, 52, ((5, 1.0),)) * 14
        self.mott = .94 + .06 * fbm(PHd, PWd, 53, ((24, 1.0), (6, .5)))
        self.reg = [((i * 5) % 11 - 5, ((i * 7) % 9) - 4) for i in range(len(self.layers))]
    def render(self, prog=1.0, reg_scale=0.0, pal=0, upto=None, stagger=1.0):
        """prog 0..len(layers) (layer k is fully pulled at prog >= k + 1); reg_scale scales the misregistration (1 = just pulled)"""
        img = self.paper.copy(); n = len(self.layers); pal_ = self.pal[pal] if isinstance(pal, int) else pal
        for k, (name, m, ink) in enumerate(self.layers):
            p = clamp(prog - k)
            if p <= 0: continue
            mk = m.astype(np.float32) / 255
            if p < 1: mk = mk * np.clip(((p * (PHd + 140) - 70) - (self.y + self.edge * .5 - 20)) / 28 + .5, 0, 1)
            dx, dy = self.reg[k]; s = reg_scale * (1 - 0 * p)
            if s > 0 and (dx or dy): mk = np.roll(np.roll(mk, int(round(dy * s)), 0), int(round(dx * s)), 1)
            col = bgr01(pal_[ink]); a = (mk * self.mott)[..., None]
            img = img * (1 - a) + col * a
        return img

def tipin(canvas, art_bgr, rect_, prog, seed=3):
    """tip the supplied picture into the poster: it drops in from above with a slight turn, a cream border and a soft shadow (it is a photograph, not a print)"""
    x0, y0, x1, y1 = rect_; w, h = x1 - x0, y1 - y0
    if prog <= 0: return
    art = cv2.resize(art_bgr, (w - 24, h - 24), interpolation=cv2.INTER_AREA).astype(np.float32); card = np.zeros((h, w, 3), np.float32) + bgr01((250, 244, 228)); card[12:h - 12, 12:w - 12] = art
    e = eout(prog); ang = (1 - e) * 5.0; dy = -(1 - e) * 360; sc = 1 + (1 - e) * .08
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[1, 2] += dy
    pad = 60; big = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32); big[pad:pad + h, pad:pad + w, :3] = card; big[pad:pad + h, pad:pad + w, 3] = 1
    M2 = M.copy(); M2[0, 2] += pad; M2[1, 2] += pad; M2[0, :2] = M[0, :2]; M2[1, :2] = M[1, :2]
    wr = cv2.warpAffine(big, M2, (w + 2 * pad, h + 2 * pad), flags=cv2.INTER_LINEAR)
    sh = cv2.GaussianBlur(wr[..., 3], (0, 0), 14) * .35 * min(1, prog * 3); ox, oy = x0 - pad, y0 - pad
    H_, W_ = canvas.shape[:2]; X0, Y0, X1, Y1 = max(0, ox), max(0, oy), min(W_, ox + wr.shape[1]), min(H_, oy + wr.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    sub = canvas[Y0:Y1, X0:X1]; s_ = sh[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox][..., None]; sub[:] = sub * (1 - s_ * np.array([0, 0, 0], np.float32) - s_ * .6)
    a = wr[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox, 3:4]; sub[:] = sub * (1 - a) + wr[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox, :3] * a

# ------------------------------------------------------------------------------------------------ the print shop stage: table, ink chips, pull counter, registration marks
_bg = {}
def shop_bg(w=W, h=H):
    k = (w, h)
    if k not in _bg:
        base = paper(h, w, (58, 30, 62), seed=17, mottle=.10, fibre=.02); yy, xx = np.mgrid[0:h, 0:w]
        grid = ((xx % 60 == 0) | (yy % 60 == 0)).astype(np.float32) * .035; base = base + grid[..., None] * bgr01((250, 238, 214)); base = base * vignette(h, w, .35)
        _bg[k] = base.astype(np.float32)
    return _bg[k].copy()

def place_poster(frame, img, cx, cy, scale, rot=0.0, shadow=True):
    """draw a poster image onto the frame (centre cx, cy; scale = output px per poster px)"""
    h, w = img.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    sh = np.zeros((h, w), np.float32) + 1
    out = cv2.warpAffine(img, M, (frame.shape[1], frame.shape[0]), flags=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    msk = cv2.warpAffine(sh, M, (frame.shape[1], frame.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if shadow:
        Ms = M.copy(); Ms[0, 2] += 14 * scale; Ms[1, 2] += 22 * scale; sm = cv2.warpAffine(sh, Ms, (frame.shape[1], frame.shape[0]), flags=cv2.INTER_LINEAR); sm = cv2.GaussianBlur(sm, (0, 0), 16 * scale + 2) * .55; frame[:] = frame * (1 - sm[..., None])
    frame[:] = frame * (1 - msk[..., None]) + out * msk[..., None]

def video_frame(cap_path, t, w, h):
    cap = cv2.VideoCapture(cap_path); cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read(); cap.release()
    if not ok: return None
    return cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

class Clip:
    """a sequential reader (frames are asked for in order), with simple caching of the last frame"""
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 29.97; self.pos = -1; self.last = None
    def at(self, t):
        i = int(round(t * self.fps))
        if i == self.pos and self.last is not None: return self.last
        if i != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = self.cap.read()
        if not ok: return self.last
        self.pos = i; self.last = fr.astype(np.float32) / 255; return self.last
