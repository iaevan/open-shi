"""Frame compositor for ICONIC: HER STORY - Episode Three (Marla Gibbs).  Everything is drawn in code from the Drive photos.

  python3 render2.py --part B --frames F0 F1 --out part.mp4        render video-only frames [F0, F1)
  python3 render2.py --part B --stills 12.5,80 --outdir d           dump JPEG frames at those times (QA)
Shots: Ken-Burns photos (fit over a blurred fill / full-bleed fill), photo pairs, chapter cards, film cards, EGOT card, typographic cards.
Overlays: lower-thirds, word stacks, kinetic quotes (words appear as they are spoken), big numbers. Grade, vignette and film grain on top."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, json, math, subprocess, zlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from e2common import *
_ctx = ""

HF = 0.25
BGR = lambda c: (c[2], c[1], c[0])
def sstep(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return sstep((t - a) / max(1e-6, b - a))
def env(t, t0, t1, fin=.5, fout=.45): return min(ramp(t, t0, t0 + fin), 1 - ramp(t, t1 - fout, t1))
def wrap(draw, text, fnt, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            test = (line + " " + w).strip()
            if fnt.getlength(test) <= maxw: line = test
            else: out.append(line); line = w
        out.append(line)
    return out
def shadowed(draw_fn, size, blur=6, off=(0, 3), alpha=150):
    lay = Image.new("RGBA", size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(lay))
    sh = Image.new("RGBA", size, (0, 0, 0, 0)); a = lay.split()[3].point(lambda v: int(v * alpha / 255)); sh.paste((0, 0, 0, 255), (0, 0), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); canvas = Image.new("RGBA", size, (0, 0, 0, 0)); canvas.paste(sh, off, sh); canvas.alpha_composite(lay); return canvas
def plum_bg(glow=0.35):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W * .5) / (W * .62)) ** 2 + ((y - H * .46) / (H * .75)) ** 2); k = np.clip(1 - r, 0, 1) ** 1.4
    top = np.array(PLUM, np.float32) * .42; mid = np.array(PLUM, np.float32) * (0.9 + glow * .5)
    return cv2.cvtColor(np.clip(top[None, None, :] * (1 - k[..., None]) + mid[None, None, :] * k[..., None], 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
def load(p): im = cv2.imread(f"{PH}/{pid(p)}.png"); assert im is not None, p; return im
def blurred_bg(im, dark=.36, tint=.2, blur=38):
    h, w = im.shape[:2]; s = max(W / w, H / h); b = cv2.resize(im, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA)
    y0, x0 = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2; b = cv2.GaussianBlur(b[y0:y0 + H, x0:x0 + W], (0, 0), blur).astype(np.float32)
    return np.clip(b * dark + np.array(BGR(PLUM), np.float32) * tint, 0, 255).astype(np.uint8)
def sharp_up(im, s):
    if min(im.shape[:2]) < 600 and s > 1.3: im = cv2.fastNlMeansDenoisingColored(im, None, 4, 4, 5, 15)     # tiny archival scans: soften the JPEG blocks before enlarging
    U = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    if s > 1: bl = cv2.GaussianBlur(U, (0, 0), 1.3); U = cv2.addWeighted(U, 1.4, bl, -.4, 0)
    return U
def drop_shadow(bg, cx, cy, fw, fh, strength=.62):
    m = np.zeros((H, W), np.float32); x0, y0 = int(cx - fw / 2), int(cy - fh / 2) + 16
    m[max(0, y0):max(0, y0 + fh), max(0, x0):max(0, x0 + fw)] = 1; m = cv2.GaussianBlur(m, (0, 0), 30)
    return (bg.astype(np.float32) * (1 - strength * m[..., None])).astype(np.uint8)
def particles(n=70, seed=3):
    rng = np.random.default_rng(seed); return rng.uniform(0, 1, (n, 2)), rng.uniform(.3, 1.0, n), rng.uniform(0, 6.28, n), rng.uniform(1.2, 3.6, n)
def dust_over(f, dust, lt, strength):
    pos, size, ph, spd = dust; ov = np.zeros((H // 4, W // 4), np.float32)
    for (x, y), s, p, v in zip(pos, size, ph, spd):
        yy = (y - lt * .018 * v) % 1.0; xx = (x + .012 * math.sin(lt * .6 + p)) % 1.0
        cv2.circle(ov, (int(xx * W / 4), int(yy * H / 4)), max(1, int(s * 2.2)), .55 + .45 * math.sin(lt * 1.3 + p), -1, cv2.LINE_AA)
    ov = cv2.resize(cv2.GaussianBlur(ov, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * strength * .55
    return np.clip(f.astype(np.float32) + ov * np.array(BGR(GOLD), np.float32)[None, None, :] * .6, 0, 255).astype(np.uint8)
def blend_layer(f, lay, a, x=0, y=0):
    if a <= 0: return f
    h, w = lay.shape[:2]; h = min(h, H - y); w = min(w, W - x)
    if h <= 0 or w <= 0: return f
    al = lay[:h, :w, 3:4].astype(np.float32) / 255 * a; roi = f[y:y + h, x:x + w]
    f[y:y + h, x:x + w] = (roi.astype(np.float32) * (1 - al) + lay[:h, :w, :3][..., ::-1].astype(np.float32) * al).astype(np.uint8); return f
def layer(draw_fn, size=(W, H), blur=10, off=(0, 5), alpha=120): return np.array(shadowed(draw_fn, size, blur=blur, off=off, alpha=alpha))

# default focus (face) of every photo, as fractions of the photo, so zooms move toward the face
FOCUS = {"67": (.5, .17), "68": (.5, .5), "69": (.45, .14), "71": (.55, .2), "72": (.5, .4), "73": (.42, .2), "74": (.37, .14), "75": (.45, .4), "76": (.32, .2),
         "77": (.4, .2), "78": (.45, .17), "79": (.57, .2), "80": (.4, .35), "81": (.47, .25), "82": (.47, .3), "83": (.5, .3), "84": (.4, .4), "85": (.5, .42),
         "87": (.52, .25), "88": (.47, .28), "90": (.5, .13), "91": (.55, .3), "92": (.4, .35), "93": (.5, .4), "94": (.4, .35), "95": (.7, .25), "96": (.5, .3),
         "97": (.5, .3), "98": (.5, .2), "99": (.5, .45), "00": (.45, .35), "01": (.45, .2), "02": (.45, .5), "03": (.5, .3)}

try:                                                                  # focus points of the new library stills (tools/lib_prep.py)
    FOCUS.update({k: (v["fx"], v["fy"]) for k, v in json.load(open(f"{EP}/lib_manifest.json"))["images"].items()})
except FileNotFoundError: pass

# ------------------------------------------------------------------------------------------------ shots
class PhotoShot:
    """One photo with a Ken-Burns move: 'fit' (whole photo over a blurred fill) or 'fill' (full bleed)."""
    def __init__(self, sh): self.sh = sh; self.ready = False
    def prep(self):
        sh = self.sh; p = sh["p"]; im = load(p); h, w = im.shape[:2]; cover = max(W / w, H / h)
        mode = sh.get("mode") or ("fill" if (abs(w / h - 16 / 9) < .3 and cover <= 2.0) else "fit")
        if mode == "fill" and cover > 2.35: mode = "fit"
        self.mode = mode; fx, fy = sh.get("fx"), sh.get("fy"); d = FOCUS.get(p, (.5, .4)); fx = d[0] if fx is None else fx; fy = d[1] if fy is None else fy
        z0, z1 = sh.get("z0"), sh.get("z1")
        if z0 is None: z0, z1 = (1.0, 1.08) if sh.get("z", "in") == "in" else (1.08, 1.0)
        small = min(w, h) < 600
        if small: z0, z1 = [min(1.12, max(1.0, v)) for v in (z0, z1)]
        if mode == "fill": z0, z1 = max(1.0, z0), max(1.0, z1)
        self.z0, self.z1 = z0, z1; zmax = max(z0, z1, 1.0)
        if mode == "fit":
            cxf = sh.get("cx", .5); self.cx = W * cxf; room = sh.get("room"); fh_frac = .86 if not room else (.66 if room == "words" else .74); self.cy = H * (.5 if not room else (.37 if room == "words" else .385))
            sf = min(fh_frac * H / h, (.43 if sh.get("stackside") else .92) * W / w, 2.2)
            bg = blurred_bg(im); fw, fhh = int(w * sf), int(h * sf); bg = drop_shadow(bg, self.cx, self.cy, fw, fhh); self.bg = bg
            U = sharp_up(im, sf * zmax); b = max(3, int(U.shape[1] / 160)); U = cv2.copyMakeBorder(U, b, b, b, b, cv2.BORDER_CONSTANT, value=BGR(CREAM))
            self.U = U; self.uw, self.uh = U.shape[1], U.shape[0]; bz = b / zmax
            self.x0 = self.cx - (fw + 2 * bz) / 2; self.y0 = self.cy - (fhh + 2 * bz) / 2; self.fwb, self.fhb = fw + 2 * bz, fhh + 2 * bz
            self.Px = self.x0 + bz + fx * fw; self.Py = self.y0 + bz + fy * fhh
        else:
            sf = cover; U = sharp_up(im, sf * zmax); self.U = U; self.uw, self.uh = U.shape[1], U.shape[0]
            fw, fhh = w * sf, h * sf; px, py = fx * fw, fy * fhh
            self.x0 = min(0, max(W - fw, W / 2 - px)); self.y0 = min(0, max(H - fhh, H * .45 - py)); self.Px, self.Py = self.x0 + px, self.y0 + py; self.bg = None
        self.zmax = zmax; self.dark = sh.get("dark", 0); self.ready = True
    def render(self, t):
        if not self.ready: self.prep()
        sh = self.sh; u = min(1, max(0, (t - sh["t0"]) / max(.5, sh["t1"] - sh["t0"])))
        z = self.z0 + (self.z1 - self.z0) * (u if self.z1 >= self.z0 else u); k = z / self.zmax
        drift = (1 if (zlib.crc32(sh["p"].encode()) % 2) else -1) * .010 * W * (u - .5)
        M = np.array([[k, 0, self.Px * (1 - z) + self.x0 * z + drift], [0, k, self.Py * (1 - z) + self.y0 * z]], np.float32)
        if self.mode == "fill": f = cv2.warpAffine(self.U, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else: f = self.bg.copy(); cv2.warpAffine(self.U, M, (W, H), dst=f, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        if self.dark: f = (f.astype(np.float32) * (1 - .55 * self.dark)).astype(np.uint8)
        return f
    def close(self):
        if self.ready: self.U = None; self.bg = None; self.ready = False

class VideoShot:
    """A cut-out of a film / interview video ($EP/clips/<clip>.mp4), played silent as b-roll ('vid') or with its own sound as an interview insert ('int').
    'fill' = full bleed (16:9 sources), 'fit' = framed picture over a blurred fill (wide 2.39:1 film frames, or when an overlay needs room)."""
    def __init__(self, sh): self.sh = sh; self.ready = False; self.cap = None; self.last = -9
    def prep(self):
        sh = self.sh; self.cap = cv2.VideoCapture(sh.get("mogpath") or f"{EP}/clips/{sh['clip']}.mp4"); cap = self.cap
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 24.0; self.n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); w, h = int(cap.get(3)), int(cap.get(4)); self.w, self.h = w, h
        ok, fr0 = cap.read(); assert ok, sh["clip"]; self.cur = 0; self.fr = fr0; self.last = 0
        mode = sh.get("mode") or ("fit" if (w / h > 1.95 or w < 700 or w / h < 1.5) else "fill"); self.mode = mode; fx, fy = sh.get("fx"), sh.get("fy"); fx = .5 if fx is None else fx; fy = .42 if fy is None else fy
        z0, z1 = sh.get("z0"), sh.get("z1")
        if z0 is None: z0, z1 = (1.0, 1.06) if sh.get("z", "in") == "in" else (1.06, 1.0)
        self.z0, self.z1 = z0, z1; self.t_start = sh.get("vstart", sh["t0"]) + sh.get("cs", 0.0)
        if mode == "fit":
            self.cx = W * sh.get("cx", .5); room = sh.get("room"); fh_frac = .86 if not room else (.66 if room == "words" else .74); self.cy = H * (.5 if not room else (.37 if room == "words" else .385))
            sf = min(fh_frac * H / h, (.43 if sh.get("stackside") else .92) * W / w, 2.2); self.sf = sf; fw, fhh = int(w * sf), int(h * sf)
            bg = blurred_bg(fr0); self.bg = drop_shadow(bg, self.cx, self.cy, fw, fhh)
        else:
            self.cover = max(W / w, H / h); self.fx, self.fy = fx, fy
        self.ready = True
    def get(self, t):
        i = int(round((t - self.t_start) * self.fps)); i = min(max(i, int(round((self.sh.get("fmin") or 0) * self.fps)), 0), self.n - 1)
        if i == self.last: return self.fr
        if i != self.last + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = self.cap.read()
        if ok: self.fr = fr
        self.last = i; return self.fr
    def render(self, t):
        if not self.ready: self.prep()
        sh = self.sh; u = min(1, max(0, (t - sh["t0"]) / max(.5, sh["t1"] - sh["t0"]))); fr = self.get(t); z = self.z0 + (self.z1 - self.z0) * u
        if self.mode == "fill":
            sc = self.cover * z; px, py = self.fx * self.w * sc, self.fy * self.h * sc
            tx = min(0, max(W - self.w * sc, W / 2 - px)); ty = min(0, max(H - self.h * sc, H * .45 - py)); M = np.array([[sc, 0, tx], [0, sc, ty]], np.float32)
            f = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        else:
            k = 1 + (z - 1) * .5; fw, fhh = int(self.w * self.sf * k), int(self.h * self.sf * k); im = cv2.resize(fr, (fw, fhh), interpolation=cv2.INTER_AREA if self.sf < 1 else cv2.INTER_CUBIC)
            b = max(3, fw // 160); im = cv2.copyMakeBorder(im, b, b, b, b, cv2.BORDER_CONSTANT, value=BGR(CREAM)); f = self.bg.copy()
            x0, y0 = int(self.cx - im.shape[1] / 2), int(self.cy - im.shape[0] / 2); xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + im.shape[1]), min(H, y0 + im.shape[0])
            f[ya:yb, xa:xb] = im[ya - y0:yb - y0, xa - x0:xb - x0]
        if sh.get("dark"): f = (f.astype(np.float32) * (1 - .55 * sh["dark"])).astype(np.uint8)
        return f
    def close(self):
        if self.cap is not None: self.cap.release(); self.cap = None
        self.ready = False; self.fr = None; self.bg = None

class PairShot:
    def __init__(self, sh): self.sh = sh; self.ready = False
    def prep(self):
        ims = [load(p) for p in self.sh["p"]]; self.bg = blurred_bg(ims[0], dark=.3, tint=.22, blur=44); self.items = []
        for i, im in enumerate(ims):
            h, w = im.shape[:2]; rm = self.sh.get("room"); sf = min((.58 if rm else .80) * H / h, .40 * W / w, 2.2); cx = W * (.29 if i == 0 else .71); cy = H * (.5 if not rm else .36)
            self.bg = drop_shadow(self.bg, cx, cy, int(w * sf), int(h * sf), .55); U = sharp_up(im, sf * 1.06); b = max(3, int(U.shape[1] / 150)); U = cv2.copyMakeBorder(U, b, b, b, b, cv2.BORDER_CONSTANT, value=BGR(CREAM))
            self.items.append((U, cx, cy))
        self.ready = True
    def render(self, t):
        if not self.ready: self.prep()
        sh = self.sh; u = min(1, max(0, (t - sh["t0"]) / max(.5, sh["t1"] - sh["t0"]))); f = self.bg.copy()
        for i, (U, cx, cy) in enumerate(self.items):
            z = (1.0 + .05 * u) / 1.06 if i == 0 else (1.05 - .05 * u) / 1.06; a = ramp(t, sh["t0"] + .15 * i, sh["t0"] + .7 + .25 * i)
            M = np.array([[z, 0, cx - U.shape[1] * z / 2 + (1 - a) * (-60 if i == 0 else 60)], [0, z, cy - U.shape[0] * z / 2]], np.float32)
            tmp = f.copy(); cv2.warpAffine(U, M, (W, H), dst=tmp, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT); f = cv2.addWeighted(f, 1 - a, tmp, a, 0)
        return f
    def close(self):
        if self.ready: self.bg = None; self.items = []; self.ready = False

class CardShot:
    """chap / film / names / title0 / txtfm / egot: all typography drawn here."""
    def __init__(self, sh): self.sh = sh; self.k = sh["k"]; self.t0 = sh["t0"]; self.t1 = sh["t1"]; self.ready = False
    def prep(self):
        sh = self.sh; k = self.k; self.dust = particles(seed=zlib.crc32(sh["a"].encode()) % 97); self.L = {}; L = self.L
        if k in ("chap", "names", "title0"):
            im = load(sh.get("bg", "75")); self.bg = blurred_bg(im, dark=.30 if k == "chap" else .26, tint=.2); self.bg_big = cv2.resize(self.bg, None, fx=1.08, fy=1.08, interpolation=cv2.INTER_LINEAR)
        elif k == "film":
            im = load(sh["p"]); self.bg = blurred_bg(im, dark=.22, tint=.26, blur=46)
            h, w = im.shape[:2]; sf = min(.80 * H / h, .38 * W / w, 2.2); cx, cy = W * .745, H * .5
            self.bg = drop_shadow(self.bg, cx, cy, int(w * sf), int(h * sf), .6); U = sharp_up(im, sf); b = max(3, int(U.shape[1] / 150)); self.photo = cv2.copyMakeBorder(U, b, b, b, b, cv2.BORDER_CONSTANT, value=BGR(CREAM)); self.pc = (cx, cy)
        else: self.bg = plum_bg(.45)
        if k == "chap":
            def d1(d): draw_tracked(d, (W / 2, 380), "MARLA GIBBS", MS(32), GOLD + (255,), tracking=14, anchor="m")
            def d2(d):
                fs = 110 if len(sh["title"]) < 26 else 92; lines = wrap(d, sh["title"], PF(fs), 1560); y = 450
                if ": " in sh["title"] and len(sh["title"]) > 28: t1, t2 = sh["title"].split(": ", 1); lines = [t1 + ":", t2]        # break after the colon, not before the last word
                for ln in lines: draw_tracked(d, (W / 2, y), ln, PF(fs), CREAM + (255,), anchor="m"); y += int(fs * 1.25)
            def d3(d): draw_tracked(d, (W / 2, 1000), "ICONIC: HER STORY", MS(22), CREAM + (170,), tracking=12, anchor="m")
            L.update(a=layer(d1), b=layer(d2), c=layer(d3))
        elif k == "film":
            small = sh.get("small") or len(sh["title"]) > 18
            def d1(d): draw_tracked(d, (150, 330 if not small else 300), sh["kick"], MS(28), GOLD + (255,), tracking=8)
            def d2(d):
                fs = 112 if not small else 78
                while fs > 60 and len(sh["title"]) < 20 and PF(fs).getlength(sh["title"]) + 2 * len(sh["title"]) > 880: fs -= 4           # a short title stays on one line and stops before the photo
                lines = wrap(d, sh["title"], PF(fs), 880); y = 390 if not small else 360
                for ln in lines: draw_tracked(d, (150, y), ln, PF(fs), CREAM + (255,), tracking=2); y += int(fs * 1.2)
                self.title_bottom = y
            def d3(d): draw_tracked(d, (150, self.title_bottom + 40), sh["sub"], MS(30), CREAM + (235,), tracking=7)
            L.update(a=layer(d1), b=layer(d2)); L.update(c=layer(d3))
        elif k == "names":
            def d1(d): draw_tracked(d, (W / 2, 280), sh["kick"], MS(30), GOLD + (255,), tracking=12, anchor="m")
            L["a"] = layer(d1)
            for i, nm in enumerate(sh["lines"]):
                fs = 150
                while fs > 60 and text_w(PF(fs), nm, round(8 * fs / 150)) > W - 280: fs -= 4                        # a long name shrinks to fit the frame
                def dd(d, nm=nm, i=i, fs=fs): draw_tracked(d, (W / 2, 400 + i * 190 + (150 - fs) * 0.45), nm, PF(fs), CREAM + (255,), tracking=round(8 * fs / 150), anchor="m")
                L[f"n{i}"] = layer(dd)
        elif k == "title0":
            def d1(d): draw_tracked(d, (W / 2, 330), "THE POWER OF", MS(46), CREAM + (230,), tracking=22, anchor="m")
            def d2(d): wd = draw_tracked(d, (W / 2 - 330, 430), "BEING", PF(230), CREAM + (255,), tracking=8, anchor="m")
            def d3(d): draw_tracked(d, (W / 2 + 390, 430), "SEEN", PF(230), GOLD + (255,), tracking=8, anchor="m")
            def d4(d): draw_tracked(d, (W / 2, 840), "VIOLA DAVIS", MS(34), GOLD + (255,), tracking=16, anchor="m")
            L.update(a=layer(d1), b=layer(d2), c=layer(d3), e=layer(d4))
        elif k == "txtfm":
            def d1(d): draw_tracked(d, (W / 2, 150), "FINDING ME", PF(190), GOLD + (255,), tracking=10, anchor="m")
            L["a"] = layer(d1)
            rows = [("Not finding fame.", CREAM, PFI(88)), ("Not finding success.", CREAM, PFI(88)), ("Not finding the approval of the world.", CREAM, PFI(88)), ("Finding yourself.", GOLD, PF(124))]
            for i, (tx, col, fnt) in enumerate(rows):
                def dd(d, tx=tx, col=col, fnt=fnt, i=i): draw_tracked(d, (W / 2, 420 + i * 125 + (30 if i == 3 else 0)), tx, fnt, col + (255,), anchor="m")
                L[f"r{i}"] = layer(dd)
        elif k == "credits":
            lg = Image.open(os.path.join(HERE, "..", "..", "brand", "kit", "logos-png", "ICONIC_logo_horizontal_for-dark-bg.png")).convert("RGBA"); lw = 640; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0)); canvas.alpha_composite(lg, ((W - lw) // 2, 170)); L["logo"] = np.array(canvas)
            rows = [("EXECUTIVE PRODUCERS", "Angelia Stone  &  Cheryl Pullins"), ("NARRATED BY", "Cheryl Pullins"), ("PRESENTED BY", "HOPE Media Group")]
            for i, (kk, vv) in enumerate(rows):
                def dd(d, kk=kk, vv=vv, i=i):
                    y = 410 + i * 190; draw_tracked(d, (W / 2, y), kk, MS(25), GOLD + (255,), tracking=10, anchor="m"); draw_tracked(d, (W / 2, y + 48), vv, PF(60), CREAM + (255,), anchor="m")
                L[f"r{i}"] = layer(dd)
        elif k == "egot":
            tiles = [("E", "EMMY", "2015", "How to Get Away with Murder"), ("G", "GRAMMY", "2023", "Finding Me  ·  audiobook"), ("O", "OSCAR", "2017", "Fences"), ("T", "TONY", "2001  ·  2010", "King Hedley II  ·  Fences")]
            def d0(d): draw_tracked(d, (W / 2, 120), "AN EGOT WINNER", MS(34), GOLD + (255,), tracking=16, anchor="m")
            L["head"] = layer(d0)
            for i, (le, nm, yr, sub) in enumerate(tiles):
                def dd(d, le=le, nm=nm, yr=yr, sub=sub, i=i):
                    x = 130 + i * 415; d.rounded_rectangle((x, 230, x + 370, 880), 26, fill=(20, 10, 22, 150), outline=GOLD + (255,), width=3)
                    draw_tracked(d, (x + 185, 250), le, PF(280), GOLD + (255,), anchor="m"); draw_tracked(d, (x + 185, 620), nm, MS(36), CREAM + (255,), tracking=12, anchor="m")
                    draw_tracked(d, (x + 185, 690), yr, PF(58), CREAM + (255,), anchor="m")
                    for j, ln in enumerate(wrap(d, sub, PFI(32), 330)): draw_tracked(d, (x + 185, 780 + j * 40), ln, PFI(32), CREAM + (215,), anchor="m")
                L[f"t{i}"] = layer(dd, blur=8)
        self.ready = True
    def render(self, t):
        if not self.ready: self.prep()
        k = self.k; lt = t - self.t0; dur = self.t1 - self.t0; L = self.L; sh = self.sh; fade_out = 1 - ramp(lt, dur - .5, dur)
        if k == "chap":
            f = cv2.resize(self.bg_big, None, fx=1, fy=1) if False else None
            z = 1 + .05 * min(1, lt / dur); M = np.array([[z, 0, W * .5 * (1 - z)], [0, z, H * .5 * (1 - z)]], np.float32); f = cv2.warpAffine(self.bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            f = blend_layer(f, L["a"], ramp(lt, .35, .9) * fade_out); f = blend_layer(f, L["b"], ramp(lt, .7, 1.4) * fade_out); f = blend_layer(f, L["c"], ramp(lt, 1.2, 2.0) * .8 * fade_out)
            ww = int(ramp(lt, 1.0, 2.2) * 360)
            if ww > 2: cv2.line(f, (W // 2 - ww // 2, 352), (W // 2 + ww // 2, 352), BGR(GOLD), 2, cv2.LINE_AA)
            return dust_over(f, self.dust, lt, .5)
        if k == "film":
            f = self.bg.copy(); U = self.photo; a = ramp(lt, .2, .9); x = int(self.pc[0] - U.shape[1] / 2 + (1 - a) * 90); y = int(self.pc[1] - U.shape[0] / 2)
            tmp = f.copy(); M = np.array([[1, 0, x], [0, 1, y]], np.float32); cv2.warpAffine(U, M, (W, H), dst=tmp, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT); f = cv2.addWeighted(f, 1 - a, tmp, a, 0)
            f = blend_layer(f, L["a"], ramp(lt, .25, .8) * fade_out); f = blend_layer(f, L["b"], ramp(lt, .5, 1.2) * fade_out); f = blend_layer(f, L["c"], ramp(lt, 1.0, 1.7) * fade_out)
            ww = int(ramp(lt, .9, 1.9) * 300); yy = (330 if not (sh.get("small") or len(sh["title"]) > 18) else 300) - 22
            if ww > 2: cv2.line(f, (150, yy), (150 + ww, yy), BGR(GOLD), 2, cv2.LINE_AA)
            return dust_over(f, self.dust, lt, .6)
        if k == "names":
            f = dust_over(cv2.warpAffine(self.bg, np.array([[1.02, 0, -20], [0, 1.02, -10]], np.float32), (W, H)), self.dust, lt, .8); f = blend_layer(f, L["a"], ramp(lt, .3, .9) * fade_out)
            for i, tt in enumerate(sh["times"]): f = blend_layer(f, L[f"n{i}"], ramp(t, tt - .1, tt + .55) * fade_out)
            return f
        if k == "title0":
            z = 1 + .035 * min(1, lt / 12); M = np.array([[z, 0, W * .5 * (1 - z)], [0, z, H * .5 * (1 - z)]], np.float32); f = cv2.warpAffine(self.bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            f = dust_over(f, self.dust, lt, 1.0); T = sh["times"]
            f = blend_layer(f, L["a"], ramp(t, T[0] - .05, T[0] + .6) * fade_out); f = blend_layer(f, L["b"], ramp(t, T[3] - .05, T[3] + .6) * fade_out)
            gold = ramp(t, T[4] - .05, T[4] + .5) * fade_out; f = blend_layer(f, L["c"], gold)
            pul = np.clip(1 - abs(t - sh["t_seen2"] - .15) / .5, 0, 1)
            if pul > 0: f = np.clip(f.astype(np.float32) + pul * 26, 0, 255).astype(np.uint8)
            return blend_layer(f, L["e"], ramp(t, T[4] + .8, T[4] + 1.6) * .9 * fade_out)
        if k == "txtfm":
            f = dust_over(self.bg, self.dust, lt, .9); T = sh["times"]
            f = blend_layer(f, L["a"], ramp(t, T[0] - .1, T[0] + .7) * fade_out)
            for i in range(4): f = blend_layer(f, L[f"r{i}"], ramp(t, T[i + 1] - .1, T[i + 1] + .55) * fade_out)
            return f
        if k == "credits":
            f = dust_over(self.bg, self.dust, lt, .6); f = blend_layer(f, L["logo"], ramp(lt, .3, 1.2) * fade_out)
            for i in range(3): f = blend_layer(f, L[f"r{i}"], ramp(lt, 1.1 + .7 * i, 1.8 + .7 * i) * fade_out)
            return f
        if k == "egot":
            f = dust_over(self.bg, self.dust, lt, .8); f = blend_layer(f, L["head"], ramp(lt, .2, .9) * fade_out)
            for i, tt in enumerate(sh["times"]):
                a = ramp(t, tt - .15, tt + .5); lay = L[f"t{i}"]
                if a > 0: s = .94 + .06 * a; M = np.float32([[s, 0, W * .5 * (1 - s)], [0, s, H * .55 * (1 - s)]]); lay = cv2.warpAffine(lay, M, (W, H), flags=cv2.INTER_LINEAR); f = blend_layer(f, lay, a * fade_out)
            return f
        return self.bg
    def close(self):
        if self.ready: self.bg = None; self.L = {}; self.ready = False

# ------------------------------------------------------------------------------------------------ overlays
def gradient_alpha(h, w, top=0.0, bottom=.78):
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; return np.repeat(top + (bottom - top) * (y ** 1.15), w, axis=1)

class Overlay:
    def __init__(self, o): self.o = o; self.cache = None; self.parts = []
    def add(self, img, x, y, t0, t1, fin=.5, fout=.45):
        a = np.array(img)[..., 3:4].astype(np.float32) / 255; rgb = np.array(img)[..., :3][..., ::-1].astype(np.float32); self.parts.append((x, y, rgb * a, a, t0, t1, fin, fout))
    def grad(self, x, y, h, w, top, bottom, t0, t1, fin=.5, fout=.45, left=False):
        g = gradient_alpha(h, w, top, bottom)
        if left: g = np.repeat((bottom * (1 - np.linspace(0, 1, w, dtype=np.float32) ** .8))[None, :], h, axis=0)
        self.parts.append((x, y, np.zeros((h, w, 3), np.float32), g[..., None], t0, t1, fin, fout))
    def build(self):
        o = self.o; k = o["k"]; t0, t1 = o["t0"], o["t1"]
        if k == "tag":
            lines = [(o.get("kicker"), MS(26), GOLD, 7, 36), (o.get("title"), PFI(64), CREAM, 0, 84), (o.get("sub"), MM(25), CREAM, 1, 38)]
            lines = [l for l in lines if l[0]]; total = sum(l[4] for l in lines); y0 = 975 - total; hh = 400
            self.grad(0, H - hh, hh, W, 0, .86, t0, t1)
            def d(dr):
                dr.rectangle((118, y0 + 8 - (H - hh), 123, y0 + total - 6 - (H - hh)), fill=GOLD + (255,)); y = y0 - (H - hh)
                for txt, fnt, col, tr, hgt in lines: draw_tracked(dr, (146, y), txt, fnt, col + (255,), tracking=tr); y += hgt
            self.add(shadowed(d, (W, hh), blur=7, alpha=170), 0, H - hh, t0, t1)
        elif k == "big":
            self.grad(0, 0, H, 1400, 0, .74, t0, t1, left=True)
            def d(dr):
                fs = 46
                while fs > 26 and text_w(MB(fs), o["small"], round(12 * fs / 46)) > 820: fs -= 2                                            # the label stops before the photo on the right
                draw_tracked(dr, (140, 150), o["big"], PF(440), GOLD + (255,), tracking=4); draw_tracked(dr, (150, 700), o["small"], MB(fs), CREAM + (255,), tracking=round(12 * fs / 46))
                if o.get("sub"):
                    for i, ln in enumerate(wrap(dr, o["sub"], PFI(44), 860)): draw_tracked(dr, (150, 780 + i * 60), ln, PFI(44), CREAM + (235,))
            self.add(shadowed(d, (1400, H), blur=9, alpha=170), 0, 0, t0, t1)
        elif k == "words":
            ws = o["items"]; hh = 260; self.grad(0, H - hh, hh, W, 0, .62, t0, t1)
            fs = 96; fnt = PF(fs); gap = 30
            total = lambda f: sum(text_w(f, w["text"], 6) for w in ws) + gap * (len(ws) - 1)
            while total(fnt) > W - 200 and fs > 50: fs -= 4; fnt = PF(fs)
            widths = [text_w(fnt, w["text"], 6) for w in ws]; x = (W - total(fnt)) / 2
            for w, wd in zip(ws, widths):
                def d(dr, w=w, x=x): draw_tracked(dr, (x, 70), w["text"], fnt, (GOLD if w.get("gold") else CREAM) + (255,), tracking=6)
                self.add(shadowed(d, (W, hh), blur=8), 0, H - hh, w["t"], t1, fin=.45, fout=.5); x += wd + gap
        elif k == "stack":
            ws = o["items"]; allines = [ln for w in ws for ln in w["text"].split("\n")]; fs = 104                      # v2: shrink the type until the longest line fits the right half of the frame
            while fs > 56 and max(text_w(PF(fs), ln, 2) for ln in allines) > W - 1010 - 50: fs -= 4
            fnt = PF(fs); lh = int(fs * 1.135); hs = []
            for w in ws: hs.append(len(w["text"].split("\n")) * lh)
            y = (H - (sum(hs) + 24 * (len(ws) - 1))) / 2 - 10; self.grad(0, 0, H, W, .0, .0, t0, t1)
            for w, hh in zip(ws, hs):
                def d(dr, w=w, y=y):
                    for j, ln in enumerate(w["text"].split("\n")): draw_tracked(dr, (1010, y + j * lh), ln, fnt, (GOLD if w.get("gold") else CREAM) + (255,), tracking=2)
                self.add(shadowed(d, (W, H), blur=9), 0, 0, w["t"], t1, fin=.55, fout=.5); y += hh + 24
        elif k == "quote":
            self.build_quote()
        self.t0 = t0; self.t1 = t1
    def build_quote(self):
        o = self.o; t0, t1 = o["t0"], o["t1"]; bottom = o.get("pos") == "bottom"; bigq = o.get("big"); right = o.get("pos") == "right"
        fs = 150 if bigq else (60 if bottom else (60 if right else 68)); fnt = (PF if bigq else PFI)(fs); maxw = 1560 if not (bottom or right) else (1500 if bottom else 860)
        # layout: wrap each paragraph; tokens carry (x, y, w, gold, line)
        raw = o["text"].split("\n"); toks = []; lines = []
        for li, para in enumerate(raw):
            words_ = []; gold = False
            for w in para.split(" "):
                g = gold
                if w.startswith("*"): gold = True; g = True; w = w[1:]
                if w.endswith("*"): w = w[:-1]; gold = False
                words_.append((w, g))
            cur = []; curw = 0
            for w, g in words_:
                ww = fnt.getlength(w + " ")
                if curw + ww > maxw and cur: lines.append((li, cur)); cur = []; curw = 0
                cur.append((w, g, ww)); curw += ww
            lines.append((li, cur))
        lh = int(fs * 1.28); total_h = len(lines) * lh; y0 = (H - total_h) / 2 - 10 if not bottom else H - 200 - total_h
        if bottom: self.grad(0, H - 520, 520, W, 0, .82, t0, t1, fin=.8, fout=.6)
        elif o.get("dim", 0) > 0: self.parts.append((0, 0, np.zeros((1, 1, 3), np.float32), np.full((1, 1, 1), o["dim"] * (.3 if right else 1), np.float32), t0, t1, .7, .6))
        pos = []; layer_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer_); ti = 0; line_of = []
        for lidx, (li, cur) in enumerate(lines):
            wl = sum(c[2] for c in cur) - fnt.getlength(" "); x = (W - wl) / 2 if not right else 990; y = y0 + lidx * lh
            for w, g, ww in cur:
                d.text((x, y), w, font=fnt, fill=(GOLD if (g or bigq) else CREAM) + (255,)); pos.append((int(x) - 6, int(y) - 4, int(x + fnt.getlength(w)) + 8, int(y + fs * 1.3), li)); x += ww; ti += 1
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(layer_)
        shd = lay.filter(ImageFilter.GaussianBlur(9)); a = np.array(shd.split()[3]).astype(np.float32) * .55; sh_arr = np.zeros((H, W, 4), np.uint8); sh_arr[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
        full = Image.fromarray(sh_arr, "RGBA"); full.alpha_composite(lay); self.q_img = np.array(full); self.q_pos = pos
        self.q_times = []
        if o.get("lines_at"): self.q_times = [o["line_t"][min(p[4], len(o["line_t"]) - 1)] for p in pos]
        else: self.q_times = o["tok_t"][:len(pos)] + [t0] * max(0, len(pos) - len(o["tok_t"]))
        a = self.q_img[..., 3:4].astype(np.float32) / 255; self.q_rgb = self.q_img[..., :3][..., ::-1].astype(np.float32) * a; self.q_a = a
    def apply(self, f, t):
        if self.cache is None: self.build(); self.cache = True
        o = self.o
        for x, y, P, A, a, b, fin, fout in self.parts:
            g = env(t, a, b, fin, fout) if b > a else 0
            if g <= 0.003: continue
            h, w = P.shape[:2]
            if h == 1: f[:] = np.clip(f.astype(np.float32) * (1 - A[0, 0, 0] * g), 0, 255).astype(np.uint8); continue
            roi = f[y:y + h, x:x + w].astype(np.float32); f[y:y + h, x:x + w] = np.clip(roi * (1 - A * g) + P * g, 0, 255).astype(np.uint8)
        if o["k"] == "quote":
            g = env(t, o["t0"], o["t1"], .5, .6)
            if g > .003:
                mask = np.zeros((H, W, 1), np.float32); lines_mode = bool(o.get("lines_at"))
                for (x0, y0, x1, y1, li), tt in zip(self.q_pos, self.q_times):
                    a = ramp(t, tt, tt + (.5 if lines_mode else .3))
                    if a > 0: mask[max(0, y0):y1, max(0, x0):x1] = a
                m = mask * self.q_a * g; f[:] = np.clip(f.astype(np.float32) * (1 - m) + self.q_rgb * mask * g, 0, 255).astype(np.uint8)
        return f

# ------------------------------------------------------------------------------------------------ engine
class Engine:
    def __init__(self, part):
        self.TL = json.load(open(f"{EP}/timeline_{part}.json")); self.part = part; self.shots = []
        for s in self.TL["shots"]:
            k = s["k"]
            self.shots.append(PhotoShot(s) if k == "ph" else PairShot(s) if k == "pair" else VideoShot(s) if (k in ("vid", "int", "mog") or s.get("mogpath")) else CardShot(s))
        self.t0s = [s.sh["t0"] for s in self.shots]; self.over = [Overlay(o) for o in self.TL["overlays"]]
        bug = cv2.imread(os.path.join(HERE, "..", "..", "brand", "kit", "logos-png", "ICONIC_logo_horizontal_for-dark-bg.png"), cv2.IMREAD_UNCHANGED); bw = 250; bug = cv2.resize(bug, (bw, int(bug.shape[0] * bw / bug.shape[1])), interpolation=cv2.INTER_AREA)
        self.bug_a = bug[..., 3:4].astype(np.float32) / 255; self.bug_rgb = bug[..., :3].astype(np.float32) * self.bug_a; self.bug_xy = (W - bw - 54, H - bug.shape[0] - 46)
        rng = np.random.default_rng(7); self.grain = []
        for _ in range(6):
            n = rng.normal(0, 2.6, (H, W)).astype(np.float32); self.grain.append((np.dstack([np.clip(n, 0, 255).astype(np.uint8)] * 3), np.dstack([np.clip(-n, 0, 255).astype(np.uint8)] * 3)))
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        self.vig = np.dstack([np.clip(255 * (1 - .34 * np.clip(r - .35, 0, 1.2) ** 1.7), 0, 255).astype(np.uint8)] * 3)
        xs = np.arange(256, dtype=np.float32) / 255; s_ = .5 + (xs - .5) * 1.07; s_ = np.clip(.028 + .972 * s_, 0, 1)
        self.lut = np.dstack([np.clip(s_ * 255 * c, 0, 255).astype(np.uint8) for c in (.972, 1.0, 1.028)]).reshape(256, 1, 3); self.cur = -1
    def idx(self, t):
        lo, hi = 0, len(self.t0s) - 1
        while lo < hi:
            m = (lo + hi + 1) // 2
            if self.t0s[m] - HF <= t: lo = m
            else: hi = m - 1
        return lo
    def frame(self, t, n):
        k = self.idx(t); sh = self.shots[k]; f = sh.render(t)
        if k > 0:
            a = sstep((t - (sh.sh["t0"] - HF)) / (2 * HF))
            if a < 1: f = cv2.addWeighted(self.shots[k - 1].render(t), 1 - a, f, a, 0)
        if k != self.cur:
            for j in range(max(0, k - 3)): self.shots[j].close()
            self.cur = k
        f = cv2.LUT(f, self.lut); f = cv2.multiply(f, self.vig, scale=1 / 255); gp, gn = self.grain[n % 6]; f = cv2.subtract(cv2.add(f, gp), gn)
        for o in self.over:
            if o.o["t0"] - 0.6 <= t <= o.o["t1"] + 1.0: f = o.apply(f, t)
        kind = lambda sh_: sh_.sh["k"] in ("ph", "pair", "vid"); vis = 1.0 if kind(sh) else 0.0
        if k > 0 and a < 1: vis = (1 - a) * (1.0 if kind(self.shots[k - 1]) else 0.0) + a * vis
        for o in self.over:
            if o.o["k"] == "words": vis *= 1 - env(t, o.o["t0"], o.o["t1"], .4, .4)
        vis *= ramp(t, 3.0, 4.0) * (1 - ramp(t, self.TL["duration"] - 2.5, self.TL["duration"] - 1.5)) * .78
        if vis > .004:
            x, y = self.bug_xy; h_, w_ = self.bug_a.shape[:2]; roi = f[y:y + h_, x:x + w_].astype(np.float32); f[y:y + h_, x:x + w_] = np.clip(roi * (1 - self.bug_a * vis) + self.bug_rgb * vis, 0, 255).astype(np.uint8)
        D = self.TL["duration"]; g = min(ramp(t, 0.0, .9), 1 - ramp(t, D - 1.1, D))
        if g < .999: f = (f.astype(np.float32) * g).astype(np.uint8)
        return f

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--part", required=True); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--out")
    ap.add_argument("--stills"); ap.add_argument("--outdir"); ap.add_argument("--crf", default="20"); a = ap.parse_args(); eng = Engine(a.part)
    if a.stills:
        os.makedirs(a.outdir, exist_ok=True)
        for ts in a.stills.split(","):
            t = float(ts); f = eng.frame(t, int(t * FPS)); cv2.imwrite(f"{a.outdir}/{a.part}_{t:07.2f}.jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    f0, f1 = a.frames
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", a.crf,
                            "-maxrate", "40M", "-bufsize", "80M", "-pix_fmt", "yuv420p", "-g", "60", "-threads", "2", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    import time; t_start = time.time()
    for n in range(f0, f1):
        enc.stdin.write(eng.frame(n / FPS, n).tobytes())
        if (n - f0) % 300 == 0: print(f"frame {n - f0}/{f1 - f0}  {(n - f0 + 1) / (time.time() - t_start):.1f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__": main()
