"""lt.py: the light table (the episode's archive world), drawn in code.  After the Archive Light Table style of lemo-opuscar (styles/archive-lighttable/STYLE.md):
real objects (the supplied photographs, the book cover, paper cards typed in code) lie on a backlit table; one camera (centre, zoom, roll) looks at the one world;
a loupe lands on an object and the inside of the lens magnifies with a pincushion and slight colour fringes; catalogue labels are pinned to the objects with an
anchor ring and a leader; one signal colour (HOPE gold).  No generated imagery: every picture on the table is a supplied photograph, every card is type.

World units (wu): the overview camera at zoom 1 shows 1920 x 1080 wu.  Textures carry their own scale (wu per texture pixel)."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from e5common import FONTS, W, H, TABLE, INK, GOLD, GOLD_DK, CREAM, PLUM_DK, bgr

_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(f"{FONTS}/{name}.ttf", int(size))
    return _fc[k]
def sstep(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def sm5(x): x = min(1.0, max(0.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def eout(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3
def ramp(t, a, b): return sstep((t - a) / max(1e-6, b - a))

# ----------------------------------------------------------------------------------------------------------------------------------- objects
class Obj:
    """a flat thing on the table: BGRA texture (with a transparent margin), centre (wu), rotation (deg), scale (wu per px)"""
    def __init__(self, tex_bgra, cx, cy, rot=0.0, scale=1.0, shadow=1.0, name=""):
        self.name = name; self.cx, self.cy, self.rot, self.scale, self.shadow_k = cx, cy, rot, scale, shadow
        self.levels = [tex_bgra]
        while min(self.levels[-1].shape[:2]) > 64 and len(self.levels) < 7: self.levels.append(cv2.pyrDown(self.levels[-1]))
        self.h0, self.w0 = tex_bgra.shape[:2]
        self.shadows = {}                                                       # soft contact shadow: the alpha, grown and blurred (room light from above);
        self.LS = min(2, len(self.levels) - 1)                                  # kept only from level 2 down (it is blurry; saves memory)
        for li in range(self.LS, len(self.levels)):
            L = self.levels[li]; f = self.w0 / L.shape[1]; pad = int(math.ceil(40 / (self.scale * f))) + 2; a = cv2.copyMakeBorder(L[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0).astype(np.float32) / 255
            a = cv2.GaussianBlur(a, (0, 0), max(.8, 11.0 / (self.scale * f))); self.shadows[li] = (a, pad)
    def size_wu(self): return self.w0 * self.scale, self.h0 * self.scale
    def t2w(self, u, v):                                                        # texture px (level 0) -> world
        a = math.radians(self.rot); x = (u - self.w0 / 2) * self.scale; y = (v - self.h0 / 2) * self.scale
        return self.cx + x * math.cos(a) - y * math.sin(a), self.cy + x * math.sin(a) + y * math.cos(a)
    def frac2w(self, fx, fy): return self.t2w(fx * self.w0, fy * self.h0)
    def M_tex(self, level):                                                     # 2x3: level texture px -> world
        f = self.w0 / self.levels[level].shape[1]; a = math.radians(self.rot); c, s = math.cos(a), math.sin(a); k = self.scale * f
        hw, hh = self.levels[level].shape[1] / 2, self.levels[level].shape[0] / 2
        return np.array([[c * k, -s * k, self.cx - (c * k * hw - s * k * hh)], [s * k, c * k, self.cy - (s * k * hw + c * k * hh)]], np.float64)

def make_print(img_bgr, border=.03, paper=(242, 246, 248), max_side=2600):
    """a photographic print: the picture with a paper border (backlit paper is a touch warmer at its edge), as BGRA with a 3 px transparent margin"""
    h, w = img_bgr.shape[:2]; s = min(1.0, max_side / max(h, w))
    if s < 1: img_bgr = cv2.resize(img_bgr, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA); h, w = img_bgr.shape[:2]
    b = int(round(border * min(h, w))); m = 3; Ht, Wt = h + 2 * b + 2 * m, w + 2 * b + 2 * m
    out = np.zeros((Ht, Wt, 4), np.uint8); out[m:Ht - m, m:Wt - m, :3] = paper; out[m:Ht - m, m:Wt - m, 3] = 255
    out[m + b:m + b + h, m + b:m + b + w, :3] = img_bgr
    edge = np.zeros((Ht, Wt), np.float32); cv2.rectangle(edge, (m, m), (Wt - m - 1, Ht - m - 1), 1.0, max(2, b // 3)); edge = cv2.GaussianBlur(edge, (0, 0), max(1.0, b / 4))
    pap = out[..., :3].astype(np.float32); pap += edge[..., None] * np.array([-6, 2, 8], np.float32) * (out[..., 3:4] > 0); out[..., :3] = np.clip(pap, 0, 255)
    return out

def make_paper(w, h, tone=(240, 245, 248), m=3):
    out = np.zeros((h + 2 * m, w + 2 * m, 4), np.uint8); out[m:-m, m:-m, :3] = tone; out[m:-m, m:-m, 3] = 255
    rng = np.random.default_rng(w * 7 + h); n = cv2.GaussianBlur(rng.normal(0, 1, (h + 2 * m, w + 2 * m)).astype(np.float32), (0, 0), 1.2) * 2.2
    out[..., :3] = np.clip(out[..., :3].astype(np.float32) + n[..., None], 0, 255); return out

# ----------------------------------------------------------------------------------------------------------------------------------- camera
class Cam:
    def __init__(self, cx, cy, z, roll=0.0): self.cx, self.cy, self.z, self.roll = cx, cy, z, roll
    def M(self):                                                                # 2x3 world -> screen
        a = math.radians(self.roll); c, s = math.cos(a) * self.z, math.sin(a) * self.z
        return np.array([[c, -s, W / 2 - (c * self.cx - s * self.cy)], [s, c, H / 2 - (s * self.cx + c * self.cy)]], np.float64)
    def w2s(self, x, y): m = self.M(); return m[0, 0] * x + m[0, 1] * y + m[0, 2], m[1, 0] * x + m[1, 1] * y + m[1, 2]
    def s2w(self, sx, sy):
        a = math.radians(-self.roll); dx, dy = (sx - W / 2) / self.z, (sy - H / 2) / self.z
        return self.cx + dx * math.cos(a) - dy * math.sin(a), self.cy + dx * math.sin(a) + dy * math.cos(a)
def compose(A, B):                                                              # 2x3 affine A o B
    a = np.vstack([A, [0, 0, 1]]); b = np.vstack([B, [0, 0, 1]]); return (a @ b)[:2]

# ----------------------------------------------------------------------------------------------------------------------------------- the table itself
_rng = np.random.default_rng(5)
def _tile(n, sig):
    t = _rng.normal(0, 1, (n, n)).astype(np.float32); t = cv2.GaussianBlur(np.tile(t, (3, 3)), (0, 0), sig)[n:2 * n, n:2 * n]; return (t - t.mean()) / (t.std() + 1e-6)
LOWF = _tile(256, 9.0); MIDF = _tile(256, 2.2)
TABLE_RECT = [-1e9, -1e9, 1e9, 1e9]                                             # set by the film (x0, y0, x1, y1) - beyond it: the dark room

def table_layer(cam, light=1.0, rect=None, out_w=W, out_h=H, M_override=None):
    """float32 BGR (0..1) of the bare table as the camera sees it (computed at quarter resolution: it is smooth)"""
    q = 4; Mq = (M_override if M_override is not None else cam.M()).copy(); Mq[:, :] /= q; w, h = out_w // q + 2, out_h // q + 2
    # low-frequency glow (1 texel = 30 wu) + a finer diffuser mottle (1 texel = 5 wu)
    S1 = compose(Mq, np.array([[30.0, 0, 0], [0, 30.0, 0]])); S2 = compose(Mq, np.array([[5.0, 0, 0], [0, 5.0, 0]]))
    lf = cv2.warpAffine(LOWF, S1, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); mf = cv2.warpAffine(MIDF, S2, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    base = np.array(bgr(TABLE), np.float32) / 255; g = (1 + .016 * lf + .004 * mf)[..., None] * base
    r = rect or TABLE_RECT
    if r[0] > -1e8:                                                             # the aluminium frame and the dark room beyond the table
        Mi = cv2.invertAffineTransform(Mq); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); wx = Mi[0, 0] * xx + Mi[0, 1] * yy + Mi[0, 2]; wy = Mi[1, 0] * xx + Mi[1, 1] * yy + Mi[1, 2]
        d = np.minimum.reduce([wx - r[0], r[2] - wx, wy - r[1], r[3] - wy])     # inside distance (wu)
        ins = np.clip(d / 6.0, 0, 1); frame_band = np.clip(1 - np.abs(d + 26) / 26, 0, 1)
        room = np.array(bgr(PLUM_DK), np.float32) / 255 * (.55 + .45 * np.clip(1 + d / 420, 0, 1))[..., None]
        glowfall = (.86 + .14 * np.clip(d / 600, 0, 1))[..., None]
        g = g * glowfall * ins[..., None] + room * (1 - ins[..., None]); g = g * (1 - frame_band[..., None] * .55) + np.array([.62, .62, .64], np.float32) * frame_band[..., None] * .55
    amb = .045
    g = g * (amb + (1 - amb) * light)
    return cv2.resize(g, (out_w + 2 * q, out_h + 2 * q), interpolation=cv2.INTER_CUBIC)[q // 2:q // 2 + out_h, q // 2:q // 2 + out_w] if (out_w, out_h) != (w, h) else g

# ----------------------------------------------------------------------------------------------------------------------------------- drawing objects
def draw_obj(frame, o, Mws, light=1.0, alpha=1.0, shadow=True, roi=(0, 0, W, H)):
    """composite object o into frame (float32 BGR 0..1, covering roi=(x0,y0,x1,y1) of the screen) with world->screen Mws"""
    x0r, y0r, x1r, y1r = roi; k_scr = math.hypot(Mws[0, 0], Mws[1, 0])          # screen px per wu
    px = o.scale * k_scr; L = int(np.clip(math.floor(math.log2(max(1e-6, 1 / max(px, 1e-6)))), 0, len(o.levels) - 1)) if px < .75 else 0
    tex = o.levels[L]; Mt = compose(Mws, o.M_tex(L)); Mt[0, 2] -= x0r; Mt[1, 2] -= y0r
    h, w = tex.shape[:2]; pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float64); sp = pts @ Mt[:, :2].T + Mt[:, 2]
    pad = 60 * k_scr + 4; bx0, by0 = int(max(0, sp[:, 0].min() - pad)), int(max(0, sp[:, 1].min() - pad)); bx1, by1 = int(min(x1r - x0r, sp[:, 0].max() + pad + 1)), int(min(y1r - y0r, sp[:, 1].max() + pad + 1))
    if bx1 <= bx0 or by1 <= by0: return
    Mb = Mt.copy(); Mb[0, 2] -= bx0; Mb[1, 2] -= by0; bw, bh = bx1 - bx0, by1 - by0
    sub = frame[by0:by1, bx0:bx1]
    if shadow and o.shadow_k > 0:
        Ls = max(L, o.LS); sa, spad = o.shadows[Ls]; Ms = compose(Mws, o.M_tex(Ls)); Ms[0, 2] -= x0r + bx0; Ms[1, 2] -= y0r + by0; off = np.array([4.0, 9.0]) * k_scr   # light from the room, slightly behind the camera
        Ms[:, 2] += Ms[:, :2] @ np.array([-spad, -spad], np.float64) + off
        s = cv2.warpAffine(sa, Ms, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        sub *= (1 - (.26 * o.shadow_k * alpha * (.4 + .6 * light)) * s)[..., None]
    rgba = cv2.warpAffine(tex, Mb, (bw, bh), flags=cv2.INTER_LINEAR if px < 1.6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)).astype(np.float32) / 255
    a = rgba[..., 3:4] * alpha; col = rgba[..., :3] * (.05 + .95 * light)
    sub[:] = sub * (1 - a) + col * a

def render_world(cam, objs, light=1.0, roi=(0, 0, W, H), Mws=None, skip=()):
    x0, y0, x1, y1 = roi; Mws = cam.M() if Mws is None else Mws
    M2 = Mws.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    fr = table_layer(cam, light, out_w=x1 - x0, out_h=y1 - y0, M_override=M2)
    for o in objs:
        if o.name in skip: continue
        if hasattr(o, "draw"): o.draw(fr, Mws, light, roi)                     # objects that change with time (episode world)
        else: draw_obj(fr, o, Mws, light, roi=roi)
    return fr

# ----------------------------------------------------------------------------------------------------------------------------------- the loupe
_RIM = {}
def _rim_sprite(R):
    """RGBA float sprite of the loupe body for lens radius R px: black ring with a bevel highlight, a clear acrylic skirt glowing at its foot"""
    R = int(round(R)); key = R // 2 * 2
    if key in _RIM: return _RIM[key]
    S = 2; Ro = int(R * 1.30) + 8; n = 2 * Ro * S; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); d = np.hypot(xx - n / 2, yy - n / 2) / S; ang = np.arctan2(yy - n / 2, xx - n / 2)
    col = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32)
    ring = (d >= R) & (d < R * 1.085); hl = np.clip(np.cos(ang + 2.3), 0, 1) ** 3                                                   # highlight up-left
    col[ring] = (np.array([.035, .03, .04]) + .55 * hl[ring][:, None] * np.clip(1 - np.abs(d[ring] - R * 1.03) / (R * .03), 0, 1)[:, None]); al[ring] = 1
    sk = (d >= R * 1.085) & (d < R * 1.24); u = (d - R * 1.085) / (R * .155)
    col[sk] = np.array([.97, .955, .93]); al[sk] = (.10 + .18 * np.clip(u[sk], 0, 1) ** 2 + .55 * np.exp(-((u[sk] - .97) / .03) ** 2))           # clear, brightening toward its foot, a fine bright edge
    inner_edge = np.exp(-((d - R) / 1.4) ** 2); col += inner_edge[..., None] * .2; al = np.maximum(al, inner_edge * .5)
    col = cv2.resize(col, (n // S, n // S), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (n // S, n // S), interpolation=cv2.INTER_AREA)
    _RIM[key] = (col, al, Ro); return _RIM[key]

def loupe(frame, cam, objs, sx, sy, R, M=2.3, k=.16, light=1.0, alpha=1.0, lift=0.0, skip=()):
    """draw a loupe whose lens (radius R screen px) sits at (sx, sy): the inside is the world seen with zoom x M, pincushioned with RGB fringes"""
    if alpha <= .01 or R < 4: return
    R = float(R); sx, sy = float(sx), float(sy); P = cam.s2w(sx, sy); zM = cam.z * M; a = math.radians(-cam.roll)
    lc = Cam(0, 0, zM, cam.roll); dx, dy = (sx - W / 2) / zM, (sy - H / 2) / zM; lc.cx = P[0] - (dx * math.cos(a) - dy * math.sin(a)); lc.cy = P[1] - (dx * math.sin(a) + dy * math.cos(a))
    x0, y0 = int(math.floor(sx - R - 2)), int(math.floor(sy - R - 2)); x1, y1 = int(math.ceil(sx + R + 2)), int(math.ceil(sy + R + 2))
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 <= cx0 or cy1 <= cy0: return
    src = render_world(lc, objs, light, roi=(x0, y0, x1, y1), skip=skip)       # magnified view around the lens (full square, even off screen)
    hh, ww = src.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); ddx, ddy = xx - (sx - x0), yy - (sy - y0); rho2 = (ddx ** 2 + ddy ** 2) / R ** 2
    out = np.empty_like(src)
    for ch, kk in enumerate((k * 1.05, k, k * .95)):                             # B, G, R: a little lateral colour toward the rim
        f = 1 / (1 + kk * rho2); out[..., ch] = cv2.remap(src[..., ch], ((sx - x0) + ddx * f).astype(np.float32), ((sy - y0) + ddy * f).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    lens = np.clip(R - np.sqrt(rho2) * R + .5, 0, 1)[..., None] * alpha
    out = out * (1 + .05 * (1 - rho2)[..., None])                                 # glass gathers a little light at its centre
    sub = frame[cy0:cy1, cx0:cx1]; o = out[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]; l = lens[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    # the body: shadow first (offset grows with lift), then lens, then rim
    col, al, Ro = _rim_sprite(R); n = col.shape[0]
    sh = cv2.GaussianBlur(al.copy(), (0, 0), 6 + 18 * lift) * (.38 - .2 * lift) * alpha; ox, oy = int(sx - n / 2 + 10 + 26 * lift), int(sy - n / 2 + 16 + 40 * lift)
    _blend_mul(frame, sh, ox, oy)
    sub[:] = sub * (1 - l) + o * l
    _blend_rgba(frame, col, al * alpha, int(round(sx - n / 2)), int(round(sy - n / 2)))

def _blend_mul(frame, a, ox, oy):
    h, w = a.shape; x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    if x1 > x0 and y1 > y0: frame[y0:y1, x0:x1] *= (1 - a[y0 - oy:y1 - oy, x0 - ox:x1 - ox])[..., None]
def _blend_rgba(frame, col, a, ox, oy):
    h, w = a.shape; x0, y0, x1, y1 = max(0, ox), max(0, oy), min(frame.shape[1], ox + w), min(frame.shape[0], oy + h)
    if x1 > x0 and y1 > y0:
        aa = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox][..., None]; frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - aa) + col[y0 - oy:y1 - oy, x0 - ox:x1 - ox] * aa

# ----------------------------------------------------------------------------------------------------------------------------------- type & marks (screen space)
_TC = {}
def text_img(txt, fname, size, color=INK, track=0.0, scale=2):
    """RGBA float image of a line of text (premultiplied-free), rendered at 2x then reduced, with optional letter spacing (em fraction)"""
    key = (txt, fname, size, color, track)
    if key in _TC: return _TC[key]
    f = font(fname, size * scale); asc, desc = f.getmetrics(); sp = track * size * scale
    wid = int(sum(f.getlength(c) for c in txt) + sp * max(0, len(txt) - 1)) + 8 * scale if track else int(f.getlength(txt)) + 8 * scale
    im = Image.new("L", (max(8, wid), asc + desc + 6 * scale), 0); d = ImageDraw.Draw(im); x = 4 * scale
    if track:
        for c in txt: d.text((x, 3 * scale), c, font=f, fill=255); x += f.getlength(c) + sp
    else: d.text((x, 3 * scale), txt, font=f, fill=255)
    a = np.asarray(im.resize((im.width // scale, im.height // scale), Image.LANCZOS)).astype(np.float32) / 255
    col = np.empty(a.shape + (3,), np.float32); col[:] = np.array(bgr(color), np.float32) / 255
    _TC[key] = (col, a, asc / scale); return _TC[key]

def put_text(frame, txt, fname, size, x, y, color=INK, alpha=1.0, track=0.0, anchor="l", reveal=1.0, base=False):
    """draw text with its top-left (anchor l), centre (c) or right (r) at (x, y); subpixel position; reveal = wipe from the anchor side (0..1)"""
    col, a, asc = text_img(txt, fname, size, color, track); h, w = a.shape
    if anchor == "c": x -= w / 2
    elif anchor == "r": x -= w
    if base: y -= asc + 3
    if alpha <= .005 or reveal <= .005: return w
    aa = a * alpha
    if reveal < 1:
        edge = (w * reveal if anchor != "r" else w * (1 - reveal)); xs = np.arange(w, dtype=np.float32)
        m = np.clip((edge - xs) / 18 + .5, 0, 1) if anchor != "r" else np.clip((xs - edge) / 18 + .5, 0, 1); aa = aa * m[None, :]
    ix, iy = int(math.floor(x)), int(math.floor(y)); fx, fy = x - ix, y - iy
    if fx > .01 or fy > .01:
        Mt = np.float32([[1, 0, fx], [0, 1, fy]]); aa = cv2.warpAffine(aa, Mt, (w + 1, h + 1)); col = cv2.warpAffine(col, Mt, (w + 1, h + 1), borderMode=cv2.BORDER_REPLICATE)
    _blend_rgba(frame, col, aa, ix, iy); return w

def text_w(txt, fname, size, track=0.0): return text_img(txt, fname, size, INK, track)[1].shape[1]

def line(frame, p0, p1, color, width=2.0, alpha=1.0, prog=1.0):
    if prog <= 0 or alpha <= 0: return
    x0, y0 = p0; x1, y1 = p0[0] + (p1[0] - p0[0]) * prog, p0[1] + (p1[1] - p0[1]) * prog
    bx0, by0 = int(max(0, min(x0, x1) - width - 3)), int(max(0, min(y0, y1) - width - 3)); bx1, by1 = int(min(W, max(x0, x1) + width + 4)), int(min(H, max(y0, y1) + width + 4))
    if bx1 <= bx0 or by1 <= by0: return
    S = 4; m = np.zeros(((by1 - by0) * S, (bx1 - bx0) * S), np.uint8)
    cv2.line(m, (int((x0 - bx0) * S), int((y0 - by0) * S)), (int((x1 - bx0) * S), int((y1 - by0) * S)), 255, max(1, int(width * S)), cv2.LINE_AA)
    a = cv2.resize(m, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * alpha
    c = np.array(bgr(color), np.float32) / 255; sub = frame[by0:by1, bx0:bx1]; sub[:] = sub * (1 - a[..., None]) + c * a[..., None]

def circle(frame, c, r, color, width=2.0, alpha=1.0, fill=False, prog=1.0):
    if alpha <= 0 or r <= 0 or prog <= 0: return
    S = 4; bx0, by0 = int(max(0, c[0] - r - width - 3)), int(max(0, c[1] - r - width - 3)); bx1, by1 = int(min(W, c[0] + r + width + 4)), int(min(H, c[1] + r + width + 4))
    if bx1 <= bx0 or by1 <= by0: return
    m = np.zeros(((by1 - by0) * S, (bx1 - bx0) * S), np.uint8); cc = (int((c[0] - bx0) * S), int((c[1] - by0) * S))
    if fill: cv2.circle(m, cc, int(r * S), 255, -1, cv2.LINE_AA)
    else: cv2.ellipse(m, cc, (int(r * S), int(r * S)), -90, 0, 360 * prog, 255, max(1, int(width * S)), cv2.LINE_AA)
    a = cv2.resize(m, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * alpha
    col = np.array(bgr(color), np.float32) / 255; sub = frame[by0:by1, bx0:bx1]; sub[:] = sub * (1 - a[..., None]) + col * a[..., None]

def rect(frame, x0, y0, x1, y1, color, alpha=1.0):
    ix0, iy0, ix1, iy1 = int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))
    if ix1 > ix0 and iy1 > iy0: frame[iy0:iy1, ix0:ix1] = frame[iy0:iy1, ix0:ix1] * (1 - alpha) + np.array(bgr(color), np.float32) / 255 * alpha

def tag(frame, anchor, lines, age, out=99.0, side="r", lead=(70, -90), color_ring=GOLD_DK, plate=False, width=None):
    """a catalogue label pinned to a point: anchor dot + ring, a leader, then the lines.  age = seconds since it was placed; out = seconds until it goes.
    lines: [(text, font, size, color, track)].  Times: ring 0-.25 s, leader .15-.45 s, text wipes .35-.85 s; it leaves in .35 s."""
    a_out = 1 - ramp(-out, -.35, 0) if out < .35 else 1.0
    if age <= 0 or a_out <= 0: return
    ax, ay = anchor; ring = eout(age / .25); circle(frame, (ax, ay), 4.5, color_ring, fill=True, alpha=a_out * min(1, age / .12)); circle(frame, (ax, ay), 15 * (.6 + .4 * ring), color_ring, 2.2, a_out * ring)
    lx, ly = ax + lead[0], ay + lead[1]; lp = eout((age - .15) / .3)
    if lp > 0:
        line(frame, (ax + (14 if lead[0] > 0 else -14 if lead[0] < 0 else 0), ay + (-14 if lead[1] < 0 else 14 if lead[1] > 0 else 0) * (0 if lead[0] else 1)), (lx, ly), color_ring, 2.0, a_out, lp)
        if lp >= 1 and side in ("r", "l"): line(frame, (lx, ly), (lx + (34 if side == "r" else -34), ly), color_ring, 2.0, a_out, eout((age - .45) / .2))
    tp = eout((age - .35) / .5)
    if tp <= 0: return
    tx = lx + (46 if side == "r" else -46); y = ly - sum(l[2] for l in lines[:1]) * .75
    hs = [l[2] * 1.32 for l in lines]; y = ly - hs[0] * .62
    if plate:
        wmax = max(text_w(l[0], l[1], l[2], l[4] if len(l) > 4 else 0) for l in lines) + 36; ht = sum(hs) + 22
        px0 = tx - 18 if side == "r" else tx - wmax + 18
        if plate == "paper":                                                    # a catalogue slip: table-white label, gold edge on the leader's side
            rx0, rx1 = (px0, px0 + wmax * tp) if side == "r" else (px0 + wmax * (1 - tp), px0 + wmax); rect(frame, rx0, y - 10, rx1, y - 10 + ht, (250, 247, 240), .9 * a_out); ex = px0 if side == "r" else px0 + wmax - 3; rect(frame, ex, y - 10, ex + 3, y - 10 + ht, GOLD, a_out * tp)
        else: rect(frame, px0, y - 10, px0 + wmax, y - 10 + ht, PLUM_DK, .84 * a_out * tp); rect(frame, px0, y - 10, px0 + 3, y - 10 + ht, GOLD, a_out * tp)
    for (txt, fn, sz, col, *tr), hh in zip(lines, hs):
        put_text(frame, txt, fn, sz, tx, y, col, a_out, tr[0] if tr else 0.0, anchor="l" if side == "r" else "r", reveal=tp); y += hh

def plate(frame, x, y, lines, age, out=99.0, anchor="l", pad=(26, 16), alpha=.86):
    """a dark caption plate (the brand's plum-black, gold left edge) holding lines; wipes in from its left"""
    a_out = 1 - ramp(-out, -.35, 0) if out < .35 else 1.0; tp = eout(age / .45)
    if tp <= 0 or a_out <= 0: return
    hs = [l[2] * 1.34 for l in lines]; wmax = max(text_w(l[0], l[1], l[2], l[4] if len(l) > 4 else 0) for l in lines) + 2 * pad[0]; ht = sum(hs) + 2 * pad[1]
    x0 = x if anchor == "l" else x - wmax if anchor == "r" else x - wmax / 2
    rect(frame, x0, y, x0 + wmax * tp, y + ht, PLUM_DK, alpha * a_out); rect(frame, x0, y, x0 + 3, y + ht, GOLD, a_out)
    yy = y + pad[1]
    for (txt, fn, sz, col, *tr), hh in zip(lines, hs):
        put_text(frame, txt, fn, sz, x0 + pad[0], yy, col, a_out, tr[0] if tr else 0.0, reveal=eout((age - .15) / .5)); yy += hh
    return wmax, ht
