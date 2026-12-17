"""Shot builders for Episode Seven.  Each builder takes a timeline shot dict (kind, t0, t1, p = parameters whose times are absolute film seconds) and returns f(t) -> float32 BGR 0..1.
Builders are made lazily by render7.py, one per shot, so a render process only pays for the presses it actually draws."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import W, H, PH, EP, S5ART, GOLD, CREAM, PLUM, INK
from e7lib import *

# ------------------------------------------------------------------------------------------------ keyframes
def K(keys, t):
    """smooth keyframes [(t, v)]: scalars or sequences, eased between keys, held at the ends"""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            u = sstep((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            if np.ndim(a) == 0: return a + (b - a) * u
            return [x + (y - x) * u for x, y in zip(a, b)]
def KL(keys, t):
    """linear keyframes"""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            if np.ndim(a) == 0: return a + (b - a) * u
            return [x + (y - x) * u for x, y in zip(a, b)]

def photo(pid): return cv2.imread(f"{PH}/{pid}.jpg")
def crop_sq(pid, cx, cy, half):
    """a square crop of a supplied photograph (fractions of its width), float BGR 0..1"""
    im = photo(pid).astype(np.float32) / 255; ih, iw = im.shape[:2]; c_x, c_y, hf = int(cx * iw), int(cy * ih), int(half * iw)
    return im[max(0, c_y - hf):c_y + hf, max(0, c_x - hf):c_x + hf]

# ================================================================================================ stained glass
_HALL = {}
def hall():
    if "h" not in _HALL:
        from glass7 import Hall
        h = Hall(); _HALL["h"] = h; _HALL["eye"] = None
        h.set_cover(cv2.imread(f"{PH}/D07.jpg").astype(np.float32) / 255)
    return _HALL["h"]

def build_glass(sh):
    from glass7 import lerp_cam
    p = sh["p"]; h = hall(); cam_keys = [(k[0], dict(pos=k[1], yaw=k[2], pitch=k[3], fov=k[4])) for k in p["cam"]]
    EYES = {"laugh": ("H14", .50, .34, .40), "portrait": ("H10", .50, .228, .16), "portrait2": ("H02", .50, .20, .17)}
    def f(t):
        for (te, name) in p.get("eyes", []):
            if t >= te and _HALL["eye"] != name:
                pid, cx, cy, hf = EYES[name]; h.set_eye(crop_sq(pid, cx, cy, hf)); _HALL["eye"] = name
        amt = [0.0] * 21
        for lab, ks in p["amt"].items(): amt[int(lab)] = K(ks, t)
        st = dict(amt=amt, gain=5.0, chairs=p.get("chairs", 1), people=0.0, eye=0.0, pane=0.0)
        for name, ks in p.get("st", {}).items(): st[name] = K(ks, t)
        cam = lerp_cam(cam_keys, t)
        return h.render(cam, st, t)
    return f

# ================================================================================================ the incised stone line
_STONE = {}
def build_incised(sh):
    """a line carved in the hall's own wall; the window's light, a band of it, travels across and the letters take it on their edges"""
    p = sh["p"]
    if "img" not in _STONE:
        h = hall(); strip = h.STONE[2790:3290, 20:1880].astype(np.float32) / 255; both = np.vstack([strip, strip[::-1]]); big = cv2.resize(both, (W, H), interpolation=cv2.INTER_CUBIC)
        _STONE["img"] = big
    base = _STONE["img"]
    lines = p["lines"]; size = p.get("size", 150); a = np.zeros((H, W), np.float32)
    n = len(lines); lh = size * 1.25
    for i, l in enumerate(lines):
        m, asc, wd = text_mask(l, "Cinzel_Variable:700", size, track=.06)
        x0 = int(W / 2 - m.shape[1] / 2); y0 = int(H / 2 + (i - (n - 1) / 2) * lh - m.shape[0] / 2)
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + m.shape[1]), min(H, y0 + m.shape[0]); a[Y0:Y1, X0:X1] = np.maximum(a[Y0:Y1, X0:X1], m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
    d = cv2.GaussianBlur(a, (0, 0), 3.0); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3)
    bevel = np.clip(-(gx * -.55 + gy * -.83) * 2.6, -1, 1)                                  # lit from the upper left: the lower-right wall of each cut is in shade
    inner = np.clip(a * 1.1, 0, 1); vig = vignette(H, W, .45)
    xs = np.arange(W, dtype=np.float32)[None, :]; ys = np.arange(H, dtype=np.float32)[:, None]; dust = np.random.default_rng(4).random((120, 4))
    def f(t):
        u = (t - sh["t0"]) / max(sh["t1"] - sh["t0"], 1e-3); e = p.get("band", [0, 1])
        bx = -300 + (W + 600) * sstep(clamp((t - e[0]) / (e[1] - e[0]))); band = np.exp(-((xs + ys * .22 - bx) / 380.0) ** 2)
        light = .06 + 1.25 * band; warm = bgr01((255, 214, 150))
        stone = base * (light[..., None] * warm * 1.0 + .05)
        cut = inner[..., None]; stone = stone * (1 - cut * .62)                               # the floor of the cut is darker
        edge_hi = np.clip(bevel, 0, 1)[..., None] * light[..., None] * warm * .95; edge_lo = np.clip(-bevel, 0, 1)[..., None] * .5
        stone = stone + edge_hi * np.clip(d * 3, 0, 1)[..., None] - stone * edge_lo
        gold = clamp((t - p.get("gild", 1e9)) / .8)
        if gold > 0: stone = stone * (1 - cut * gold * .7) + (cut * gold * .85) * bgr01((214, 176, 96)) * (.4 + band[..., None] * 1.4) * .9
        for i, (dx, dy, dz, dw) in enumerate(dust):                                         # dust drifting through the band
            x = (dx * W + 18 * math.sin(t * .4 + dz * 6.28) + t * 8 * (dw - .5)) % W; y = (dy * H - t * (6 + 8 * dw)) % H
            li = float(band[int(y), int(x)])
            if li > .08: cv2.circle(stone, (int(x), int(y)), 1 + int(dw * 1.6), tuple(float(v) for v in (warm * (.5 + 1.2 * li))), -1, cv2.LINE_AA)
        img = np.clip(stone, 0, 1.6) * vig; img = img / (1 + .2 * img); return np.clip(np.power(np.clip(img * 1.12, 0, 1), 1 / 1.1), 0, 1).astype(np.float32)
    return f

# ================================================================================================ woodcut
_WD = {}
def plate(kind, **kw):
    from wood7 import Plate
    k = (kind, tuple(sorted(kw.items())))
    if k not in _WD:
        if len(_WD) > 3: _WD.pop(next(iter(_WD)))
        _WD[k] = Plate(kind, **kw)
    return _WD[k]

def real_print(pid, rect_, pw_h):
    """the unaltered photograph pulled onto a sheet of laid paper at the same place where the woodcut's block sits"""
    from wood7 import laid_paper, PW, PHT, p_photo
    pap = laid_paper(PHT, PW, seed=7).astype(np.float32); ox, oy, ww, hh = rect_; tone, crop = p_photo(pid); img = crop.astype(np.float32) / 255
    sh = np.zeros((PHT, PW), np.float32); sh[oy + 14:oy + hh + 14, ox + 10:ox + ww + 10] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 14) * .5; pap = pap * (1 - sh[..., None])
    b = 12; pap[oy - b:oy + hh + b, ox - b:ox + ww + b] = bgr01((250, 246, 236)); pap[oy:oy + hh, ox:ox + ww] = img; return pap

def build_wood(sh):
    from wood7 import flip, block_front, peel, PW, PHT
    from e7lib import warp_view
    p = sh["p"]; kind = p["kind"]; pl = plate(kind, **p.get("kw", {}))
    camk = p.get("cam", [(sh["t0"], (PW / 2, PHT / 2, .86)), (sh["t1"], (PW / 2, PHT / 2, .96))])
    cap = p.get("cap")
    front = block_front() if kind == "name" else None; fcache = {}
    def draw_cap(img, t):
        if not cap: return
        s = ramp(t, cap["t"], cap["t"] + .5)
        if s <= 0: return
        y = H - 78; w_ = text_width(cap["text"], "Montserrat_700Bold", 32, .42); lw, lh = int(w_ + 90), 74; x0 = int(W / 2 - lw / 2) ; y0 = y - 50
        lab = np.zeros((lh, lw), np.float32); lab[:] = 1; sub = img[y0:y0 + lh, x0:x0 + lw]; a_ = (s * .96); sub[:] = sub * (1 - a_) + bgr01((248, 242, 226)) * a_
        sub[2:4] = sub[2:4] * (1 - s) + bgr01((40, 22, 36)) * s; sub[-4:-2] = sub[-4:-2] * (1 - s) + bgr01((40, 22, 36)) * s
        put_text(img, cap["text"], "Montserrat_700Bold", 32, W / 2, y, (40, 22, 36), s * .95, .42, "c")
    def f(t):
        u = t - sh["t0"]; dur = sh["t1"] - sh["t0"]; cam = K(camk, t)
        r0 = p.get("rev", sh["t0"] + .05); pr = ramp(t, r0, r0 + p.get("rev_dur", 1.4))
        if kind == "name":
            tf = p["flip"]; th = math.pi * eio(clamp((t - tf) / .95)); back = pl.frame(u, dur, cam, 1.0)
            fv = warp_view(front, *cam, border=cv2.BORDER_REFLECT)
            img = flip(fv, back, th) if t < tf + .95 else back; draw_cap(img, t); return img
        top = pl.frame(u, dur, cam, pr)
        if kind == "photo" and t >= p["peel"]:
            und = warp_view(real_print(p["kw"]["photo"], pl.rect, None), *cam, border=cv2.BORDER_REFLECT)
            img = peel(top, und, clamp((t - p["peel"]) / p.get("peel_dur", 2.2)) ** 1.4)
            return img
        draw_cap(top, t); return top
    return f

# ================================================================================================ halftone press proof
def build_half(sh):
    import half7 as hf
    p = sh["p"]; kind = p["kind"]
    if kind == "numerals":
        n = hf.Numerals(p["hits"], p["bar_t0"], p.get("bar", 2.79), p.get("beat", .698), head_t=sh["t0"] + .3); return lambda t: n.frame(t)
    if kind == "news":
        n = hf.Newsprint(p["pid"], tuple(p["crop"]), pitch=p.get("pitch", 14))
        return lambda t: n.frame(t, swell=sstep(clamp((t - sh["t0"]) / p.get("swell_dur", 3.5))), push=.07 * ramp(t, sh["t0"], sh["t1"]))
    if kind == "zoom":
        z = hf.SnapZoom(p["pid"], tuple(p["crop"]), p["cx"], p["cy"])
        def f(t):
            zoom = math.exp(K(p["zoom"], t)); ign = ramp(t, p["ignite"], p["ignite"] + .5); gr = 0 if t < p["ignite"] else 40 + 1500 * (clamp((t - p["ignite"]) / p["spread"]) ** 1.5)
            return z.frame(t, zoom, ign * (1 - ramp(t, p["ignite"] + .8, p["ignite"] + 2.5)), gr)
        return f
    if kind == "beat":
        n = hf.Newsprint(p["pid"], tuple(p["crop"]), pitch=p.get("pitch", 14), angle=45); t0 = p["bar_t0"]; beat, bar = p.get("beat", .698), p.get("bar", 2.79)
        def f(t):
            ph = ((t - t0) % beat) / beat; bph = ((t - t0) % bar) / bar
            return n.frame(t, swell=1.0, push=.03 * ramp(t, sh["t0"], sh["t1"]), beat_pulse=.34 * math.exp(-ph * 5.0) + .5 * math.exp(-bph * 5.5))
        return f
    if kind == "proofs":
        pr = hf.Proofs(p["pid"], tuple(p["crop"])); return lambda t: pr.frame(t, K(p["pan"], t))
    if kind == "stamp":
        st = hf.Stamp(p["pid"], tuple(p["crop"]), p.get("word", "WORK")); return lambda t: st.frame(t, p["hit"], .07 * ramp(t, p["hit"], sh["t1"]))

# ================================================================================================ silkscreen
_PS = {}
def posters():
    if not _PS:
        import silk7 as sk
        _PS["rabbit"] = sk.Poster(sk.poster_rabbit()); _PS["show"] = sk.Poster(sk.poster_show()); _PS["settles"] = sk.Poster(sk.poster_settles())
    return _PS

def poster_img(name, prog, reg, pal, art_prog=1.0):
    import silk7 as sk
    P = posters()[name]; im = P.render(prog, reg, pal)
    if name == "show" and art_prog > 0:
        art = cv2.imread(f"{PH}/D05.jpg").astype(np.float32) / 255; sk.tipin(im, art, P.spec["shots"]["frame"], art_prog)
    return im

_SEP = {}
def separations(name, pal, t, t_open, t_close):
    """the poster's screens laid out as a sheet of separations: every ink on its own sheet of paper, labelled, which then fly together into the finished print"""
    import silk7 as sk
    P = posters()[name]; layers = P.layers; n = len(layers); cols = 8 if n > 14 else 7; rows = (n + cols - 1) // cols; s = .19 if cols == 8 else .205
    tw, th = int(sk.PWd * s), int(sk.PHd * s)
    if (name, pal) not in _SEP:
        tiles = []
        for k, (nm, m, ink) in enumerate(layers):
            mk = cv2.resize(m, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; tiles.append((mk, bgr01(P.pal[pal][ink]), nm.upper()))
        _SEP[(name, pal)] = tiles
    tiles = _SEP[(name, pal)]; fr = sk.shop_bg(); gap = 22; gw = cols * tw + (cols - 1) * gap; x0 = (W - gw) / 2; lab_h = 46; gh = rows * (th + lab_h) + (rows - 1) * 26; y0 = (H - gh) / 2 - 8
    fin = poster_img(name, 99, 0.0, pal, 1.0); fin_sc = .62; conv = eio(clamp((t - t_close) / 1.5))
    paper_tile = np.zeros((th, tw, 3), np.float32) + bgr01((246, 238, 220))
    for k, (mk, col, nm) in enumerate(tiles):
        r, c = divmod(k, cols); tx = x0 + c * (tw + gap) + tw / 2; ty = y0 + r * (th + lab_h + 26) + th / 2
        e = eout(clamp((t - t_open - k * .09) / .7)); 
        if e <= 0: continue
        cx = W / 2 + (tx - W / 2) * e; cy = H / 2 + (ty - H / 2) * e; sc = .5 + (1 - .5) * e
        cx += (W / 2 - cx) * conv; cy += (H / 2 - cy) * conv; sc = sc + (fin_sc * (sk.PWd * s / tw) * 0 + (sk.PWd * fin_sc / tw) - sc) * conv
        tile = paper_tile * (1 - mk[..., None]) + col * mk[..., None]; ed = np.zeros((th, tw), np.float32); ed[:] = 1
        a_ = 1 - conv * .0
        M = np.float32([[sc, 0, cx - sc * tw / 2], [0, sc, cy - sc * th / 2]]); out = cv2.warpAffine(tile, M, (W, H), flags=cv2.INTER_LINEAR); msk = cv2.warpAffine(ed, M, (W, H), flags=cv2.INTER_LINEAR)
        shm = cv2.GaussianBlur(np.roll(np.roll(msk, 10, 0), 6, 1), (0, 0), 8) * .45 * (1 - conv); fr[:] = fr * (1 - shm[..., None])
        fr[:] = fr * (1 - msk[..., None] * a_) + out * msk[..., None] * a_
        if conv < .3: put_text(fr, f"{k + 1:02d} {nm}", "Montserrat_600SemiBold", 17, tx, ty + th / 2 + 30, (250, 238, 214), e * (1 - conv * 3), .12, "c")
    if conv > 0:
        full = shop_stage_poster(fin, fin_sc); fr[:] = fr * (1 - conv * .0) ; fr[:] = fr * (1 - ramp(conv, .75, 1) ) + full * ramp(conv, .75, 1)
    return fr

def shop_stage_poster(img, sc):
    import silk7 as sk
    f = sk.shop_bg(); sk.place_poster(f, img, W / 2, H / 2, sc, 0.0); return f

def stage_sides(fr, name, prog, pal, t):
    """the print shop around a poster being pulled: the inks used so far as chips on the left, the pull counter on the right"""
    P = posters()[name]; L = len(P.layers); n = int(min(prog, L)); done = prog >= L
    used = []
    for k in range(n):
        ink = P.layers[k][2]
        if ink not in used: used.append(ink)
    ntot = len({l[2] for l in P.layers}); tight = name == "show" and ntot > 7          # this poster carries a lower third: keep the chip column above its plate
    for i, ink in enumerate(used):
        y = int(round(112 + i * (784 - 112) / (ntot - 1))) if tight else 150 + i * 94; col = P.pal[pal][ink]; cv2.circle(fr, (250, y), 34, tuple(float(v) for v in bgr01(col)), -1, cv2.LINE_AA); cv2.circle(fr, (250, y), 38, tuple(float(v) for v in bgr01((250, 238, 214))), 2, cv2.LINE_AA)
        put_text(fr, f"INK {i + 1}", "Montserrat_600SemiBold", 20, 310, y + 7, (250, 238, 214), .75, .2)
    put_text(fr, "SCREEN", "Montserrat_600SemiBold", 22, W - 290, 360, (214, 176, 96), .9, .3, "c")
    put_text(fr, f"{min(n + (1 if not done else 0), L):02d}", "AlfaSlabOne_Regular", 190, W - 290, 530, (250, 238, 214), 1.0, 0, "c")
    put_text(fr, f"OF {L}", "Montserrat_700Bold", 40, W - 290, 600, (214, 176, 96), 1.0, .2, "c")
    # a registration target
    cx, cy, r = W - 290, 740, 38; col = tuple(float(v) for v in bgr01((250, 238, 214)))
    cv2.circle(fr, (cx, cy), r, col, 2, cv2.LINE_AA); cv2.circle(fr, (cx, cy), 14, col, 2, cv2.LINE_AA); cv2.line(fr, (cx - 56, cy), (cx + 56, cy), col, 2, cv2.LINE_AA); cv2.line(fr, (cx, cy - 56), (cx, cy + 56), col, 2, cv2.LINE_AA)

def build_silk(sh):
    import silk7 as sk
    p = sh["p"]; kind = p["kind"]; P = posters()
    if kind in ("rabbit", "show"):
        L = len(P[kind].layers)
        def f(t):
            prog = KL(p["prog"], t); s = K(p["scale"], t); art = ramp(t, p.get("art", 1e9), p.get("art", 1e9) + 1.1)
            im = poster_img(kind, prog, clamp(1.0 - (prog - int(prog)) * 0) * (1.0 if prog < L else max(0, 1 - (t - p["settle"]) / 1.5)), 0, art)
            fr = sk.shop_bg(); stage_sides(fr, kind, prog, 0, t); sk.place_poster(fr, im, W / 2 + K(p["x"], t), H / 2 + K(p["y"], t), s, K(p.get("rot", [(0, 0)]), t)); return fr
        return f
    if kind == "exploded":
        return lambda t: separations(p["name"], p.get("pal", 0), t, p["t_open"], p["t_close"])
    if kind == "settles":
        clip = sk.Clip(p["clip"]); scr = P["settles"].spec["shots"]["screen"]; sx0, sy0, sx1, sy1 = scr; L = len(P["settles"].layers)
        def f(t):
            prog = KL(p["prog"], t); s = K(p["scale"], t); cyp = 540 + (810 - (sy0 + sy1) / 2) * s
            im = poster_img("settles", prog, max(0, 1 - (t - p["settle"]) / 1.5) if prog >= L else 1.0, 0)
            fr = sk.shop_bg(); sk.place_poster(fr, im, W / 2, cyp, s, 0, shadow=s < 1.2)
            if t >= p["clip_t0"]:
                u = t - p["clip_t0"]; src = p["clip_src"] + u
                a = ramp(t, p["clip_t0"], p["clip_t0"] + .35) * (1 - ramp(t, p["clip_t1"] - .45, p["clip_t1"]))
                if u < p["clip_t1"] - p["clip_t0"] + .1:
                    v = clip.at(src)
                    if v is not None:
                        x0, y0 = W / 2 + (sx0 - 540) * s, cyp + (sy0 - 810) * s; w_, h_ = (sx1 - sx0) * s, (sy1 - sy0) * s
                        vv = cv2.resize(v, (int(round(w_)), int(round(h_))), interpolation=cv2.INTER_AREA if w_ < v.shape[1] else cv2.INTER_LINEAR)
                        yy, xx = np.mgrid[0:vv.shape[0], 0:vv.shape[1]].astype(np.float32); vg = 1 - .35 * (((xx - vv.shape[1] / 2) / (vv.shape[1] / 2)) ** 2 + ((yy - vv.shape[0] / 2) / (vv.shape[0] / 2)) ** 2) ** 1.2
                        scan = 1 - .07 * (np.sin(yy * math.pi / 3.0) * .5 + .5); vv = vv * (vg * scan)[..., None] * bgr01((255, 250, 240)); ix, iy = int(round(x0)), int(round(y0))
                        X0, Y0, X1, Y1 = max(0, ix), max(0, iy), min(W, ix + vv.shape[1]), min(H, iy + vv.shape[0])
                        if X1 > X0 and Y1 > Y0: sub = fr[Y0:Y1, X0:X1]; sub[:] = sub * (1 - a) + vv[Y0 - iy:Y1 - iy, X0 - ix:X1 - ix] * a
            return fr
        return f
    if kind == "wall":
        art = cv2.imread(f"{PH}/D05.jpg").astype(np.float32) / 255
        imgs = {n: P[n] for n in ("rabbit", "show", "settles")}; cache = {}
        def f(t):
            s = K(p["scale"], t); fr = sk.shop_bg(); xs = K(p["xs"], t); pal_keys = p["pal"]; ys = K(p.get("y", [(0, 0)]), t)
            for i, n in enumerate(("rabbit", "show", "settles")):
                pal = int(KL(pal_keys[i], t) + .5) % 3; key = (n, pal)
                if key not in cache:
                    im = imgs[n].render(len(imgs[n].layers), 0.0, pal)
                    if n == "show": sk.tipin(im, art, imgs[n].spec["shots"]["frame"], 1.0)
                    cache[key] = im
                sk.place_poster(fr, cache[key], W / 2 + (i - 1) * xs + K(p.get("pan", [(0, 0)]), t), H / 2 + ys + (i == 1) * -14, s * (1.06 if i == 1 else 1.0), (-2.5, 0, 2.5)[i] * K(p.get("tilt", [(0, 1)]), t))
            return fr
        return f

# ================================================================================================ engraving collage
def build_collage(sh):
    import coll7 as c
    p = sh["p"]; items = p["items"]; tb = p.get("table", [1, (200, 156, 104)])
    def f(t):
        fr = c.table_base(tb[0], tuple(tb[1]))
        for it in items:
            ty = it["k"]; t0 = it["t0"]; t_out = it.get("t_out", 1e9)
            if t < t0 or t > t_out + .01: continue
            e = clamp((t - t0) / it.get("ent", .35)); x_o = 1 - clamp((t - t_out) / .3) if t_out < 1e8 else 1.0
            if ty == "paper":
                d = it.get("from", (0, -900)); k_ = 1 - eout(e); dx, dy = d[0] * k_, d[1] * k_
                c.torn(fr, it["pts"], tuple(it["col"]), seed=it.get("seed", 3), dx=dx, dy=dy, alpha=x_o)
            elif ty == "sprite":
                sp = c.Sprite(it["name"], it["col"], seed=it.get("seed", 3), scale=it.get("sc", .8)); jx, jy, jr = c.jit(t, it.get("seed", 3) + int(it["x"]))
                s = it.get("s", 1.0); ent = it.get("enter", "pop")
                if ent == "pop": sc = s * (.55 + .45 * back(e)); ox, oy = 0, 0
                elif ent == "drop": sc = s; ox, oy = 0, -(1 - eout(e)) * 640
                else: sc = s; d = it.get("from", (-700, 0)); ox, oy = d[0] * (1 - eout(e)), d[1] * (1 - eout(e))
                mv = it.get("move"); mx = my = 0
                if mv: u2 = clamp((t - mv[0]) / (mv[1] - mv[0])); mx = (mv[2]) * eio(u2); my = (mv[3]) * eio(u2)
                c.blit(fr, sp.rgb, sp.a, it["x"] + ox + jx + mx, it["y"] + oy + jy + my, scale=sc, rot=it.get("rot", 0) + jr * 3 + (1 - e) * it.get("spin", 0), alpha=min(1, e * 3) * x_o, shadow=(10, 14))
            elif ty == "slip":
                c.typed_slip(fr, it["text"], it["x"], it["y"], t, t0, it["t_end"], size=it.get("size", 46), rot=it.get("rot", -1.5), wmax=it.get("wmax", 900), fname=it.get("font", "CourierPrime_Bold"))
            elif ty == "ransom":
                c.ransom(fr, it["text"], it["x"], it["y"], t, t0, step=it.get("step", .14), size=it.get("size", 120))
            elif ty == "clip":
                r = clamp((t - it["r0"]) / (it["r1"] - it["r0"])) ** 1.2; dy = -(1 - eout(e)) * 700 + (ramp(t, t_out - .6, t_out) ** 2 * 1100 if t_out < 1e8 else 0)          # it is pulled away downward before t_out
                c.clipping(fr, it["pid"], tuple(it["crop"]), it["x"], it["y"] + dy, it["w"], it["h"], r, t, rot=it.get("rot", -2))
            elif ty == "text":
                a = ramp(t, t0, t0 + .35) * x_o; put_text(fr, it["text"], it.get("font", "PlayfairDisplay_700Bold_Italic"), it.get("size", 60), it["x"], it["y"], tuple(it.get("col", (40, 22, 36))), a, it.get("track", 0), "c")
        if p.get("vig", True): fr = fr * vignette(H, W, .30)
        return np.clip(fr, 0, 1)
    return f

BUILD = {"glass": build_glass, "incised": build_incised, "wood": build_wood, "half": build_half, "silk": build_silk, "collage": build_collage}
