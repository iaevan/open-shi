"""de5.py: the double exposures of Episode Five, after the Double Exposure style of lemo-opuscar (styles/double-exposure/STYLE.md).
A silhouette drawn in code (an oval portrait frame, a salon mirror, a dress form, a spool of thread, an open book, a house, the word GALVESTON) is a window:
inside it, illustrative stock footage printed in black and white; outside, a pale high-key ground.  The fill drifts more slowly than the outline (two speeds),
the rim darkens inward and throws a faint halo, a new shape develops on a shutter click (the picture prints in from the bottom), one shape becomes another by
superimposition (both whole, fills screen-blended), and warm lamps are the only colour.  Every shot is labelled as illustrative footage.
"""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
import lt
from lt import font, sstep, sm5, eout, ramp
from e5common import W, H, INK, GOLD, GOLD_DK, PLUM, PLUM_DK, FONTS, bgr

# ------------------------------------------------------------------------------------------------------------------- silhouettes (mask canvases)
S = 2                                                                         # supersampling of the mask canvas
def _smooth(pts, n=24):
    """closed Catmull-Rom curve through pts"""
    P = np.array(pts, np.float64); out = []
    for i in range(len(P)):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t; out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return [tuple(p) for p in out]

def shape_mask(kind, h=800):
    """float32 mask (0..1) of a silhouette whose height is h px, on a canvas with margin; returns (mask, (w, h) of the shape box)"""
    if kind.startswith("text:"):
        txt = kind[5:]; f = font("PlayfairDisplay_700Bold", int(h * S * 1.32)); wd = int(f.getlength(txt)); asc, desc = f.getmetrics()
        im = Image.new("L", (wd + 80 * S, asc + desc + 40 * S), 0); d = ImageDraw.Draw(im); d.text((40 * S, 20 * S), txt, font=f, fill=255)
        a = np.asarray(im).astype(np.float32) / 255; ys, xs = np.where(a > .5); a = a[max(0, ys.min() - 40 * S):ys.max() + 40 * S, max(0, xs.min() - 40 * S):xs.max() + 40 * S]
        a = cv2.resize(a, (a.shape[1] // S, a.shape[0] // S), interpolation=cv2.INTER_AREA); return a, (a.shape[1] - 80, a.shape[0] - 80)
    ar = {"oval": .76, "arch": .66, "dressform": .62, "spool": .62, "book": 1.55, "house": 1.0, "frame": .8}[kind]
    w = int(h * ar); m = 60; cw, ch = (w + 2 * m) * S, (h + 2 * m) * S; im = Image.new("L", (cw, ch), 0); d = ImageDraw.Draw(im)
    X = lambda x: (m + x * w) * S; Y = lambda y: (m + y * h) * S
    if kind == "oval": d.ellipse((X(0), Y(0), X(1), Y(1)), fill=255)
    elif kind == "frame": d.rounded_rectangle((X(0), Y(0), X(1), Y(1)), radius=int(.04 * h * S), fill=255)
    elif kind == "arch":                                                       # a salon mirror: arched top
        d.rectangle((X(0), Y(.5 * w / h), X(1), Y(1)), fill=255); d.ellipse((X(0), Y(0), X(1), Y(w / h)), fill=255)
    elif kind == "dressform":
        body = [(.30, .02), (.50, 0), (.70, .02), (.78, .07), (.86, .14), (.80, .30), (.72, .40), (.74, .48), (.86, .62), (.80, .72), (.50, .735), (.20, .72), (.14, .62), (.26, .48), (.28, .40), (.20, .30), (.14, .14), (.22, .07)]
        d.polygon([(X(x), Y(y)) for x, y in _smooth(body)], fill=255); d.rectangle((X(.475), Y(.72), X(.525), Y(.95)), fill=255)
        d.ellipse((X(.44), Y(-.035), X(.56), Y(.035)), fill=255); d.polygon([(X(.22), Y(1)), (X(.5), Y(.93)), (X(.78), Y(1)), (X(.74), Y(1.0)), (X(.5), Y(.955)), (X(.26), Y(1.0))], fill=255)
    elif kind == "spool":
        d.rounded_rectangle((X(0), Y(0), X(1), Y(.12)), radius=int(.03 * h * S), fill=255); d.rounded_rectangle((X(0), Y(.88), X(1), Y(1)), radius=int(.03 * h * S), fill=255)
        body = [(.13, .12), (.87, .12), (.84, .30), (.86, .50), (.84, .70), (.87, .88), (.13, .88), (.16, .70), (.14, .50), (.16, .30)]
        d.polygon([(X(x), Y(y)) for x, y in _smooth(body, 12)], fill=255)
    elif kind == "book":                                                       # an open book seen from above, pages curving to the gutter
        L = [(0, .10)] + [(x, .10 - .07 * math.sin(math.pi * x / .5)) for x in np.linspace(.02, .48, 12)] + [(.5, .105), (.5, .98)] + [(x, .98 - .06 * math.sin(math.pi * x / .5)) for x in np.linspace(.48, .02, 12)] + [(0, .96)]
        R = [(1 - x, y) for x, y in L][::-1]
        d.polygon([(X(x), Y(y)) for x, y in L], fill=255); d.polygon([(X(x), Y(y)) for x, y in R], fill=255)
    elif kind == "house":
        d.polygon([(X(.5), Y(0)), (X(1), Y(.42)), (X(.9), Y(.42)), (X(.9), Y(1)), (X(.1), Y(1)), (X(.1), Y(.42)), (X(0), Y(.42))], fill=255); d.rectangle((X(.70), Y(.08), X(.80), Y(.30)), fill=255)
    a = np.asarray(im.resize((cw // S, ch // S), Image.LANCZOS)).astype(np.float32) / 255; return a, (w, h)

_SH = {}
def get_shape(kind, h):
    k = (kind, int(h))
    if k not in _SH:
        a, box = shape_mask(kind, h); g = cv2.GaussianBlur(a, (0, 0), max(3.0, .028 * box[1]))          # G: the blurred mask (rim and halo)
        _SH[k] = (a, g, box)
    return _SH[k]

# ------------------------------------------------------------------------------------------------------------------- footage
class Footage:
    """a pre-cut clip (grey, 1920x1080, 30 fps, all-intra) read by frame index"""
    def __init__(self, path): self.cap = cv2.VideoCapture(path); assert self.cap.isOpened(), path; self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.pos = -1; self.last = None
    def get(self, i):
        i = int(min(self.n - 1, max(0, i)))
        if i == self.pos and self.last is not None: return self.last
        if i != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = self.cap.read(); self.pos = i
        if ok: self.last = (f[..., 0] if f.ndim == 3 else f).astype(np.float32) / 255
        return self.last
    def close(self): self.cap.release()

SHADOW = np.array(bgr((26, 22, 30)), np.float32) / 255; HIGH = np.array(bgr((247, 240, 229)), np.float32) / 255
def tone(g):
    """black and white print: a little contrast, the highlights lifted toward the paper, the faintest cool shadow / warm highlight split"""
    g = np.clip((g - .03) / .93, 0, 1); g = g * g * (3 - 2 * g) * .35 + g * .65; g = g * .9
    return SHADOW + (HIGH - SHADOW) * g[..., None]

# ------------------------------------------------------------------------------------------------------------------- the outside (first exposure): pale ground with drifting mist
_yy, _xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
GROUND = (np.array(bgr((243, 239, 232)), np.float32) / 255 * (1 - .05 * np.clip(((_xx / (W / 4)) * .6 + (_yy / (H / 4)) * .7), 0, 1.3))[..., None])
def outside(t):
    q = 4; M = np.array([[1 / 9.0, 0, t * .9], [0, 1 / 9.0, t * .25]], np.float32)
    mist = cv2.warpAffine(lt.LOWF, M, (W // q, H // q), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    g = GROUND * (1 + .011 * mist[..., None]); return cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)

# ------------------------------------------------------------------------------------------------------------------- one frame
def _warp_into(src, cx, cy, scale, out_shape=(H, W), interp=cv2.INTER_LINEAR):
    """place src (centred) at screen (cx, cy) with scale"""
    h, w = src.shape[:2]; M = np.array([[scale, 0, cx - scale * w / 2], [0, scale, cy - scale * h / 2]], np.float32)
    return cv2.warpAffine(src, M, (out_shape[1], out_shape[0]), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def lamp(frame, x, y, a, r=46):
    """a warm lamp: soft glow plus a hot core (the only colour in the double exposures)"""
    if a <= .01: return
    R = int(r * 3); x0, y0 = int(x) - R, int(y) - R; yy, xx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32); d2 = ((xx - R - (x - int(x))) ** 2 + (yy - R - (y - int(y))) ** 2)
    glow = np.exp(-d2 / (2 * r * r))[..., None] * np.array(bgr((255, 172, 92)), np.float32) / 255 * .55 + np.exp(-d2 / (2 * (r * .16) ** 2))[..., None] * np.array(bgr((255, 226, 168)), np.float32) / 255
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if cx1 <= cx0 or cy1 <= cy0: return
    g = glow[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] * a; sub = frame[cy0:cy1, cx0:cx1]; sub[:] = 1 - (1 - sub) * (1 - np.clip(g, 0, 1))

def track(keys, t):
    """keys: [(t, cx, cy, h)] -> eased values at t"""
    if t <= keys[0][0]: return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1: e = sm5((t - t0) / max(1e-6, t1 - t0)); return [x + (y - x) * e for x, y in zip(a, b)]
    return keys[-1][1:]

def render(spec, t, readers):
    """spec: dict(t0, t1, layers=[dict(shape, clip, ss, speed, t_in, t_out, keys=[(t, cx, cy, h)], fill=(zoom, fx, fy), lamps=[(fx, fy, t_on)])], labels=[...], quote=...)
    t: film time.  Returns float32 BGR 0..1."""
    out = outside(t); F = np.zeros((H, W, 3), np.float32); Mtot = np.zeros((H, W), np.float32); Gtot = np.zeros((H, W), np.float32); dark = np.zeros((H, W), np.float32)
    for L in spec["layers"]:
        if not (L["t_in"] - .01 <= t <= L["t_out"] + .01): continue
        a_in = ramp(t, L["t_in"], L["t_in"] + L.get("fade", .9)) if L.get("fade_in", True) else 1.0; a_out = 1 - ramp(t, L["t_out"] - L.get("fade", .9), L["t_out"]) if L.get("fade_out", True) else 1.0; al = min(a_in, a_out)
        if al <= .002: continue
        cx, cy, hh = track(L["keys"], t); breathe = 1 + .006 * math.sin((t - L["t_in"]) * 2 * math.pi / 5.5)
        mask, G, box = get_shape(L["shape"], L.get("base_h", 800)); sc = hh / L.get("base_h", 800) * breathe
        if L["shape"].startswith("text:"): sc = min(sc, 1700 * W / 1920 / box[0] * breathe)               # a word always fits the frame (1700 px at the episode's 1920)
        R = _warp_into(mask, cx, cy, sc); Gs = _warp_into(G, cx, cy, sc)
        # the fill: footage frame, sized to cover the shape box, moving at 0.7 of the outline's motion
        fr = readers(L["clip"]).get((t - L["t_in"]) * 30)
        if fr is None: continue
        z, fx, fy = L.get("fill", (1.0, .5, .5)); k0 = L["keys"][0]; c0x, c0y, h0 = k0[1], k0[2], k0[3]
        fs = max(box[0] * sc * 1.08 / fr.shape[1], box[1] * sc * 1.08 / fr.shape[0]) * z * (hh / h0) ** -.3 * (1 + .012 * (t - L["t_in"]))
        pcx = c0x + (cx - c0x) * .7 + (fx - .5) * fr.shape[1] * fs * -1; pcy = c0y + (cy - c0y) * .7 + (fy - .5) * fr.shape[0] * fs * -1
        fill = tone(_warp_into(fr, pcx, pcy, fs))
        # develop: the shape stands dark, a shutter click, the picture prints in from the bottom
        dv = L.get("develop")
        if dv is not None:
            p = eout((t - dv) / .95); top = cy + box[1] * sc * .62 - p * box[1] * sc * 1.4; ys = np.arange(H, dtype=np.float32)
            dev = np.clip((ys - top) / (box[1] * sc * .25), 0, 1)[:, None]; dark = np.maximum(dark, R * al * (1 - dev) * ramp(t, L["t_in"], L["t_in"] + .35)); fill = fill * dev[..., None] + (1 - dev[..., None]) * np.array(bgr(PLUM_DK), np.float32) / 255 * 1.4
        rim = (.52 + .48 * np.clip((Gs - .5) * 2.2, 0, 1))[..., None]                                      # the inner rim darkens
        fill = fill * rim
        for (lx, ly, lt_on) in L.get("lamps", []):
            lamp(fill, cx + (lx - .5) * box[0] * sc, cy + (ly - .5) * box[1] * sc, ramp(t, lt_on, lt_on + .8) * (.85 + .15 * math.sin(t * 2.1 + lx * 9)))
        m = R * al
        F = F * (1 - m[..., None]) + (F + fill - F * fill) * (m * Mtot)[..., None] + fill * (m * (1 - Mtot))[..., None]                      # superimposition: screen where two windows overlap
        Mtot = 1 - (1 - Mtot) * (1 - m); Gtot = np.maximum(Gtot, Gs * al)
    Fn = F / np.maximum(Mtot, 1e-4)[..., None] * np.minimum(1, Mtot * 1e4)[..., None]
    halo = (Gtot * (1 - Mtot))[..., None]; out = out * (1 - .16 * halo)                                    # a faint shadow around the window
    out = out * (1 - Mtot[..., None]) + Fn * Mtot[..., None]
    # type: labels (mono, quiet) and an optional quote typed as it is spoken
    for lab in spec.get("labels", []):
        a = ramp(t, spec["t0"] + .5, spec["t0"] + 1.2) * (1 - ramp(t, spec["t1"] - .6, spec["t1"] - .1))
        lt.put_text(out, lab[0], "JetBrainsMono-Medium", 19, lab[1], lab[2], (118, 104, 114), a, .14, anchor=lab[3] if len(lab) > 3 else "l")
    q = spec.get("quote")
    if q:
        a = ramp(t, q["t_on"] - .2, q["t_on"] + .4) * (1 - ramp(t, spec["t1"] - .6, spec["t1"] - .1))
        lt.put_text(out, q["header"], "JetBrainsMono-Medium", 20, q["x"], q["y"] - 70, (118, 104, 114), a, .14)
        lt.rect(out, q["x"], q["y"] - 34, q["x"] + 90 * a, q["y"] - 31, GOLD)
        for (wt, wx, wy, word) in q["words"]: lt.put_text(out, word, "PlayfairDisplay_400Regular_Italic", 46, q["x"] + wx, q["y"] + wy, INK, a * ramp(t, wt - .05, wt + .14))
        if q.get("source"): lt.put_text(out, q["source"], "Montserrat_500Medium", 20, q["x"], q["y"] + q["h"] + 18, (118, 104, 114), a)
    return out

def layout_quote(words, maxw=760, size=46, lh=64):
    """words [(t, word)] -> [(t, x, y, word)] wrapped to maxw px; also returns the block height"""
    f = font("PlayfairDisplay_400Regular_Italic", size); sp = f.getlength(" "); x = y = 0; out = []
    for t, w in words:
        lw = f.getlength(w)
        if x + lw > maxw and x > 0: x = 0; y += lh
        out.append((t, x, y, w)); x += lw + sp
    return out, y + lh
