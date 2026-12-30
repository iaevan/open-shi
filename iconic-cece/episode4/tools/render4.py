"""render4.py: the picture of Episode Four, composited in code from the supplied photographs and footage + the Remotion scenes (no generated imagery).
  python3 render4.py --seg 0/4 --out part0.mp4        render one of N time segments (run N in parallel, then join: build4.sh)
  python3 render4.py --stills 12.5,40 --outdir d      dump JPEG frames at those film seconds (QA)
Look: every photograph / SD clip sits in a thin cream frame over a blurred, darkened, plum-tinted plate of itself (nothing is stretched past ~2.6x; the soft source is presented as archive);
HD footage runs full-bleed.  Snow falls on the plate, a string of lights trims the top edge, film grade + grain + vignette, 0.4 s dissolves.  Remotion scenes (chapter cards, explainers, the
audio-reactive waveforms, credits) play as full-frame shots."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, json, math, subprocess, time
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from e4common import EP, SRC, WORK, FPS
import story4 as S

W, H = 1920, 1080
TL = json.load(open(f"{EP}/timeline.json")); SHOTS = TL["shots"]; TOTAL = TL["total"]
PLUM = np.array([72, 32, 74], np.float32)[::-1]; CREAM = (214, 238, 250); GOLD = (96, 176, 214)             # BGR
FONTS = f"{WORK}/fonts"
def font(n, s): return ImageFont.truetype(f"{FONTS}/{n}.ttf", s)
def sstep(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return sstep((t - a) / max(1e-6, b - a))
STING = {"intro": f"{EP}/sting_drive/ICONIC_HerStory_intro_16x9.mp4", "outro": f"{EP}/sting_drive/ICONIC_HerStory_outro_16x9.mp4"}

# ------------------------------------------------------------------------------------------------------------------- shared finishing layers
rng = np.random.default_rng(7)
GRAIN = [(np.dstack([np.clip(n, 0, 255).astype(np.uint8)] * 3), np.dstack([np.clip(-n, 0, 255).astype(np.uint8)] * 3)) for n in [rng.normal(0, 2.4, (H, W)).astype(np.float32) for _ in range(6)]]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.dstack([np.clip(255 * (1 - .34 * np.clip(rr - .35, 0, 1.2) ** 1.7), 0, 255).astype(np.uint8)] * 3)
xs = np.arange(256, dtype=np.float32) / 255; s_ = np.clip(.026 + .974 * (.5 + (xs - .5) * 1.06), 0, 1); LUT = np.dstack([np.clip(s_ * 255 * k, 0, 255).astype(np.uint8) for k in (.97, 1.0, 1.03)]).reshape(256, 1, 3)
TOPSHADE = (1 - .42 * np.clip(1 - np.arange(H, dtype=np.float32) / 120, 0, 1) ** 1.6)[:, None, None]
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H + 40), rng.uniform(26, 70), rng.choice([1.2, 1.6, 2.2, 3.0], p=[.4, .3, .2, .1]), rng.uniform(0, 6.28), rng.uniform(.2, .6)) for _ in range(72)]
BOKEH = [(rng.uniform(0, W), rng.uniform(0, H + 60), rng.uniform(14, 30), rng.uniform(9, 17), rng.uniform(0, 6.28)) for _ in range(12)]
BULBS = []; NSW = 8; SW_ = 2000 / NSW
for k in range(NSW):
    for j in range(1, 6): u = j / 6; BULBS.append((-40 + k * SW_ + u * SW_, 8 + 22 * math.sin(math.pi * u) + 12, [(122, 210, 255), (223, 243, 255), (128, 138, 255), (122, 210, 255), (223, 243, 255), (180, 227, 155)][(k * 5 + j) % 6]))
WIRE = []
for k in range(NSW):
    WIRE.append(np.array([[-40 + k * SW_ + (i / 24) * SW_, 8 + 22 * math.sin(math.pi * i / 24)] for i in range(25)], np.int32))

def garland(f, t, a=1.0):
    """string lights along the top edge (drawn into the top strip only)"""
    if a <= .01: return f
    strip = f[:64].astype(np.float32); glow = np.zeros_like(strip)
    for w_ in WIRE: cv2.polylines(strip, [w_], False, (52, 92, 120), 2, cv2.LINE_AA)
    for i, (x, y, c) in enumerate(BULBS):
        tw = .62 + .38 * math.sin(t * 2.3 + i * 1.9); cv2.circle(glow, (int(x), int(y)), 15, tuple(v * .5 * tw for v in c), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), 7); strip = 255 - (255 - strip) * (255 - glow * a) / 255
    for i, (x, y, c) in enumerate(BULBS):
        tw = .62 + .38 * math.sin(t * 2.3 + i * 1.9); cv2.ellipse(strip, (int(x), int(y)), (5, 7), 0, 0, 360, tuple(min(255, v * (.55 + .45 * tw) * 1.1) for v in c), -1, cv2.LINE_AA); cv2.circle(strip, (int(x) - 1, int(y) - 2), 1, (255, 255, 255), -1, cv2.LINE_AA)
    f[:64] = np.clip(strip * a + f[:64] * (1 - a), 0, 255).astype(np.uint8); return f

def snow_layer(t, shape=(H, W)):
    cv = np.zeros((H, W, 3), np.uint8)
    for (x0, y0, v, r, p, al) in FLAKES:
        x = ((x0 + math.sin(t * .55 + p) * 34 + t * 9) % (W + 60)) - 30; y = ((y0 + t * v) % (H + 40)) - 20; c = int(255 * al); cv2.circle(cv, (int(x), int(y)), max(1, int(round(r))), (c, c, c), -1, cv2.LINE_AA)
    for (x0, y0, v, r, p) in BOKEH:
        x = ((x0 + math.sin(t * .3 + p) * 40) % W); y = ((y0 + t * v * .45) % (H + 60)) - 30; cv2.circle(cv, (int(x), int(y)), int(r), (40, 46, 52), -1, cv2.LINE_AA)
    return cv

def plate_of(img_bgr, dark=.36, tint=.24):
    h, w = img_bgr.shape[:2]; s = max(W / w, H / h); b = cv2.resize(img_bgr, (max(W // 6, int(w * s / 6) + 1), max(H // 6, int(h * s / 6) + 1)), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(b, (0, 0), 9); b = cv2.resize(b, (W, H) if b.shape[:2] != (H, W) else (W, H), interpolation=cv2.INTER_CUBIC)
    p = b.astype(np.float32) * dark + PLUM * tint
    return np.clip(p, 0, 255).astype(np.uint8)

def frame_shadow(fx0, fy0, fw, fh):
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (fx0 + 8, fy0 + 20), (fx0 + fw + 8, fy0 + fh + 20), 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 26) * .62
    return m[..., None]

# ------------------------------------------------------------------------------------------------------------------- shot types
class Framed:
    """a still (photo or clip frame source) presented in a frame on its plate; subclass supplies .src(t) -> BGR"""
    mode = "frame"
    def layout(self, w, h, mode):
        self.mode = mode; self.iw, self.ih = w, h
        if mode == "full": self.fx0 = self.fy0 = 0; self.fw, self.fh = W, H; self.s0 = max(W / w, H / h); return
        BW, BH = 1560, 900; s0 = min(BW / w, BH / h, 2.6); self.s0 = s0; self.fw, self.fh = int(w * s0) // 2 * 2, int(h * s0) // 2 * 2; self.fx0 = (W - self.fw) // 2; self.fy0 = (H - self.fh) // 2 + 14
    def prep_plate(self, first):
        self.plate = plate_of(first); self.shadow = frame_shadow(self.fx0, self.fy0, self.fw, self.fh) if self.mode == "frame" else None
    def draw(self, t, img, u, fx=.5, fy=.5):
        z = 1 + .055 * u; s = self.s0 * z; cx = min(max(fx * self.iw, self.fw / 2 / s), self.iw - self.fw / 2 / s); cy = min(max(fy * self.ih, self.fh / 2 / s), self.ih - self.fh / 2 / s)
        M = np.array([[s, 0, self.fw / 2 - s * cx], [0, s, self.fh / 2 - s * cy]], np.float32)
        body = cv2.warpAffine(img, M, (self.fw, self.fh), flags=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        if s > 1.3: body = cv2.addWeighted(body, 1.3, cv2.GaussianBlur(body, (0, 0), 1.3), -.3, 0)
        if self.mode == "full": return body
        out = self.plate.astype(np.float32); out = np.clip(out + snow_layer(t).astype(np.float32) * .55, 0, 255); out = out * (1 - self.shadow)
        out = out.astype(np.uint8); out[self.fy0:self.fy0 + self.fh, self.fx0:self.fx0 + self.fw] = body
        cv2.rectangle(out, (self.fx0 - 1, self.fy0 - 1), (self.fx0 + self.fw, self.fy0 + self.fh), CREAM, 2, cv2.LINE_AA); return out

class PhotoShot(Framed):
    def __init__(self, sh):
        self.sh = sh; im = cv2.imread(f"{SRC}/photos/{sh['file']}", cv2.IMREAD_COLOR)
        if im is None: im = cv2.cvtColor(np.array(Image.open(f"{SRC}/photos/{sh['file']}").convert("RGB")), cv2.COLOR_RGB2BGR)
        h, w = im.shape[:2]; self.img = im; self.layout(w, h, "full" if (w / h >= 1.7 and w >= 1400) else "frame"); self.prep_plate(im)
        self.fy = {"vega": .45}.get(sh["key"], .5)
    def render(self, t): return self.draw(t, self.img, sstep((t - self.sh["t0"]) / max(.1, self.sh["t1"] - self.sh["t0"])), .5, self.fy)
    def close(self): pass

class ClipShot(Framed):
    def __init__(self, sh):
        self.sh = sh; self.cap = cv2.VideoCapture(f"{EP}/clips/{sh['id']}.mp4"); assert self.cap.isOpened(), sh["id"]
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); w, h = int(self.cap.get(3)), int(self.cap.get(4)); self.pos = -1; ok, first = self.cap.read(); self.last = first; self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0); self.pos = -1
        self.layout(w, h, "full" if h >= 700 else "frame"); self.prep_plate(first)
    def raw(self, t):
        idx = min(self.n - 1, max(0, int(round((t - self.sh["t0"]) * 30))))
        if idx == self.pos: return self.last
        if idx != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read(); self.pos = idx
        if ok: self.last = fr
        return self.last
    def render(self, t): return self.draw(t, self.raw(t), sstep((t - self.sh["t0"]) / max(.1, self.sh["t1"] - self.sh["t0"])) * .6, .5, .5)
    def close(self): self.cap.release()

class VideoShot:                        # a Remotion scene or a sting: full-frame, played as is
    def __init__(self, sh):
        self.sh = sh; path = STING[sh["which"]] if sh["k"] == "sting" else f"{EP}/mog/{sh['id']}.mp4"; self.cap = cv2.VideoCapture(path); assert self.cap.isOpened(), path
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30; self.pos = -1; self.last = None
    def render(self, t):
        idx = min(self.n - 1, max(0, int(round((t - self.sh["t0"]) * self.fps))))
        if idx == self.pos and self.last is not None: return self.last
        if idx != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read(); self.pos = idx
        if ok: self.last = fr
        return self.last if self.last is not None else np.zeros((H, W, 3), np.uint8)
    def close(self): self.cap.release()

def make_lt(l1, l2):
    """lower third: plum plate, gold rule, name + source (drawn once, slid in)"""
    f1, f2 = font("Montserrat_700Bold", 34), font("Montserrat_500Medium", 25); w = int(max(f1.getlength(l1) + 40 * 0 , f2.getlength(l2)) + 110)
    im = Image.new("RGBA", (w, 118), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, 117), 8, fill=(46, 20, 48, 232)); d.rectangle((0, 0, 6, 117), fill=(214, 176, 96, 255))
    x = 34; d.text((x, 20), l1, font=f1, fill=(250, 238, 214, 255)); d.text((x, 66), l2, font=f2, fill=(214, 176, 96, 255)); return np.array(im)

class Engine:
    def __init__(self):
        self.shots = SHOTS; self.objs = {}; self.lt = {}
        for i, s in enumerate(self.shots):
            if s.get("lt"): self.lt[i] = make_lt(*s["lt"])
    def obj(self, i):
        if i not in self.objs:
            s = self.shots[i]; k = s["k"]
            self.objs[i] = PhotoShot(s) if k == "photo" else ClipShot(s) if k == "clip" else VideoShot(s) if k in ("mog", "sting") else None
            if len(self.objs) > 5:
                for j in sorted(self.objs)[:-4]:
                    o = self.objs.pop(j)
                    if o is not None: o.close()
        return self.objs[i]
    def idx(self, t):
        lo, hi = 0, len(self.shots) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.shots[mid]["t0"] <= t + 1e-6: lo = mid
            else: hi = mid - 1
        return lo
    def shot_frame(self, i, t):
        s = self.shots[i]; o = self.obj(i); f = o.render(t)
        if s["k"] in ("photo", "clip"):
            f = cv2.LUT(f, LUT); f = cv2.multiply(f, VIG, scale=1 / 255); f = (f.astype(np.float32) * TOPSHADE).astype(np.uint8)
        return f
    def frame(self, t, n):
        k = self.idx(t); s = self.shots[k]; f = self.shot_frame(k, t); xf = DISS.get(s["k"], .4)
        if k > 0 and t < s["t0"] + xf and s["k"] != "sting" and self.shots[k - 1]["k"] != "sting":
            a = sstep((t - s["t0"]) / xf); f = cv2.addWeighted(self.shot_frame(k - 1, t), 1 - a, f, a, 0)
        if s["k"] in ("photo", "clip"):
            gp, gn = GRAIN[n % 6]; f = cv2.subtract(cv2.add(f, gp), gn); f = garland(f, t, ramp(t, s["t0"] + .02, s["t0"] + .5) if self.shots[k - 1]["k"] in ("mog", "sting") else 1.0)
            if k in self.lt and s.get("lt"):                                           # lower third, slid in for the first-person video
                lt = self.lt[k]; a = ramp(t, s["t0"] + .6, s["t0"] + 1.2) * (1 - ramp(t, s["t1"] - .9, s["t1"] - .4)); lh, lw = lt.shape[:2]; y0 = 830; x0 = int(96 - (1 - a) * 80)
                if a > .01:
                    r = lt[..., :3][..., ::-1].astype(np.float32); al = lt[..., 3:4].astype(np.float32) / 255 * a; roi = f[y0:y0 + lh, x0:x0 + lw].astype(np.float32); f[y0:y0 + lh, x0:x0 + lw] = (roi * (1 - al) + r * al).astype(np.uint8)
        g = min(ramp(t, 0, .04), 1 - ramp(t, TOTAL - .5, TOTAL))
        if g < .999: f = (f.astype(np.float32) * g).astype(np.uint8)
        return f
DISS = {"photo": .45, "clip": .40, "mog": .35, "sting": 0.0}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seg"); ap.add_argument("--range"); ap.add_argument("--out"); ap.add_argument("--stills"); ap.add_argument("--outdir"); ap.add_argument("--crf", default="15"); a = ap.parse_args(); eng = Engine()
    if a.stills:
        os.makedirs(a.outdir, exist_ok=True)
        for ts in a.stills.split(","):
            t = float(ts); cv2.imwrite(f"{a.outdir}/f_{t:07.2f}.jpg", eng.frame(t, int(round(t * 30))), [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    N = int(round(TOTAL * FPS))
    if a.range: n0, n1 = map(int, a.range.split(":")); i, n = 0, 1
    else: i, n = map(int, a.seg.split("/")); n0, n1 = N * i // n, N * (i + 1) // n
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-maxrate", "30M", "-bufsize", "60M", "-pix_fmt", "yuv420p", "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
    t0 = time.time()
    for fr in range(n0, n1):
        enc.stdin.write(eng.frame(fr / FPS, fr).tobytes())
        if (fr - n0) % 300 == 0: print(f"seg {i}/{n}: frame {fr - n0}/{n1 - n0}  {(fr - n0 + 1) / (time.time() - t0):.1f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__": main()
