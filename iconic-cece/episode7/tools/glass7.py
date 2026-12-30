"""Stained-glass engine for Episode Seven (Chapters 1 and 6, "the hall").
One real 3D pinhole camera looks at three planes: the wall with its baked window (Z = 0), the flagstone floor (Y = 0) and, drawn over them, chair and audience billboards.
Light is the only thing that changes: every piece of glass is dark and milky until a region's amount rises; the same lit window is projected as a coloured patch on the floor (a shear of the window by the sun's angle),
and the chairs are lit by that patch.  The rose's eye carries the supplied photograph as a backlit transparency, and the fifth lancet's opening takes the *Ms. American Dream* cover (leaded in piece by piece).
World units: X right, Y up (0 = floor), Z toward the camera (the wall is Z = 0).  Window design pixel (u, v) = world (u - 950, 3300 - v, 0).  A chair is 110 wide; a lancet is 300 wide.
"""
import json, math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import EP, W, H
from e7lib import sstep, clamp, ramp, eout, eio, fbm

GD = f"{EP}/cache/glass"
G = lambda x: np.power(np.maximum(x, 0), 2.2)
GL = (np.arange(256, dtype=np.float32) / 255) ** 2.2
def G8(a): return GL[a]
def srgb(x): return np.power(np.clip(x, 0, 1), 1 / 2.2)

class Cam:
    def __init__(self, pos, yaw=0.0, pitch=0.0, fov=50.0, roll=0.0, w=W, h=H):
        self.p = np.array(pos, np.float64); self.yaw = math.radians(yaw); self.pitch = math.radians(pitch); self.fov = fov; self.w = w; self.h = h; self.roll = math.radians(roll)
        self.f = (w / 2) / math.tan(math.radians(fov) / 2)
        cy, sy, cp, sp = math.cos(self.yaw), math.sin(self.yaw), math.cos(self.pitch), math.sin(self.pitch)
        self.F = np.array([-sy * cp, sp, -cy * cp]); up0 = np.array([0, 1.0, 0])
        self.R = np.cross(self.F, up0); self.R /= np.linalg.norm(self.R); self.U = np.cross(self.R, self.F)
        if self.roll:
            c, s = math.cos(self.roll), math.sin(self.roll); R2 = c * self.R + s * self.U; U2 = -s * self.R + c * self.U; self.R, self.U = R2, U2
    def project(self, P):
        d = np.asarray(P, np.float64) - self.p; x = d @ self.R; y = d @ self.U; z = d @ self.F; z = np.where(np.abs(z) < 1e-6, 1e-6, z)
        return self.w / 2 + self.f * x / z, self.h / 2 - self.f * y / z, z

def lerp_cam(keys, t):
    """keys: list of (time, dict(pos=, yaw=, pitch=, fov=, roll=)); eased between keys (smooth in/out), clamped at the ends"""
    if t <= keys[0][0]: k = keys[0][1]; return Cam(k["pos"], k.get("yaw", 0), k.get("pitch", 0), k.get("fov", 50), k.get("roll", 0))
    if t >= keys[-1][0]: k = keys[-1][1]; return Cam(k["pos"], k.get("yaw", 0), k.get("pitch", 0), k.get("fov", 50), k.get("roll", 0))
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u) if a.get("ease", True) else u
            L = lambda x, y: x + (y - x) * u
            return Cam([L(a["pos"][i], b["pos"][i]) for i in range(3)], L(a.get("yaw", 0), b.get("yaw", 0)), L(a.get("pitch", 0), b.get("pitch", 0)), L(a.get("fov", 50), b.get("fov", 50)), L(a.get("roll", 0), b.get("roll", 0)))

def plane_H(cam, tex_pts, world):
    P = np.array([world(*p) for p in tex_pts], np.float64); sx, sy, zc = cam.project(P)
    if (zc <= 1.0).any(): raise ValueError("plane anchor behind camera")
    return cv2.getPerspectiveTransform(np.float32(tex_pts), np.float32(np.stack([sx, sy], 1)))

def tonemap(rgb, k=0.9):
    """hue-preserving filmic curve on linear BGR: scale by a luminance curve, then a little per-channel shoulder so extreme highlights desaturate"""
    Y = .114 * rgb[..., 0] + .587 * rgb[..., 1] + .299 * rgb[..., 2]; Yt = Y * (1 + Y / 6.0) / (1 + Y * k)
    hp = rgb * (Yt / np.maximum(Y, 1e-5))[..., None]; pc = rgb * (1 + rgb / 8.0) / (1 + rgb * k)
    mx = np.clip((hp.max(-1, keepdims=True) - 1.0) * 1.2, 0, 1); return np.clip(hp * (1 - .35 * mx) + pc * (.35 * mx), 0, 1.5)

class Hall:
    def __init__(self):
        M = json.load(open(f"{GD}/meta.json")); self.M = M; self.WW, self.WH = M["WW"], M["WH"]; self.FS = M["FS"]
        self.T = np.ascontiguousarray(np.load(f"{GD}/T.npy")[..., ::-1])            # BGR uint8
        self.L = np.load(f"{GD}/L.npy"); self.Gr = np.load(f"{GD}/G.npy"); self.LAB = np.load(f"{GD}/LAB.npy")
        self.STONE = np.load(f"{GD}/STONE.npy"); self.FLOOR = np.load(f"{GD}/FLOOR.npy")          # both BGR uint8 (written reversed)
        self.glass = np.load(f"{GD}/GLASS.npy")
        s = self.FS; lo = (int(self.WW * s), int(self.WH * s))
        self.Tlo = cv2.resize(self.T, lo, interpolation=cv2.INTER_AREA); self.Llo = cv2.resize(self.L, lo, interpolation=cv2.INTER_AREA)
        self.Glo = cv2.resize(self.Gr, lo, interpolation=cv2.INTER_AREA); self.LABlo = cv2.resize(self.LAB, lo, interpolation=cv2.INTER_NEAREST)
        self.Mlo = cv2.resize(self.glass, lo, interpolation=cv2.INTER_AREA)
        self.fh, self.fw = self.FLOOR.shape[:2]; self.floor_lin = G(self.FLOOR.astype(np.float32) / 255)
        self.PADX = 600                                   # the flagstones continue past the baked slab (mirrored tiles), so a far camera never sees the slab's edge; 16-bit so the dark stone keeps its steps
        self.floor_pad = cv2.copyMakeBorder(np.clip(self.floor_lin * 65535 + .5, 0, 65535).astype(np.uint16), 0, self.fh, self.PADX, self.PADX, cv2.BORDER_REFLECT)
        self.stone_lin = G(self.STONE.astype(np.float32) / 255)
        self.eye = None; self.cover = None; self._patch_maps()
        self.rose_c = M["ROSE_C"]; self.eye_r = M["EYE_R"]; self.mx = [M["LX"][i] + M["LW"] / 2 for i in range(5)]
        self.dust = np.random.default_rng(5).random((260, 4)).astype(np.float32)

    # ---------------------------------------------------------------- the sun's patch on the floor: floor tex pixel (fx, fy) <- window low-res pixel
    SHEAR = .16; KZ = .80
    def _patch_maps(self):
        fx, fy = np.meshgrid(np.arange(self.fw, dtype=np.float32), np.arange(self.fh, dtype=np.float32))
        X = fx / self.FS - 3000.0; Z = fy / self.FS
        y = 3300.0 - Z / self.KZ; x = 950.0 + (X - self.SHEAR * Z)
        self.pmx = (x * self.FS).astype(np.float32); self.pmy = (y * self.FS).astype(np.float32)
        self.pfall = np.clip(1.0 - .45 * Z / 2600.0, 0, 1)[..., None].astype(np.float32)

    def set_eye(self, img_bgr):
        """img: float 0..1 BGR square crop of the supplied photograph; stored at 2x design pixels with the circular mask and a faint glass-sheet texture"""
        n = int(self.eye_r * 2 * 2); im = cv2.resize(img_bgr, (n, n), interpolation=cv2.INTER_AREA if img_bgr.shape[0] > n else cv2.INTER_CUBIC)
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); r = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / (n / 2)
        a = np.clip((.96 - r) / .02, 0, 1)
        self.eye = np.dstack([im, a]).astype(np.float32)
    def set_cover(self, img_bgr):
        pw, ph = self.M["PANE"]; self.cover = cv2.resize(img_bgr, (pw * 3, ph * 3), interpolation=cv2.INTER_AREA).astype(np.float32)

    def _pane_img(self, p):
        """the cover, cut into a 3 x 4 lattice of pieces that slide in, one after another, and are leaded: progress p 0..1 -> BGRA float image"""
        c = self.cover; h, w = c.shape[:2]; out = np.zeros((h, w, 4), np.float32)
        if c is None: return out
        nx, ny = 3, 4; rng = np.random.default_rng(9); order = rng.permutation(nx * ny)
        for k in range(nx * ny):
            i, j = k % nx, k // nx; q = (order[k] / (nx * ny)) * .62; u = clamp((p - q) / .38); e = sstep(u) ** 1.0
            x0, x1, y0, y1 = i * w // nx, (i + 1) * w // nx, j * h // ny, (j + 1) * h // ny
            ang = rng.uniform(0, 6.283); off = (1 - e) * 420 * np.array([math.cos(ang), math.sin(ang)])
            if e <= 0: continue
            M = np.float32([[1, 0, off[0]], [0, 1, off[1]]]); tile = np.zeros((h, w, 4), np.float32); tile[y0:y1, x0:x1, :3] = c[y0:y1, x0:x1]; tile[y0:y1, x0:x1, 3] = 1
            tw = cv2.warpAffine(tile, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=0); a = tw[..., 3:4] * e
            out[..., :3] = out[..., :3] * (1 - a) + tw[..., :3] * a; out[..., 3:4] = np.maximum(out[..., 3:4], a)
            if e >= .985:                                                  # settled: lead came around the piece, with a brief white weld flash
                col = (0.02, 0.02, 0.03, 1.0); cv2.rectangle(out, (x0, y0), (x1 - 1, y1 - 1), col, 6)
        # glass-sheet feel: slightly milky, uneven
        return out

    # ---------------------------------------------------------------- lighting tables
    def lut(self, st):
        a = np.zeros(21, np.float32); a[:len(st["amt"])] = st["amt"]; return a

    def lit_window(self, T_bgr, LAB, Gr, Lc, st, ysweep=None):
        """linear radiance of the glass (BGR float) for a window image at any scale"""
        amt = self.lut(st)[LAB]
        if ysweep is not None: amt = amt * ysweep
        c = G8(T_bgr) * (1 - .55 * (Gr.astype(np.float32) / 255))[..., None]
        lead = Lc.astype(np.float32) / 255
        Y = (.114 * c[..., 0] + .587 * c[..., 1] + .299 * c[..., 2])[..., None]
        milk = (c * .35 + Y * .65) * st.get("milk", .06)
        tint = np.array(st.get("tint", (1, 1, 1)), np.float32)[::-1]
        rad = (c * (amt[..., None] * st.get("gain", 5.0)) * tint + milk * (1 - np.clip(amt, 0, 1)[..., None])) * (1 - lead[..., None] * .96)
        return rad

    def sweep_y(self, st, y):
        sy = st.get("sweep")
        if sy is None: return None
        return np.clip((y - sy) / st.get("sweep_soft", 170) + .5, 0, 1)

    def patch(self, st):
        sw = None
        if st.get("sweep") is not None:
            ys = (np.arange(self.Tlo.shape[0], dtype=np.float32) / self.FS)[:, None]; sw = np.broadcast_to(self.sweep_y(st, ys), self.Tlo.shape[:2])
        lit = self.lit_window(self.Tlo, self.LABlo, self.Glo, self.Llo, st, sw)
        lit = lit * (self.Mlo.astype(np.float32) / 255)[..., None]
        if self.eye is not None and st.get("eye", 0) > 0:                  # the photograph rides along in the patch
            n = self.eye.shape[0]; sc = self.FS * self.eye_r * 2 / n; rc = self.rose_c
            M = np.float32([[sc, 0, (rc[0] - self.eye_r) * self.FS], [0, sc, (rc[1] - self.eye_r) * self.FS]]); ev = cv2.warpAffine(self.eye, M, (lit.shape[1], lit.shape[0]), flags=cv2.INTER_AREA)
            a = ev[..., 3:4] * st["eye"]; ph = G(ev[..., :3]) * st.get("gain", 5.0) * (self.lut(st)[18]) * (1 if sw is None else 1)
            lit = lit * (1 - a) + ph * a
        pt = cv2.remap(lit, self.pmx, self.pmy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        pt = cv2.GaussianBlur(pt, (0, 0), 1.6) * self.pfall * st.get("patch_gain", 1.0)
        return pt

    # ---------------------------------------------------------------- one frame
    def render(self, cam, st, t=0.0):
        w, h = cam.w, cam.h
        Hw = plane_H(cam, [(300, 300), (1600, 300), (1600, 3000), (300, 3000)], lambda u, v: (u - 950.0, 3300.0 - v, 0.0))
        Hf = plane_H(cam, [(900, 300), (1200, 300), (1200, 600), (900, 600)], lambda fx, fy: (fx / self.FS - 3000.0, 0.0, fy / self.FS))
        warp = lambda im, Hm, interp=cv2.INTER_LINEAR, bd=cv2.BORDER_CONSTANT: cv2.warpPerspective(im, Hm, (w, h), flags=interp, borderMode=bd, borderValue=0)
        Tv = warp(self.T, Hw); Lv = warp(self.L, Hw); Gv = warp(self.Gr, Hw); LABv = warp(self.LAB, Hw, cv2.INTER_NEAREST); Mv = warp(self.glass, Hw)
        Sv = warp(self.STONE, Hw, cv2.INTER_LINEAR, cv2.BORDER_REFLECT)
        # design y of each view pixel (for the rising sun)
        ysw = None
        if st.get("sweep") is not None:
            Hi = np.linalg.inv(Hw); xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
            den = Hi[2, 0] * xs + Hi[2, 1] * ys + Hi[2, 2]; yd = (Hi[1, 0] * xs + Hi[1, 1] * ys + Hi[1, 2]) / den; ysw = self.sweep_y(st, yd)
        rad = self.lit_window(Tv, LABv, Gv, Lv, st, ysw)
        gm = (Mv.astype(np.float32) / 255)[..., None]
        # overlays in the window: the photograph in the rose's eye, the cover in the fifth lancet's opening
        if self.eye is not None and st.get("eye", 0) > 0:
            n = self.eye.shape[0]; rc = self.rose_c; sc = self.eye_r * 2 / n
            A = np.array([[sc, 0, rc[0] - self.eye_r], [0, sc, rc[1] - self.eye_r], [0, 0, 1]]); ev = cv2.warpPerspective(self.eye, Hw @ A, (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
            a = ev[..., 3:4] * st["eye"]; amt_e = float(self.lut(st)[18]) * (1 if ysw is None else 1)
            gain = st.get("eye_gain", 1.15); ph = G(np.clip(ev[..., :3], 0, 1)) * amt_e * gain * (1 if ysw is None else ysw[..., None])
            rad = rad * (1 - a) + ph * a
        if self.cover is not None and st.get("pane", 0) > 0:
            pw, ph_ = self.M["PANE"]; cx = self.mx[4]; cy = self.M["MED_Y"]; pimg = self._pane_img(st["pane"]); nh, nw = pimg.shape[:2]
            A = np.array([[pw / nw, 0, cx - pw / 2], [0, ph_ / nh, cy - ph_ / 2], [0, 0, 1]]); pv = cv2.warpPerspective(pimg, Hw @ A, (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
            a = pv[..., 3:4]; amt_p = float(self.lut(st)[20]); pl = G(np.clip(pv[..., :3], 0, 1)) * amt_p * st.get("gain", 5.0)
            rad = rad * (1 - a) + pl * a
        # stone, lit by the window's glow
        Y = rad.mean(-1) * gm[..., 0]
        small = cv2.resize(rad * gm, (w // 8, h // 8), interpolation=cv2.INTER_AREA); glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 7), (w, h), interpolation=cv2.INTER_LINEAR)
        glow2 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 20), (w, h), interpolation=cv2.INTER_LINEAR)
        stone = G8(Sv) * (st.get("amb", .035) + st.get("stone_gain", 2.6) * (.9 * glow + 1.4 * glow2))
        wall = stone * (1 - gm) + rad * gm
        # floor
        patch = self.patch(st)
        # the flagstones go on past the baked slab (padded, mirrored tiles, dim); the sun's patch does not, so it is warped on its own with a zero border
        PX = self.PADX; Hfp = plane_H(cam, [(900 + PX, 300), (1200 + PX, 300), (1200 + PX, 600), (900 + PX, 600)], lambda fx, fy: ((fx - PX) / self.FS - 3000.0, 0.0, fy / self.FS))
        fl_sun = self.floor_lin * (st.get("floor_gain", 6.0) * patch + .45 * patch * patch)
        floor = cv2.warpPerspective(self.floor_pad, Hfp, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32) * (st.get("floor_amb", .045) / 65535) \
              + cv2.warpPerspective(fl_sun, Hf, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        # floor half-plane: below the wall's base line
        p0 = cam.project(np.array([[-5000, 0, 0], [5000, 0, 0]], np.float64)); ref = cam.project(np.array([[0, 0, 1500.0]], np.float64))
        (x0, x1), (y0, y1) = p0[0], p0[1]; dx, dy = x1 - x0, y1 - y0
        side = lambda x, y: dx * (y - y0) - dy * (x - x0)
        xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
        sv = side(xs, ys) / max(math.hypot(dx, dy), 1e-6); s_ref = side(ref[0][0], ref[1][0])
        fm = np.clip(sv * (1 if s_ref > 0 else -1) + .5, 0, 1)[..., None].astype(np.float32)
        # depth fog on the floor: darker toward the base line's horizon distance
        hor = h / 2 - cam.f * math.tan(cam.pitch)
        fog = np.clip((ys - hor) / max(h * .22, 1), 0, 1) ** .55; floor = floor * (.25 + .75 * fog[..., None])
        img = wall * (1 - fm) + floor * fm
        # chairs and audience
        if st.get("chairs", 0) > 0: self.draw_chairs(img, cam, st, patch, t)
        # dust in the light
        if st.get("dust", 1.0) > 0: self.draw_dust(img, st, t)
        # bloom and tone
        bright = np.clip(img - .9, 0, None); b1 = cv2.resize(cv2.GaussianBlur(cv2.resize(bright, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), 5), (w, h), interpolation=cv2.INTER_LINEAR)
        b2 = cv2.resize(cv2.GaussianBlur(cv2.resize(bright, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 9), (w, h), interpolation=cv2.INTER_LINEAR)
        img = img + st.get("bloom", .5) * b1 + st.get("bloom2", .5) * b2
        img = tonemap(img * st.get("exp", 1.0)); out = srgb(img)
        vig = np.clip(1 - .38 * (((xs - w / 2) / (w / 2)) ** 2 + ((ys - h / 2) / (h / 2)) ** 2) ** 1.1, 0, 1)[..., None]
        return (out * vig).astype(np.float32)

    # ---------------------------------------------------------------- dust motes drifting in the light
    def draw_dust(self, img, st, t):
        h, w = img.shape[:2]; d = self.dust; n = int(len(d) * min(1.0, st.get("dust", 1.0)))
        xs = (d[:n, 0] * w + 22 * np.sin(t * .31 + d[:n, 2] * 6.28) + t * 6 * (d[:n, 3] - .5)) % w; ys = (d[:n, 1] * h - t * (5 + 9 * d[:n, 3]) + 14 * np.cos(t * .27 + d[:n, 3] * 6.28)) % h
        lum = img.mean(-1)
        for i in range(n):
            x, y = int(xs[i]), int(ys[i]); l = lum[y, x]; a = clamp((l - .05) * 1.4) * (.25 + .75 * d[i, 2]) * .9
            if a < .02: continue
            r = 1 + int(d[i, 3] * 1.8); c = img[max(0, y - 8):y + 8, max(0, x - 8):x + 8].mean((0, 1)) if False else img[y, x]
            cv2.circle(img, (x, y), r, tuple(float(v) for v in (c * (1 + 2.2 * a) + .05 * a)), -1, cv2.LINE_AA)

    # ---------------------------------------------------------------- the chairs (seen from behind, facing the window) and the people in them
    def draw_chairs(self, img, cam, st, patch, t):
        h, w = img.shape[:2]; rows = st.get("rows", 5); per = st.get("per", 9); z0 = st.get("z0", 760); dz = st.get("dz", 300); dxs = st.get("dx", 156)
        people = st.get("people", 0.0); amtc = st.get("chairs", 1.0); rng = np.random.default_rng(31)
        def pr(P):
            x, y, z = cam.project(np.array(P, np.float64)); return np.stack([x, y], 1)
        def samp(X, Z):
            fx = int(np.clip((X + 3000) * self.FS, 0, self.fw - 1)); fy = int(np.clip(Z * self.FS, 0, self.fh - 1)); return patch[max(0, fy - 2):fy + 3, max(0, fx - 6):fx + 7].mean((0, 1))
        order = []
        for r in range(rows):
            for c in range(per):
                X = (c - (per - 1) / 2) * dxs + rng.uniform(-6, 6); Z = z0 + r * dz + rng.uniform(-8, 8); order.append((Z, X, r, c, float(rng.random())))
        order.sort(key=lambda a: np.linalg.norm(np.array([a[1], 0, a[0]]) - cam.p), reverse=True)
        enc = lambda col: tuple(int(v) for v in np.clip(srgb(np.clip(np.asarray(col, np.float32), 0, 1)) * 255 + .5, 0, 255))
        for (Z, X, r, c, rnd) in order:
            occupied = people > 0 and rnd < people * 1.05
            if rnd > 1 - st.get("gap", 0) and not occupied: continue
            pt = pr(np.array([[X - 70, 0, Z - 40], [X + 70, 0, Z - 40], [X - 70, 430, Z], [X + 70, 430, Z], [X - 70, 0, Z + 40], [X + 70, 0, Z + 40]]))
            x0, y0 = int(pt[:, 0].min()) - 6, int(pt[:, 1].min()) - 6; x1, y1 = int(pt[:, 0].max()) + 7, int(pt[:, 1].max()) + 7
            if x1 < 0 or y1 < 0 or x0 > w or y0 > h or x1 - x0 > 2400 or y1 - y0 > 2400: continue
            cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
            if cx1 <= cx0 or cy1 <= cy0: continue
            roi_c = np.zeros((cy1 - cy0, cx1 - cx0, 3), np.uint8); roi_a = np.zeros((cy1 - cy0, cx1 - cx0), np.uint8); off = np.array([cx0, cy0], np.float64)
            def poly(P, col):
                p = np.round((pr(P) - off) * 8).astype(np.int32); cv2.fillPoly(roi_c, [p], enc(col), cv2.LINE_AA, 3); cv2.fillPoly(roi_a, [p], 255, cv2.LINE_AA, 3)
            def line(P, col, th=2):
                p = np.round((pr(P) - off) * 8).astype(np.int32); cv2.line(roi_c, tuple(p[0]), tuple(p[1]), enc(col), th, cv2.LINE_AA, 3); cv2.line(roi_a, tuple(p[0]), tuple(p[1]), 255, th, cv2.LINE_AA, 3)
            lit = np.clip(samp(X, Z - 30) * 1.3, 0, 3.0); dark = np.array([.0050, .0037, .0033], np.float32)
            for sx_ in (-50, 50): poly(np.array([[X + sx_ - 6, 0, Z + 26], [X + sx_ + 6, 0, Z + 26], [X + sx_ + 6, 218, Z + 26], [X + sx_ - 6, 218, Z + 26]]), dark * 1.3)
            poly(np.array([[X - 55, 105, Z - 45], [X + 55, 105, Z - 45], [X + 55, 105, Z + 30], [X - 55, 105, Z + 30]]), dark * 1.6 + lit * .30)
            if occupied:                                               # head and shoulders, nobody in particular, in front of the chair back (which hides the torso)
                hx = X + 4 * math.sin(c * 2.3 + r); bob = 3 * math.sin(t * 1.1 + c * .8 + r); hy = 288 + bob + 8 * ((c * 5 + r * 3) % 4 == 0); lean = 5 * math.sin(c * 1.3 + r * .7)
                sw_ = 50 + 4 * ((c + r) % 3)
                top = [(-sw_, 170), (-sw_, 224), (-sw_ + 8, 238), (-26, 246), (-10, 249), (10, 249), (26, 246), (sw_ - 8, 238), (sw_, 224), (sw_, 170)]
                P = np.array([[X + dx_ + lean * (y_ - 170) / 80, y_ + bob * .5, Z] for dx_, y_ in top]); poly(P, dark * 1.1 + lit * .03)
                ang = np.linspace(0, 2 * math.pi, 26, endpoint=False); rxh, ryh = 20 + 2 * (r % 2), 27
                poly(np.array([[hx + lean - 7, 246 + bob, Z], [hx + lean + 7, 246 + bob, Z], [hx + lean + 6, hy - 14, Z], [hx + lean - 6, hy - 14, Z]]), dark)
                poly(np.stack([hx + lean + rxh * np.cos(ang), hy + ryh * np.sin(ang), np.full_like(ang, Z)], 1), dark * .9)
                k_ = (c * 3 + r * 5) % 6
                if k_ == 0: poly(np.stack([hx + lean + 2 + 13 * np.cos(ang), hy + ryh + 6 + 12 * np.sin(ang), np.full_like(ang, Z)], 1), dark * .9)       # a bun
                if k_ == 1: poly(np.stack([hx + lean + (rxh + 9) * np.cos(ang), hy + 4 + (ryh + 6) * np.sin(ang), np.full_like(ang, Z)], 1), dark * .8)      # fuller hair
                for k2, pp in enumerate(([(-sw_ + 8, 238), (-26, 246), (-10, 249)], [(10, 249), (26, 246), (sw_ - 8, 238)])):   # the shoulder line, backlit
                    line(np.array([[X + dx_ + lean * (y_ - 170) / 80, y_ + bob * .5, Z] for dx_, y_ in pp[:2]]), lit * .9 + .01, 2); line(np.array([[X + dx_ + lean * (y_ - 170) / 80, y_ + bob * .5, Z] for dx_, y_ in pp[1:]]), lit * .9 + .01, 2)
                crown = np.stack([hx + lean + rxh * np.cos(ang[16:23]), hy + ryh * np.sin(ang[16:23]), np.full(7, Z)], 1)
                for q in range(6): line(crown[q:q + 2], lit * 1.5 + .02, 2)
            for yy in (128, 160, 192):                                  # slats of the ladder back: gaps between them show the room through
                poly(np.array([[X - 50, yy, Z + 30], [X + 50, yy, Z + 30], [X + 50, yy + 15, Z + 30], [X - 50, yy + 15, Z + 30]]), dark * 1.5)
            poly(np.array([[X - 55, 205, Z + 30], [X + 55, 205, Z + 30], [X + 55, 220, Z + 30], [X - 55, 220, Z + 30]]), dark * 1.8)
            line(np.array([[X - 55, 220, Z + 30], [X + 55, 220, Z + 30]]), lit * 1.3 + .015, 3)                   # the top rail, backlit by the window
            a = (roi_a.astype(np.float32) / 255)[..., None] * amtc; col = G8(roi_c)
            sub = img[cy0:cy1, cx0:cx1]; sub[:] = sub * (1 - a) + col * amtc
