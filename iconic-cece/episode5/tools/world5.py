"""world5.py: the one light table of Episode Five, and everything lying on it.
Every picture is a supplied photograph (printed with a paper border) or the supplied book cover; every card is type set in code; the tape measure is drawn in code.
Objects can change with time (cards type their rows, the CBS print plays its clip, a slip slides in): the film sets world5.NOW before drawing a frame.

Layout (world units, y down; the overview camera at zoom 1 shows 1920 x 1080 wu):
  row -1 (y -3950)  the diagnosis card
  row 0  (y -2700)  Billboard 2025, the name card, the two 2008 portraits, the question card, the CBS print, (Ch2) memoir pages, Celestine card, Linda Smith card
  row 1  (y -1450)  mother & daughter, the author portrait, Tina with young Beyonce, THE FAMILY PHOTOGRAPH (centre), the school photo hidden under its edge, (Ch2) ...
  row 2  (y 0)      her work along the tape measure: Headliners (age 32) . Destiny's Child . the 2010 ribbon cutting . the memoir (age 71); (Ch5) to the right
  tape   (y 650)    ages 0-80, 110 wu to the year
  row 3  (y 1500)   ledger, shape/colour card, Johnny, the sisters, mother/designer, (Ch5) community, Dereon, Cecred
  row 4  (y 2750)   (Ch7) Harper's Bazaar 2025, keep-cards, ask-card, (Ch6) gala 2023, celebration 2025, memoir pages 2, four things
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw
import lt
from lt import Obj, make_print, font
from e5common import PHOTOS, PHOTOS2, INK, GOLD, GOLD_DK, CREAM, PLUM, PLUM_DK, MAG, bgr, W, H

NOW = 0.0                                                                    # film time of the frame being drawn
SC = 0.5                                                                     # cards: wu per texture px
CARD = (246, 241, 231)                                                       # card stock (RGB), a little warmer than print paper
MUTED = (128, 102, 118); RULE = (214, 220, 228)

def px(v): return int(round(v / SC))
def _to_bgra(rgba_pil): a = np.asarray(rgba_pil.convert("RGBA")); return a[..., [2, 1, 0, 3]].copy()

# ----------------------------------------------------------------------------------------------------------- objects with layers that change over time
class Thing(Obj):
    """an Obj that can move (keyframed position) and carries timed ink layers (rows typed, a line struck, a ring drawn)"""
    def __init__(self, tex, cx, cy, rot=0.0, scale=1.0, shadow=1.0, name="", lit=0.0):
        super().__init__(tex, cx, cy, rot, scale, shadow, name); self.layers = []; self.track = None; self.lit = lit; self.home = (cx, cy, rot); self.visible = None
    def at(self, t):
        """position at film time t: track = [(t, cx, cy, rot), ...] eased between keys"""
        if not self.track: return
        k = self.track
        if t <= k[0][0]: self.cx, self.cy, self.rot = k[0][1:]; return
        for (t0, *a), (t1, *b) in zip(k, k[1:]):
            if t0 <= t <= t1:
                e = lt.sm5((t - t0) / max(1e-6, t1 - t0)); self.cx, self.cy, self.rot = [x + (y - x) * e for x, y in zip(a, b)]; return
        self.cx, self.cy, self.rot = k[-1][1:]
    def add(self, patch_bgra, u, v, t_on, kind="type", dur=None, fade_out=None):
        """an ink layer: patch (BGRA uint8, card texture px) with top-left at (u, v) in level-0 texture px"""
        levels = [patch_bgra]
        while min(levels[-1].shape[:2]) > 8 and len(levels) < len(self.levels): levels.append(cv2.pyrDown(levels[-1]))
        d = dur if dur is not None else {"type": .55, "strike": .55, "ring": .7, "tick": .22, "word": .16, "draw": 1.1, "fade": .6}[kind]
        L = dict(levels=levels, u=u, v=v, t=t_on, kind=kind, dur=d, out=fade_out)
        if kind == "ring":                                                     # angular wipe (starts at the top left, clockwise), one map per level
            L["angs"] = []
            for lv in levels:
                h, w = lv.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); L["angs"].append(((np.arctan2(yy - h / 2, xx - w / 2) + math.pi * .55) % (2 * math.pi)) / (2 * math.pi))
        self.layers.append(L); return L
    def draw(self, frame, Mws, light, roi):
        if self.visible is not None and not (self.visible[0] <= NOW <= self.visible[1]): return
        self.at(NOW); lgt = max(light, self.lit)
        lt.draw_obj(frame, self, Mws, lgt, roi=roi)
        if not self.layers: return
        k_scr = math.hypot(Mws[0, 0], Mws[1, 0]); pxs = self.scale * k_scr
        Lv = int(np.clip(math.floor(math.log2(max(1e-6, 1 / max(pxs, 1e-6)))), 0, len(self.levels) - 1)) if pxs < .75 else 0
        M0 = lt.compose(Mws, self.M_tex(0)); x0r, y0r, x1r, y1r = roi
        for L in self.layers:
            p = (NOW - L["t"]) / L["dur"]
            if p <= 0: continue
            a_out = 1.0 if L["out"] is None else 1 - lt.ramp(NOW, L["out"], L["out"] + .4)
            if a_out <= 0: continue
            lv = min(Lv, len(L["levels"]) - 1); tex = L["levels"][lv]; f = L["levels"][0].shape[1] / tex.shape[1]
            Mt = lt.compose(M0, np.array([[f, 0, L["u"]], [0, f, L["v"]]], np.float64)); Mt[0, 2] -= x0r; Mt[1, 2] -= y0r
            h, w = tex.shape[:2]; pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float64) @ Mt[:, :2].T + Mt[:, 2]
            bx0, by0 = int(max(0, pts[:, 0].min() - 2)), int(max(0, pts[:, 1].min() - 2)); bx1, by1 = int(min(x1r - x0r, pts[:, 0].max() + 3)), int(min(y1r - y0r, pts[:, 1].max() + 3))
            if bx1 <= bx0 or by1 <= by0: continue
            a = tex[..., 3].astype(np.float32) / 255; kind = L["kind"]
            if p < 1:
                if kind in ("type", "strike", "tick", "draw"):
                    e = lt.eout(p) if kind != "draw" else lt.sstep(p); xs = np.arange(w, dtype=np.float32); soft = max(2.0, w * (.08 if kind == "type" else .03))
                    a = a * np.clip((e * (w + soft) - xs) / soft, 0, 1)[None, :] * (min(1, p * 3) if kind == "type" else 1)
                elif kind == "ring": a = a * np.clip((lt.eout(p) - L["angs"][lv]) * 40 + .5, 0, 1)
                else: a = a * lt.sstep(p)
            Mb = Mt.copy(); Mb[0, 2] -= bx0; Mb[1, 2] -= by0
            col = cv2.warpAffine(tex[..., :3], Mb, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
            aa = cv2.warpAffine(a, Mb, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None] * a_out
            sub = frame[by0:by1, bx0:bx1]; sub[:] = sub * (1 - aa) + col * (.05 + .95 * lgt) * aa

class VideoThing(Thing):
    """a print of a broadcast still that plays: the texture is refreshed from a pre-cut clip at film time NOW (schedule of windows)"""
    def __init__(self, first_bgr, cx, cy, rot, w_wu, name, border=26):
        self.border = border; self.tw = int(round(w_wu / .75)); h0, w0 = first_bgr.shape[:2]; self.th = int(round(self.tw * h0 / w0)); self.sched = []; self._cap = {}; self._key = None
        super().__init__(self._frame_tex(first_bgr), cx, cy, rot, .75, 1.2, name)
    def _frame_tex(self, img):
        b = self.border; m = 3; t = np.zeros((self.th + 2 * b + 2 * m, self.tw + 2 * b + 2 * m, 4), np.uint8); t[m:-m, m:-m] = (22, 18, 20, 255)
        t[m + b:m + b + self.th, m + b:m + b + self.tw, :3] = cv2.resize(img, (self.tw, self.th), interpolation=cv2.INTER_AREA); return t
    def play(self, t0, t1, clip, fps=30): self.sched.append((t0, t1, clip, fps))
    def draw(self, frame, Mws, light, roi):
        for t0, t1, clip, fps in self.sched:
            if t0 - .05 <= NOW <= t1 + .05:
                idx = max(0, int(round((NOW - t0) * fps))); key = (clip, idx)
                if key != self._key:
                    cap = self._cap.get(clip)
                    if cap is None: cap = self._cap[clip] = [cv2.VideoCapture(clip), -1, None]
                    if idx != cap[1] + 1: cap[0].set(cv2.CAP_PROP_POS_FRAMES, idx)
                    ok, fr = cap[0].read()
                    if ok: cap[1], cap[2] = idx, fr
                    if cap[2] is not None:
                        tex = self._frame_tex(cap[2]); self.levels = [tex]
                        while min(self.levels[-1].shape[:2]) > 64 and len(self.levels) < 7: self.levels.append(cv2.pyrDown(self.levels[-1]))
                    self._key = key
                break
        super().draw(frame, Mws, light, roi)

# ----------------------------------------------------------------------------------------------------------- textures
def P(f): return cv2.imread(f"{PHOTOS}/{f}")
def P2(f): return cv2.cvtColor(np.asarray(Image.open(f"{PHOTOS2}/{f}").convert("RGB")), cv2.COLOR_RGB2BGR)

def card_base(w, h, kicker=None, num=None, title=None, title_size=62, ruled=True, hole=True, tone=CARD, gold_rule=True, title_font="PlayfairDisplay_700Bold", title_y=128, kicker_color=MUTED):
    """an index card (sizes in wu): card stock, faint rules, a punched hole, the kicker in mono, a gold rule, the title"""
    Wp, Hp = px(w), px(h); m = 3; im = Image.new("RGBA", (Wp + 2 * m, Hp + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((m, m, Wp + m - 1, Hp + m - 1), fill=tone + (255,))
    if ruled:
        for y in np.arange(250, h - 50, 62): d.line((m + px(40), m + px(y), m + Wp - px(40), m + px(y)), fill=RULE + (255,), width=max(1, px(1.6)))
    if gold_rule: d.line((m + px(70), m + px(108), m + Wp - px(70), m + px(108)), fill=GOLD + (255,), width=px(2.6))
    if kicker: d.text((m + px(70), m + px(80)), kicker, font=font("JetBrainsMono-Medium", px(24)), fill=kicker_color + (255,), anchor="ls")
    if num: d.text((m + Wp - px(70), m + px(80)), num, font=font("JetBrainsMono-Regular", px(20)), fill=MUTED + (255,), anchor="rs")
    if title: d.text((m + px(70), m + px(title_y)), title, font=font(title_font, px(title_size)), fill=INK + (255,))
    if hole:
        r = px(15); cx, cy = m + Wp // 2, m + Hp - px(44); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 0))
    arr = _to_bgra(im); rng = np.random.default_rng(w * 13 + h)
    n = cv2.GaussianBlur(rng.normal(0, 1, arr.shape[:2]).astype(np.float32), (0, 0), 1.4) * 2.0
    arr[..., :3] = np.clip(arr[..., :3].astype(np.float32) + n[..., None], 0, 255).astype(np.uint8)
    edge = np.zeros(arr.shape[:2], np.float32); cv2.rectangle(edge, (m, m), (arr.shape[1] - m - 1, arr.shape[0] - m - 1), 1.0, px(5)); edge = cv2.GaussianBlur(edge, (0, 0), px(4))
    arr[..., :3] = np.clip(arr[..., :3].astype(np.float32) + edge[..., None] * np.array([-8, 0, 6], np.float32) * (arr[..., 3:4] > 0), 0, 255).astype(np.uint8)
    return arr

def text_patch(txt, fname, size_wu, color=INK, track=0.0):
    """BGRA patch of one line of text at card resolution; returns (patch, width_px, ascent_px)"""
    f = font(fname, px(size_wu)); asc, desc = f.getmetrics(); sp = track * px(size_wu)
    wd = int(sum(f.getlength(c) for c in txt) + sp * (len(txt) - 1)) + 8 if track else int(f.getlength(txt)) + 8
    im = Image.new("RGBA", (max(8, wd), asc + desc + 8), color + (0,)); d = ImageDraw.Draw(im)
    if track:
        x = 4
        for c in txt: d.text((x, 4), c, font=f, fill=color + (255,)); x += f.getlength(c) + sp
    else: d.text((4, 4), txt, font=f, fill=color + (255,))
    return _to_bgra(im), wd, asc

def stroke_patch(w_px, h_px, draw_fn):
    im = Image.new("RGBA", (w_px, h_px), GOLD_DK + (0,)); d = ImageDraw.Draw(im); draw_fn(d); return _to_bgra(im)

class Card(Thing):
    def __init__(self, name, cx, cy, rot, w=1000, h=620, shadow=1.0, **kw):
        self.w_wu, self.h_wu = w, h; super().__init__(card_base(w, h, **kw), cx, cy, rot, SC, shadow, name)
    def row(self, txt, x_wu, y_wu, t_on, fname="Montserrat_500Medium", size=36, color=INK, kind="type", track=0.0, out=None):
        p, wd, asc = text_patch(txt, fname, size, color, track); self.add(p, 3 + px(x_wu) - 4, 3 + px(y_wu) - 4, t_on, kind, fade_out=out); return wd * SC
    def strike(self, x0, x1, y, t_on, width=4.0):
        p = stroke_patch(px(x1 - x0) + 8, px(16) + 8, lambda d: d.line((4, px(8) + 4, px(x1 - x0) + 4, px(8) + 4), fill=GOLD_DK + (255,), width=px(width)))
        self.add(p, 3 + px(x0) - 4, 3 + px(y - 8) - 4, t_on, "strike")
    def ring(self, cx, cy, rx, ry, t_on, width=4.0):
        w, h = px(2 * rx) + 16, px(2 * ry) + 16; p = stroke_patch(w, h, lambda d: d.ellipse((8, 8, w - 8, h - 8), outline=GOLD_DK + (255,), width=px(width)))
        self.add(p, 3 + px(cx - rx) - 8, 3 + px(cy - ry) - 8, t_on, "ring")
    def tick(self, x, y, t_on, s=30):
        p = stroke_patch(px(s * 1.3) + 10, px(s) + 10, lambda d: d.line([(5, px(s * .55) + 5), (px(s * .4) + 5, px(s) + 2), (px(s * 1.3) + 5, 5)], fill=GOLD_DK + (255,), width=px(4.5), joint="curve"))
        self.add(p, 3 + px(x) - 5, 3 + px(y) - 5, t_on, "tick")

def slip(name, cx, cy, rot, header, source, words, w=980, size=40, lh=58):
    """a transcript slip: the words of a first-person recording appear as they are spoken (words = [(film_t, word)])"""
    f = font("PlayfairDisplay_400Regular_Italic", px(size))
    maxw = px(w - 150); lines = [[]]; x = 0; sp = f.getlength(" ")
    for t, wd in words:
        lw = f.getlength(wd)
        if x + lw > maxw and lines[-1]: lines.append([]); x = 0
        lines[-1].append((t, wd, x)); x += lw + sp
    h = 190 + len(lines) * lh + 90
    c = Card(name, cx, cy, rot, w, h, kicker=header, num=None, title=None, ruled=False, hole=False, tone=(244, 240, 233))
    c.row(source, 70, 128, -1e9, "Montserrat_500Medium", 22, MUTED, kind="fade")
    fname = "PlayfairDisplay_400Regular_Italic"
    for i, ln in enumerate(lines):
        for t, wd, x in ln: p, _, _ = text_patch(wd, fname, size, INK); c.add(p, 3 + px(75) + int(x) - 4, 3 + px(190 + i * lh) - 4, t - .04, "word")
    return c

def make_book(img_bgr, h_wu=980):
    """the memoir as an object: the supplied cover on board, a spine shadow at its left edge, a thin page block at the right"""
    h0, w0 = img_bgr.shape[:2]; m = 3; pg = int(w0 * .012); t = np.zeros((h0 + 2 * m, w0 + pg + 2 * m, 4), np.uint8); t[m:-m, m:-m, 3] = 255
    t[m:-m, m + w0:m + w0 + pg, :3] = (226, 236, 240); t[m:h0 + m, m:m + w0, :3] = img_bgr
    xs = np.arange(w0, dtype=np.float32) / w0; sh = 1 - .22 * np.exp(-((xs - .035) / .012) ** 2) + .06 * np.exp(-((xs - .055) / .01) ** 2) - .10 * np.clip(1 - xs / .02, 0, 1)
    t[m:h0 + m, m:m + w0, :3] = np.clip(t[m:h0 + m, m:m + w0, :3].astype(np.float32) * sh[None, :, None], 0, 255).astype(np.uint8)
    return t, h_wu / h0

# ----------------------------------------------------------------------------------------------------------- the tape measure (the film's signature: ages)
TAPE_Y = 650; TAPE_U = 110.0; TAPE_X0 = -1700 - 32 * TAPE_U; TAPE_H = 74; TSC = .3
def tape_x(age): return TAPE_X0 + age * TAPE_U
def tape_segment(a0, a1):
    """a dressmaker's tape from age a0 to a1: ivory, numbers every unit, eighths ticked, every tenth in a plum box; metal tip at 0"""
    Wp = int(round((a1 - a0) * TAPE_U / TSC)); Hp = int(round(TAPE_H / TSC)); m = 3; im = Image.new("RGBA", (Wp + 2 * m, Hp + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((m, m, Wp + m - 1, Hp + m - 1), fill=(241, 233, 211, 255)); u = TAPE_U / TSC
    f = font("Montserrat_600SemiBold", int(32 / TSC)); fs = font("Montserrat_500Medium", int(15 / TSC))
    k0 = int(math.ceil(a0 * 8 - 1e-6))
    for k in range(k0, int(math.floor(a1 * 8 + 1e-6)) + 1):
        x = m + (k / 8 - a0) * u; L = 18 if k % 8 == 0 else 11 if k % 4 == 0 else 7
        for y0 in (m, m + Hp):
            d.line((x, y0, x, y0 + (L / TSC if y0 == m else -L / TSC)), fill=(52, 34, 46, 255), width=max(2, int(1.6 / TSC)))
    for a in range(int(math.ceil(a0 + .01)), int(math.floor(a1 - .01)) + 1):
        x = m + (a - a0) * u; s = str(a); tw = f.getlength(s)
        if a % 10 == 0:
            d.rectangle((x - tw / 2 - 12 / TSC * .5 - 8, m + 20 / TSC, x + tw / 2 + 8 + 2, m + Hp - 20 / TSC), fill=(92, 34, 84, 255)); d.text((x - tw / 2, m + Hp / 2 - 21 / TSC), s, font=f, fill=(246, 238, 220, 255))
        else: d.text((x - tw / 2 - (24 if a > 9 else 0) * 0, m + Hp / 2 - 21 / TSC), s, font=f, fill=(46, 28, 40, 255))
    arr = _to_bgra(im)
    if a0 <= 0:                                                              # the brass tip
        tip = int(9 / TSC); arr[m:m + Hp, m:m + tip, :3] = (120, 160, 186); arr[m:m + Hp, m + tip - 3:m + tip, :3] = (80, 110, 130)
    n = cv2.GaussianBlur(np.random.default_rng(int(a0)).normal(0, 1, arr.shape[:2]).astype(np.float32), (0, 0), 1.6) * 2.4
    arr[..., :3] = np.clip(arr[..., :3].astype(np.float32) + n[..., None], 0, 255).astype(np.uint8); return arr

# ----------------------------------------------------------------------------------------------------------- the world
BIG = {"REF05", "P11", "P13", "COVER", "P04", "P03"}                        # prints the loupe or a close push visits keep their full resolution
def pr(objs, name, img, cx, cy, h=None, rot=0.0, w=None, shadow=1.0, border=.03, lit=0.0):
    t = make_print(img, border=border, max_side=2600 if name in BIG else 1700); th, tw = t.shape[:2]; s = (h / th) if h else (w / tw)
    o = Thing(t, cx, cy, rot, s, shadow, name, lit); objs.append(o); return o

def build(T):
    """T: dict of film times for the timed parts of the cards (filled by the plan); returns (objs, by_name)"""
    g = lambda k, d=1e9: T.get(k, d)
    objs = []
    # -- row 1: the family photograph and what lies around it (P11 first: it lies under the family photograph's edge)
    pr(objs, "REF02", P("REF02_mother_daughter_fashion.jpg"), -4200, -1450, h=950, rot=-2.0)
    pr(objs, "P06", P2("Tina_Knowles_01_Portrait.webp"), -2850, -1420, h=980, rot=1.5, lit=1.0)
    pr(objs, "REF01", P("REF01_younger_tina_with_beyonce.jpg"), -1500, -1400, h=950, rot=2.5)
    p11 = pr(objs, "P11", P("P11_young_tina_knowles_harpers_bazaar.jpg"), 905, -1330, h=1000, rot=7.0, shadow=1.3)
    pr(objs, "REF05", P("REF05_knowles_family_archive.jpg"), 0, -1450, w=1500, rot=-1.2, shadow=1.2)
    # -- row 0
    pr(objs, "REF03", P("REF03_billboard_women_in_music_2025.jpg"), -4250, -2700, h=700, rot=1.5)
    nm = Card("NAME", -2800, -2700, -1.0, 1150, 700, kicker="ICONIC: HER STORY", num="EPISODE FIVE", title="Tina Knowles", title_size=86)
    for i, (k, txt) in enumerate((("n1", "the entrepreneur"), ("n2", "the visionary"), ("n3", "the matriarch"))): nm.row(txt, 76, 300 + i * 92, g(k), "PlayfairDisplay_500Medium_Italic", 54, PLUM)
    objs.append(nm)
    pr(objs, "P01", P("P01_tina_knowles_portrait_2008.jpg"), -1650, -2700, h=900, rot=-3.0)
    pr(objs, "P02", P("P02_tina_knowles_alternate_portrait_2008.jpg"), -930, -2680, h=900, rot=2.5)
    q = Card("QUESTION", 330, -2720, 1.2, 1000, 620, kicker="A QUESTION", num="CH. 1", title=None)
    q.row("Who am I within the life", 76, 190, g("q1"), "PlayfairDisplay_500Medium_Italic", 64, INK); q.row("I have helped build?", 76, 290, g("q1") + .9, "PlayfairDisplay_500Medium_Italic", 64, INK); objs.append(q)
    # the CBS print (texture refreshed by the renderer)
    cbs = None
    if "cbs_first" in T: cbs = VideoThing(T["cbs_first"], 1850, -2720, -1.5, 1300, "CBS"); objs.append(cbs)
    # -- row 2: her work along the tape
    hd = Card("HEAD", tape_x(32), 0, -2.0, 960, 640, kicker="1986  ·  HOUSTON, TEXAS", num="AGE 32", title="Headliners", title_size=96, title_y=150)
    hd.row("a hair salon, opened by Tina Knowles", 72, 330, -1e9, "Montserrat_500Medium", 36, INK, kind="fade"); objs.append(hd)
    pr(objs, "P13", P("P13_destinys_child_backstage_vanity_fair.jpg"), -60, 10, h=760, rot=1.5)
    pr(objs, "P04", P("P04_tina_knowles_cosmetology_center_2010.jpg"), 960, -10, h=820, rot=-2.5)
    btex, bs = make_book(P2("IMG_5993.PNG")); book = Thing(btex, tape_x(71), -30, 2.0, bs, 1.8, "COVER"); objs.append(book)
    # the tape
    for a0 in range(0, 80, 10):                                              # segments end at half units, so no number is cut
        b0, b1 = max(0, a0 - .5), min(80, a0 + 9.5) if a0 < 70 else 80; t = tape_segment(b0, b1); objs.append(Thing(t, tape_x((b0 + b1) / 2), TAPE_Y, 0.0, TSC, .7, f"TAPE{a0}"))
    # -- Ch2 (rows 0-1, right)
    lu = Card("LUMIS", 3250, -1450, -1.5, 1000, 620, kicker="HER PARENTS", num="CH. 2", title=None)
    lu.row("Lumis Albert Beyincé", 72, 150, g("lu1"), "PlayfairDisplay_700Bold", 52); lu.row("her father  ·  a dockworker", 72, 228, g("lu1") + .5, "Montserrat_500Medium", 32, MUTED)
    lu.row("Agnéz Deréon", 72, 330, g("lu2"), "PlayfairDisplay_700Bold", 52); lu.row("her mother  ·  a seamstress", 72, 408, g("lu2") + .5, "Montserrat_500Medium", 32, MUTED)
    lu.row("Louisiana Creole  →  Galveston, Texas", 72, 498, g("lu3"), "Montserrat_600SemiBold", 30, PLUM); objs.append(lu)
    pr(objs, "P14", P("P14_agnez_dereon_tina_mother_archive.jpg"), 4550, -1450, h=930, rot=2.0)
    pr(objs, "P08", P("P08_matriarch_publisher_promo_portrait_1.jpg"), 4550, -2700, h=900, rot=-2.0)
    ce = Card("CELESTINE", 5850, -2700, 1.5, 1000, 640, kicker="THE NAME", num="CH. 2", title="Celestine", title_size=74, title_y=126)
    ce.row("for her mother's sister,", 72, 276, g("ce1"), "Montserrat_500Medium", 34); ce.row("who died in infancy", 72, 326, g("ce1") + .45, "Montserrat_500Medium", 34)
    ce.row("for her great-grandmother,", 72, 412, g("ce2"), "Montserrat_500Medium", 34); ce.row("Célestine Joséphine Lacy", 72, 462, g("ce2") + .5, "PlayfairDisplay_700Bold", 38); ce.row("who lived nearly a century", 72, 520, g("ce2") + 2.4, "Montserrat_500Medium", 30, MUTED); objs.append(ce)
    li = Card("LINDA", 7150, -2700, -1.2, 1000, 620, kicker="THE NAME SHE PREFERRED", num="CH. 2", title=None)
    wl = li.row("Linda Smith", 72, 170, g("li1"), "PlayfairDisplay_700Bold", 80); li.strike(66, 72 + wl + 8, 232, g("li2"))
    li.row("Tina", 72, 300, g("li3"), "PlayfairDisplay_700Bold_Italic", 104, PLUM)
    li.row("registered at school, persuaded by her brothers", 72, 470, g("li3") + .8, "Montserrat_500Medium", 28, MUTED); li.row("as she told Michelle Obama & Craig Robinson", 72, 515, g("li4"), "Montserrat_500Medium", 24, MUTED); objs.append(li)
    rc = Card("RECORDS", 7150, -1450, 1.0, 1000, 620, kicker="AS RECORDED", num="CH. 2", title=None)
    rc.row("Celestine Ann", 72, 150, g("rc1"), "Montserrat_500Medium", 34, MUTED); wa = rc.row("BEYONCÉ", 72, 196, g("rc1") + .3, "PlayfairDisplay_700Bold", 78)
    rc.row("Lumis Albert", 72, 336, g("rc2"), "Montserrat_500Medium", 34, MUTED); rc.row("BEYINCÉ", 72, 382, g("rc2") + .3, "PlayfairDisplay_700Bold", 78)
    f78 = font("PlayfairDisplay_700Bold", px(78)); xo = 72 + (f78.getlength("BEY") + 4) * SC; wo = f78.getlength("O") * SC; wi = f78.getlength("I") * SC
    rc.ring(xo + wo / 2, 196 + 60, wo * .66, 54, g("rc3")); rc.ring(xo + wi / 2, 382 + 60, max(wi, 30) * .9, 54, g("rc3") + .25)
    rc.row("Her mother met discrimination when she sought a correction.", 72, 520, g("rc4"), "Montserrat_500Medium", 25, MUTED); objs.append(rc)
    pr(objs, "P15", P("P15_beyonce_and_solange_school_archive.jpg"), 5850, -1450, h=720, rot=-1.5)
    qs = Card("QUESTIONS", 8550, -1450, -1.0, 1080, 700, kicker="TO ASK AND LISTEN", num="CH. 2", title=None)
    for i, (k, txt) in enumerate((("qs1", "What do we know about our mothers"), ("qs1b", "before they became our mothers?"), ("qs2", "What ambitions did our grandmothers have?"), ("qs3", "Which details will disappear"), ("qs3b", "if no one records them?"))):
        qs.row(txt, 72, 150 + i * 92 + (24 if i >= 2 else 0) + (24 if i >= 3 else 0), g(k), "PlayfairDisplay_500Medium_Italic", 46)
    objs.append(qs)
    # -- Ch3 / Ch4 (row 3)
    lg = Card("LEDGER", tape_x(32), 1500, 1.5, 1000, 680, kicker="RUNNING A SALON MEANS", num="CH. 3", title=None)
    for i, (k, txt) in enumerate((("lg1", "managing appointments"), ("lg2", "paying bills"), ("lg3", "keeping customers happy"), ("lg4", "making sure the business"))):
        lg.tick(72, 160 + i * 96, g(k) - .05, 34); lg.row(txt, 140, 152 + i * 96, g(k), "PlayfairDisplay_700Bold", 46)
    lg.row("can open again tomorrow", 140, 152 + 3 * 96 + 66, g("lg4") + .8, "PlayfairDisplay_700Bold", 46); objs.append(lg)
    sh = Card("SHAPE", -100, 1500, -1.0, 1000, 620, kicker="EACH PERFORMER, A DISTINCT IDENTITY", num="CH. 4", title=None)
    for i, (k, txt) in enumerate((("sh1", "shape"), ("sh2", "color"), ("sh3", "embellishment"))): sh.row(txt, 72, 140 + i * 120, g(k), "PlayfairDisplay_700Bold", 84 if i < 2 else 74, PLUM if i == 1 else INK)
    objs.append(sh)
    jo = Card("JOHNNY", 1250, 1500, 1.8, 1000, 620, kicker="FAMILY", num="CH. 4", title="Johnny", title_size=86, title_y=130)
    jo.row("her nephew", 72, 300, g("jo1"), "Montserrat_600SemiBold", 38, PLUM); jo.row("an important creative influence", 72, 370, g("jo2"), "Montserrat_500Medium", 36); jo.row("and beloved member of the family", 72, 422, g("jo2") + .6, "Montserrat_500Medium", 36); objs.append(jo)
    pr(objs, "P12", P("P12_knowles_family_harpers_bazaar.jpg"), 2600, 1520, h=680, rot=-2.0)
    md = Card("MOTHERDES", 3950, 1500, 1.2, 1000, 620, kicker="WE CAN CELEBRATE BOTH", num="CH. 4", title=None)
    md.row("a mother", 140, 170, g("md1"), "PlayfairDisplay_700Bold", 72); md.row("a designer", 140, 300, g("md2"), "PlayfairDisplay_700Bold", 72)
    md.tick(64, 192, g("md3"), 40); md.tick(64, 322, g("md3") + .3, 40); md.row("and a story of her own", 140, 452, g("md4"), "PlayfairDisplay_500Medium_Italic", 44, PLUM); objs.append(md)
    # -- Ch5 (row 2 right, row 3 right)
    ho = Card("HOD", 4150, 20, -1.5, 1000, 640, kicker="A FASHION HOUSE", num="CH. 5", title="House of Deréon", title_size=74, title_y=126)
    ho.row("2004", 72, 270, g("ho1"), "JetBrainsMono-Bold", 40, PLUM); ho.row("Tina and Beyoncé form a fashion venture", 220, 276, g("ho1") + .3, "Montserrat_500Medium", 32)
    ho.row("2005", 72, 360, g("ho2"), "JetBrainsMono-Bold", 40, PLUM); ho.row("House of Deréon reaches retail", 220, 366, g("ho2") + .3, "Montserrat_500Medium", 32)
    ho.row("named for her mother, Agnéz Deréon", 72, 470, g("ho3"), "PlayfairDisplay_500Medium_Italic", 40, INK); objs.append(ho)
    tg = Card("GEN3", 5500, 0, 1.0, 1150, 680, kicker="THREE GENERATIONS, ONE FASHION ENTERPRISE", num="CH. 5", title=None)
    gen3_art(tg, g("g1"), g("g2"), g("g3")); objs.append(tg)
    pr(objs, "P03", P("P03_tina_knowles_miss_tina_portrait_2010.jpg"), 6900, 20, h=1000, rot=-1.5)
    cc = Card("CECRED", 8100, 1500, 1.5, 1000, 620, kicker="2024  ·  BEAUTY", num="CH. 5", title="Cécred", title_size=90, title_y=130)
    cc.row("a return to her beauty roots", 72, 330, g("cc1"), "PlayfairDisplay_500Medium_Italic", 46); objs.append(cc)
    dr = Card("DEREON", 6750, 1500, -1.2, 1000, 620, kicker="HER MOTHER'S NAME, ON A FASHION LABEL", num="CH. 5", title=None)
    wd = dr.row("Deréon", 72, 150, g("dr1"), "PlayfairDisplay_500Medium_Italic", 150, PLUM)
    stitch = stroke_patch(px(wd + 20) + 10, px(14) + 10, lambda d: [d.line((5 + k, px(7) + 5, 5 + min(k + px(22), px(wd + 20)), px(7) + 5), fill=GOLD_DK + (255,), width=px(5)) for k in range(0, px(wd + 20), px(36))])
    dr.add(stitch, 3 + px(66) - 5, 3 + px(372) - 5, g("dr2"), "draw", dur=1.2); objs.append(dr)
    cm = Card("COMMUNITY", 5400, 1500, 1.0, 1000, 620, kicker="HER COMMUNITY WORK", num="CH. 5", title=None)
    for i, (k, txt) in enumerate((("cm1", "Knowles-Rowland Center for Youth"), ("cm2", "Tina's Angels"), ("cm3", "WACO Theater"))): cm.row(txt, 72, 160 + i * 110, g(k), "PlayfairDisplay_700Bold", 52)
    objs.append(cm)
    # -- Ch6
    pr(objs, "P05", P("P05_tina_knowles_hollyrod_gala_2023.jpg"), 2150, 2750, h=1000, rot=1.5)
    dg = Card("DIAGNOSIS", 3300, -3950, -1.0, 1000, 620, kicker="HER HEALTH", num="CH. 6", title=None)
    dg.row("2024", 72, 160, g("dg1"), "JetBrainsMono-Bold", 44, PLUM); dg.row("diagnosed with stage I breast cancer", 250, 166, g("dg1") + .3, "Montserrat_500Medium", 34)
    dg.row("2025", 72, 270, g("dg2"), "JetBrainsMono-Bold", 44, PLUM); dg.row("revealed it publicly", 250, 276, g("dg2") + .3, "Montserrat_500Medium", 34)
    dg.row("learning to prioritize her own well-being", 72, 420, g("dg3"), "PlayfairDisplay_500Medium_Italic", 42, INK); objs.append(dg)
    pr(objs, "REF07", P("REF07_matriarch_book_celebration_2025.jpg"), 3500, 2750, h=950, rot=-2.0)
    pr(objs, "P09", P("P09_matriarch_publisher_promo_portrait_2.jpg"), 4850, 2750, h=900, rot=1.5)
    ft = Card("FOUR", 6250, 2750, -1.2, 1050, 680, kicker="A CAREER SHAPED BY MAKING THINGS", num="CH. 6", title=None)
    for i, (k, txt) in enumerate((("ft1", "a business"), ("ft2", "a garment"), ("ft3", "an opportunity"), ("ft4", "a written account that can be passed on"))):
        ft.row(txt, 72, 150 + i * 100, g(k), "PlayfairDisplay_700Bold", 60 if i < 3 else 44, INK if i < 3 else PLUM)
    objs.append(ft)
    # -- Ch7
    pr(objs, "P10", P("P10_tina_knowles_harpers_bazaar_2025.jpg"), -1800, 2750, h=700, rot=-1.5)
    kp = Card("KEEP", -350, 2750, 1.2, 1000, 620, kicker="REASONS", num="CH. 7", title=None)
    for i, (k, txt) in enumerate((("kp1", "keep creating"), ("kp2", "keep learning"), ("kp3", "keep discovering who we are"))): kp.row(txt, 72, 150 + i * 116, g(k), "PlayfairDisplay_700Bold", 70 if i < 2 else 56)
    objs.append(kp)
    ak = Card("ASK", 950, 2750, -1.5, 1000, 620, kicker="ASK", num="CH. 7", title=None)
    for i, (k, txt) in enumerate((("ak1", "about the work she loved."), ("ak2", "what she still hopes to learn."), ("ak3", "which part of her story"), ("ak3b", "she wants remembered."))):
        ak.row(txt, 72, 150 + i * 96 + (30 if i >= 2 else 0), g(k), "PlayfairDisplay_500Medium_Italic", 52)
    objs.append(ak)
    by = {o.name: o for o in objs}
    return objs, by

def gen3_art(c, t1, t2, t3):
    """three line drawings in gold (needle & thread, a dress form, a microphone), each drawn as the narration names it, with its word typed below"""
    def needle(d, s):
        d.line((s(40), s(250), s(150), s(30)), fill=GOLD_DK + (255,), width=s(5)); d.ellipse((s(132), s(26), s(156), s(56)), outline=GOLD_DK + (255,), width=s(4))
        pts = [(s(148), s(42))] + [(s(148 - 30 * k + 25 * math.sin(k * 1.4)), s(42 + 36 * k)) for k in range(1, 7)]; d.line(pts, fill=GOLD_DK + (255,), width=s(3), joint="curve")
    def form(d, s):
        body = [(s(70), s(20)), (s(130), s(20)), (s(150), s(60)), (s(138), s(110)), (s(160), s(190)), (s(40), s(190)), (s(62), s(110)), (s(50), s(60)), (s(70), s(20))]
        d.line(body, fill=GOLD_DK + (255,), width=s(5), joint="curve"); d.line((s(100), s(190), s(100), s(255)), fill=GOLD_DK + (255,), width=s(5)); d.line((s(60), s(262), s(140), s(262)), fill=GOLD_DK + (255,), width=s(5))
    def mic(d, s):
        d.rounded_rectangle((s(72), s(20), s(128), s(120)), radius=s(28), outline=GOLD_DK + (255,), width=s(5))
        for y in (50, 72, 94): d.line((s(80), s(y), s(120), s(y)), fill=GOLD_DK + (255,), width=s(2))
        d.arc((s(56), s(60), s(144), s(160)), 0, 180, fill=GOLD_DK + (255,), width=s(5)); d.line((s(100), s(160), s(100), s(230)), fill=GOLD_DK + (255,), width=s(5)); d.line((s(64), s(236), s(136), s(236)), fill=GOLD_DK + (255,), width=s(5))
    for i, (fn, t, word) in enumerate(((needle, t1, "a seamstress"), (form, t2, "a designer"), (mic, t3, "a performer"))):
        k = 1.25; s = lambda v: int(round(px(v * k))); x0 = 90 + i * 340
        p = stroke_patch(s(200), s(280), lambda d: fn(d, s)); c.add(p, 3 + px(x0), 3 + px(150), t, "draw", dur=1.0)
        c.row(word, x0 + 10, 520, t + .5, "PlayfairDisplay_500Medium_Italic", 40, PLUM)
