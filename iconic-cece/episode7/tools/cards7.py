"""Brand cards for Episode Seven, drawn in code after the kit's layouts: chapter card, series title card, the held slot for Cheryl's line, the credits card and roll, lower thirds, the sting reader.
All frames are float32 BGR 0..1 (the rest of the Episode Seven engines use the same convention)."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
from e7common import KIT, W, H, GOLD, CREAM, STING, bgr
from e7lib import font, ramp, sstep, sm5, eout, bgr01, put_text, text_mask, text_width, blend

def to8(f): return np.clip(f * 255 + .5, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------------------------------------ plates from the brand kit
_BG = {}
def bg(name):
    if name not in _BG:
        im = cv2.imread(f"{KIT}/video/{name}"); _BG[name] = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return _BG[name]
def push(img, z):
    M = np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]], np.float32); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def rect(frame, x0, y0, x1, y1, color, alpha=1.0):
    """axis-aligned rectangle with sub-pixel edges"""
    xs = np.arange(int(max(0, x0 - 1)), int(min(W, x1 + 2)), dtype=np.float32); ys = np.arange(int(max(0, y0 - 1)), int(min(H, y1 + 2)), dtype=np.float32)
    if len(xs) == 0 or len(ys) == 0: return
    ax = np.clip(np.minimum(xs + 1, x1) - np.maximum(xs, x0), 0, 1); ay = np.clip(np.minimum(ys + 1, y1) - np.maximum(ys, y0), 0, 1)
    a = (ay[:, None] * ax[None, :] * alpha)[..., None]; sub = frame[int(ys[0]):int(ys[-1]) + 1, int(xs[0]):int(xs[-1]) + 1]; sub[:] = sub * (1 - a) + bgr01(color) * a
def circle(frame, c, r, color, alpha=1.0):
    x, y = c; R = int(r + 3); x0, y0 = int(x) - R, int(y) - R; yy, xx = np.mgrid[y0:y0 + 2 * R, x0:x0 + 2 * R].astype(np.float32)
    a = np.clip(r + .5 - np.sqrt((xx + .5 - x) ** 2 + (yy + .5 - y) ** 2), 0, 1) * alpha
    blend(frame, x0, y0, a, bgr01(color), 1.0)

def draw_txt(frame, s, fname, size, cx, y_base, color, alpha=1.0, track=0.0, anchor="c", dy=0.0, clip=None):
    put_text(frame, s, fname, size, cx, y_base, color, alpha, track, anchor, dy=dy, clip=clip)

def stitch_rule(frame, x0, x1, y, p, fill, alpha=1.0, th=2.6):
    """the gold rule sewn as a running stitch: dashes follow a needle left to right (p 0..1), then the gaps close (fill 0..1)"""
    if p <= 0: return
    L = x1 - x0; head = x0 + L * eout(p); on, off = 18.0, 11.0; x = x0
    while x < x1:
        e = min(x + on, x1)
        if e <= head: rect(frame, x, y - th / 2, e, y + th / 2, GOLD, alpha)
        elif x < head: rect(frame, x, y - th / 2, head, y + th / 2, GOLD, alpha)
        g1 = min(e + off, x1)
        if fill > 0 and g1 <= head: rect(frame, e, y - th / 2, g1, y + th / 2, GOLD, alpha * fill)
        x = e + off
    if p < 1: circle(frame, (head, y), 3.2, (255, 236, 190), alpha); lamp_glow(frame, head, y, .5 * alpha)
def lamp_glow(frame, x, y, a, r=16):
    R = int(r * 3); yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32); g = np.exp(-(xx ** 2 + yy ** 2) / (2 * r * r))[..., None] * bgr01((255, 214, 140)) * a
    x0, y0 = int(x) - R, int(y) - R; cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if cx1 > cx0 and cy1 > cy0: sub = frame[cy0:cy1, cx0:cx1]; sub[:] = 1 - (1 - sub) * (1 - g[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0])
def sweep(frame, t, a, b, mask=None, k=.16):
    """a soft band of warm light crossing the frame (the kit's sheen), screen-blended"""
    p = (t - a) / (b - a)
    if not (0 < p < 1): return
    p = sm5(p); xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)
    c = (p * 1.4 - .25) * (W + 600) - 300; d = (xs[None, :] + ys[:, None] * .18) - c; band = np.exp(-(d / 140) ** 2) * k
    g = band[..., None] * bgr01((255, 236, 190))
    if mask is not None: g = g * mask[..., None]
    frame[:] = 1 - (1 - frame) * (1 - g)

def balance(words, fname, size, maxw):
    f = font(fname, size); s = " ".join(words)
    if f.getlength(s) <= maxw: return [s]
    best = None; small = {"the", "a", "an", "of", "for", "with", "her", "to", "and", "in"}
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:]); m = max(f.getlength(a), f.getlength(b)) * (1.3 if words[i - 1].lower() in small else 1.0)
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]

# ------------------------------------------------------------------------------------------------ chapter card, series title card
def render_C(sh, t):
    """chapter card in the kit's layout: sewn gold rule, kicker, title in Playfair, series name at the foot.  Titles are unnumbered."""
    u = t - sh["t0"]; d = sh["t1"] - sh["t0"]; f = push(bg("background_plum_1920x1080.jpg"), 1.0 + .025 * u / max(d, 1))
    lines = sh.get("_lines")
    if lines is None:
        size = 112; ls = balance(sh["title"].split(), "PlayfairDisplay_700Bold", size, 1500)
        while max(font("PlayfairDisplay_700Bold", size).getlength(l) for l in ls) > 1560: size -= 4
        sh["_lines"] = lines = (ls, size)
    lines, size = lines; lh = size * 1.21; n = len(lines)
    blockH = 40 + 54 + n * lh; top = 540 - blockH / 2 - 10
    yr = top; yk = top + 52; yt0 = yk + 24 + size * .98
    stitch_rule(f, 760, 1160, yr, (u - .12) / .9, ramp(u, 1.05, 1.4))
    ak = ramp(u, .1, .7); draw_txt(f, "MS. PAT", "Montserrat_600SemiBold", 34, 960, yk, GOLD, ak, .45, dy=(1 - ak) * 14)
    for i, ln in enumerate(lines):
        p = eout((u - .4 - .14 * i) / .95); yb = yt0 + i * lh
        if p > 0: draw_txt(f, ln, "PlayfairDisplay_700Bold", size, 960, yb, CREAM, min(1, p * 1.4), dy=(1 - p) * size * .62, clip=(yb - size * 1.05, yb + size * .3, size * .26))
    draw_txt(f, "ICONIC: HER STORY", "Montserrat_500Medium", 25, 960, 1018, CREAM, .66 * ramp(u, .7, 1.4), .52)
    if .9 < u < 2.3:
        lum = cv2.cvtColor(to8(f), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; sweep(f, t, sh["t0"] + .9, sh["t0"] + 2.3, mask=np.clip((lum - .5) / .2, 0, 1), k=.5)
    return f

_TITLE = {}
def render_X(sh, t):
    """the series title card (kit title-card.jpg), a sheen across the lettering, then the subject's name and the film's working title beneath the rule"""
    if not _TITLE:
        im = bg("title-card.jpg"); lum = cv2.cvtColor(to8(im), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; _TITLE["im"] = im
        _TITLE["mask"] = cv2.GaussianBlur(np.clip((lum - .42) / .2, 0, 1), (0, 0), 1.2)
    u = t - sh["t0"]; z = 1.0 + .03 * sm5(u / 7.0); f = push(_TITLE["im"], z); m = push(_TITLE["mask"][..., None].repeat(3, 2), z)[..., 0]
    sweep(f, t, sh["t0"] + .25, sh["t0"] + 1.9, mask=m, k=.55)
    v = t - sh["name_at"]; a1 = ramp(v, 0, .7); a2 = ramp(v, .35, 1.1)
    yrule = 540 + (672 - 540) * z
    draw_txt(f, "MS. PAT", "Montserrat_600SemiBold", 34, 960, yrule + 82, GOLD, a1, .42, dy=(1 - a1) * 16)
    draw_txt(f, "Finding Joy in the Life She Built", "PlayfairDisplay_500Medium_Italic", 50, 960, yrule + 152, CREAM, a2, dy=(1 - a2) * 16)
    return f

def render_held(sh, t):
    """the held slot reserved for Cheryl Pullins's own opening take: the plum background with the gold rule and the series name, nothing spoken yet"""
    u = t - sh["t0"]; d = sh["t1"] - sh["t0"]; f = push(bg("background_plum_1920x1080.jpg"), 1.0 + .02 * u / max(d, 1))
    stitch_rule(f, 760, 1160, 540, (u - .1) / 1.0, ramp(u, 1.1, 1.5))
    a = ramp(u, .2, .9) * (1 - ramp(u, d - .5, d))
    draw_txt(f, "ICONIC: HER STORY", "Montserrat_600SemiBold", 40, 960, 470, GOLD, a, .45)
    draw_txt(f, "Ms. Pat", "PlayfairDisplay_700Bold", 104, 960, 650, CREAM, a, dy=(1 - a) * 16)
    return f

# ------------------------------------------------------------------------------------------------ credits (the series layout: a card, then a roll)
def rr_mask(x0, y0, x1, y1, r):
    m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_e = np.clip(np.sqrt(((_xx - W / 2) / (W * .8)) ** 2 + ((_yy - H * .45) / (H * .8)) ** 2), 0, 1)
CRED_BG = (bgr01((0x1d, 0x10, 0x20)) * (1 - _e[..., None]) + bgr01((0x0d, 0x06, 0x10)) * _e[..., None]).astype(np.float32)
del _yy, _xx, _e
PANEL = rr_mask(240, 96, W - 240, H - 70, 34); PANEL_EDGE = np.clip(cv2.GaussianBlur(PANEL, (0, 0), .8) - cv2.erode(PANEL, np.ones((3, 3), np.uint8)), 0, 1)
PANEL_SH = cv2.GaussianBlur(np.roll(PANEL, 40, 0), (0, 0), 50) * .6
WHITE, GREY, GREY2 = (255, 255, 255), (169, 169, 169), (154, 154, 154)

def render_card(sh, t):
    P = sh["props"]; u = t - sh["t0"]; d = sh["t1"] - sh["t0"]; out = 1 - ramp(u, d - .5, d); f = CRED_BG.copy()
    pa = ramp(u, 0, .7) * out; f *= (1 - PANEL_SH * pa)[..., None]
    f = f * (1 - (PANEL * pa)[..., None]) + bgr01((17, 17, 17)) * (PANEL * pa)[..., None]
    f = f * (1 - (PANEL_EDGE * .25 * pa)[..., None]) + bgr01(GOLD) * (PANEL_EDGE * .25 * pa)[..., None]
    rows = [("HOPE MEDIA GROUP PRESENTS", "Montserrat_600SemiBold", 30, GOLD, .17, .3, 46), ("ICONIC: HER STORY", "Montserrat_700Bold", 92, WHITE, .01, .6, 108),
            ("PHOTOGRAPHY & ARCHIVAL CREDITS", "Montserrat_500Medium", 28, GREY, .11, .9, 48), ("rule", 1.1, 66)]
    for i, (k, v) in enumerate(P["lines"]): rows.append((f"{k}: {v}", "Montserrat_500Medium", 33, (244, 244, 244), 0, 1.4 + i * .35, 54))
    rows += [("note", 2.7, 0), ("rule", 3.1, 62), ("EXECUTIVE PRODUCERS", "Montserrat_500Medium", 26, GREY, .11, 3.4, 54), (P["producers"], "Montserrat_600SemiBold", 40, WHITE, 0, 3.7, 60),
             (P["copyright"], "Montserrat_500Medium", 25, GOLD, 0, 4.0, 40)]
    note = []; fn = font("Montserrat_500Medium", 25); cur = ""
    for w_ in P["note"].split():
        if fn.getlength((cur + " " + w_).strip()) > 1100: note.append(cur); cur = w_
        else: cur = (cur + " " + w_).strip()
    note.append(cur)
    hsum = sum(r[-1] for r in rows) + len(note) * 35 + 14; y = 540 - hsum / 2 + 30
    for r in rows:
        if r[0] == "rule":
            a = ramp(u, r[1], r[1] + .7) * out; y += r[2] / 2; rect(f, 960 - 550, y, 960 + 550, y + 2, (68, 68, 68), a); y += r[2] / 2; continue
        if r[0] == "note":
            a = ramp(u, r[1], r[1] + .7) * out; y += 14
            for ln in note: y += 35; draw_txt(f, ln, "Montserrat_500Medium", 25, 960, y - 8, GREY2, a, dy=(1 - ramp(u, r[1], r[1] + .7)) * 16)
            continue
        txt, fnm, sz, col, tr, at, hh = r; a = ramp(u, at, at + .7) * out; y += hh
        draw_txt(f, txt, fnm, sz, 960, y - hh * .22, col, a, tr, dy=(1 - ramp(u, at, at + .7)) * 16)
    return f

_ROLL = {}
def render_roll(sh, t):
    if "im" not in _ROLL:
        fn = font("Montserrat_500Medium", 31); items = [("PHOTOGRAPHY & ARCHIVAL CREDITS", "head")]
        for s in sh["sections"]:
            items.append((s["title"], "sec"))
            for l in s["lines"]:
                cur = ""
                for w_ in l.split():
                    if fn.getlength((cur + " " + w_).strip()) > 1500: items.append((cur, "line")); cur = w_
                    else: cur = (cur + " " + w_).strip()
                items.append((cur, "line"))
            items.append(("", "gap"))
        Hh = 120 + sum({"head": 114, "sec": 50, "line": 52, "gap": 56}[k] for _, k in items) + 40; im = np.zeros((Hh, W, 3), np.float32); al = np.zeros((Hh, W), np.float32)
        y = 60
        for s, k in items:
            if k == "gap": y += 56; continue
            fnm, sz, col, tr, hh = {"head": ("Montserrat_600SemiBold", 30, GOLD, .2, 114), "sec": ("Montserrat_600SemiBold", 25, GOLD, .24, 50), "line": ("Montserrat_500Medium", 31, (241, 235, 224), 0, 52)}[k]
            a, asc, wd = text_mask(s, fnm, sz, tr); h, w = a.shape; x = int(960 - wd / 2 - 8); yy = int(y + 34 - asc)
            al[yy:yy + h, x:x + w] = np.maximum(al[yy:yy + h, x:x + w], a); im[yy:yy + h, x:x + w] = np.where(a[..., None] > 0, bgr01(col), im[yy:yy + h, x:x + w]); y += hh
        _ROLL.update(im=im, al=al, h=Hh)
    u = (t - sh["t0"]) / (sh["t1"] - sh["t0"]); y = 1080 - (_ROLL["h"] + 1080) * min(1, max(0, u)); f = CRED_BG.copy(); iy = int(round(y))
    s0, s1 = max(0, -iy), min(_ROLL["h"], H - iy)
    if s1 > s0:
        A = _ROLL["al"][s0:s1][..., None]; f[iy + s0:iy + s1] = f[iy + s0:iy + s1] * (1 - A) + _ROLL["im"][s0:s1] * A
    ys = np.arange(H, dtype=np.float32) / H; edge = np.clip(1 - np.minimum(ys / .14, (1 - ys) / .14), 0, 1)[:, None, None]
    return f * (1 - edge) + CRED_BG * edge

# ------------------------------------------------------------------------------------------------ lower thirds (the series plate)
def make_lt(l1, l2):
    f1, f2 = font("Montserrat_700Bold", 34), font("Montserrat_500Medium", 25); w = int(max(f1.getlength(l1), f2.getlength(l2)) + 110)
    im = Image.new("RGBA", (w, 118), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, 117), 8, fill=(46, 20, 48, 232)); d.rectangle((0, 0, 6, 117), fill=(214, 176, 96, 255))
    d.text((34, 20), l1, font=f1, fill=(250, 238, 214, 255)); d.text((34, 66), l2, font=f2, fill=(214, 176, 96, 255)); return np.array(im)
_LT = {}
def draw_lts(f, t, lts):
    """f uint8 BGR; lts: list of dicts t0, t1, l1, l2"""
    for l in lts:
        a = ramp(t, l["t0"], l["t0"] + .6) * (1 - ramp(t, l["t1"] - .5, l["t1"]))
        if a <= .01: continue
        key = (l["l1"], l["l2"])
        if key not in _LT: _LT[key] = make_lt(*key)
        im = _LT[key]; lh, lw = im.shape[:2]; y0 = H - 250; x0 = int(96 - (1 - a) * 80)
        r = im[..., :3][..., ::-1].astype(np.float32); al = im[..., 3:4].astype(np.float32) / 255 * a; roi = f[y0:y0 + lh, x0:x0 + lw].astype(np.float32)
        f[y0:y0 + lh, x0:x0 + lw] = (roi * (1 - al) + r * al).astype(np.uint8)
    return f

class Sting:
    def __init__(self, which): self.cap = cv2.VideoCapture(STING[which]); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.pos = -1; self.last = None
    def render(self, u):
        idx = min(self.n - 1, max(0, int(round(u * 30))))
        if idx == self.pos and self.last is not None: return self.last
        if idx != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read(); self.pos = idx
        if ok: self.last = fr
        return self.last if self.last is not None else np.zeros((H, W, 3), np.uint8)
