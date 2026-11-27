"""Picture of the 30-second Episode Three trailer, drawn in code from the episode's own stills and clips (no generated imagery).
  python3 trailer.py --fmt 16x9|9x16|1x1 --out trailer_16x9_silent.mp4          render all 900 frames (video only; sound is mix_trailer.py)
  python3 trailer.py --fmt 9x16 --stills 1,9,19.5,25,28.5 --outdir d             dump JPEG frames at those film seconds (QA)
The timeline (shots, text, flashes) is trailer_spec.py.  16:9 = full-bleed crops; 9:16 = full-bleed stills, clips as a feathered 4:5 window over their own blurred
plate (720p sources would be enlarged 2.7x otherwise); 1:1 = full-bleed crops."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, json, math, subprocess, time
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from e2common import EP, PH, HERE, pid, PLUM, GOLD, CREAM, PF, PFI, MB, MS, MM, text_w
import trailer3_spec as S

FMT = {"16x9": dict(W=1920, H=1080, k=1.00, ty=.825, wy=.80, maxw=.84, bug="tr"),
       "9x16": dict(W=1080, H=1920, k=.74, ty=.745, wy=.70, maxw=.86, bug="tc"),
       "1x1":  dict(W=1080, H=1080, k=.78, ty=.82, wy=.80, maxw=.86, bug="tr")}
FONT = {"PF": PF, "PFI": PFI, "MB": MB, "MS": MS, "MM": MM}
LOGOS = os.path.join(HERE, "..", "..", "brand", "kit", "logos-png")
BGR = lambda c: (c[2], c[1], c[0])
def sstep(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return sstep((t - a) / max(1e-6, b - a))
def env(t, t0, t1, fin=.22, fout=.22): return min(ramp(t, t0, t0 + fin), 1 - ramp(t, t1 - fout, t1))

def text_img(lines, maxw, align="m", pad=44, shadow=True):
    """lines: [(text, fontkey, size, (r,g,b), tracking_em)] -> RGBA uint8 with soft shadow. Each line is shrunk to fit maxw."""
    rows = []
    for text, fk, size, col, trk in lines:
        sz = int(size)
        while sz > 12 and text_w(FONT[fk](sz), text, trk * sz) > maxw: sz -= 2
        rows.append((text, FONT[fk](sz), sz, col, trk * sz))
    wmax = int(max(text_w(f, t, tk) for t, f, sz, c, tk in rows)); gap = [int(r[2] * .16) for r in rows]
    Hh = int(sum(r[2] * 1.2 for r in rows) + sum(gap)) + 2 * pad; Ww = wmax + 2 * pad
    lay = Image.new("RGBA", (Ww, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); y = pad
    for (t, f, sz, c, tk), g in zip(rows, gap):
        w = text_w(f, t, tk); x = pad + (wmax - w) / 2 if align == "m" else pad
        if tk:
            for ch in t: d.text((x, y), ch, font=f, fill=c + (255,)); x += f.getlength(ch) + tk
        else: d.text((x, y), t, font=f, fill=c + (255,))
        y += int(sz * 1.2) + g
    if shadow:
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); a = lay.split()[3].point(lambda v: int(v * .62)); sh.paste((8, 2, 10, 255), (0, 0), a)
        sh = sh.filter(ImageFilter.GaussianBlur(9)); out = Image.new("RGBA", lay.size, (0, 0, 0, 0)); out.paste(sh, (0, 4), sh); out.alpha_composite(lay); lay = out
    return np.array(lay)

def blit(f, rgba, cx, cy, a=1.0, scale=1.0, dy=0):
    if a <= .003: return
    if abs(scale - 1) > .01: rgba = cv2.resize(rgba, (max(1, int(rgba.shape[1] * scale)), max(1, int(rgba.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2 + dy); H, W = f.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return
    r = rgba[ya - y0:yb - y0, xa - x0:xb - x0]; al = r[..., 3:4].astype(np.float32) / 255 * a; roi = f[ya:yb, xa:xb].astype(np.float32)
    f[ya:yb, xa:xb] = (roi * (1 - al) + r[..., 2::-1].astype(np.float32) * al).astype(np.uint8)

def cover(im, W, H, fx, fy, z):
    h, w = im.shape[:2]; s = max(W / w, H / h) * z; ww, hh = W / s, H / s
    cx = min(max(fx * w, ww / 2), w - ww / 2); cy = min(max(fy * h, hh / 2), h - hh / 2)
    M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if s > 1.25: out = cv2.addWeighted(out, 1.35, cv2.GaussianBlur(out, (0, 0), 1.4), -.35, 0)
    return out
def blurred_plate(im, W, H, dark=.34, tint=.22):
    h, w = im.shape[:2]; s = max(W / w, H / h); b = cv2.resize(im, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA)
    y0, x0 = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2; b = cv2.GaussianBlur(b[y0:y0 + H, x0:x0 + W], (0, 0), 34).astype(np.float32)
    return np.clip(b * dark + np.array(BGR(PLUM), np.float32) * tint, 0, 255).astype(np.uint8)
def card_window(im, W, H, fx, fy, z):
    """9:16 clips: a 4:5 window over its own blurred plate, feathered top and bottom"""
    bg = blurred_plate(im, W, H); ch = int(W * 1.25); y0 = int(H * .13); h, w = im.shape[:2]
    win = cover(im, W, ch, fx, fy, z); m = np.ones((ch, 1), np.float32); fe = int(ch * .11)
    m[:fe, 0] = np.linspace(0, 1, fe) ** 1.5; m[-fe:, 0] = np.linspace(1, 0, fe) ** 1.5
    roi = bg[y0:y0 + ch].astype(np.float32); bg[y0:y0 + ch] = (roi * (1 - m[..., None]) + win.astype(np.float32) * m[..., None]).astype(np.uint8); return bg

class Shot:
    def __init__(self, sh, eng):
        self.sh = sh = {**sh, **sh.get("alt", {}).get(eng.fmt, {})}; self.e = eng; self.t0, self.t1 = sh["t0"], sh["t1"]; self.im = None; self.cap = None; self.last = (-9, None)
    def prep(self):
        if self.im is not None or self.cap is not None or self.sh["kind"] == "black": return
        W, H = self.e.W, self.e.H
        if self.sh["kind"] == "still":
            im = cv2.imread(f"{PH}/{pid(self.sh['id'])}.png"); assert im is not None, self.sh["id"]; h, w = im.shape[:2]
            need = max(W / w, H / h) * 1.3                                   # keep ~1.3x headroom for the push-in, never more pixels than needed
            self.im = cv2.resize(im, (int(w * need) + 1, int(h * need) + 1), interpolation=cv2.INTER_AREA) if need < .75 else im
        else:
            self.cap = cv2.VideoCapture(f"{EP}/clips/{self.sh['id']}.mp4"); assert self.cap.isOpened(), self.sh["id"]
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0; self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.pos = -1
            need = (self.sh.get("ss", 0) + self.t1 - self.t0) * self.fps
            assert need <= self.n + 2, f"{self.sh['id']}: window ends at frame {need:.0f}, clip has {self.n}"
    def raw(self, t):
        if self.sh["kind"] == "still": return self.im
        idx = min(self.n - 1, max(0, int(round((self.sh.get("ss", 0) + (t - self.t0)) * self.fps))))
        if idx == self.last[0]: return self.last[1]
        if idx != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read(); self.pos = idx
        if not ok: fr = self.last[1]
        self.last = (idx, fr); return fr
    def render(self, t):
        W, H = self.e.W, self.e.H; sh = self.sh
        if sh["kind"] == "black": return np.zeros((H, W, 3), np.uint8)
        self.prep(); t = min(max(t, self.t0), self.t1); u = sstep((t - self.t0) / max(1e-6, self.t1 - self.t0)); z = sh.get("z0", 1.0) + (sh.get("z1", 1.0) - sh.get("z0", 1.0)) * u
        fr = self.raw(t); fx, fy = sh.get("fx", .5), sh.get("fy", .4)
        f = card_window(fr, W, H, fx, fy, z) if (sh["kind"] == "clip" and self.e.fmt == "9x16") else cover(fr, W, H, fx, fy, z)
        return self.look(f, sh.get("look", "warm"))
    def look(self, f, look):
        if look == "cold":      # the breakdown: drained, a little darker, cooler
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32); f = np.clip((g + (f.astype(np.float32) - g) * .50) * .84 + np.array([10, 4, 0], np.float32), 0, 255).astype(np.uint8)
        elif look == "eyes":
            f = np.clip((f.astype(np.float32) - 128) * 1.08 + 124, 0, 255).astype(np.uint8)
        return f
    def close(self):
        if self.cap is not None: self.cap.release(); self.cap = None

class Engine:
    def __init__(self, fmt):
        c = FMT[fmt]; self.fmt = fmt; self.W, self.H = c["W"], c["H"]; self.c = c; W, H = self.W, self.H
        self.shots = [Shot(s, self) for s in S.SHOTS]; self.cur = -1
        rng = np.random.default_rng(7); self.grain = []
        for _ in range(6):
            n = rng.normal(0, 2.6, (H, W)).astype(np.float32); self.grain.append((np.dstack([np.clip(n, 0, 255).astype(np.uint8)] * 3), np.dstack([np.clip(-n, 0, 255).astype(np.uint8)] * 3)))
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        self.vig = np.dstack([np.clip(255 * (1 - .36 * np.clip(r - .35, 0, 1.2) ** 1.7), 0, 255).astype(np.uint8)] * 3)
        xs = np.arange(256, dtype=np.float32) / 255; s_ = .5 + (xs - .5) * 1.07; s_ = np.clip(.028 + .972 * s_, 0, 1)
        self.lut = np.dstack([np.clip(s_ * 255 * k_, 0, 255).astype(np.uint8) for k_ in (.972, 1.0, 1.028)]).reshape(256, 1, 3)
        gy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; self.grad = np.clip((gy - .56) / .44, 0, 1) ** 1.3          # bottom shade behind captions
        self.texts = [self.build_text(o) for o in S.TEXT]; self.bug = self.build_bug(); self.card = self.build_card()
    # ------------------------------------------------------------------ text
    def build_text(self, o):
        k = self.c["k"]; W = self.W; mw = W * self.c["maxw"]; kk = o["k"]; sm = .78 if o.get("small") else 1.0
        if kk == "question": L = [(S.Q_KICK, "MB", 31 * k, GOLD, .34), (S.Q_LINE, "PFI", 104 * k, CREAM, 0)]
        elif kk == "line":
            L = [(o["text"], "PFI", 88 * k * sm, CREAM, 0)]
            if o.get("gold"): L.append((o["gold"], "PF", 118 * k * sm, GOLD, .06))
        elif kk == "lyric": L = [("UNAPOLOGETICALLY", "MB", 50 * k, CREAM, .2), ("ICONIC.", "PF", 150 * k, GOLD, .08)]
        elif kk == "tag": L = [(o["kick"], "MB", 27 * k, CREAM, .3)]
        elif kk == "word": L = [(o["text"], "PF", 205 * k, GOLD, .10)]
        elif kk == "quote":
            L = [(o["text"], "PFI", 100 * k, CREAM, 0)]
            if o.get("attrib"): L.append((S.WHO, "MB", 29 * k, GOLD, .34))
        if kk == "word": mw = W * .74                                   # the big words pop to 1.14x: keep them >= ~70 px from the edges at the peak
        return dict(o=o, img=text_img(L, mw))
    def build_bug(self):
        im = cv2.imread(os.path.join(LOGOS, "ICONIC_logo_horizontal_for-dark-bg.png"), cv2.IMREAD_UNCHANGED); bw = int(250 * self.c["k"] ** .5 * (1.0 if self.fmt != "9x16" else 1.05))
        im = cv2.resize(im, (bw, int(im.shape[0] * bw / im.shape[1])), interpolation=cv2.INTER_AREA); return cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
    def build_card(self):
        W, H, k = self.W, self.H, self.c["k"]; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W * .5) / (W * .62)) ** 2 + ((y - H * .46) / (H * .75)) ** 2); kk = np.clip(1 - r, 0, 1) ** 1.4
        top = np.array(PLUM, np.float32) * .30; mid = np.array(PLUM, np.float32) * 1.05
        bg = cv2.cvtColor(np.clip(top * (1 - kk[..., None]) + mid * kk[..., None], 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        lg = cv2.imread(os.path.join(LOGOS, "ICONIC_logo_tagline_presented-by_for-dark-bg.png"), cv2.IMREAD_UNCHANGED); lg = cv2.cvtColor(lg, cv2.COLOR_BGRA2RGBA)
        if self.fmt == "16x9":
            lw = 720; lg = cv2.resize(lg, (lw, int(lg.shape[0] * lw / lg.shape[1])), interpolation=cv2.INTER_AREA); logo_xy = (W * .285, H * .50)
            txt = text_img([(S.CARD[0], "MB", 32, GOLD, .36), (S.CARD[1], "PF", 112, CREAM, .02), (S.CARD[2], "PFI", 62, GOLD, 0)], W * .40, align="l")
            txt_xy = (W * .535 + txt.shape[1] / 2, H * .50); rule = (int(W * .50), int(H * .5 - 195), int(H * .5 + 195))
        else:
            lw = int(W * (.66 if self.fmt == "9x16" else .46)); lg = cv2.resize(lg, (lw, int(lg.shape[0] * lw / lg.shape[1])), interpolation=cv2.INTER_AREA)
            ty = .20 if self.fmt == "9x16" else .15; logo_xy = (W / 2, H * (.64 if self.fmt == "9x16" else .66))
            txt = text_img([(S.CARD[0], "MB", 30 * k * 1.15, GOLD, .36), (S.CARD[1], "PF", 104 * k * 1.15, CREAM, .02), (S.CARD[2], "PFI", 58 * k * 1.15, GOLD, 0)], W * .88)
            txt_xy = (W / 2, H * ty + (0 if self.fmt == "9x16" else 20)); rule = None
        return dict(bg=bg, logo=lg, logo_xy=logo_xy, txt=txt, txt_xy=txt_xy, rule=rule)
    # ------------------------------------------------------------------ frame
    def idx(self, t):
        i = 0
        for j, s in enumerate(self.shots):
            if s.t0 <= t + 1e-6: i = j
        return i
    def frame(self, t, n):
        W, H = self.W, self.H; k = self.idx(t); sh = self.shots[k]
        if k != self.cur:
            for j in range(max(0, k - 2)): self.shots[j].close()
            self.cur = k
        if t >= S.CARD_T: f = self.card_frame(t)
        else:
            f = sh.render(t); xf = sh.sh.get("xf", 0)
            if k > 0 and xf > 0 and t < sh.t0 + xf:
                a = sstep((t - sh.t0) / xf); f = cv2.addWeighted(self.shots[k - 1].render(t), 1 - a, f, a, 0)
            fade = min(ramp(t, sh.t0, sh.t0 + sh.sh["fin"]) if sh.sh.get("fin") else 1.0, 1 - ramp(t, sh.t1 - sh.sh["fout"], sh.t1) if sh.sh.get("fout") else 1.0)
            if fade < .999: f = (f.astype(np.float32) * fade).astype(np.uint8)
            f = cv2.LUT(f, self.lut); f = cv2.multiply(f, self.vig, scale=1 / 255); gp, gn = self.grain[n % 6]; f = cv2.subtract(cv2.add(f, gp), gn)
            f = self.overlays(f, t)
        for (ft, st, dec) in S.FLASH:                                              # flashes on the drop, the return and the hit
            if ft - 1 / S.FPS * .5 <= t < ft + dec * 3:
                a = st * math.exp(-(t - ft) / (dec * .5)) if t >= ft else 0
                if a > .01: f = (f.astype(np.float32) * (1 - a) + np.array(BGR(CREAM), np.float32) * a).astype(np.uint8)
        g = min(ramp(t, 0, .05), 1 - ramp(t, S.DUR - .45, S.DUR))
        if g < .999: f = (f.astype(np.float32) * g).astype(np.uint8)
        return f
    def overlays(self, f, t):
        W, H = self.W, self.H; act = []; sh_a = 0.0
        for tx in self.texts:
            o = tx["o"]
            if not (o["t0"] - .1 <= t <= o["t1"] + .1): continue
            a = env(t, o["t0"], o["t1"], .2 if o["k"] != "word" else .05, .22 if o["k"] != "word" else .06)
            if a <= 0: continue
            act.append((tx, o, a))
            sh_a = max(sh_a, a * (.45 if o["k"] in ("tag", "word") else .66))
        if sh_a > .004:                                                   # shade the bottom of the picture behind captions
            f = (f.astype(np.float32) * (1 - self.grad * sh_a)[..., None]).astype(np.uint8)
        for tx, o, a in act:
            kd = o["k"]; cy = H * self.c["ty"]
            if kd == "word": cy = H * self.c["wy"]
            elif kd == "question": cy = H * (self.c["ty"] - .02)
            elif kd == "lyric": cy = H * (self.c["ty"] - .03)
            elif kd == "tag": cy = H * (.90 if self.fmt == "16x9" else self.c["ty"] + .09)
            pop = 1 + .14 * math.exp(-max(0, t - o["t0"]) * 16) if kd == "word" else 1.0
            dy = 0 if kd == "word" else (1 - ramp(t, o["t0"], o["t0"] + .3)) * 18 * self.c["k"]
            blit(f, tx["img"], W / 2, cy, a, pop, dy=dy)
        a = .74 * ramp(t, .9, 1.6) * (1 - ramp(t, S.CARD_T - .35, S.CARD_T - .05))      # the series logo in the corner (every picture section)
        if a > .01:
            h, w = self.bug.shape[:2]; m = 52 * self.c["k"] ** .3
            cx = W / 2 if self.c["bug"] == "tc" else W - w / 2 - m - 10; cy = (150 if self.c["bug"] == "tc" else m + h / 2 + 4)
            blit(f, self.bug, cx, cy, a)
        return f
    def card_frame(self, t):
        W, H = self.W, self.H; c = self.card; f = c["bg"].copy(); u = t - S.CARD_T
        # soft gold dust
        for i in range(26):
            r_ = np.random.default_rng(i); x0, y0, v = r_.uniform(0, 1), r_.uniform(0, 1), r_.uniform(.012, .03)
            xx = (x0 + .02 * math.sin(t * .8 + i)) % 1; yy = (y0 - t * v) % 1; cv2.circle(f, (int(xx * W), int(yy * H)), 2 + i % 3, (int(GOLD[2] * .8), int(GOLD[1] * .8), int(GOLD[0] * .8)), -1, cv2.LINE_AA)
        f = cv2.GaussianBlur(f, (0, 0), 1.0)
        lx, ly = c["logo_xy"]; a = ramp(u, .04, .5); blit(f, c["logo"], lx, ly, a, .94 + .06 * sstep(u / .8))
        if c["rule"]:
            x, y0, y1 = c["rule"]; ra = ramp(u, .25, .7) * .8; h_ = int((y1 - y0) * ramp(u, .25, .8)); yc = (y0 + y1) // 2
            cv2.line(f, (x, yc - h_ // 2), (x, yc + h_ // 2), tuple(int(v * ra) for v in BGR(GOLD)), 2, cv2.LINE_AA)
        blit(f, c["txt"], c["txt_xy"][0], c["txt_xy"][1], ramp(u, .22, .7), 1.0, dy=(1 - ramp(u, .22, .8)) * 14)
        f = cv2.multiply(f, self.vig, scale=1 / 255); return f

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--fmt", required=True, choices=list(FMT)); ap.add_argument("--out"); ap.add_argument("--stills"); ap.add_argument("--outdir")
    ap.add_argument("--crf", default="17"); a = ap.parse_args(); eng = Engine(a.fmt)
    if a.stills:
        os.makedirs(a.outdir, exist_ok=True)
        for ts in a.stills.split(","):
            t = float(ts); cv2.imwrite(f"{a.outdir}/{a.fmt}_{t:06.2f}.jpg", eng.frame(t, int(round(t * S.FPS))), [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    N = int(round(S.DUR * S.FPS)); W, H = eng.W, eng.H
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(S.FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf,
                            "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-g", "30", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    t_start = time.time()
    for n in range(N):
        enc.stdin.write(eng.frame(n / S.FPS, n).tobytes())
        if n % 150 == 0: print(f"{a.fmt}: frame {n}/{N}  {(n + 1) / (time.time() - t_start):.1f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__": main()
