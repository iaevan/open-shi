"""Engraving-collage engine for Episode Seven, Chapter 5 ("Recognizing the Good in the Life We Have").
Grammar (lemo-opuscar "vintage-collage", written from scratch here): ordinary things cut from coloured paper, each carrying an engraved line drawing, with a white cut margin and a hard shadow, laid on torn paper on a kitchen table; motion is on twos (12 fps) with a little hand jitter;
typewriter slips type as the line is spoken; ransom-note letters are cut from different papers; the real photograph arrives as a halftone clipping that resolves to the unaltered print.
Objects are drawn in code (a tone image each, engraved by a line screen); nothing is generated and the real face is only ever the supplied photograph."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, FPS, PH
from e7lib import *
from half7 import Lat, dots, photo_cov, INKP

SEPIA = bgr01((38, 24, 26)); PAPERS = dict(kraft=(201, 160, 107), teal=(42, 127, 122), mustard=(224, 169, 59), red=(181, 48, 59), cream=(246, 238, 218), plum=(90, 44, 88), sage=(140, 170, 140), pink=(232, 150, 160), ink=(40, 28, 44), sky=(110, 160, 200))

def engrave(tone, pitch=5.5, angle=0.0, seed=1, warp=.8, mode="lines", c=None, gamma=1.0):
    """black lines on paper: line width follows darkness (the opposite of a woodcut)"""
    h, w = tone.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    if mode == "radial": cx, cy = c or (w / 2, h / 2); u = np.hypot(xx - cx, yy - cy) / pitch
    else: u = (xx * ca + yy * sa) / pitch
    n = fbm(h, w, seed, ((40, 1.0), (12, .4))); u = u + warp * (n - .5) * 3
    cd = np.abs(u - np.floor(u) - .5) * 2; wd = np.clip((1 - tone), 0, 1) ** gamma * 1.15
    return np.clip((wd - cd) / (1.6 / pitch * 2) + .5, 0, 1).astype(np.float32)

# ------------------------------------------------------------------------------------------------ sprite drawing (tone images 0..1, 1 = lit paper), on a canvas of S x S
S_ = 480
def T0(): return np.ones((S_, S_), np.float32)
def sh_ell(t, cx, cy, rx, ry, base=.55, rot=0, k=.5, light=(-.6, -.7)):
    ys, xs = np.mgrid[0:S_, 0:S_].astype(np.float32); c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); dx, dy = xs - cx, ys - cy
    u = (dx * c + dy * s) / rx; v = (-dx * s + dy * c) / ry; r2 = u * u + v * v; m = np.clip((1 - r2) * rx * .4, 0, 1)
    nz = np.sqrt(np.clip(1 - r2, 0, 1)); l = np.clip(-(u * light[0] + v * light[1]) * .5 + nz * .6, 0, 1); tone = np.clip(base + (l - .5) * k * 2 * .6, 0, 1)
    t[:] = t * (1 - m) + tone * m
def sh_poly(t, pts, v): cv2.fillPoly(t, [np.round(np.asarray(pts, np.float32) * 8).astype(np.int32)], float(v), cv2.LINE_AA, 3)
def sh_line(t, p0, p1, th, v): cv2.line(t, (int(p0[0] * 8), int(p0[1] * 8)), (int(p1[0] * 8), int(p1[1] * 8)), float(v), int(th), cv2.LINE_AA, 3)
def sh_rect(t, x0, y0, x1, y1, v): cv2.rectangle(t, (int(x0), int(y0)), (int(x1), int(y1)), float(v), -1, cv2.LINE_AA)

def draw_kettle():
    t = T0(); m = np.zeros((S_, S_), np.float32)
    sh_poly(m, [(300, 260), (420, 150), (440, 170), (320, 300)], 1); sh_poly(t, [(300, 260), (420, 150), (440, 170), (320, 300)], .5)             # spout
    sh_ell(t, 220, 300, 140, 120, .5); sh_ell(m, 220, 300, 140, 120, 1); sh_ell(t, 220, 190, 78, 34, .55); sh_ell(m, 220, 190, 78, 34, 1); sh_ell(t, 220, 158, 22, 22, .45); sh_ell(m, 220, 158, 22, 22, 1)
    for a_ in np.linspace(-1, 1, 12): sh_poly(m, [(60 + 0, 220 + a_ * 40), (50, 240 + a_ * 40), (80, 250 + a_ * 40)], 0)
    sh_poly(m, [(78, 230), (30, 270), (36, 330), (88, 360), (96, 340), (60, 322), (62, 280), (96, 250)], 1); sh_poly(t, [(78, 230), (30, 270), (36, 330), (88, 360), (96, 340), (60, 322), (62, 280), (96, 250)], .22)
    mm = m > .5; tt = np.where(mm, t, 1)
    return tt, m, dict(angle=-12)
def draw_cup():
    t = T0(); m = np.zeros((S_, S_), np.float32)
    sh_ell(t, 240, 360, 190, 46, .62); sh_ell(m, 240, 360, 190, 46, 1)
    sh_poly(m, [(110, 160), (370, 160), (340, 340), (140, 340)], 1); sh_poly(t, [(110, 160), (370, 160), (340, 340), (140, 340)], .55)
    for k in range(10): sh_line(t, (110 + k * 26 + 6, 165), (146 + k * 20, 335), 8, .34 + .4 * abs(math.sin(k * .7)))
    sh_ell(t, 240, 160, 130, 30, .30); sh_ell(m, 240, 160, 130, 30, 1); sh_ell(t, 240, 164, 112, 22, .12)
    sh_poly(m, [(370, 190), (440, 190), (440, 270), (350, 280), (354, 255), (410, 250), (410, 215), (368, 214)], 1); sh_poly(t, [(370, 190), (440, 190), (440, 270), (350, 280), (354, 255), (410, 250), (410, 215), (368, 214)], .35)
    tt = np.where(m > .5, t, 1); return tt, m, dict(angle=-8)
def draw_domino():
    t = T0(); m = np.zeros((S_, S_), np.float32); rr = lambda a: a
    sh_rect(m, 90, 40, 390, 440, 1); sh_rect(t, 90, 40, 390, 440, .88)
    for x0, y0, x1, y1 in ((90, 40, 390, 440),): cv2.rectangle(t, (x0, y0), (x1, y1), .15, 6, cv2.LINE_AA)
    sh_line(t, (110, 240), (370, 240), 7, .15)
    pips = [(160, 100), (320, 100), (240, 140), (160, 180), (320, 180)]; pips2 = [(160, 300), (320, 300), (160, 340), (320, 340), (160, 400), (320, 400)]
    for (x, y) in pips + pips2: sh_ell(t, x, y, 24, 24, .16, k=.3);
    return t, m, dict(angle=90)
def draw_lamp():
    t = T0(); m = np.zeros((S_, S_), np.float32)
    sh_poly(m, [(140, 100), (340, 100), (400, 250), (80, 250)], 1); sh_poly(t, [(140, 100), (340, 100), (400, 250), (80, 250)], .55)
    for k in range(9): sh_line(t, (140 + k * 25, 104), (82 + k * 40, 248), 5, .78)
    sh_rect(m, 228, 250, 252, 400, 1); sh_rect(t, 228, 250, 252, 400, .25); sh_ell(m, 240, 420, 90, 24, 1); sh_ell(t, 240, 420, 90, 24, .35)
    sh_ell(m, 240, 340, 26, 18, 1); sh_ell(t, 240, 340, 26, 18, .35)
    return np.where(m > .5, t, 1), m, dict(angle=-90)
def draw_chair():
    t = T0(); m = np.zeros((S_, S_), np.float32)
    sh_poly(m, [(120, 60), (160, 60), (190, 300), (150, 300)], 1); sh_poly(t, [(120, 60), (160, 60), (190, 300), (150, 300)], .3)                   # back leg/stile
    for k in range(4): sh_poly(m, [(128 + k * 6, 90 + k * 50), (190 + k * 6, 90 + k * 50), (190 + k * 7, 112 + k * 50), (128 + k * 6, 112 + k * 50)], 1); sh_poly(t, [(128 + k * 6, 90 + k * 50), (190 + k * 6, 90 + k * 50), (190 + k * 7, 112 + k * 50), (128 + k * 6, 112 + k * 50)], .42)
    sh_poly(m, [(120, 290), (360, 290), (360, 320), (120, 320)], 1); sh_poly(t, [(120, 290), (360, 290), (360, 320), (120, 320)], .55)
    for x in (140, 340): sh_poly(m, [(x, 320), (x + 24, 320), (x + 28, 450), (x + 6, 450)], 1); sh_poly(t, [(x, 320), (x + 24, 320), (x + 28, 450), (x + 6, 450)], .3)
    sh_line(t, (150, 400), (350, 400), 8, .35); sh_line(m, (150, 400), (350, 400), 8, 1)
    return np.where(m > .5, t, 1), m, dict(angle=0)
def draw_clock():
    t = T0(); m = np.zeros((S_, S_), np.float32)
    sh_ell(m, 240, 240, 200, 200, 1); sh_ell(t, 240, 240, 200, 200, .45, k=.35); sh_ell(t, 240, 240, 168, 168, .92, k=0)
    for k in range(12):
        a = k * math.pi / 6; sh_line(t, (240 + 140 * math.sin(a), 240 - 140 * math.cos(a)), (240 + 160 * math.sin(a), 240 - 160 * math.cos(a)), 8 if k % 3 == 0 else 4, .12)
    sh_line(t, (240, 240), (240 + 90 * math.sin(2.1), 240 - 90 * math.cos(2.1)), 10, .1); sh_line(t, (240, 240), (240 + 130 * math.sin(.4), 240 - 130 * math.cos(.4)), 7, .1); sh_ell(t, 240, 240, 12, 12, .1, k=0)
    return np.where(m > .5, t, 1), m, dict(angle=0, mode="radial")
def draw_calendar(blank_day=None):
    t = T0(); m = np.zeros((S_, S_), np.float32); sh_rect(m, 50, 30, 430, 450, 1); sh_rect(t, 50, 30, 430, 450, .94); sh_rect(t, 50, 30, 430, 110, .38)
    for r in range(5):
        for c in range(7):
            x0, y0 = 62 + c * 52, 130 + r * 62; cv2.rectangle(t, (x0, y0), (x0 + 46, y0 + 54), .6, 3, cv2.LINE_AA)
            if (r + c) % 3 == 0: sh_ell(t, x0 + 23, y0 + 27, 5, 5, .2, k=0)
    for x in (130, 350): sh_ell(t, x, 30, 14, 14, .15, k=0)
    return np.where(m > .5, t, 1), m, dict(angle=0)
def draw_holly():
    t = T0(); m = np.zeros((S_, S_), np.float32); rng = np.random.default_rng(3)
    for a, ln in ((-.9, 170), (-.2, 190), (.5, 170), (1.15, 150), (-1.5, 140)):
        base = (240, 330); tip = (base[0] + ln * math.sin(a) * 1.0, base[1] - ln * math.cos(a)); mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2); px, py = -(tip[1] - base[1]) * .22, (tip[0] - base[0]) * .22
        pts = [base] + [(mid[0] + px * math.sin(k * .8) * (1 if k % 2 else -1) * 1.0 + (tip[0] - base[0]) * (k / 10 - .5) * .9, mid[1] + (tip[1] - base[1]) * (k / 10 - .5) * .9 + (14 if k % 2 else -14)) for k in range(11)] + [tip]
        sh_poly(m, [base, (mid[0] + px * 1.3, mid[1] + py * 1.3), tip, (mid[0] - px * 1.3, mid[1] - py * 1.3)], 1); sh_poly(t, [base, (mid[0] + px * 1.3, mid[1] + py * 1.3), tip, (mid[0] - px * 1.3, mid[1] - py * 1.3)], .42)
        sh_line(t, base, tip, 3, .1)
    for (x, y) in ((236, 330), (270, 350), (210, 352)): sh_ell(m, x, y, 26, 26, 1); sh_ell(t, x, y, 26, 26, .25)
    return np.where(m > .5, t, 1), m, dict(angle=20)
def draw_bubble(side=1):
    t = T0(); m = np.zeros((S_, S_), np.float32); sh_ell(m, 240, 210, 200, 140, 1); sh_ell(t, 240, 210, 200, 140, .9, k=0)
    tail = [(240 + 80 * side, 320), (240 + 150 * side, 440), (240 + 20 * side, 340)]; sh_poly(m, tail, 1); sh_poly(t, tail, .9)
    cv2.ellipse(t, (240 * 8, 210 * 8), (200 * 8, 140 * 8), 0, 0, 360, .1, 6, cv2.LINE_AA, 3)
    for k in range(3): sh_ell(t, 150 + k * 90, 210, 18, 18, .12, k=0)
    return np.where(m > .5, t, 1), m, dict(angle=-90)

class Sprite:
    """a cut-out: coloured paper, an engraved drawing, a white cut margin; premultiplied RGBA float, size S_ x S_ plus margin"""
    _c = {}
    def __init__(self, name, paper_col="kraft", draw=None, seed=1, scale=1.0, margin=12):
        key = (name, paper_col, seed, scale, margin)
        if key in Sprite._c: self.__dict__ = Sprite._c[key].__dict__; return
        tone, m, info = (draw or DRAW[name])(); self.name = name
        ink = engrave(tone, pitch=5.2, angle=info.get("angle", 0), seed=seed, mode=info.get("mode", "lines"), c=(240, 240) if info.get("mode") == "radial" else None)
        pad = margin + 6; big = np.zeros((S_ + 2 * pad, S_ + 2 * pad), np.float32); big[pad:pad + S_, pad:pad + S_] = m
        er = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * margin + 1, 2 * margin + 1)); cut = cv2.dilate(big, er); cut = cv2.GaussianBlur(cut, (0, 0), 1.2)
        rng = np.random.default_rng(seed); wob = (fbm(cut.shape[0], cut.shape[1], seed + 5, ((10, 1.0),)) - .5) * 2.0; cut = np.clip(cut + wob * .5 * (cut > .02) * (cut < .98), 0, 1)
        col = bgr01(PAPERS[paper_col]); body = np.zeros(cut.shape + (3,), np.float32) + bgr01((248, 244, 232))            # the white cut margin
        inner = np.zeros_like(cut); inner[pad:pad + S_, pad:pad + S_] = m; inner = cv2.GaussianBlur(inner, (0, 0), .8)
        fill = np.zeros_like(body); fill[:] = col; ie = np.zeros_like(cut); ie[pad:pad + S_, pad:pad + S_] = ink
        fillc = col * (1 - ie[..., None] * .92) + SEPIA * ie[..., None] * .92
        body = body * (1 - inner[..., None]) + fillc * inner[..., None]
        if scale != 1.0:
            nh, nw = int(body.shape[0] * scale), int(body.shape[1] * scale); body = cv2.resize(body, (nw, nh), interpolation=cv2.INTER_AREA); cut = cv2.resize(cut, (nw, nh), interpolation=cv2.INTER_AREA)
        self.rgb = body.astype(np.float32); self.a = cut.astype(np.float32); self.h, self.w = cut.shape
        Sprite._c[key] = self

DRAW = dict(kettle=draw_kettle, cup=draw_cup, domino=draw_domino, lamp=draw_lamp, chair=draw_chair, clock=draw_clock, calendar=draw_calendar, holly=draw_holly, bubble=lambda: draw_bubble(1), bubble2=lambda: draw_bubble(-1))

def blit(frame, rgb, a, cx, cy, scale=1.0, rot=0.0, alpha=1.0, shadow=(10, 14), shadow_a=.42, tint=None):
    """draw a premultiplied-free RGB + alpha sprite about its centre; a hard offset shadow first"""
    h, w = a.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    corners = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float32) @ M.T; x0, y0 = corners.min(0); x1, y1 = corners.max(0)
    ox, oy = int(math.floor(cx - w / 2 + x0 - (w / 2 * 0) - 2)), int(math.floor(cy - h / 2 + y0 - 2)); bw, bh = int(x1 - x0) + 6, int(y1 - y0) + 6
    M2 = M.copy(); M2[0, 2] += -x0 + 2 + ((cx - w / 2 + x0) - math.floor(cx - w / 2 + x0 - 2) - 2 + 2 - 2) * 0; M2[1, 2] += -y0 + 2
    fx = (cx - w / 2 + x0 - 2) - ox; fy = (cy - h / 2 + y0 - 2) - oy; M2[0, 2] += fx; M2[1, 2] += fy
    X0, Y0, X1, Y1 = max(0, ox), max(0, oy), min(frame.shape[1], ox + bw), min(frame.shape[0], oy + bh)
    if X1 <= X0 or Y1 <= Y0: return
    wa = cv2.warpAffine(a, M2, (bw, bh), flags=cv2.INTER_LINEAR); wr = cv2.warpAffine(rgb, M2, (bw, bh), flags=cv2.INTER_LINEAR)
    sx, sy = X0 - ox, Y0 - oy; sub = frame[Y0:Y1, X0:X1]; wa = wa[sy:sy + (Y1 - Y0), sx:sx + (X1 - X0)]; wr = wr[sy:sy + (Y1 - Y0), sx:sx + (X1 - X0)]
    if shadow:
        Ms = np.float32([[1, 0, shadow[0]], [0, 1, shadow[1]]]); sa = cv2.warpAffine(wa, Ms, (wa.shape[1], wa.shape[0])); sub[:] = sub * (1 - sa[..., None] * shadow_a * alpha)
    k = (wa * alpha)[..., None]; sub[:] = sub * (1 - k) + (wr if tint is None else wr * tint) * k

# ------------------------------------------------------------------------------------------------ torn paper
_TORN = {}
def torn_layer(pts, color, seed=1, fibre=(247, 241, 228)):
    """a polygon of coloured paper with a torn, fibrous edge, computed once inside its own bounding box: (x0, y0, body, edge, shadow, colour image)"""
    key = (tuple((round(x), round(y)) for x, y in pts), tuple(color), seed)
    if key in _TORN: return _TORN[key]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; x0, y0 = int(min(xs)) - 40, int(min(ys)) - 40; x1, y1 = int(max(xs)) + 40, int(max(ys)) + 40; w, h = x1 - x0, y1 - y0
    m = poly_mask(h, w, [(x - x0, y - y0) for x, y in pts], ss=1)
    n = fbm(h, w, seed, ((18, 1.0), (6, .6))); n2 = fbm(h, w, seed + 1, ((4, 1.0),))
    d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 3)
    torn_in = (d > 3 + 9 * n).astype(np.float32); torn_out = (d > 0.5 + 6 * n * n2).astype(np.float32); edge = torn_out - torn_in
    sm = cv2.GaussianBlur(np.roll(np.roll(torn_out, 7, 0), 5, 1), (0, 0), 3) * .28
    col = bgr01(color) * (.94 + .1 * fbm(h, w, seed + 2, ((30, 1.0), (7, .5))))[..., None]
    if len(_TORN) > 40: _TORN.pop(next(iter(_TORN)))
    _TORN[key] = (x0, y0, torn_in, edge, sm, col.astype(np.float32), bgr01(fibre)); return _TORN[key]

def torn(frame, pts, color, seed=1, shadow=True, fibre=(247, 241, 228), dx=0, dy=0, alpha=1.0):
    """a sheet of torn paper laid on the frame (offset dx, dy, for slides); the layer is cached"""
    x0, y0, tin, edge, sm, col, fb = torn_layer(pts, color, seed, fibre); h, w = tin.shape; x0 += int(dx); y0 += int(dy)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(frame.shape[1], x0 + w), min(frame.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    sx, sy = X0 - x0, Y0 - y0; sl = (slice(sy, sy + Y1 - Y0), slice(sx, sx + X1 - X0)); sub = frame[Y0:Y1, X0:X1]
    if shadow: sub[:] = sub * (1 - sm[sl][..., None] * alpha)
    ti = (tin[sl] * alpha)[..., None]; sub[:] = sub * (1 - ti) + col[sl] * ti
    e = (edge[sl] * .96 * alpha)[..., None]; sub[:] = sub * (1 - e) + fb * e

def blob(cx, cy, rx, ry, seed=1, n=18, rough=.18):
    rng = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, n, endpoint=False); r = 1 + rng.uniform(-rough, rough, n)
    return [(cx + rx * rr * math.cos(t_), cy + ry * rr * math.sin(t_)) for rr, t_ in zip(r, a)]

_TB = {}
def table_base(seed=1, base=(200, 156, 104)):
    k = (seed, base)
    if k not in _TB:
        f = paper(H, W, base, seed=seed + 40, mottle=.08, fibre=.035).astype(np.float32)
        g = fbm(H // 12, W, seed + 41, ((200, 1.0), (30, .5))); g = cv2.resize(g, (W, H)); _TB[k] = (f * (.9 + .16 * g[..., None])).astype(np.float32)   # wood grain on the kraft table
    return _TB[k].copy()

def typed_slip(frame, text, cx, cy, t, t0, t1, size=46, fname="CourierPrime_Bold", rot=-1.5, paper_col=(250, 246, 232), pad=26, wmax=900, fade_in=.2):
    """a strip of paper with typed text, one character per key between t0 and t1; returns the number of characters shown"""
    lines = []; cur = ""
    for wd in text.split(" "):
        if len(cur) + len(wd) + 1 > wmax // int(size * .6): lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur); n_all = sum(len(l) for l in lines); n = int(n_all * clamp((t - t0) / max(t1 - t0, 1e-3)))
    lw = max(text_width(l, fname, size) for l in lines) + 2 * pad; lh = int(size * 1.35) * len(lines) + 2 * pad
    sl = np.zeros((lh, int(lw), 3), np.float32) + bgr01(paper_col); ar = np.ones((lh, int(lw)), np.float32)
    shown = 0
    for i, l in enumerate(lines):
        k = max(0, min(len(l), n - shown)); shown += len(l)
        if k > 0: put_text(sl, l[:k], fname, size, pad, pad + size * (1.0 + 1.35 * i) - 6, bgr01((30, 22, 28)) if False else (30, 22, 28))
    s = ramp(t, t0 - fade_in, t0)
    if s <= 0: return n
    blit(frame, sl, ar, cx, cy, scale=.92 + .08 * eout(s), rot=rot, alpha=s, shadow=(8, 10))
    return n

def ransom(frame, word, cx, cy, t, t0, step=.14, size=120, rng_seed=4, on_twos=True):
    """letters cut from different papers and typefaces, each popping in on twos"""
    rng = np.random.default_rng(rng_seed + sum(map(ord, word))); fonts = ["AlfaSlabOne_Regular", "PlayfairDisplay_700Bold", "Cinzel_Variable:700", "CourierPrime_Bold", "Montserrat_700Bold", "IMFellEnglish_Regular"]
    pcols = ["cream", "red", "mustard", "teal", "sage", "pink", "plum"]; letters = list(word); widths = [size * .92 for _ in letters]; x = cx - sum(widths) / 2
    for i, ch in enumerate(letters):
        s = ramp(t, t0 + i * step, t0 + i * step + .10)
        pc = PAPERS[pcols[int(rng.integers(0, len(pcols)))]]; fn = fonts[int(rng.integers(0, len(fonts)))]; rot = float(rng.uniform(-9, 9)); dyy = float(rng.uniform(-14, 14)); sz = size * float(rng.uniform(.8, 1.05))
        if s <= 0: x += widths[i]; continue
        tile = np.zeros((int(size * 1.35), int(size * 1.1), 3), np.float32) + bgr01(pc); ar = np.ones(tile.shape[:2], np.float32)
        dark = pc in (PAPERS["plum"], PAPERS["red"], PAPERS["teal"]); col = (250, 244, 228) if dark else (30, 22, 28)
        put_text(tile, ch, fn, sz, tile.shape[1] / 2, tile.shape[0] * .74, col, anchor="c")
        jit = (1 if on_twos else 0) * (int(t * 12) % 3 - 1) * .8
        blit(frame, tile, ar, x + widths[i] / 2 + jit, cy + dyy, scale=.8 + .2 * back(s), rot=rot + jit, alpha=min(1, s * 2), shadow=(6, 8))
        x += widths[i]

def jit(t, seed, amp=1.2):
    """hand jitter on twos: the same offset for two frames"""
    k = int(t * 12); rng = np.random.default_rng(seed * 1009 + k); return rng.uniform(-amp, amp), rng.uniform(-amp, amp), rng.uniform(-.35, .35)

_CLIP = {}
def clipping(frame, pid, crop, cx, cy, w, h, resolve, t, rot=-2.0, pitch=13):
    """the real photograph as a torn newsprint clipping with tape: halftone dots that resolve to the continuous print as resolve goes 0 -> 1"""
    ck = (pid, tuple(crop), w, h, pitch)
    if ck not in _CLIP:
        cov, col = photo_cov(pid, crop, w, h); lat = Lat(w, h, pitch, 45)
        ht = np.zeros((h, w, 3), np.float32) + bgr01((246, 240, 224)); ink = dots(cov, lat, 1.0); ht = ht * (1 - ink[..., None] * .95) + INKP * ink[..., None] * .95
        _CLIP[ck] = (ht, col)
    ht, col = _CLIP[ck]; img = ht * (1 - resolve) + col * resolve
    pad = 30; big = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.float32) + bgr01((245, 240, 226)); big[pad:pad + h, pad:pad + w] = img
    a = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); a[:] = 1.0; rng = np.random.default_rng(8)
    n = fbm(a.shape[0], a.shape[1], 77, ((16, 1.0), (5, .6))); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); edge = np.minimum(np.minimum(xx, a.shape[1] - 1 - xx), np.minimum(yy, a.shape[0] - 1 - yy))
    a = np.clip((edge - 5 * n) / 1.5, 0, 1)
    blit(frame, big, a, cx, cy, scale=1.0, rot=rot, shadow=(12, 16), shadow_a=.5)
    # tape at two corners
    for sx in (-1, 1):
        tape = np.zeros((44, 150, 3), np.float32) + bgr01((236, 214, 150)); ta = np.ones((44, 150), np.float32) * .78
        blit(frame, tape, ta, cx + sx * (w / 2 - 10), cy - h / 2 + 4, rot=rot + (38 if sx < 0 else -38), shadow=(3, 4), shadow_a=.18)
