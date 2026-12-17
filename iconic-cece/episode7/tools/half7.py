"""Halftone press-proof engine for Episode Seven, Chapter 3 ("Learning What the Room Will Hear").
Newsprint grammar (lemo-opuscar "halftone-dossier", used as a *press proof*, never as a case file): cream paper, tone made of dots whose size follows the image, screens at their own angles,
headline type printed with a misregistered second plate, numbered exhibits that slam on the spoken words, dot-field transitions, and one rubber stamp.  Cells are never smaller than 14 px at 1080p (no moire).
Every dot is computed from a precomputed lattice (distance to the cell centre + the cell centre's pixel), so a frame is a handful of array operations."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, FPS, PH, GOLD, CREAM, PLUM, MAG, INK
from e7lib import *

INKP = bgr01((44, 20, 50)); GOLDC = bgr01((222, 170, 70)); MAGC = bgr01((190, 30, 112)); CYAN = bgr01((0, 150, 200)); YEL = bgr01((250, 205, 40)); PAPER = (247, 240, 224)

class Lat:
    """a screen: for every pixel its distance to the cell centre (in cells) and the pixel position of that centre"""
    _c = {}
    def __init__(self, w, h, pitch, angle, ox=0.0, oy=0.0):
        key = (w, h, round(pitch, 2), round(angle, 2), round(ox, 1), round(oy, 1))
        if key in Lat._c: self.__dict__ = Lat._c[key].__dict__; return
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a = math.radians(angle); c, s = math.cos(a), math.sin(a)
        u = ((xx - ox) * c + (yy - oy) * s) / pitch; v = (-(xx - ox) * s + (yy - oy) * c) / pitch
        iu = np.floor(u); iv = np.floor(v); fu = u - iu - .5; fv = v - iv - .5
        self.d = np.sqrt(fu * fu + fv * fv).astype(np.float32); self.pitch = pitch
        cu = (iu + .5) * pitch; cv_ = (iv + .5) * pitch
        self.cx = (cu * c - cv_ * s + ox).astype(np.float32); self.cy = (cu * s + cv_ * c + oy).astype(np.float32)
        if len(Lat._c) > 24: Lat._c.pop(next(iter(Lat._c)))
        Lat._c[key] = self

def dots(cov, lat, gain=1.0, aa=None):
    """cov 0..1 coverage image (frame size) -> ink 0..1 with round dots; coverage is read at each cell's centre"""
    c = cv2.remap(cov.astype(np.float32), lat.cx, lat.cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    r = .7071 * np.sqrt(np.clip(c * gain, 0, 1)); aa = aa or (1.1 / lat.pitch)
    return np.clip((r - lat.d) / aa + .5, 0, 1)

def newsprint(w=W, h=H, seed=7):
    return paper(h, w, PAPER, seed=seed, mottle=.06, fibre=.05, laid=0.0)

def over(img, ink, col, a=1.0):
    k = (ink * a)[..., None]; img[:] = img * (1 - k) + np.asarray(col, np.float32) * k

def mul(img, ink, col, a=1.0):
    k = (ink * a)[..., None]; img[:] = img * (1 - k) + img * np.asarray(col, np.float32) * k

def photo_cov(pid, crop, w, h, gamma=1.0, lift=0.0, flip=False):
    """coverage (dark = ink) of a crop of the supplied photograph, fitted to w x h.  crop = (fx, fy, fw): centre and width as fractions of the image"""
    im = cv2.imread(f"{PH}/{pid}.jpg"); ih, iw = im.shape[:2]; fx, fy, fw = crop; cw = int(iw * fw); ch = int(cw * h / w)
    x0 = int(np.clip(fx * iw - cw / 2, 0, iw - cw)); y0 = int(np.clip(fy * ih - ch / 2, 0, ih - ch)); c = im[y0:y0 + ch, x0:x0 + cw]
    c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC)
    if flip: c = c[:, ::-1]
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; g8 = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4)).apply((g * 255).astype(np.uint8)).astype(np.float32) / 255
    tone = np.clip(g8 * 1.05 + lift, 0, 1) ** gamma; return 1 - tone, c.astype(np.float32) / 255

# ------------------------------------------------------------------------------------------------ headline plate: heavy slab, a second plate offset, dot edges
def slab_mask(s, size, w=W, h=H, cx=None, cy=None, rot=0.0, track=0.0, fname="AlfaSlabOne_Regular"):
    a, asc, wd = text_mask(s, fname, size, track, pad=10); m = np.zeros((h, w), np.float32); hh, ww = a.shape
    x0 = int((w / 2 if cx is None else cx) - ww / 2); y0 = int((h / 2 if cy is None else cy) - hh / 2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x0 + ww), min(h, y0 + hh)
    if X1 > X0 and Y1 > Y0: m[Y0:Y1, X0:X1] = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    if rot:
        M = cv2.getRotationMatrix2D(((w / 2 if cx is None else cx), (h / 2 if cy is None else cy)), rot, 1.0); m = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR)
    return m

def scale_about(m, s, cx, cy, w=W, h=H):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]]); return cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR)

# ------------------------------------------------------------------------------------------------ shots
class Numerals:
    """three exhibits slammed on the spoken words: 01 RHYTHM, 02 EMPHASIS, 03 THE MOMENT; the dot field behind pulses on the bar"""
    def __init__(self, hits, bar_t0=0.0, bar=2.79, beat=.698, words=("RHYTHM", "EMPHASIS", "THE MOMENT"), head=("STAND-UP", "COMEDY"), head_t=None):
        self.head = head; self.head_t = head_t; self.hits = hits; self.t0 = bar_t0; self.bar = bar; self.beat = beat; self.words = words
        self.paper = newsprint(); self.lat = Lat(W, H, 22, 45); self.lat2 = Lat(W, H, 22, 15)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.xx, self.yy = xx, yy
        self.cols = [(W * .20, H * .46), (W * .50, H * .46), (W * .80, H * .46)]
    def frame(self, t):
        img = self.paper.copy()
        # the field: a gentle gradient of coverage that swells with each beat, strongest right after a hit
        ph = ((t - self.t0) % self.beat) / self.beat; pulse = math.exp(-ph * 4.2); bar_ph = ((t - self.t0) % self.bar) / self.bar; bar_sw = math.exp(-bar_ph * 2.4)
        n = sum(1 for h_ in self.hits if t >= h_)
        cov = (.16 + .12 * pulse + .10 * bar_sw) * (.55 + .45 * np.sin(self.xx / 360.0 + t * .35) * np.cos(self.yy / 300.0))[..., ] * np.clip(.35 + (self.xx / W), .35, 1.0)
        mul(img, dots(cov, self.lat, 1.0), bgr01((120, 150, 190)), .55)
        for k, (hx, (cx, cy)) in enumerate(zip(self.hits, self.cols)):
            if t < hx: continue
            a = t - hx; s = 1 + (1 - back(a / .22, 1.9)) * 0 + max(0, 1 - a / .22) * .55; sh = max(0, 1 - a / .5)
            num = f"{k + 1:02d}"; rot = (-3, 2, -2)[k]
            m = slab_mask(num, 340, cx=cx, cy=cy - 30, rot=rot); m = scale_about(m, s, cx, cy)
            edge = dots(cv2.GaussianBlur(m, (0, 0), 7), self.lat, 1.0); solid = np.clip(m * 1.4 - .25, 0, 1)
            sh_off = (22 + 16 * sh, 14 + 10 * sh)
            sd = np.roll(np.roll(np.maximum(edge * 0, cv2.GaussianBlur(m, (0, 0), 1.2)), int(sh_off[1]), 0), int(sh_off[0]), 1)
            mul(img, dots(sd * .9 + 0, self.lat2, 1.0), GOLDC, .95); mul(img, sd * 0, GOLDC, 0)
            over(img, np.maximum(solid * .95, edge * (1 - solid)), INKP if k != 1 else MAGC, 1.0)
            # the word on a plate under the numeral
            wm = slab_mask(self.words[k], 60 if len(self.words[k]) < 9 else 52, cx=cx, cy=cy + 250, fname="Montserrat_700Bold", track=.12); wm = scale_about(wm, 1, cx, cy)
            over(img, wm, INKP, min(1, a / .12))
            put_text(img, "EXHIBIT", "Montserrat_600SemiBold", 30, cx, cy - 270, (74, 32, 72), alpha=min(1, a / .2), track=.4, anchor="c")
        if self.head and self.head_t is not None and t < self.hits[0] - .1:
            a = ramp(t, self.head_t, self.head_t + .5) * (1 - ramp(t, self.hits[0] - .45, self.hits[0] - .1)); s_ = 1 + (1 - eout((t - self.head_t) / .5)) * .25
            for i, ln in enumerate(self.head):
                m = scale_about(slab_mask(ln, 250, cy=H / 2 + (i - .5) * 270, rot=-2), s_, W / 2, H / 2); edge = dots(cv2.GaussianBlur(m, (0, 0), 6), self.lat, 1.0); solid = np.clip(m * 1.4 - .25, 0, 1)
                sd = np.roll(np.roll(cv2.GaussianBlur(m, (0, 0), 1.2), 16, 0), 20, 1); mul(img, dots(sd * .9, self.lat2, 1.0), GOLDC, .95 * a); over(img, np.maximum(solid * .95, edge * (1 - solid)), INKP, a)
        # crop marks and a folio, so it reads as a proof sheet
        for (x, y) in ((60, 60), (W - 60, 60), (60, H - 60), (W - 60, H - 60)):
            over(img, line_mask(H, W, (x - 26, y), (x + 26, y), 3) + line_mask(H, W, (x, y - 26), (x, y + 26), 3), INKP, .85)
        put_text(img, "PRESS PROOF · TOO SOON TO PRINT", "Montserrat_600SemiBold", 26, W / 2, H - 52, (74, 32, 72), alpha=.7, track=.35, anchor="c")
        return np.clip(img, 0, 1)

class Newsprint:
    """the supplied portrait as a one-ink halftone.  mode 'swell': dots grow from nothing to the image's own tone; mode 'beat': dots pulse on the beat; mode 'still': the image as it is"""
    def __init__(self, pid, crop, pitch=14, angle=45, flip=False, label=None, ink=INKP, bg=None):
        self.cov, self.col = photo_cov(pid, crop, W, H, gamma=1.0, flip=flip); self.pitch = pitch; self.angle = angle; self.lat = Lat(W, H, pitch, angle); self.paper = newsprint(); self.label = label; self.ink = ink
        self.pid = pid; self.crop = crop; self.flip = flip
    def frame(self, t, swell=1.0, push=0.0, beat_pulse=0.0, hot=None):
        img = self.paper.copy(); cov = self.cov
        if push: cov = warp_view(cov, W / 2, H / 2, 1 + push, border=cv2.BORDER_REFLECT)
        g = swell * (1 + beat_pulse); ink = dots(cov, self.lat, g)
        over(img, ink, self.ink, .96)
        return np.clip(img, 0, 1)

class SnapZoom:
    """zoom into the print until a single dot fills the frame; it ignites gold and the field follows"""
    def __init__(self, pid, crop, cx_f, cy_f, base_pitch=14):
        self.cov, _ = photo_cov(pid, crop, W, H); self.paper = newsprint(); self.cx = cx_f * W; self.cy = cy_f * H; self.bp = base_pitch
    def frame(self, t, zoom, ignite=0.0, gold_r=0.0):
        z = max(1.0, zoom); view = warp_view(self.cov, self.cx, self.cy, 1.0, border=cv2.BORDER_REFLECT)          # the *image* stays put; the screen's pitch scales (we zoom into the printed matter)
        pitch = self.bp * z; lat = Lat(W, H, pitch, 45, ox=W / 2 + (self.cx - W / 2) * 0, oy=H / 2)
        # to make the zoom read as a push into the same print, sample the image through a zoom about the chosen point
        cov = warp_view(self.cov, self.cx, self.cy, z, border=cv2.BORDER_REFLECT)
        img = self.paper.copy(); ink = dots(cov, lat, 1.0)
        # gold field: distance from the screen centre in screen px
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - W / 2, yy - H / 2); gm = np.clip((gold_r - r) / 40 + .5, 0, 1) if gold_r > 0 else np.zeros_like(r)
        over(img, ink * (1 - gm), INKP, .96); over(img, ink * gm, GOLDC, 1.0)
        if ignite > 0:
            glow = np.exp(-(r / (pitch * .9)) ** 2) * ignite; img = img + glow[..., None] * bgr01((255, 214, 120)) * .55
        return np.clip(img, 0, 1)

class Proofs:
    """two press proofs of the same photograph side by side: the black plate alone, then all four plates with colour bars and registration marks (a slow pan)"""
    def __init__(self, pid, crop):
        pw, ph = 760, 940; self.pw, self.ph = pw, ph; self.paper = newsprint(); self.pid = pid
        self.cov, self.col = photo_cov(pid, crop, pw, ph, gamma=1.0); self.big = None
        self.CW, self.CH = 2 * W + 360, H
        c = self.col; k = 1 - c.max(-1); den = np.maximum(1 - k, 1e-3); self.cC = np.clip((1 - c[..., 2] - k) / den, 0, 1); self.cM = np.clip((1 - c[..., 1] - k) / den, 0, 1); self.cY = np.clip((1 - c[..., 0] - k) / den, 0, 1); self.cK = np.clip(k * 1.0 + 0, 0, 1)
        self.lat = {n: Lat(pw, ph, 13, a) for n, a in (("c", 15), ("m", 75), ("y", 0), ("k", 45))}
    def frame(self, t, pan, reveal=1.0):
        W2 = self.CW; canvas = newsprint(W2, H, seed=9); pw, ph = self.pw, self.ph
        def sheet(x0, color):
            y0 = (H - ph) // 2 - 20; pap = np.zeros((ph, pw, 3), np.float32) + bgr01((252, 247, 236))
            if color:
                for n, cov, ink in (("y", self.cY, YEL), ("m", self.cM, MAGC), ("c", self.cC, CYAN)):
                    mul(pap, dots(cov, self.lat[n], 1.0), ink, 1.0)
                mul(pap, dots(self.cK * .8, self.lat["k"], 1.0), bgr01((40, 24, 40)), 1.0)
            else: over(pap, dots(self.cov, self.lat["k"], 1.0), INKP, .96)
            sub = canvas[y0:y0 + ph, x0:x0 + pw]; sub[:] = pap
            cv2.rectangle(canvas, (x0 - 1, y0 - 1), (x0 + pw, y0 + ph), (.15, .1, .12), 2)
            for (rx, ry) in ((x0 - 46, y0 + ph // 2), (x0 + pw + 46, y0 + ph // 2)):                          # registration targets
                cv2.circle(canvas, (rx, ry), 18, (.1, .08, .1), 2, cv2.LINE_AA); cv2.line(canvas, (rx - 28, ry), (rx + 28, ry), (.1, .08, .1), 2, cv2.LINE_AA); cv2.line(canvas, (rx, ry - 28), (rx, ry + 28), (.1, .08, .1), 2, cv2.LINE_AA)
            return y0
        x_a = 250; x_b = x_a + pw + 330
        y0 = sheet(x_a, False); sheet(x_b, True)
        # colour bars under the colour proof
        for i, c in enumerate((CYAN, MAGC, YEL, bgr01((40, 24, 40)))): cv2.rectangle(canvas, (x_b + i * 80, y0 + ph + 26), (x_b + i * 80 + 70, y0 + ph + 56), tuple(float(v) for v in c), -1)
        put_text(canvas, "BLACK PLATE ALONE", "Montserrat_600SemiBold", 30, x_a, y0 + ph + 60, (74, 32, 72), track=.3, alpha=.85); put_text(canvas, "ALL FOUR PLATES", "Montserrat_600SemiBold", 30, x_b + 340, y0 + ph + 52, (74, 32, 72), track=.3, alpha=.85)
        cx = pan; return canvas[:, int(cx):int(cx) + W].copy() if int(cx) + W <= W2 else canvas[:, -W:].copy()

class Stamp:
    """the portrait held in a screen, and one rubber stamp that slams on the word"""
    def __init__(self, pid, crop, word="WORK"):
        self.np = Newsprint(pid, crop, pitch=15, angle=45); self.word = word
        m = slab_mask(word, 400, rot=-7); self.m = m; self.ring = None
        rng = np.random.default_rng(3); self.tex = (fbm(H, W, 31, ((5, 1.0), (14, .6))) > .35).astype(np.float32) * np.clip(1 - .45 * (fbm(H, W, 32, ((3, 1.0),)) > .72), 0, 1)
        fr = np.zeros((H, W), np.uint8); cv2.rectangle(fr, (int(W * .17), int(H * .27)), (int(W * .83), int(H * .73)), 255, 18, cv2.LINE_AA); cv2.rectangle(fr, (int(W * .185), int(H * .295)), (int(W * .815), int(H * .705)), 255, 5, cv2.LINE_AA)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), -7, 1.0); self.fr = cv2.warpAffine(fr.astype(np.float32) / 255, M, (W, H), flags=cv2.INTER_LINEAR)
    def frame(self, t, hit, push=0.0):
        img = self.np.frame(t, 1.0, push)
        # dim the portrait under the stamp
        a = t - hit
        if a < 0: return img
        s = 1 + max(0, 1 - a / .12) * .9; mk = np.maximum(self.m, self.fr); mk = scale_about(mk, s, W / 2, H / 2) * self.tex
        sx = int(14 * max(0, 1 - a / .35) * math.sin(a * 90)); sy = int(9 * max(0, 1 - a / .35) * math.cos(a * 70))
        if sx or sy: img = np.roll(np.roll(img, sy, 0), sx, 1)
        halo = cv2.GaussianBlur(mk, (0, 0), 26) * min(1, a / .1) * .35; img = img * (1 - halo[..., None] * .5)
        over(img, mk, MAGC, min(1, a / .06)); return np.clip(img, 0, 1)
