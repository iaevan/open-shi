"""Frame compositor for ICONIC: HER STORY.

usage:
  python3 render.py --frames F0 F1 --out part.mp4      render video-only frames [F0, F1)
  python3 render.py --stills 12.5,80,300 --outdir d    dump PNG frames at those times (QA)

Everything is drawn in code: Ken Burns stills, clip shots (pre-cut by prep_clips.py), dissolves, branded cards,
lower-thirds, a mild grade, vignette and film grain. No third-party template.
"""
import argparse, json, math, os, subprocess, sys, zlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from prep_clips import clip_key, clip_shots, PAD_IN

TL = json.load(open(f"{WORK}/timeline.json"))
CLIPINFO = json.load(open(f"{WORK}/clips.json"))
HF = 0.25   # half-length of a dissolve
BGR = lambda c: (c[2], c[1], c[0])

def sstep(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return sstep((t - a) / max(1e-6, b - a))
def env(t, t0, t1, fin=.5, fout=.45):
    return min(ramp(t, t0, t0 + fin), 1 - ramp(t, t1 - fout, t1))

def pil2bgr(im): return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)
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
    """render draw_fn onto a transparent layer and add a soft shadow beneath; returns RGBA."""
    lay = Image.new("RGBA", size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(lay))
    sh = Image.new("RGBA", size, (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: v * alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh = Image.composite(Image.new("RGBA", size, (0, 0, 0, 255)), Image.new("RGBA", size, (0, 0, 0, 0)), sh.split()[3])
    base = Image.new("RGBA", size, (0, 0, 0, 0)); base.alpha_composite(sh, off); base.alpha_composite(lay); return base

# ------------------------------------------------------------------------ backgrounds / video readers
def plum_bg(glow=0.35):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W * .5) / (W * .62)) ** 2 + ((y - H * .46) / (H * .75)) ** 2)
    k = np.clip(1 - r, 0, 1) ** 1.4
    top = np.array(PLUM, np.float32) * .42; mid = np.array(PLUM, np.float32) * (0.9 + glow * .5)
    img = top[None, None, :] * (1 - k[..., None]) + mid[None, None, :] * k[..., None]
    return cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

def blurred_photo_bg(path, dark=.34, tint=.22):
    im = cv2.imread(path); h, w = im.shape[:2]; s = max(W / w, H / h)
    im = cv2.resize(im, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA)
    y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    im = cv2.GaussianBlur(im, (0, 0), 38).astype(np.float32)
    out = im * dark + np.array(BGR(PLUM), np.float32) * tint
    return np.clip(out, 0, 255).astype(np.uint8)

class Reader:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.next = 0; self.cur = None
    def get(self, i):
        i = max(0, min(i, self.n - 1))
        if i < self.next - 1 or i > self.next + 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i); self.next = i; self.cur = None
        while self.next <= i:
            ok, f = self.cap.read()
            if not ok: break
            self.cur = f; self.next += 1
        return self.cur
    def close(self): self.cap.release()

def zoomed(f, z, cx=.5, cy=.5):
    if abs(z - 1) < 1e-4: return f
    M = np.array([[z, 0, W * cx * (1 - z)], [0, z, H * cy * (1 - z)]], np.float32)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ------------------------------------------------------------------------ shots
class ClipShot:
    def __init__(self, sh):
        self.sh = sh; self.info = CLIPINFO[clip_key(sh)]; self.r = None
        self.start = sh["t0"] - PAD_IN; self.zoom = sh.get("zoom", "in")
    def render(self, t):
        if self.r is None: self.r = Reader(self.info["file"])
        i = int(round((t - self.start) * FPS)); n = self.info["frames"]
        f = self.r.get(min(i, n - 1))
        u = (t - self.sh["t0"]) / max(.1, self.sh["t1"] - self.sh["t0"])
        z = 1 + .035 * u if self.zoom == "in" else (1.035 - .035 * u if self.zoom == "out" else 1.0)
        if i >= n: z += .012 * (i - n) / FPS      # keep drifting while holding the last frame
        return zoomed(f, z)
    def close(self):
        if self.r: self.r.close(); self.r = None

class ImgShot:
    def __init__(self, sh):
        self.sh = sh; self.ready = False
        self.path = f"{SHOTS}/{sh['ref']}.png" if sh["kind"] == "still" else f"{IMG}/{sh['ref']}"
    def prep(self):
        sh = self.sh; im = cv2.imread(self.path); assert im is not None, self.path
        h, w = im.shape[:2]; mode = sh.get("mode", "auto"); cover = max(W / w, H / h)
        if mode == "auto": mode = "fill" if (abs(w / h - 16 / 9) < .12 and cover <= 2.0) else "fit"
        if mode == "fill" and cover > 2.3: mode = "fit"
        self.mode = mode; self.zmax = 1.09; self.cx = W * sh.get('cx', .5); self.cy = H / 2
        if mode == "cover_archive":
            tagged = bool(sh.get("tags")); self.bg = plum_bg(); sf = ((.72 if tagged else .86) * H) / h; self.cx = W * .37; self.cy = H * (.43 if tagged else .5)
        elif mode == "fit":
            tagged = bool(sh.get("tags"))
            sf = min((.74 if tagged else .90) * H / h, .92 * W / w, 2.3)
            if tagged: self.cy = H * .385
            s = cover; bgi = cv2.resize(im, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA)
            y0, x0 = (bgi.shape[0] - H) // 2, (bgi.shape[1] - W) // 2; bgi = bgi[y0:y0 + H, x0:x0 + W]
            bgi = cv2.GaussianBlur(bgi, (0, 0), 40).astype(np.float32)
            self.bg = np.clip(bgi * .40 + np.array(BGR(PLUM), np.float32) * .16, 0, 255).astype(np.uint8)
        else:
            sf = cover
        fw, fh = int(w * sf), int(h * sf)
        if mode in ("fit", "cover_archive"):
            # soft drop shadow baked into the background
            m = np.zeros((H, W), np.float32); x0, y0 = int(self.cx - fw / 2), int(self.cy - fh / 2) + 16
            m[max(0, y0):y0 + fh, max(0, x0):x0 + fw] = 1; m = cv2.GaussianBlur(m, (0, 0), 30)
            self.bg = (self.bg.astype(np.float32) * (1 - .62 * m[..., None])).astype(np.uint8)
        # pre-upscale once (Lanczos + light unsharp) at the largest size the Ken Burns move needs
        UW, UH = int(fw * self.zmax) + 1, int(fh * self.zmax) + 1
        U = cv2.resize(im, (UW, UH), interpolation=cv2.INTER_LANCZOS4 if sf > 1 else cv2.INTER_AREA)
        blur = cv2.GaussianBlur(U, (0, 0), 1.4); U = cv2.addWeighted(U, 1.45, blur, -.45, 0)
        if mode in ("fit", "cover_archive"):
            b = max(3, int(UW / 150)); U = cv2.copyMakeBorder(U, b, b, b, b, cv2.BORDER_CONSTANT, value=BGR(CREAM))
        self.U = U; self.sf = sf; self.ready = True
    def render(self, t):
        if not self.ready: self.prep()
        sh = self.sh; u = min(1, max(0, (t - sh["t0"]) / max(.1, sh["t1"] - sh["t0"] + .5)))
        zdir = sh.get("zoom", "in"); z = (1 + .08 * u) if zdir == "in" else (1.08 - .08 * u)
        z = z / self.zmax                       # U is stored at zmax; current scale relative to it
        uh, uw = self.U.shape[:2]
        drift = (1 if (zlib.crc32(sh["ref"].encode()) % 2) else -1) * .012 * W * (u - .5) if self.mode == "fill" else 0
        M = np.array([[z, 0, self.cx + drift - uw * z / 2], [0, z, self.cy - uh * z / 2]], np.float32)
        if self.mode == "fill":
            return cv2.warpAffine(self.U, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out = self.bg.copy()
        cv2.warpAffine(self.U, M, (W, H), dst=out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        return out
    def close(self):
        if self.ready: self.U = None; self.bg = None; self.ready = False

def particles(n=70, seed=3):
    rng = np.random.default_rng(seed)
    return rng.uniform(0, 1, (n, 2)), rng.uniform(.3, 1.0, n), rng.uniform(0, 6.28, n), rng.uniform(1.2, 3.6, n)

class CardShot:
    """Title / chapter / end / credits / triplet cards (all typography drawn here)."""
    def __init__(self, sh):
        self.sh = sh; self.key = sh["ref"]; self.t0 = sh["t0"]; self.t1 = sh["t1"]
        self.c = next((c for c in TL["cards"] if c["key"] == self.key), {}); self.ready = False
    def layer(self, draw_fn):
        return np.array(shadowed(draw_fn, (W, H), blur=10, off=(0, 5), alpha=120))
    def prep(self):
        k = self.key; self.dust = particles()
        if k in ("c1", "c2", "c3", "c4", "hope"):
            path = f"{IMG}/{self.c['bg']}"; self.bg = blurred_photo_bg(path)
            self.bg_big = cv2.resize(self.bg, None, fx=1.08, fy=1.08, interpolation=cv2.INTER_LINEAR)
        elif k == "triplet":
            self.bg = plum_bg(.2); im = cv2.imread(f"{IMG}/IMG_3800.JPG"); h, w = im.shape[:2]; s = H / h * 1.05
            im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC); x0 = W - im.shape[1] - 50
            canvas = np.zeros((H, W, 3), np.uint8); canvas[:, max(0, x0):x0 + im.shape[1]] = im[:H, :min(im.shape[1], W - x0)] if x0 >= 0 else im[:H, -x0:-x0 + W]
            self.photo = (cv2.GaussianBlur(canvas, (0, 0), 1.2).astype(np.float32) * .55)
            self.bg = np.clip(self.bg.astype(np.float32) * .85 + self.photo * .5, 0, 255).astype(np.uint8)
        else:
            self.bg = plum_bg(.5)
        self.layers = {}
        L = self.layers
        if k == "title":
            def d1(d): draw_tracked(d, (W / 2, 235), "ICONIC", PF(230), GOLD + (255,), tracking=26, anchor="m")
            def d2(d): draw_tracked(d, (W / 2, 505), "HER STORY", PFI(150), CREAM + (255,), tracking=10, anchor="m")
            def d3(d): draw_tracked(d, (W / 2, 790), "EPISODE ONE   ·   CECE WINANS", MS(34), CREAM + (235,), tracking=10, anchor="m")
            def d4(d): draw_tracked(d, (W / 2, 880), "Bold.  Brilliant.  Beautiful.", PFI(44), GOLD + (255,), tracking=3, anchor="m")
            L.update(a=self.layer(d1), b=self.layer(d2), c=self.layer(d3), d=self.layer(d4))
        elif k in ("c1", "c2", "c3", "c4", "hope"):
            c = self.c
            def d1(d): draw_tracked(d, (W / 2, 380), c["k"], MS(32), GOLD + (255,), tracking=14, anchor="m")
            def d2(d):
                lines = wrap(d, c["t"], PF(110), 1500); y = 450
                for ln in lines: draw_tracked(d, (W / 2, y), ln, PF(110), CREAM + (255,), anchor="m"); y += 138
            def d3(d): draw_tracked(d, (W / 2, 1000), "ICONIC: HER STORY", MS(22), CREAM + (170,), tracking=12, anchor="m")
            L.update(a=self.layer(d1), b=self.layer(d2), c=self.layer(d3))
        elif k == "endtitle":
            def d1(d): draw_tracked(d, (W / 2, 250), "ICONIC", PF(230), GOLD + (255,), tracking=26, anchor="m")
            def d2(d): draw_tracked(d, (W / 2, 508), "HER STORY", PFI(150), CREAM + (255,), tracking=10, anchor="m")
            def d3(d): draw_tracked(d, (W / 2, 745), "Bold.  Brilliant.  Beautiful.", PFI(54), GOLD + (255,), tracking=3, anchor="m")
            def d4(d): draw_tracked(d, (W / 2, 880), "PRESENTED BY  HOPE MEDIA GROUP", MS(30), CREAM + (240,), tracking=12, anchor="m")
            def d5(d): draw_tracked(d, (W / 2, 960), "myhopemag.com", MM(24), CREAM + (170,), tracking=4, anchor="m")
            L.update(a=self.layer(d1), b=self.layer(d2), c=self.layer(d3), d=self.layer(d4), e=self.layer(d5))
        elif k == "credits":
            rows = [("CREATED BY", "Angelia Stone  &  Cheryl Pullins"), ("EXECUTIVE PRODUCERS", "Angelia Stone  &  Cheryl Pullins"),
                    ("RESEARCH & EDITORIAL", "HOPE Editorial Team"), ("PRESENTED BY", "HOPE Media Group")]
            def d1(d):
                y = 250
                for kk, vv in rows:
                    draw_tracked(d, (W / 2, y), kk, MS(25), GOLD + (255,), tracking=10, anchor="m")
                    draw_tracked(d, (W / 2, y + 46), vv, PF(54), CREAM + (255,), anchor="m"); y += 188
            L.update(a=self.layer(d1))
        elif k == "triplet":
            for i, (name, ln) in enumerate(zip("abc", self.sh["lines"])):
                def dd(d, ln=ln, i=i):
                    wd = draw_tracked(d, (150, 250 + i * 190), ln["text"][:-1], PF(150), CREAM + (255,), tracking=6)
                    draw_tracked(d, (150 + wd + 8, 250 + i * 190), ".", PF(150), GOLD + (255,))
                L[name] = self.layer(dd)
        self.ready = True
    def blend(self, f, layer, a):
        if a <= 0: return f
        lay = layer; al = lay[..., 3:4].astype(np.float32) / 255 * a
        return (f.astype(np.float32) * (1 - al) + lay[..., :3][..., ::-1].astype(np.float32) * al).astype(np.uint8)
    def render(self, t):
        if not self.ready: self.prep()
        k = self.key; lt = t - self.t0; dur = self.t1 - self.t0; L = self.layers
        if k in ("c1", "c2", "c3", "c4", "hope"):
            z = 1 + .05 * min(1, lt / dur); f = zoomed(self.bg, z)
            f = self.blend(f, L["a"], ramp(lt, .35, .9) * (1 - ramp(lt, dur - .5, dur)))
            f = self.blend(f, L["b"], ramp(lt, .7, 1.4) * (1 - ramp(lt, dur - .5, dur)))
            f = self.blend(f, L["c"], ramp(lt, 1.2, 2.0) * .8 * (1 - ramp(lt, dur - .5, dur)))
            # gold hairline that draws itself
            ww = int(ramp(lt, 1.0, 2.2) * 360); y = 352 if k != "hope" else 352
            if ww > 2: cv2.line(f, (W // 2 - ww // 2, y), (W // 2 + ww // 2, y), BGR(GOLD), 2, cv2.LINE_AA)
            return self.dust_over(f, lt, .5)
        if k == "title":
            f = zoomed(self.bg, 1 + .03 * lt / dur)
            f = self.dust_over(f, lt, 1.0)
            f = self.blend(f, L["a"], ramp(lt, .6, 1.8)); f = self.blend(f, L["b"], ramp(lt, 1.5, 2.7))
            ww = int(ramp(lt, 2.2, 3.4) * 560)
            if ww > 2: cv2.line(f, (W // 2 - ww // 2, 745), (W // 2 + ww // 2, 745), BGR(GOLD), 2, cv2.LINE_AA)
            f = self.blend(f, L["c"], ramp(lt, 2.9, 3.8)); f = self.blend(f, L["d"], ramp(lt, 3.9, 4.9))
            return f
        if k == "endtitle":
            f = self.dust_over(zoomed(self.bg, 1 + .02 * lt / dur), lt, 1.0)
            f = self.blend(f, L["a"], ramp(lt, .3, 1.3)); f = self.blend(f, L["b"], ramp(lt, 1.0, 2.0))
            f = self.blend(f, L["c"], ramp(lt, 2.0, 3.0)); f = self.blend(f, L["d"], ramp(lt, 3.0, 4.0)); f = self.blend(f, L["e"], ramp(lt, 3.6, 4.6))
            return f
        if k == "credits":
            f = self.dust_over(self.bg, lt, .6)
            return self.blend(f, L["a"], ramp(lt, .3, 1.2) * (1 - ramp(lt, dur - .6, dur)))
        if k == "triplet":
            f = self.bg
            for name, ln in zip("abc", self.sh["lines"]):
                f = self.blend(f, L[name], ramp(t, ln["t"] - .05, ln["t"] + .45))
            return f
        return self.bg
    def close(self):
        if self.ready: self.bg = None; self.layers = {}; self.ready = False
    def dust_over(self, f, lt, strength):
        pos, size, ph, spd = self.dust; ov = np.zeros((H // 4, W // 4), np.float32)
        for (x, y), s, p, v in zip(pos, size, ph, spd):
            yy = (y - lt * .018 * v) % 1.0; xx = (x + .012 * math.sin(lt * .6 + p)) % 1.0
            cv2.circle(ov, (int(xx * W / 4), int(yy * H / 4)), max(1, int(s * 2.2)), .55 + .45 * math.sin(lt * 1.3 + p), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.6); ov = cv2.resize(ov, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * strength * .55
        g = np.array(BGR(GOLD), np.float32)
        return np.clip(f.astype(np.float32) + ov * g[None, None, :] * .6, 0, 255).astype(np.uint8)

class RevealShot:
    """2006 cover slides left, the Fall 2026 cover arrives: the full-circle moment."""
    def __init__(self, sh):
        self.sh = sh; self.cu = sh["cues"]; self.ready = False
    def prep(self):
        self.bg = plum_bg()
        def prep_cover(path, hh):
            im = cv2.imread(path); h, w = im.shape[:2]; s = hh / h
            U = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
            blur = cv2.GaussianBlur(U, (0, 0), 1.4); U = cv2.addWeighted(U, 1.45, blur, -.45, 0)
            b = 5; return cv2.copyMakeBorder(U, b, b, b, b, cv2.BORDER_CONSTANT, value=BGR(CREAM))
        self.c06 = prep_cover(f"{IMG}/bc78ffd0.jpg", int(.72 * H)); self.c26 = prep_cover(f"{IMG}/IMG_3427.JPG", int(.72 * H))
        def lab(txt, size):
            return np.array(shadowed(lambda d: draw_tracked(d, (0, 0), txt, PF(size), GOLD + (255,), anchor="l"), (400, 140), blur=8, alpha=140))
        self.l06, self.l26 = lab("2006", 96), lab("2026", 96)
        def d_two(d): draw_tracked(d, (W / 2, 40), "TWO JOURNEYS   ·   TWENTY YEARS", MS(34), CREAM + (255,), tracking=12, anchor="m")
        self.two = np.array(shadowed(d_two, (W, 120), blur=8))
        self.ready = True
    def put(self, canvas, U, cx, cy, s, alpha=1.0):
        h, w = U.shape[:2]; m = np.zeros((H, W), np.float32)
        x0, y0 = cx - w * s / 2, cy - h * s / 2 + 14; cv2.rectangle(m, (int(x0), int(y0)), (int(x0 + w * s), int(y0 + h * s)), 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), 30); canvas[:] = (canvas.astype(np.float32) * (1 - .6 * m[..., None])).astype(np.uint8)
        M = np.array([[s, 0, cx - w * s / 2], [0, s, cy - h * s / 2]], np.float32)
        cv2.warpAffine(U, M, (W, H), dst=canvas, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    def render(self, t):
        if not self.ready: self.prep()
        c = self.bg.copy(); sl = self.cu["slide"]; k = sstep((t - sl) / 1.4)
        z = 1 + .03 * min(1, max(0, (t - self.sh["t0"]) / 16))
        x06 = W * .37 + (W * .27 - W * .37) * k; s06 = z * (1 + (.86 - 1) * k)
        self.put(c, self.c06, x06, H * .43, s06)
        if k > 0:
            x26 = W * (1.35 + (.70 - 1.35) * k); self.put(c, self.c26, x26, H * .43, 1.0 * z)
        def paste(lay, x, y, a):
            if a <= 0: return
            xs, ys = int(x), int(y); h, w = lay.shape[:2]; h = min(h, H - ys); w = min(w, W - xs)
            if h <= 0 or w <= 0: return
            lay = lay[:h, :w]; roi = c[ys:ys + h, xs:xs + w]
            al = lay[..., 3:4].astype(np.float32) / 255 * a; roi[:] = (roi.astype(np.float32) * (1 - al) + lay[..., :3][..., ::-1].astype(np.float32) * al).astype(np.uint8)
        a = ramp(t, self.cu["labels"], self.cu["labels"] + .6)
        ly = int(H * .43 + .72 * H / 2 + 22)
        paste(self.l06, W * .27 - 100, ly, a); paste(self.l26, W * .70 - 100, ly, a)
        paste(self.two, 0, H - 120, ramp(t, self.cu["text"], self.cu["text"] + .7))
        return c
    def close(self): pass

# ------------------------------------------------------------------------ overlays
def gradient_alpha(h, w, top=0.0, bottom=.78, left=False):
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; g = top + (bottom - top) * (y ** 1.15)
    return np.repeat(g, w, axis=1)

class Overlay:
    def __init__(self, o): self.o = o; self.cache = None
    def build(self):
        o = self.o; k = o["kind"]; self.parts = []     # list of (x, y, premult float32 HxWx3 (BGR), alpha float32 HxWx1, tt0, tt1, fin, fout)
        def add(img, x, y, t0, t1, fin=.5, fout=.45):
            a = np.array(img)[..., 3:4].astype(np.float32) / 255; rgb = np.array(img)[..., :3][..., ::-1].astype(np.float32)
            self.parts.append((x, y, rgb * a, a, t0, t1, fin, fout))
        def grad(x, y, h, w, top, bottom, t0, t1, left=False, fin=.5, fout=.45):
            g = gradient_alpha(h, w, top, bottom)
            if left: g = np.repeat((bottom * (1 - np.linspace(0, 1, w, dtype=np.float32) ** .8))[None, :], h, axis=0)
            self.parts.append((x, y, np.zeros((h, w, 3), np.float32), g[..., None], t0, t1, fin, fout))
        t0, t1 = o["t0"], o["t1"]
        if k == "tag":
            lines = [(o.get("kicker"), MS(26), GOLD, 7, 36), (o.get("title"), PFI(64), CREAM, 0, 84), (o.get("sub"), MM(25), CREAM, 1, 38)]
            lines = [l for l in lines if l[0]]; total = sum(l[4] for l in lines); y0 = 975 - total; hh = 400
            grad(0, H - hh, hh, W, 0, .86, t0, t1)
            def d(dr):
                dr.rectangle((118, y0 + 8 - (H - hh), 123, y0 + total - 6 - (H - hh)), fill=GOLD + (255,)); y = y0 - (H - hh)
                for txt, fnt, col, tr, hgt in lines:
                    draw_tracked(dr, (146, y), txt, fnt, col + (255,), tracking=tr); y += hgt
            add(shadowed(d, (W, hh), blur=7, alpha=170), 0, H - hh, t0, t1)
        elif k == "bignum":
            grad(0, 0, H, 1400, 0, .74, t0, t1, left=True)
            def d(dr):
                draw_tracked(dr, (140, 150), o["big"], PF(440), GOLD + (255,), tracking=4)
                wd = draw_tracked(dr, (150, 700), o["small"], MB(46), CREAM + (255,), tracking=12)
                if o.get("sub"):
                    for i, ln in enumerate(wrap(dr, o["sub"], PFI(44), 980)): draw_tracked(dr, (150, 780 + i * 60), ln, PFI(44), CREAM + (235,))
            add(shadowed(d, (1400, H), blur=9, alpha=170), 0, 0, t0, t1)
        elif k == "words":
            ws = o["words"]; hh = 260; grad(0, H - hh, hh, W, 0, .6, t0, t1)
            fnt = PF(96); gap = 70; widths = [fnt.getlength(w["text"]) for w in ws]; total = sum(widths) + gap * (len(ws) - 1) + 40 * (len(ws) - 1)
            x = (W - total) / 2
            for w, wd in zip(ws, widths):
                def d(dr, w=w, x=x): draw_tracked(dr, (x, 70), w["text"], fnt, CREAM + (255,), tracking=8)
                add(shadowed(d, (W, hh), blur=8), 0, H - hh, w["t"], t1, fin=.45, fout=.5)
                x += wd + gap + 40
            self.parts.append((0, 0, np.zeros((1, 1, 3), np.float32), np.zeros((1, 1, 1), np.float32), t0, t0, 0, 0))
        elif k == "quote":
            txt = o["text"]
            if o.get("big"):
                def d(dr): draw_tracked(dr, (1130, 400), txt, PFI(108), GOLD + (255,))
            else:
                def d(dr):
                    lines = wrap(dr, "“" + txt + "”", PFI(56), 700); y = 330
                    for ln in lines: draw_tracked(dr, (1130, y), ln, PFI(56), CREAM + (255,)); y += 78
            add(shadowed(d, (W, H), blur=9), 0, 0, t0, t1, fin=.7, fout=.6)
        elif k == "words_stack":
            for i, w in enumerate(o["words"]):
                def d(dr, w=w, i=i): draw_tracked(dr, (1140, 230 + i * 150), w["text"], PF(108), CREAM + (255,) if i < 2 else GOLD + (255,), tracking=2)
                add(shadowed(d, (W, H), blur=9), 0, 0, w["t"], o["t1"], fin=.55, fout=.5)
        elif k == "coverline":
            def d(dr):
                for i, ln in enumerate(wrap(dr, o["text"], PFI(42), 700)): draw_tracked(dr, (1144, 700 + i * 58), ln, PFI(42), CREAM + (235,))
            add(shadowed(d, (W, H), blur=8), 0, 0, t0, t1, fin=.7, fout=.4)
        elif k == "quote_big":
            hh = 460; grad(0, H - hh, hh, W, 0, .80, t0, t1, fin=.8, fout=.6)
            def d(dr):
                lines = o["text"].split("\n"); y = 250
                for ln in lines: draw_tracked(dr, (W / 2, y), ln, PFI(70), CREAM + (255,), anchor="m"); y += 98
                draw_tracked(dr, (W / 2, y + 22), "HOPE  ·  ICONIC: HER STORY", MS(24), GOLD + (255,), tracking=10, anchor="m")
            add(shadowed(d, (W, hh), blur=9, alpha=180), 0, H - hh, t0 + .3, t1, fin=.9, fout=.6)
        elif k == "sbquote":
            hh = 400; grad(0, H - hh, hh, W, 0, .80, t0, t1, fin=.5, fout=.5)
            def da(dr): draw_tracked(dr, (W / 2, 165), "CECE WINANS", MS(26), GOLD + (255,), tracking=10, anchor="m")
            add(shadowed(da, (W, hh), blur=7), 0, H - hh, t0, t1)
            for ch in o["chunks"]:
                def d(dr, ch=ch):
                    lines = wrap(dr, ch["text"], PFI(48), 1560); y = 222
                    for ln in lines: draw_tracked(dr, (W / 2, y), ln, PFI(48), CREAM + (255,), anchor="m"); y += 64
                add(shadowed(d, (W, hh), blur=8, alpha=190), 0, H - hh, ch["t0"], ch["t1"], fin=.18, fout=.18)
        self.t0 = t0; self.t1 = t1
    def apply(self, f, t):
        if self.cache is None: self.build(); self.cache = True
        for x, y, P, A, a, b, fin, fout in self.parts:
            g = env(t, a, b, fin, fout) if b > a else 0
            if g <= 0.003: continue
            h, w = P.shape[:2]
            if h == 1: continue
            roi = f[y:y + h, x:x + w].astype(np.float32)
            f[y:y + h, x:x + w] = np.clip(roi * (1 - A * g) + P * g, 0, 255).astype(np.uint8)
        return f

# ------------------------------------------------------------------------ engine
class Engine:
    def __init__(self):
        self.shots = []
        sh_clip = {id(s): s for s in clip_shots(TL)}
        for s in TL["shots"]:
            k = s["kind"]
            if k == "clip": self.shots.append(ClipShot(s))
            elif k in ("img", "still"): self.shots.append(ImgShot(s))
            elif k == "card": self.shots.append(CardShot(s))
            elif k == "reveal": self.shots.append(RevealShot(s))
            elif k == "montage":
                n = len(s["refs"]); dur = (s["t1"] - s["t0"]) / n
                for i, sc in enumerate(s["refs"]):
                    ms = dict(kind="clip", ref=sc, t0=s["t0"] + i * dur, t1=s["t0"] + (i + 1) * dur, off=0.0, montage=True)
                    self.shots.append(ClipShot(ms))
            else: raise ValueError(k)
        self.shots.sort(key=lambda s: s.sh["t0"])
        self.t0s = [s.sh["t0"] for s in self.shots]
        self.over = [Overlay(o) for o in TL["overlays"]]
        rng = np.random.default_rng(7)
        self.grain = []
        for _ in range(6):
            n = rng.normal(0, 2.6, (H, W)).astype(np.float32)
            self.grain.append((np.dstack([np.clip(n, 0, 255).astype(np.uint8)] * 3), np.dstack([np.clip(-n, 0, 255).astype(np.uint8)] * 3)))
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        self.vig = np.dstack([np.clip(255 * (1 - .34 * np.clip(r - .35, 0, 1.2) ** 1.7), 0, 255).astype(np.uint8)] * 3)
        xs = np.arange(256, dtype=np.float32) / 255
        s = 0.5 + (xs - 0.5) * 1.07                      # gentle contrast
        s = np.clip(0.028 + 0.972 * s, 0, 1)            # lifted blacks: a slightly filmic floor
        self.lut = np.dstack([np.clip(s * 255 * c, 0, 255).astype(np.uint8) for c in (.972, 1.0, 1.028)]).reshape(256, 1, 3)   # B,G,R: gentle warmth
        self.cur = -1
    def idx(self, t):
        lo, hi = 0, len(self.t0s) - 1
        while lo < hi:
            m = (lo + hi + 1) // 2
            if self.t0s[m] - HF <= t: lo = m
            else: hi = m - 1
        return lo
    def frame(self, t, n):
        k = self.idx(t); sh = self.shots[k]
        f = sh.render(t)
        if k > 0:
            a = sstep((t - (sh.sh["t0"] - HF)) / (2 * HF))
            if a < 1: f = cv2.addWeighted(self.shots[k - 1].render(t), 1 - a, f, a, 0)
        if k != self.cur:       # free readers of shots that are no longer needed
            for j in range(max(0, k - 3)): self.shots[j].close()
            self.cur = k
        f = cv2.LUT(f, self.lut); f = cv2.multiply(f, self.vig, scale=1 / 255)
        gp, gn = self.grain[n % 6]; f = cv2.subtract(cv2.add(f, gp), gn)
        for o in self.over:
            if o.o["t0"] - 0.6 <= t <= o.o["t1"] + 1.0: f = o.apply(f, t)
        # fade from / to black
        g = min(ramp(t, 0.0, 1.3), 1 - ramp(t, TL["duration"] - 1.5, TL["duration"]))
        if g < .999: f = (f.astype(np.float32) * g).astype(np.uint8)
        return f

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--out")
    ap.add_argument("--stills"); ap.add_argument("--outdir"); ap.add_argument("--crf", default="20")
    a = ap.parse_args(); eng = Engine()
    if a.stills:
        os.makedirs(a.outdir, exist_ok=True)
        for ts in a.stills.split(","):
            t = float(ts); f = eng.frame(t, int(t * FPS)); cv2.imwrite(f"{a.outdir}/t{t:07.2f}.jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    f0, f1 = a.frames
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "fast", "-crf", a.crf, "-maxrate", "13M", "-bufsize", "26M", "-pix_fmt", "yuv420p", "-g", "60", "-threads", "2", "-movflags", "+faststart", a.out],
                           stdin=subprocess.PIPE)
    import time; t_start = time.time()
    for n in range(f0, f1):
        enc.stdin.write(eng.frame(n / FPS, n).tobytes())
        if (n - f0) % 300 == 0: print(f"frame {n - f0}/{f1 - f0}  {(n - f0 + 1) / (time.time() - t_start):.1f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    main()
