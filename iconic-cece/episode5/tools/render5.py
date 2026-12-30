"""render5.py: the picture of Episode Five, composited in code from $EP/timeline.json (plan5.py), the supplied photographs and the illustrative footage.
  python3 render5.py --seg 0/4 --out part0.mp4        render one of N time segments (run N in parallel, then join: build5.sh)
  python3 render5.py --stills 12.5,40 --outdir d      dump frames at those film seconds (QA)
Shots
  T  the light table (world5): one camera path over the whole film (consecutive table shots are one continuous move), loupes, catalogue tags, the table light
  D  a double exposure (de5)      C  a chapter card (the series layout)      X  the series title card (brand kit) with the episode name
  credits_card / credits_roll (the series layout, after Episode Four)      sting: the series intro / outro, as supplied
Joins: table <-> double exposure by a luma dissolve (the incoming picture's light arrives first); cards by a dissolve; stings by a cut.
Finish: film curve + vignette on the table and the double exposures, fine grain on everything but the stings."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, json, math, subprocess, time, collections
import numpy as np, cv2
from PIL import Image, ImageDraw
import lt, world5, de5
from lt import font, sstep, sm5, eout, ramp
from e5common import EP, KIT, STING, FPS, W, H, INK, GOLD, GOLD_DK, CREAM, PLUM, PLUM_DK, bgr
from world5 import MUTED, tape_x, TAPE_Y, TAPE_H

TL = json.load(open(os.environ.get("E5_TL", f"{EP}/timeline.json"))); SHOTS = TL["shots"]; TOTAL = TL["total"]          # E5_TL: another plan (the trailer)
lt.TABLE_RECT = [-5600, -4700, 9500, 4100]

# ------------------------------------------------------------------------------------------------------------------- finishing
rng = np.random.default_rng(7)
GRAIN = [(np.dstack([np.clip(n, 0, 255).astype(np.uint8)] * 3), np.dstack([np.clip(-n, 0, 255).astype(np.uint8)] * 3)) for n in [rng.normal(0, 2.4, (H, W)).astype(np.float32) for _ in range(6)]]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32); _rr = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG_T = np.dstack([np.clip(255 * (1 - .34 * np.clip(_rr - .35, 0, 1.2) ** 1.7), 0, 255).astype(np.uint8)] * 3)
VIG_D = np.dstack([np.clip(255 * (1 - .20 * np.clip(_rr - .45, 0, 1.2) ** 1.7), 0, 255).astype(np.uint8)] * 3)
_xs = np.arange(256, dtype=np.float32) / 255; _s = np.clip(.026 + .974 * (.5 + (_xs - .5) * 1.06), 0, 1)
LUT = np.dstack([np.clip(_s * 255 * k, 0, 255).astype(np.uint8) for k in (.97, 1.0, 1.03)]).reshape(256, 1, 3)
del _yy, _xx
def to8(f): return np.clip(f * 255 + .5, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------------------------------------------------------- the light table: world, camera path, light, loupes, tags
TAG_STY = {"big": ("Montserrat_700Bold", 40, INK, .06), "head": ("Montserrat_700Bold", 30, INK, .06), "sub": ("Montserrat_500Medium", 25, MUTED, 0.0), "mono": ("JetBrainsMono-Medium", 21, MUTED, .14)}
class Table:
    def __init__(self):
        T = dict(TL["cues"]); cap = cv2.VideoCapture(f"{EP}/clips/cbs_ch1.mp4"); ok, fr = cap.read(); cap.release(); assert ok; T["cbs_first"] = fr
        t0 = time.time(); self.objs, self.by = world5.build(T)
        # the CBS print: plays its windows, and between them rests on the last frame it showed
        cbs = self.by["CBS"]; cbs.__class__ = CBSPrint
        for t0_, t1_, key in TL["cbs"]: cbs.play(t0_, t1_, f"{EP}/clips/{key}.mp4")
        # the transcript slips: slide in from below the table edge, leave after their excerpt
        self.slip_names = {sl["name"] for sl in TL["slips"]}
        for sl in TL["slips"]:
            o = world5.slip(sl["name"], sl["cx"], sl["cy"], sl["rot"], sl["header"], sl["source"], sl["words"]); a, b = sl.get("slide_in", (sl["t_in"], sl["t_in"] + .6)); cx, cy, r = sl["cx"], sl["cy"], sl["rot"]
            fx, fy, fr = sl.get("from", (260, 1500, 7))                     # where it slides in from (offset); the episode: from below
            o.track = [(a, cx + fx, cy + fy, r + fr), (b, cx, cy, r), (sl["t_out"], cx, cy, r), (sl["t_out"] + .9, cx - 300, cy + 1600, r - 6)]; o.visible = (a - .05, sl["t_out"] + 1.0)
            self.objs.append(o); self.by[o.name] = o
        # prints moved during a shot (the school photo slides out from under the family photograph)
        tshots = [s for s in SHOTS if s["k"] == "T"]
        for s in tshots:
            for name, a, b, dest in s["slide"]:
                if dest is not None: o = self.by[name]; hx, hy, hr = o.home; o.track = [(a, hx, hy, hr), (b, *dest)]
        print(f"table: {len(self.objs)} objects, built in {time.time() - t0:.1f} s", flush=True)
        # one camera path through every table shot
        keys = []
        for i, s in enumerate(SHOTS):
            if s["k"] != "T": continue
            cont = i > 0 and SHOTS[i - 1]["k"] == "T"
            for j, (t, tgt, d) in enumerate(s["cam"]):
                jump = j == 0 and (not cont or s.get("cut", False))          # "cut": a table shot that starts with a hard cut (the trailer)
                if j == 0 and cont and d < .5 and not s.get("cut", False): d = 1.9                         # table shot after table shot: glide, do not cut
                keys.append((t, tgt, d, jump))
        keys.sort(key=lambda k: k[0]); self.segs = []
        for t, tgt, d, jump in keys:
            x, y, z = self.cam_target(tgt, t + d)
            if jump or not self.segs: self.segs.append((t, 0.0, (x, y, z), (x, y, z), 0.0)); continue
            s0 = self.cam_eval(t)
            if tgt[0] == "pivot":                                              # zoom about a screen point (tgt[1] px below the centre): the table under it stays put
                py = s0[1] + tgt[1] / s0[2]; self.segs.append((t, d, s0, (s0[0], py - tgt[1] / z, z), ("pivot", tgt[1], py))); continue
            dist = math.hypot(x - s0[0], y - s0[1]); span = dist * min(z, s0[2])
            arc = float(np.clip((span - 900) / 6000, 0, .36)) if d >= 1.2 else 0.0
            self.segs.append((t, d, s0, (x, y, z), arc))
        self.seg_t = [s[0] for s in self.segs]
        L = []
        for s in tshots: L += [tuple(k) for k in (s["light"] or [])]
        self.light = sorted(L)
        self.loupes = [tuple(l) for s in tshots for l in s["loupe"]]; self.tags = [tuple(g) for s in tshots for g in s["tags"]]
    def cam_target(self, tgt, t_end):
        k = tgt[0]
        if k == "o":
            o = self.by[tgt[1]]
            if o.name in self.slip_names: o.cx, o.cy, o.rot = o.home                  # a slip is framed where it comes to rest
            elif isinstance(o, world5.Thing): o.at(t_end)
            x, y = o.frac2w(tgt[2], tgt[3]); return x, y, tgt[4]
        if k == "tape": return tape_x(tgt[1]), TAPE_Y + tgt[3], tgt[2]
        if k == "pivot": return None, None, tgt[2]
        return tgt[1], tgt[2], tgt[3]
    def anchor(self, tgt, lead_dy=-1):
        if tgt[0] == "o": return self.by[tgt[1]].frac2w(tgt[2], tgt[3])
        return tape_x(tgt[1]), TAPE_Y + (-TAPE_H / 2 if lead_dy < 0 else TAPE_H / 2)
    def cam_eval(self, t):
        import bisect
        i = bisect.bisect_right([s[0] for s in self.segs], t) - 1
        if i < 0: return self.segs[0][2]
        t0, d, a, b, arc = self.segs[i]
        if d <= 0 or t >= t0 + d: return b
        e = sm5((t - t0) / d)
        if isinstance(arc, tuple):                                             # pivot: log zoom, the camera slides so the pivot's table point keeps its place
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * e); return a[0], arc[2] - arc[1] / z, z
        z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * e) * (1 - arc * math.sin(math.pi * e))
        return a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, z
    def cam(self, t):
        x, y, z = self.cam_eval(t)
        x += 7 / z * math.sin(.23 * t); y += 5 / z * math.sin(.17 * t + 1.3); z *= 1 + .005 * math.sin(.13 * t)          # the hand-held breath of a camera on a stand
        return lt.Cam(x, y, z, .3 * math.sin(.11 * t + .5))
    def light_at(self, t):
        L = self.light
        if not L: return 1.0
        if t <= L[0][0]: return L[0][1]
        for (a, v), (b, w) in zip(L, L[1:]):
            if a <= t <= b: return v + (w - v) * (t - a) / max(1e-6, b - a)
        return L[-1][1] if t >= L[-1][0] else 1.0
    def render(self, t):
        world5.NOW = t; cam = self.cam(t); light = self.light_at(t)
        fr = lt.render_world(cam, self.objs, light)
        lens = []
        for a, b, tgt, R, M in self.loupes:
            if not (a <= t <= b): continue
            bx, by = cam.w2s(*self.anchor(tgt, 0)) if tgt[0] == "o" else cam.w2s(tape_x(tgt[1]), TAPE_Y)
            off = (W + R * 1.7, H + R * 1.3); pin = eout((t - a) / .55); pout = sstep((t - (b - .45)) / .45)
            sx, sy = off[0] + (bx - off[0]) * pin, off[1] + (by - off[1]) * pin
            if pout > 0: sx, sy = sx + (off[0] - sx) * pout, sy + (off[1] - sy) * pout
            lt.loupe(fr, cam, self.objs, sx, sy, R, M, .16, light, 1.0, max(1 - pin, pout)); lens.append((tuple(tgt), sx, sy, R))
        for a, b, tgt, lines, side, lead in self.tags:
            if not (a <= t <= b + .4): continue
            ax, ay = cam.w2s(*self.anchor(tgt, lead[1]))
            for lt_, sx, sy, R in lens:                                    # a label for what the loupe is on is pinned to the loupe's rim
                if lt_ == tuple(tgt): n = math.hypot(*lead); ax, ay = sx + lead[0] / n * R * 1.13, sy + lead[1] / n * R * 1.13
            ls = [(txt, *TAG_STY[st]) for txt, st in lines]
            lt.tag(fr, (ax, ay), ls, t - a, b - t, side, tuple(lead), GOLD_DK, plate="paper")
        return fr

class CBSPrint(world5.VideoThing):
    def _load(self, clip, idx):
        if (clip, idx) == self._key: return
        cap = self._cap.get(clip)
        if cap is None: c = cv2.VideoCapture(clip); cap = self._cap[clip] = [c, -1, None, int(c.get(cv2.CAP_PROP_FRAME_COUNT))]
        idx = min(idx, cap[3] - 1)
        if idx != cap[1] + 1: cap[0].set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = cap[0].read()
        if ok: cap[1], cap[2] = idx, fr
        if cap[2] is not None:
            tex = self._frame_tex(cap[2]); self.levels = [tex]
            while min(self.levels[-1].shape[:2]) > 64 and len(self.levels) < 7: self.levels.append(cv2.pyrDown(self.levels[-1]))
        self._key = (clip, idx)
    def draw(self, frame, Mws, light, roi):
        t = world5.NOW; sel = None
        for t0, t1, clip, fps in self.sched:
            if t0 - .05 <= t <= t1 + .05: sel = (clip, max(0, int(round((t - t0) * fps)))); break
        if sel is None:
            prev = [s for s in self.sched if s[1] < t]
            s = max(prev, key=lambda s: s[1]) if prev else min(self.sched); sel = (s[2], int(round((s[1] - s[0]) * s[3])) if prev else 0)
        self._load(*sel); world5.Thing.draw(self, frame, Mws, light, roi)

# ------------------------------------------------------------------------------------------------------------------- double exposures
class Readers:
    def __init__(self, n=8): self.c = collections.OrderedDict(); self.n = n
    def __call__(self, key):
        if key in self.c: self.c.move_to_end(key); return self.c[key]
        r = self.c[key] = de5.Footage(f"{EP}/clips/{key}.mp4")
        while len(self.c) > self.n: self.c.popitem(last=False)[1].close()
        return r
READERS = Readers()
def render_D(sh, t):
    spec = sh.get("_spec")
    if spec is None:                                                          # the last window(s) of a shot run on past its end, so the join has a picture to leave
        spec = dict(sh); spec["layers"] = [dict(L, t_out=L["t_out"] + 1.2, fade_out=False) if L["t_out"] >= sh["t1"] - 1e-3 else L for L in sh["layers"]]
        for L in spec["layers"]: L["keys"] = [tuple(k) for k in L["keys"]]; L["lamps"] = [tuple(x) for x in L["lamps"]]; L["fill"] = tuple(L["fill"])
        sh["_spec"] = spec
    return de5.render(spec, t, READERS)

# ------------------------------------------------------------------------------------------------------------------- brand cards (drawn in code, after the kit's layouts)
def _bg(path):
    im = cv2.imread(path); return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
_BG = {}
def bg(name):
    if name not in _BG: _BG[name] = _bg(f"{KIT}/video/{name}")
    return _BG[name]
def push(img, z):
    M = np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]], np.float32); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

_TXT = {}
def txt_rgba(s, fname, size, color, track=0.0):
    """float RGBA (BGR order) of one line of text, tight box, with its ascent; drawn at 2x"""
    key = (s, fname, size, color, track)
    if key in _TXT: return _TXT[key]
    S = 2; f = font(fname, size * S); asc, desc = f.getmetrics(); sp = track * size * S
    wd = int(sum(f.getlength(c) for c in s) + sp * (len(s) - 1)) if track else int(f.getlength(s))
    im = Image.new("L", (wd + 16 * S, asc + desc + 16 * S), 0); d = ImageDraw.Draw(im); x = 8 * S
    if track:
        for c in s: d.text((x, 8 * S), c, font=f, fill=255); x += f.getlength(c) + sp
    else: d.text((x, 8 * S), s, font=f, fill=255)
    a = np.asarray(im.resize((im.width // S, im.height // S), Image.LANCZOS)).astype(np.float32) / 255
    _TXT[key] = (a, np.array(bgr(color), np.float32) / 255, asc / S + 8, wd / S); return _TXT[key]
def draw_txt(frame, s, fname, size, cx, y_base, color, alpha=1.0, track=0.0, anchor="c", dy=0.0, clip=None):
    """text with its baseline at y_base; anchor c/l/r on cx; clip=(y0, y1, fade_px) hides what is outside a band (a mask the text rises out of)"""
    a, col, asc, wd = txt_rgba(s, fname, size, color, track); h, w = a.shape
    x = cx - wd / 2 - 8 if anchor == "c" else cx - 8 if anchor == "l" else cx - wd - 8; y = y_base - asc + dy
    ix, iy = int(math.floor(x)), int(math.floor(y)); fy = y - iy
    aa = a * alpha
    if fy > .01: aa = cv2.warpAffine(aa, np.float32([[1, 0, 0], [0, 1, fy]]), (w, h + 1)); h += 1
    if clip is not None:
        ys = np.arange(h, dtype=np.float32) + iy; y0, y1, fd = clip; m = np.clip((ys - y0) / 1.0 + 1, 0, 1) * np.clip((y1 - ys) / fd, 0, 1); aa = aa * m[:, None]
    x0, y0_, x1, y1_ = max(0, ix), max(0, iy), min(W, ix + w), min(H, iy + h)
    if x1 <= x0 or y1_ <= y0_: return
    A = aa[y0_ - iy:y1_ - iy, x0 - ix:x1 - ix][..., None]; sub = frame[y0_:y1_, x0:x1]; sub[:] = sub * (1 - A) + col * A

def stitch_rule(frame, x0, x1, y, p, fill, alpha=1.0, th=2.6):
    """the gold rule sewn as a running stitch: dashes follow a needle point left to right (p 0..1), then the gaps close (fill 0..1)"""
    if p <= 0: return
    L = x1 - x0; head = x0 + L * eout(p); on, off = 18.0, 11.0; k = 0; x = x0
    col = np.array(bgr(GOLD), np.float32) / 255
    while x < x1:
        e = min(x + on, x1)
        if e <= head: lt.rect(frame, x, y - th / 2, e, y + th / 2, GOLD, alpha)
        elif x < head: lt.rect(frame, x, y - th / 2, head, y + th / 2, GOLD, alpha)
        g1 = min(e + off, x1)
        if fill > 0 and g1 <= head: lt.rect(frame, e, y - th / 2, g1, y + th / 2, GOLD, alpha * fill)
        x = e + off; k += 1
    if p < 1: lt.circle(frame, (head, y), 3.2, (255, 236, 190), fill=True, alpha=alpha); lamp_glow(frame, head, y, .5 * alpha)
def lamp_glow(frame, x, y, a, r=16):
    R = int(r * 3); yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32); g = np.exp(-(xx ** 2 + yy ** 2) / (2 * r * r))[..., None] * np.array(bgr((255, 214, 140)), np.float32) / 255 * a
    x0, y0 = int(x) - R, int(y) - R; cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if cx1 > cx0 and cy1 > cy0: sub = frame[cy0:cy1, cx0:cx1]; sub[:] = 1 - (1 - sub) * (1 - g[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0])

def sweep(frame, t, a, b, mask=None, k=.16):
    """a soft band of warm light crossing the frame (the kit's sheen), screen-blended"""
    p = (t - a) / (b - a)
    if not (0 < p < 1): return
    p = sm5(p); xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)
    c = (p * 1.4 - .25) * (W + 600) - 300; d = (xs[None, :] + ys[:, None] * .18) - c; band = np.exp(-(d / 140) ** 2) * k
    g = band[..., None] * np.array(bgr((255, 236, 190)), np.float32) / 255
    if mask is not None: g = g * mask[..., None]
    frame[:] = 1 - (1 - frame) * (1 - g)

def balance(words, fname, size, maxw):
    """one line if it fits, else two lines of near-equal width"""
    f = font(fname, size); s = " ".join(words)
    if f.getlength(s) <= maxw: return [s]
    best = None; small = {"the", "a", "an", "of", "for", "with", "her", "to", "and"}
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:]); m = max(f.getlength(a), f.getlength(b)) * (1.3 if words[i - 1].lower() in small else 1.0)
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]

def render_C(sh, t):
    """chapter card, the kit's layout (chapter-card_template.jpg): gold rule, kicker, the title in Playfair, the series name at the foot; the rule is sewn"""
    u = t - sh["t0"]; d = sh["t1"] - sh["t0"]; f = push(bg("background_plum_1920x1080.jpg"), 1.0 + .025 * u / max(d, 1))
    lines = sh.get("_lines")
    if lines is None:
        size = 112; lines = balance(sh["title"].split(), "PlayfairDisplay_700Bold", size, 1500)
        while max(font("PlayfairDisplay_700Bold", size).getlength(l) for l in lines) > 1560: size -= 4
        sh["_lines"] = lines = (lines, size)
    lines, size = lines; lh = size * 1.21; n = len(lines)
    blockH = 40 + 54 + n * lh; top = 540 - blockH / 2 - 10                     # rule, kicker, title lines, centred as in the template
    yr = top; yk = top + 52; yt0 = yk + 24 + size * .98
    stitch_rule(f, 760, 1160, yr, (u - .12) / .9, ramp(u, 1.05, 1.4))
    ak = ramp(u, .1, .7); draw_txt(f, "TINA KNOWLES", "Montserrat_600SemiBold", 34, 960, yk, GOLD, ak, .45, dy=(1 - ak) * 14)
    for i, ln in enumerate(lines):
        p = eout((u - .4 - .14 * i) / .95); yb = yt0 + i * lh
        if p > 0: draw_txt(f, ln, "PlayfairDisplay_700Bold", size, 960, yb, CREAM, min(1, p * 1.4), dy=(1 - p) * size * .62, clip=(yb - size * 1.05, yb + size * .3, size * .26))
    draw_txt(f, "ICONIC: HER STORY", "Montserrat_500Medium", 25, 960, 1018, CREAM, .66 * ramp(u, .7, 1.4), .52)
    if .9 < u < 2.3:                                                          # the sheen crosses the lettering only
        lum = cv2.cvtColor(to8(f), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; sweep(f, t, sh["t0"] + .9, sh["t0"] + 2.3, mask=np.clip((lum - .5) / .2, 0, 1), k=.5)
    return f

_TITLE = {}
def render_X(sh, t):
    """the series title card (brand kit title-card.jpg), a sheen crossing the lettering, then the episode's name beneath the rule"""
    if not _TITLE:
        im = bg("title-card.jpg"); lum = cv2.cvtColor(to8(im), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; _TITLE["im"] = im
        _TITLE["mask"] = cv2.GaussianBlur(np.clip((lum - .42) / .2, 0, 1), (0, 0), 1.2)
    u = t - sh["t0"]; z = 1.0 + .03 * sm5(u / 7.0); f = push(_TITLE["im"], z); m = push(_TITLE["mask"][..., None].repeat(3, 2), z)[..., 0]
    sweep(f, t, sh["t0"] + .25, sh["t0"] + 1.9, mask=m, k=.55)
    v = t - sh["name_at"]; a1 = ramp(v, 0, .7); a2 = ramp(v, .35, 1.1)
    yrule = 540 + (672 - 540) * z
    draw_txt(f, "TINA KNOWLES", "Montserrat_600SemiBold", 34, 960, yrule + 82, GOLD, a1, .42, dy=(1 - a1) * 16)
    draw_txt(f, "The Woman Behind the Matriarch", "PlayfairDisplay_500Medium_Italic", 50, 960, yrule + 152, CREAM, a2, dy=(1 - a2) * 16)
    return f

# ------------------------------------------------------------------------------------------------------------------- credits (Episode Four's layout: card, then the roll)
def rr_mask(x0, y0, x1, y1, r):
    m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_e = np.clip(np.sqrt(((_xx - W / 2) / (W * .8)) ** 2 + ((_yy - H * .45) / (H * .8)) ** 2), 0, 1)
CRED_BG = (np.array(bgr((0x1d, 0x10, 0x20)), np.float32) / 255 * (1 - _e[..., None]) + np.array(bgr((0x0d, 0x06, 0x10)), np.float32) / 255 * _e[..., None]).astype(np.float32)
del _yy, _xx, _e
PANEL = rr_mask(240, 96, W - 240, H - 70, 34); PANEL_EDGE = np.clip(cv2.GaussianBlur(PANEL, (0, 0), .8) - cv2.erode(PANEL, np.ones((3, 3), np.uint8)), 0, 1)
PANEL_SH = cv2.GaussianBlur(np.roll(PANEL, 40, 0), (0, 0), 50) * .6
WHITE, GREY, GREY2 = (255, 255, 255), (169, 169, 169), (154, 154, 154)
def render_card(sh, t):
    P = sh["props"]; u = t - sh["t0"]; d = sh["t1"] - sh["t0"]; out = 1 - ramp(u, d - .5, d); f = CRED_BG.copy()
    pa = ramp(u, 0, .7) * out; f *= (1 - PANEL_SH * pa)[..., None]
    f = f * (1 - (PANEL * pa)[..., None]) + np.array(bgr((17, 17, 17)), np.float32) / 255 * (PANEL * pa)[..., None]
    f = f * (1 - (PANEL_EDGE * .25 * pa)[..., None]) + np.array(bgr(GOLD), np.float32) / 255 * (PANEL_EDGE * .25 * pa)[..., None]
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
            a = ramp(u, r[1], r[1] + .7) * out; y += r[2] / 2; lt.rect(f, 960 - 550, y, 960 + 550, y + 2, (68, 68, 68), a); y += r[2] / 2; continue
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
                words = l.split(); cur = ""
                for w_ in words:
                    if fn.getlength((cur + " " + w_).strip()) > 1500: items.append((cur, "line")); cur = w_
                    else: cur = (cur + " " + w_).strip()
                items.append((cur, "line"))
            items.append(("", "gap"))
        Hh = 120 + sum({"head": 114, "sec": 50, "line": 52, "gap": 56}[k] for _, k in items) + 40; im = np.zeros((Hh, W, 3), np.float32); al = np.zeros((Hh, W), np.float32)
        y = 60
        for s, k in items:
            if k == "gap": y += 56; continue
            fnm, sz, col, tr, hh = {"head": ("Montserrat_600SemiBold", 30, GOLD, .2, 114), "sec": ("Montserrat_600SemiBold", 25, GOLD, .24, 50), "line": ("Montserrat_500Medium", 31, (241, 235, 224), 0, 52)}[k]
            a, c, asc, wd = txt_rgba(s, fnm, sz, col, tr); h, w = a.shape; x = int(960 - wd / 2 - 8); yy = int(y + 34 - asc)
            al[yy:yy + h, x:x + w] = np.maximum(al[yy:yy + h, x:x + w], a); im[yy:yy + h, x:x + w] = np.where(a[..., None] > 0, c, im[yy:yy + h, x:x + w]); y += hh
        _ROLL.update(im=im, al=al, h=Hh)
    u = (t - sh["t0"]) / (sh["t1"] - sh["t0"]); y = 1080 - (_ROLL["h"] + 1080) * min(1, max(0, u)); f = CRED_BG.copy(); iy = int(round(y))
    s0, s1 = max(0, -iy), min(_ROLL["h"], H - iy)
    if s1 > s0:
        A = _ROLL["al"][s0:s1][..., None]; f[iy + s0:iy + s1] = f[iy + s0:iy + s1] * (1 - A) + _ROLL["im"][s0:s1] * A
    ys = np.arange(H, dtype=np.float32) / H; edge = np.clip(1 - np.minimum(ys / .14, (1 - ys) / .14), 0, 1)[:, None, None]
    f = f * (1 - edge) + CRED_BG * edge
    return f

# ------------------------------------------------------------------------------------------------------------------- lower thirds (Episode Four's plate)
def make_lt(l1, l2):
    f1, f2 = font("Montserrat_700Bold", 34), font("Montserrat_500Medium", 25); w = int(max(f1.getlength(l1), f2.getlength(l2)) + 110)
    im = Image.new("RGBA", (w, 118), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, 117), 8, fill=(46, 20, 48, 232)); d.rectangle((0, 0, 6, 117), fill=(214, 176, 96, 255))
    d.text((34, 20), l1, font=f1, fill=(250, 238, 214, 255)); d.text((34, 66), l2, font=f2, fill=(214, 176, 96, 255)); return np.array(im)
LTS = [(l["t0"], l["t1"], make_lt(l["l1"], l["l2"])) for l in TL["lower_thirds"]]
def draw_lts(f, t):
    for t0, t1, im in LTS:
        a = ramp(t, t0, t0 + .6) * (1 - ramp(t, t1 - .5, t1))
        if a <= .01: continue
        lh, lw = im.shape[:2]; y0 = H - 250; x0 = int(96 - (1 - a) * 80)
        r = im[..., :3][..., ::-1].astype(np.float32); al = im[..., 3:4].astype(np.float32) / 255 * a; roi = f[y0:y0 + lh, x0:x0 + lw].astype(np.float32)
        f[y0:y0 + lh, x0:x0 + lw] = (roi * (1 - al) + r * al).astype(np.uint8)
    return f

# ------------------------------------------------------------------------------------------------------------------- the engine
class Sting:
    def __init__(self, sh): self.sh = sh; self.cap = cv2.VideoCapture(STING[sh["which"]]); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.pos = -1; self.last = None
    def render(self, t):
        idx = min(self.n - 1, max(0, int(round((t - self.sh["t0"]) * 30))))
        if idx == self.pos and self.last is not None: return self.last
        if idx != self.pos + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read(); self.pos = idx
        if ok: self.last = fr
        return self.last if self.last is not None else np.zeros((H, W, 3), np.uint8)

EXTRA = {}                                                                    # more shot kinds, registered by another film (the trailer's end card)
class Engine:
    def __init__(self): self.table = None; self.stings = {}; self.t0s = [s["t0"] for s in SHOTS]
    def idx(self, t):
        import bisect
        return max(0, bisect.bisect_right(self.t0s, t + 1e-6) - 1)
    def shot_frame(self, i, t):
        """uint8 BGR, graded"""
        s = SHOTS[i]; k = s["k"]
        if k == "sting":
            if i not in self.stings: self.stings[i] = Sting(s)
            return self.stings[i].render(t)
        if k == "T":
            if self.table is None: self.table = Table()
            f = to8(self.table.render(t)); return cv2.multiply(cv2.LUT(f, LUT), VIG_T, scale=1 / 255)
        if k == "D": return cv2.multiply(cv2.LUT(to8(render_D(s, t)), LUT), VIG_D, scale=1 / 255)
        fn = {"C": render_C, "X": render_X, "credits_card": render_card, "credits_roll": render_roll}.get(k) or EXTRA[k]
        return to8(fn(s, t))
    def frame(self, t, n):
        k = self.idx(t); s = SHOTS[k]; f = self.shot_frame(k, t)
        if k > 0:
            p = SHOTS[k - 1]; pk, ck = p["k"], s["k"]
            xf = 0.0 if "sting" in (pk, ck) or (pk == ck == "T") else .7 if {pk, ck} <= {"T", "D"} else .5
            xf = s.get("xin", xf)                                              # the trailer cuts on the beat
            if xf and t < s["t0"] + xf:
                a = (t - s["t0"]) / xf; g = self.shot_frame(k - 1, t)
                if {pk, ck} <= {"T", "D"}:                                   # luma dissolve: the incoming picture's light arrives first
                    lum = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (W // 8, H // 8), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
                    lum = cv2.resize(cv2.GaussianBlur(lum, (0, 0), 2.0), (W, H), interpolation=cv2.INTER_LINEAR); soft = .45
                    m = np.clip((sstep(a) * (1 + soft) - (1 - lum)) / soft, 0, 1)[..., None]
                    f = (g.astype(np.float32) * (1 - m) + f.astype(np.float32) * m).astype(np.uint8)
                else: f = cv2.addWeighted(g, 1 - sstep(a), f, sstep(a), 0)
        if s["k"] != "sting":
            gp, gn = GRAIN[n % 6]; f = cv2.subtract(cv2.add(f, gp), gn)
        f = draw_lts(f, t)
        g = min(ramp(t, 0, .04), 1 - ramp(t, TOTAL - .5, TOTAL))
        if g < .999: f = (f.astype(np.float32) * g).astype(np.uint8)
        return f

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seg"); ap.add_argument("--range"); ap.add_argument("--out"); ap.add_argument("--stills"); ap.add_argument("--outdir"); ap.add_argument("--crf", default="15"); a = ap.parse_args(); eng = Engine()
    if a.stills:
        os.makedirs(a.outdir, exist_ok=True)
        for ts in a.stills.split(","):
            t = float(ts); t1 = time.time(); fr = eng.frame(t, int(round(t * 30))); cv2.imwrite(f"{a.outdir}/f_{t:07.2f}.png", fr); print(f"{t:8.2f}  {SHOTS[eng.idx(t)]['k']}  {time.time() - t1:.2f} s", flush=True)
        return
    N = int(round(TOTAL * FPS))
    if a.range: n0, n1 = map(int, a.range.split(":")); i, n = 0, 1
    else: i, n = map(int, a.seg.split("/")); n0, n1 = N * i // n, N * (i + 1) // n
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-maxrate", "30M", "-bufsize", "60M",
                            "-pix_fmt", "yuv420p", "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
    t0 = time.time()
    for fr in range(n0, n1):
        enc.stdin.write(eng.frame(fr / FPS, fr).tobytes())
        if (fr - n0) % 300 == 0: print(f"seg {i}/{n}: frame {fr - n0}/{n1 - n0}  {(fr - n0 + 1) / (time.time() - t0):.2f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__": main()
