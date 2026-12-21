"""Shot builders for the second cut of Episode Seven.  Each builder takes the shot record (t0, t1, p = parameters) and returns f(t) -> float32 BGR frame (0..1) at film time t.
All of them are built from the supplied photographs and clips (treat7.py); cameras are views of a plate that is a little bigger than the frame; kinetic type is drawn on top, on the spoken word.
  gphoto    a photograph as leaded glass (pieces assemble, then clear to the true photograph)            gbank     a bank of arched glass panels, each its own photograph, a camera along them
  reduct    a colour linocut of a photograph, printed in passes (and, if asked, peeled back to the photograph)       silkp     a photograph as a screen print, ink by ink
  cmyk      a four-ink halftone proof                                                                       clipfx    a supplied clip as a screen print / one-ink halftone / graded
  typecard  words on a printed ground
"""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, FPS, PLUM, PLUM_DK, CREAM, GOLD, INK, MAG
from e7lib import *
import treat7 as T

PW, PHH = int(W * 1.12), int(H * 1.12)
_C = {}
def cached(key, fn, keep=5):
    if key not in _C:
        if len(_C) >= keep: _C.pop(next(iter(_C)))
        _C[key] = fn()
    return _C[key]

def plate_of(p, w=PW, h=PHH):
    """the working picture for a shot: a face-driven crop, or a manual crop=(cx, cy, width) as fractions of the still"""
    if p.get("crop"): img = T.crop(p["pid"], *p["crop"], w, h, p.get("flip", False))
    else: img = T.fcrop(p["pid"], p.get("face", .30), w, h, p.get("dx", 0.0), p.get("dy", 0.0), p.get("flip", False))
    if p.get("lift"): img = np.clip(img, 0, 1) ** p["lift"]
    return img
def pkey(p, *names): return tuple(str(p.get(n)) for n in names)

_ENV = {}
def voice_env(beat):
    """the loudness of a narration paragraph, 30 per second, 0..1 (smoothed): lets the glass breathe with the voice"""
    if beat not in _ENV:
        import subprocess, json
        from e7common import EP
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{EP}/narr/b{beat:02d}.wav", "-f", "f32le", "-ac", "1", "-ar", "3000", "-"], capture_output=True, check=True).stdout, np.float32)
        hop = 100; n = len(x) // hop; e = np.sqrt(np.array([np.mean(x[i * hop:(i + 1) * hop] ** 2) for i in range(n)])); e = e / (np.percentile(e, 95) + 1e-6)
        e = cv2.GaussianBlur(e.astype(np.float32)[None], (0, 0), .9)[0]; _ENV[beat] = np.clip(e, 0, 1.3)
    return _ENV[beat]

def cam_at(keys, t):
    """keys: [(time, (cx, cy, zoom))] with cx, cy as fractions of the plate; smooth between keys, held outside"""
    if not keys: return (.5, .5, 1.0)
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            u = sstep((t - t0) / max(t1 - t0, 1e-6)); return tuple(x + (y - x) * u for x, y in zip(a, b))
def drift(t0, t1, z0=1.0, z1=1.08, c0=(.5, .5), c1=(.5, .5)): return [(t0, (c0[0], c0[1], z0)), (t1, (c1[0], c1[1], z1))]
def view(plate, keys, t, shake=0.0):
    ph, pw = plate.shape[:2]; cx, cy, z = cam_at(keys, t)
    if shake: cx += shake * math.sin(t * 1.7) / pw * 6; cy += shake * math.cos(t * 1.3) / ph * 6
    return warp_view(plate, cx * pw, cy * ph, z, border=cv2.BORDER_REFLECT)

def draw_texts(f, texts, t):
    for d in texts or []:
        col = bgr01(d.get("col", CREAM)); sh = d.get("shadow"); sh = (sh[0], sh[1], bgr01(sh[2]), sh[3]) if sh else None
        T.kin(f, d["text"], d.get("font", "Montserrat_700Bold"), d.get("size", 60), d.get("x", W / 2), d.get("y", H / 2), col, t, d["t0"], d.get("t1", 1e9), d.get("mode", "slam"), d.get("track", 0.0), sh, d.get("rot", 0.0), d.get("out", .22))

def keyed(keys, t, default=0.0):
    """a float that follows (time, value) keys, linear, held at both ends"""
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1: return a + (b - a) * (t - t0) / max(t1 - t0, 1e-6)

# ================================================================================================ glass
def build_gphoto(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]
    def plate():
        img = plate_of(p)
        return T.Glass(img, size=p.get("size", 40), seed=p.get("seed", 3), focus=(.5 + p.get("dx", 0) + p.get("fdx", 0), .5 + p.get("dy", 0) + p.get("fdy", 0)), palette=p.get("palette", "cathedral"), came=p.get("came", .8), fine=p.get("fine", 15), mixown=p.get("mixown", .3))
    g = cached(("g",) + pkey(p, "pid", "face", "crop", "dx", "dy", "size", "seed", "flip", "palette", "lift", "came"), plate)
    a0, a1 = p.get("assemble", (t0, t0)); c0, c1 = p.get("clear", (1e9, 1e9 + 1)); keys = p.get("cam") or drift(t0, t1, 1.0, 1.07)
    env = voice_env(p["voice"][0]) if p.get("voice") else None
    def f(t):
        a = ramp(t, a0, a1) if a1 > a0 else 1.0; c = ramp(t, c0, c1); lt = keyed(p.get("light"), t, 1.0) * (1 + .03 * math.sin(t * 2.1))
        if env is not None:
            b_, k_ = p["voice"]; u = (t - p["voice_t0"]) * 30.0; i = int(np.clip(u, 0, len(env) - 1)); lt *= 1 + k_ * float(env[i]) * (1.0 if 0 <= u < len(env) else 0.0)
        im = T.tone_glass(g.frame(assemble=a, clear=c, light=lt, glow=p.get("glow", 1.0), warm=p.get("warm", 0.0)))
        v = view(im, keys, t); v = v * vignette(H, W, p.get("vig", .32), 1.6)
        draw_texts(v, p.get("texts"), t); return v
    return f

def arch_mask(w, h):
    """a gothic lancet: straight sides, pointed arch (two arcs of radius w)"""
    S = 4; W_, H_ = w * S, h * S; sp = .866 * W_ + 6 * S; pts = [(0, H_), (0, sp)]
    for th in np.linspace(math.pi, 2 * math.pi / 3, 40): pts.append((W_ + W_ * math.cos(th), sp - W_ * math.sin(th)))
    for th in np.linspace(math.pi / 3, 0, 40): pts.append((W_ * math.cos(th), sp - W_ * math.sin(th)))
    pts += [(W_, sp), (W_, H_)]; m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 255, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def build_gbank(sh):
    """panels: list of dict(pid, face, dx, dy, light=[(t, v)...], clear=(t0, t1), assemble=(t0, t1)); a camera along the bank"""
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]; panels = p["panels"]; pw_, ph_ = p.get("pw", 520), p.get("ph", 860); gap = p.get("gap", 90); n = len(panels)
    CW = int(n * pw_ + (n + 1) * gap); CH = int(PHH * 1.0); y0 = (CH - ph_) // 2 + p.get("dy", 10)
    am = cached(("am", pw_, ph_), lambda: arch_mask(pw_, ph_)); gl = []
    for i, d in enumerate(panels):
        gl.append(cached(("gb",) + pkey(d, "pid", "face", "crop", "dx", "dy") + (pw_, ph_), lambda d=d, i=i: T.Glass(plate_of(d, pw_, ph_), size=d.get("size", 26), seed=5 + i, focus=(.5, .4), came=.6, fine=11, palette=d.get("palette", "cathedral")), keep=12))
    stone = cached(("stone", CW, CH), lambda: _stone(CW, CH))
    glowk = np.zeros((CH, CW, 3), np.float32)
    keys = p["cam"]
    def f(t):
        canvas = stone.copy(); halo = np.zeros_like(canvas)
        for i, (d, g) in enumerate(zip(panels, gl)):
            lt = keyed(d.get("light"), t, 1.0); c = ramp(t, *d["clear"]) if d.get("clear") else 0.0; a = ramp(t, *d["assemble"]) if d.get("assemble") else 1.0
            fr = T.tone_glass(g.frame(assemble=a, clear=c, light=lt, glow=.8)); x0 = gap + i * (pw_ + gap); m = am[..., None]
            sub = canvas[y0:y0 + ph_, x0:x0 + pw_]; sub[:] = sub * (1 - m) + fr * m
            halo[y0:y0 + ph_, x0:x0 + pw_] += fr * m * min(lt, 1.2)
            lb = d.get("label")
            if lb:
                u = ramp(t, lb[1], lb[1] + .35)
                if u > 0: put_text(canvas, lb[0], "Cinzel_Variable:700", lb[2] if len(lb) > 2 else 58, x0 + pw_ / 2, y0 + ph_ + 62 + (1 - u) * 14, (214, 176, 96), u, .16, "c")
            # a sill and a lit frame around the opening
            cv2.rectangle(canvas, (x0 - 6, y0 + ph_), (x0 + pw_ + 6, y0 + ph_ + 14), (.05, .04, .06), -1)
        hb = cv2.resize(cv2.GaussianBlur(cv2.resize(halo, (CW // 6, CH // 6), interpolation=cv2.INTER_AREA), (0, 0), 6), (CW, CH), interpolation=cv2.INTER_LINEAR)
        canvas = np.clip(canvas + hb * .55 * (stone[..., :1] * 3 + .4), 0, 1.4)
        v = view(canvas, keys, t) * vignette(H, W, .35, 1.6); v = np.clip(v, 0, 1)
        draw_texts(v, p.get("texts"), t); return v
    return f

def _stone(w, h):
    base = np.array([.045, .032, .05], np.float32); n = fbm(h, w, 4, ((40, 1.0), (12, .5), (3, .3))); img = np.zeros((h, w, 3), np.float32) + base * (.7 + .9 * n[..., None])
    # courses of ashlar: faint mortar lines
    for y in range(0, h, 150): img[max(0, y - 1):y + 2] *= .6
    for r, y in enumerate(range(0, h, 150)):
        for x in range((r % 2) * 150, w, 300): img[y:y + 150, max(0, x - 1):x + 2] *= .6
    return img

# ================================================================================================ woodcut colour print
def build_reduct(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]
    def mk():
        img = plate_of(p) if p.get("lift") else np.clip(plate_of(dict(p, lift=.8)), 0, 1)
        return T.Reduction(img, p["pal"], p.get("key", (24, 14, 20)), seed=p.get("seed", 2), pitch=p.get("pitch", 7.5), angle=p.get("angle", 35), bands=p.get("bands", (.86, .58, .30)), outline=p.get("outline", 1.6)), img
    r, img = cached(("r",) + pkey(p, "pid", "face", "crop", "dx", "dy", "seed", "flip", "lift", "pal", "pitch", "angle", "bands"), mk)
    passes = p.get("passes", [t0 + .1, t0 + .9, t0 + 1.7, t0 + 2.5]); pd = p.get("pass_dur", .85); keys = p.get("cam") or drift(t0, t1, 1.0, 1.06)
    peel = p.get("peel"); drain = p.get("drain")
    def f(t):
        ps = [ramp(t, a, a + pd) for a in passes]; settle = ramp(t, passes[-1], passes[-1] + 1.2)
        im = r.frame(ps, settle)
        if drain and t >= drain[0]:
            u = sstep((t - drain[0]) / max(drain[1] - drain[0], 1e-3)); g = T.luma(im)[..., None]; mono = bgr01((74, 32, 72)) * (1 - g) + bgr01((244, 236, 216)) * g; im = im * (1 - u) + mono * u
        if peel and t >= peel[0]:
            u = clamp((t - peel[0]) / (peel[1] - peel[0])); im = T.wipe(im, np.clip(img, 0, 1), u, "ink", 7)
        v = view(im, keys, t); draw_texts(v, p.get("texts"), t); return v * vignette(H, W, .18, 1.6)
    return f
def paper_frame(img):
    """the photograph with a thin paper margin look (kept simple: the print itself)"""
    return img

# ================================================================================================ silkscreen
def build_silkp(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]
    def mk():
        img = plate_of(p)
        return T.Silk(np.clip(img, 0, 1), p["inks"], thr=p.get("thr", (.30, .50, .70, .86)), key=p.get("key", (20, 10, 22)), seed=p.get("seed", 1), sigma=p.get("sigma", 2.4), detail=p.get("detail", 1.0))
    s = cached(("s",) + pkey(p, "pid", "face", "crop", "dx", "dy", "seed", "flip", "lift", "inks", "thr"), mk)
    n = len(p["inks"]); passes = p.get("passes", [t0 + .15 + .55 * i for i in range(n)]); pd = p.get("pass_dur", .6); keys = p.get("cam") or drift(t0, t1, 1.0, 1.06)
    def f(t):
        ps = [1.0] + [ramp(t, a, a + pd) for a in passes[1:]] + [ramp(t, passes[-1] + .3, passes[-1] + .3 + pd)]; settle = ramp(t, passes[-1], passes[-1] + 1.4)
        if t < passes[0]: ps[0] = 0.0
        im = s.frame(ps, settle) if t >= passes[0] else np.zeros((PHH, PW, 3), np.float32) + .02
        v = view(im, keys, t); draw_texts(v, p.get("texts"), t); return v
    return f

# ================================================================================================ colour halftone proof
def build_cmyk(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]; keys = p.get("cam") or drift(t0, t1, 1.0, 1.05)
    img = cached(("ci",) + pkey(p, "pid", "face", "crop", "dx", "dy", "flip", "lift"), lambda: np.clip(plate_of(dict(p, lift=p.get("lift", .62))), 0, 1))
    lat = cached(("cl", PW, PHH, p.get("pitch", 13)), lambda: T.cmyk_lattices(PW, PHH, p.get("pitch", 13)))
    full = {}
    def frame_at(sw):
        k = round(sw, 2)
        if k >= 1.0:
            if "f" not in full: full["f"] = T.half_cmyk(img, lat, 1.0)
            return full["f"]
        return T.half_cmyk(img, lat, k)
    sw0, sw1 = p.get("swell", (t0, t0 + 1.2))
    def f(t):
        s_ = sstep(ramp(t, sw0, sw1)) * (1 + .22 * keyed(p.get("pulse"), t, 0.0)); s_ = min(1.2, s_)
        im = frame_at(s_) if s_ < .999 or s_ > 1.001 else frame_at(1.0)
        v = view(im, keys, t); draw_texts(v, p.get("texts"), t); return v
    return f

# ================================================================================================ clips
SILK_INKS = [(74, 32, 72), (178, 32, 111), (240, 138, 36), (232, 176, 74), (250, 238, 214)]
def build_clipfx(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]; clip = cached(("clip", p["clip"]), lambda: T.Clip(p["clip"]), keep=8); keys = p.get("cam") or drift(t0, t1, 1.0, 1.0)
    fx = p.get("fx", "silk"); inks = p.get("inks", SILK_INKS)
    def f(t):
        ts = p["src"] + (t - t0) * p.get("rate", 1.0); fr = clip.getf(ts, W, H)
        if fx == "silk": im = T.silk_video(fr, inks, thr=p.get("thr", (.28, .46, .66, .84)))
        elif fx == "half":
            lat = cached(("hl", W, H, p.get("pitch", 11)), lambda: __import__("half7").Lat(W, H, p.get("pitch", 11), 45)); import half7 as hf
            cov = 1 - np.clip(T.clahe(T.luma(fr), 2.0, (4, 4)), 0, 1); im = hf.newsprint(W, H); hf.over(im, hf.dots(cov, lat, 1.05), hf.INKP, .96)
        elif fx == "grade": im = T.grade(fr, gamma=p.get("gamma", .9), vig=.25)
        else: im = fr
        cx, cy, z = cam_at(keys, t)
        if abs(z - 1) > 1e-3 or abs(cx - .5) > 1e-3 or abs(cy - .5) > 1e-3: im = warp_view(im, cx * W, cy * H, z, border=cv2.BORDER_REFLECT)
        if p.get("flash") and t - t0 < .12: im = im + (1 - (t - t0) / .12) * .5
        draw_texts(im, p.get("texts"), t); return im
    return f

# ================================================================================================ words on a ground
def build_typecard(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]; ground = p.get("ground", "paper"); tone = tuple(p.get("tone", (244, 236, 216)))
    if ground == "paper": bg = cached(("bgp", tone), lambda: np.ascontiguousarray(T.paper_img(PHH, PW, tone)))
    elif ground == "plum": bg = cached(("bgl",), lambda: _plum_ground())
    elif ground == "news": bg = cached(("bgn",), lambda: __import__("half7").newsprint(PW, PHH))
    else: bg = cached(("bgi", tone), lambda: np.zeros((PHH, PW, 3), np.float32) + bgr01(tone) * (.9 + .2 * fbm(PHH, PW, 9, ((60, 1.0), (14, .4)))[..., None]))
    keys = p.get("cam") or drift(t0, t1, 1.0, 1.04)
    def f(t):
        v = view(bg, keys, t).copy(); draw_texts(v, p.get("texts"), t)
        for d in p.get("rules", []):                              # printed rules: (t, x0, x1, y, th, rgb)
            u = ramp(t, d[0], d[0] + .35);
            if u > 0: cv2.rectangle(v, (int(d[1]), int(d[3])), (int(d[1] + (d[2] - d[1]) * u), int(d[3] + d[4])), tuple(float(x) for x in bgr01(d[5])), -1)
        return v
    return f
def _plum_ground():
    y, x = np.mgrid[0:PHH, 0:PW].astype(np.float32); r = np.hypot((x - PW / 2) / PW, (y - PHH / 2) / PHH)
    return (bgr01(PLUM)[None, None] * (1.25 - 1.1 * r[..., None]) + bgr01(PLUM_DK)[None, None] * (r[..., None] * .6)).astype(np.float32)

# ================================================================================================ a to-do list in marker on paper
def build_checklist(sh):
    p = sh["p"]; t0, t1 = sh["t0"], sh["t1"]; bg = cached(("bgp", (244, 236, 216)), lambda: np.ascontiguousarray(T.paper_img(PHH, PW, (244, 236, 216)))); keys = p.get("cam") or drift(t0, t1, 1.0, 1.04)
    rows = p["rows"]; x0 = p.get("x", 470); y0 = p.get("y", 330); dy = p.get("dy", 150); size = p.get("size", 78); ink = bgr01((40, 22, 36)); mag = bgr01((178, 32, 111))
    def f(t):
        v = view(bg, keys, t).copy()
        for i, r in enumerate(rows):
            y = y0 + i * dy; ta = r.get("t", t0 + .3 + .25 * i); u = ramp(t, ta, ta + .3); col = mag if r.get("hot") else ink
            if u <= 0: continue
            yo = y + (r.get("sink") and sstep(ramp(t, *r["sink"])) * 90 or 0)
            a_ = u * (1 - (r.get("fade") and ramp(t, *r["fade"]) * .6 or 0))
            cv2.rectangle(v, (x0, int(yo - size * .62)), (x0 + int(size * .72), int(yo + size * .10)), tuple(float(c) for c in col), 4, cv2.LINE_AA)
            put_text(v, r["text"], "AlfaSlabOne_Regular", size, x0 + size * 1.1, yo, tuple(int(x) for x in ((178, 32, 111) if r.get("hot") else (40, 22, 36))), a_, 0.02, "l")
            if r.get("tick") is not None:
                k = ramp(t, r["tick"], r["tick"] + .28)
                if k > 0:
                    pts = np.array([(x0 + size * .08, yo - size * .28), (x0 + size * .30, yo - size * .02), (x0 + size * 1.0, yo - size * .95)], np.float32)
                    n1 = min(1.0, k * 1.8); n2 = max(0.0, k * 1.8 - .8)
                    pa = pts[0] + (pts[1] - pts[0]) * n1; cv2.line(v, tuple(int(x) for x in pts[0]), tuple(int(x) for x in pa), tuple(float(c) for c in mag), 11, cv2.LINE_AA)
                    if n2 > 0: pb = pts[1] + (pts[2] - pts[1]) * min(1, n2 / .2); cv2.line(v, tuple(int(x) for x in pts[1]), tuple(int(x) for x in pb), tuple(float(c) for c in mag), 11, cv2.LINE_AA)
        draw_texts(v, p.get("texts"), t); return v * vignette(H, W, .18, 1.6)
    return f

BUILD2 = dict(gphoto=build_gphoto, gbank=build_gbank, reduct=build_reduct, silkp=build_silkp, cmyk=build_cmyk, clipfx=build_clipfx, typecard=build_typecard, checklist=build_checklist)
