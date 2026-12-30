"""Bake the stained-glass window of Episode Seven ("the hall") into arrays, once, so every render worker only moves a camera over them.
Design space: 1900 x 3300 px, y down; the wall's floor line is y = 3300.  A rose over five pointed lancets; two hues carry the picture (indigo, ruby), touches of gold, green, murrey.
Outputs (npy, in $EP/cache):  T (h,w,3 uint8: transmittance colour of the glass, RGB), L (h,w uint8: lead came), G (h,w uint8: grisaille trace), LAB (h,w uint8: region labels),
STONE (h,w,3 uint8: ashlar wall albedo, RGB), FLOOR (fh,fw,3 uint8: flagstone albedo), meta.json (geometry for the camera and the story).
Label ids: 0 stone, 1..5 lancets, 6..17 rose petals, 18 rose eye (the photograph), 19 rose ring (the rest of the rose), 20 the fifth lancet's new pane (cover).
  python3 -I glass_bake7.py <out_dir>"""
import json, math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7lib import fbm, hexrgb

WW, WH = 1900, 3300
ROSE_C = (950, 640); ROSE_R = 520; EYE_R = 235
LW, LGAP = 300, 44; LX = [112 + i * (LW + LGAP) for i in range(5)]; SPRING = 1400; APEX = SPRING - int(LW * math.sqrt(3) / 2); LBOT = 2780
MED_Y = 2100; MED_R = 120; PANE = (180, 272)
PAL = dict(indigo=hexrgb("#2A3A94"), indigo2=hexrgb("#3A2F8A"), ruby=hexrgb("#B5174F"), ruby2=hexrgb("#9C1238"), gold=hexrgb("#E9B238"), gold2=hexrgb("#F2CB6B"), green=hexrgb("#2F8A5A"),
           murrey=hexrgb("#80306E"), white=hexrgb("#D6E8DE"), white2=hexrgb("#EAF2E4"), amber=hexrgb("#D98B2B"), sky=hexrgb("#5C86C8"))

def main(out):
    os.makedirs(out, exist_ok=True); rng = np.random.default_rng(11)
    T = np.zeros((WH, WW, 3), np.float32); L = np.zeros((WH, WW), np.uint8); G = np.zeros((WH, WW), np.uint8); LAB = np.zeros((WH, WW), np.uint8)
    def jc(c, amt=.075):                                                         # a piece of glass is never quite the colour of its neighbour: brightness and hue drift
        k = 1 + rng.uniform(-amt, amt); sh = rng.uniform(-amt, amt) * .5
        return tuple(float(np.clip(c[i] * k * (1 + sh * (i - 1)), 0, 255)) for i in range(3))
    def poly(pts, col, lead=6, lab=0, lead_all=True):
        p = np.round(np.asarray(pts, np.float64) * 8).astype(np.int32)
        cv2.fillPoly(T, [p], tuple(jc(col)) if col is not None else (0, 0, 0), lineType=cv2.LINE_AA, shift=3)
        if lab: cv2.fillPoly(LAB, [p], int(lab), lineType=cv2.LINE_8, shift=3)
        if lead: cv2.polylines(L, [p], True, 255, lead, cv2.LINE_AA, 3)
    def disc(c, r, col, lead=6, lab=0):
        cv2.circle(T, (int(c[0] * 8), int(c[1] * 8)), int(r * 8), tuple(jc(col)), -1, cv2.LINE_AA, 3)
        if lab: cv2.circle(LAB, (int(c[0] * 8), int(c[1] * 8)), int(r * 8), int(lab), -1, cv2.LINE_8, 3)
        if lead: cv2.circle(L, (int(c[0] * 8), int(c[1] * 8)), int(r * 8), 255, lead, cv2.LINE_AA, 3)
    def trace(pts, th=2, closed=False):
        cv2.polylines(G, [np.round(np.asarray(pts, np.float64) * 8).astype(np.int32)], closed, 255, th, cv2.LINE_AA, 3)
    def lancet_pts(x0, n=40):
        a = []; sp = SPRING; w = LW
        a.append((x0, LBOT)); a.append((x0, sp))
        for k in range(n + 1):                                                    # left arc: centre (x0+w, sp), radius w, from angle 180 deg to 120 deg
            t = math.radians(180 - 60 * k / n); a.append((x0 + w + w * math.cos(t), sp - w * math.sin(t)))
        for k in range(1, n + 1):                                                 # right arc: centre (x0, sp), from 60 deg to 0
            t = math.radians(60 - 60 * k / n); a.append((x0 + w * math.cos(t), sp - w * math.sin(t)))
        a.append((x0 + w, LBOT)); return np.array(a)
    glass = np.zeros((WH, WW), np.uint8)
    # ---------------------------------------------------------------- the five lancets
    for i, x0 in enumerate(LX):
        lp = lancet_pts(x0); m = np.zeros((WH, WW), np.uint8); cv2.fillPoly(m, [np.round(lp * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        glass = np.maximum(glass, m); inner = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * 36 + 1, 2 * 36 + 1)))
        fil = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * 31 + 1, 2 * 31 + 1)))
        ys, xs = np.nonzero(m); y0, y1, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sub = (slice(y0, y1), slice(xa, xb)); LAB[sub][m[sub] > 127] = i + 1
        # border: a chequer of ruby and murrey squares, a pale fillet, then the field
        yy, xx = np.mgrid[y0:y1, xa:xb]; chk = (((xx // 36) + (yy // 36)) % 2).astype(bool)
        base = np.where(chk[..., None], np.array(PAL["ruby"], np.float32), np.array(PAL["murrey"], np.float32))
        Tsub = T[sub]; mm = (m[sub] > 127)[..., None]; Tsub[:] = np.where(mm, base, Tsub)
        gridL = np.zeros((y1 - y0, xb - xa), np.uint8)
        for gx in range(xa - (xa % 36), xb, 36):
            cv2.line(gridL, (gx - xa, 0), (gx - xa, y1 - y0), 255, 2, cv2.LINE_AA)
        for gy in range(y0 - (y0 % 36), y1, 36):
            cv2.line(gridL, (0, gy - y0), (xb - xa, gy - y0), 255, 2, cv2.LINE_AA)
        band = (m[sub] > 127) & ~(cv2.erode(inner, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))[sub] > 127)
        Lsub = L[sub]; Lsub[:] = np.where(band, gridL, Lsub)
        fm = (fil[sub] > 127) & ~(inner[sub] > 127); Tsub[:] = np.where(fm[..., None], np.array(PAL["white"], np.float32), Tsub)
        cv2.polylines(L, [np.round(lp * 8).astype(np.int32)], True, 255, 9, cv2.LINE_AA, 3)
        # the field: hand-cut lozenge quarries (jittered lattice) in indigo, every one with its own tone and a small painted leaf
        qw, qh = 40, 62; fieldT = np.zeros((y1 - y0, xb - xa, 3), np.float32); fieldL = np.zeros((y1 - y0, xb - xa), np.uint8); fieldG = np.zeros((y1 - y0, xb - xa), np.uint8)
        cols = [PAL["indigo"], PAL["indigo2"], PAL["indigo"], PAL["sky"]] if i % 2 == 0 else [PAL["indigo2"], PAL["indigo"], PAL["murrey"], PAL["indigo"]]
        nx, ny = (xb - xa) // qw + 3, int((y1 - y0) / (qh * .5)) + 4
        for r in range(ny):
            for c in range(nx):
                cx = (c + (.5 if r % 2 else 0)) * qw - qw + qw / 2; cy = r * qh * .5 - qh + qh / 2
                p = np.array([[cx, cy - qh / 2], [cx + qw / 2, cy], [cx, cy + qh / 2], [cx - qw / 2, cy]], np.float32) + rng.uniform(-2.6, 2.6, (4, 2)).astype(np.float32)
                col = cols[int(rng.integers(0, len(cols)))]
                cv2.fillPoly(fieldT, [np.round(p * 8).astype(np.int32)], tuple(jc(col, .12)), cv2.LINE_AA, 3)
                cv2.polylines(fieldL, [np.round(p * 8).astype(np.int32)], True, 255, 3, cv2.LINE_AA, 3)
                leaf = [(cx, cy - 11), (cx + 5, cy), (cx, cy + 11), (cx - 5, cy)]; cv2.polylines(fieldG, [np.round(np.array(leaf, np.float32) * 8).astype(np.int32)], True, 255, 2, cv2.LINE_AA, 3)
                cv2.line(fieldG, (int(cx * 8), int((cy - 11) * 8)), (int(cx * 8), int((cy + 11) * 8)), 255, 2, cv2.LINE_AA, 3)
        fmask = (inner[sub] > 127) & (fil[sub] > 127)
        # the pale fillet's inner edge stays; paint the field inside
        fld = cv2.erode(inner, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))[sub] > 127
        Tsub[:] = np.where(fld[..., None], fieldT, Tsub); Lsub = L[sub]; Lsub[:] = np.maximum(Lsub, np.where(fld, fieldL, 0))
        Gs = G[sub]; Gs[:] = np.maximum(Gs, np.where(fld, fieldG, 0))
        cv2.polylines(L, [np.round(lp * 8).astype(np.int32)], True, 255, 9, cv2.LINE_AA, 3)
        # medallion
        cx = x0 + LW / 2; cy = MED_Y
        for (qy, qr) in ((cy, MED_R + 26), (SPRING - 120, 50)):
            cv2.circle(L, (int(cx), int(qy)), int(qr), 0, -1); cv2.circle(G, (int(cx), int(qy)), int(qr), 0, -1)
        if i < 4:
            disc((cx, cy), MED_R + 22, PAL["white2"], 7, lab=i + 1); disc((cx, cy), MED_R + 10, PAL["gold"], 5); disc((cx, cy), MED_R, PAL["ruby2"] if i % 2 == 0 else PAL["green"], 8, lab=i + 1)
            for k in range(16):                                                   # pearls on the white ring
                a = k * 2 * math.pi / 16
                disc((cx + (MED_R + 16) * math.cos(a), cy + (MED_R + 16) * math.sin(a)), 4.0, PAL["gold2"], 0)
        else:                                                                     # the fifth lancet: an empty opening (the pane for the cover is leaded in during Chapter 6)
            cv2.rectangle(L, (int(cx - 110), int(cy - 158)), (int(cx + 110), int(cy + 158)), 0, -1); cv2.rectangle(G, (int(cx - 110), int(cy - 158)), (int(cx + 110), int(cy + 158)), 0, -1)
            rect = lambda hw, hh: [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]; pw, ph = PANE[0] / 2, PANE[1] / 2
            poly(rect(pw + 20, ph + 20), PAL["white2"], 6, lab=i + 1); poly(rect(pw + 10, ph + 10), PAL["gold"], 4)
            poly(rect(PANE[0] / 2, PANE[1] / 2), (20, 14, 24), 8, lab=20)
        # a small trefoil in the arch above the medallion
        ty = SPRING - 120
        for k in range(3):
            a = -math.pi / 2 + k * 2 * math.pi / 3; disc((cx + 26 * math.cos(a), ty + 26 * math.sin(a)), 22, [PAL["gold"], PAL["ruby"], PAL["white"]][k], 5, lab=i + 1)
        disc((cx, ty), 10, PAL["indigo2"], 4)
        # the icon (pieces of glass with lead; grisaille for the fine lines)
        ic = [mic, book, tv, talk, None][i]
        if ic: ic(poly, disc, trace, cx, cy)
    # ---------------------------------------------------------------- the rose
    cx0, cy0 = ROSE_C
    def pol(r, a):                                                               # polar to design
        return (cx0 + r * math.cos(a), cy0 + r * math.sin(a))
    cv2.circle(glass, (int(cx0 * 8), int(cy0 * 8)), int((ROSE_R) * 8), 255, -1, cv2.LINE_AA, 3)
    disc((cx0, cy0), ROSE_R, PAL["murrey"], 12, lab=19)
    # outer ring: 24 lozenges, then a gold fillet
    for k in range(24):
        a0 = k * 2 * math.pi / 24; a1 = (k + 1) * 2 * math.pi / 24; am = (a0 + a1) / 2
        pts = [pol(432, a0), pol(432, a1), pol(ROSE_R - 14, a1 - .01), pol(ROSE_R - 14, a0 + .01)]
        poly(pts, [PAL["ruby"], PAL["indigo"], PAL["gold"], PAL["indigo2"]][k % 4], 6, lab=19)
        disc(pol(ROSE_R - 38, am), 6.5, PAL["gold2"], 0)
    # twelve petals (the hours) with infill triangles
    for k in range(12):
        a = k * math.pi / 6 - math.pi / 2; half = math.radians(12.5)
        outer = [pol(430, a + half * .55), pol(430, a - half * .55)]
        left = [pol(r, a - half * math.sin(math.pi * (r - 262) / (430 - 262)) * 1.0) for r in np.linspace(262, 430, 14)]
        right = [pol(r, a + half * math.sin(math.pi * (r - 262) / (430 - 262)) * 1.0) for r in np.linspace(430, 262, 14)]
        petal = left + right
        poly(petal, [PAL["ruby"], PAL["indigo"]][k % 2], 8, lab=6 + k)
        inner = [pol(r, a - half * .52 * math.sin(math.pi * (r - 288) / (410 - 288))) for r in np.linspace(288, 410, 10)] + [pol(r, a + half * .52 * math.sin(math.pi * (r - 288) / (410 - 288))) for r in np.linspace(410, 288, 10)]
        poly(inner, [PAL["gold"], PAL["white2"]][k % 2], 5, lab=6 + k)
        trace([pol(r, a) for r in np.linspace(296, 404, 8)], 2)
        # the infill between this petal and the next
        a2 = a + math.pi / 6; am = (a + a2) / 2
        tri = [pol(430, a + half * .55), pol(430, a2 - half * .55), pol(300, am + .001)]
        poly(tri, [PAL["green"], PAL["murrey"], PAL["indigo2"]][k % 3], 6, lab=6 + k)
    # inner gold ring and the eye
    disc((cx0, cy0), 262, PAL["gold"], 9, lab=18)
    for k in range(32):
        a = k * 2 * math.pi / 32; disc(pol(248, a), 6.0, PAL["white2"], 3, lab=18)
    disc((cx0, cy0), EYE_R, (20, 14, 24), 12, lab=18)                           # the eye: the photograph is laid here at run time
    # ---------------------------------------------------------------- the rest: arch tracery above and between lancets stays stone; frame lines
    # ---------------------------------------------------------------- texture of the glass (streaks, bubbles) and aged edges
    n1 = fbm(WH // 4, WW // 4, 5, ((2, 1.0), (6, .6), (14, .4)))
    st = cv2.resize(n1, (WW, WH), interpolation=cv2.INTER_CUBIC)
    # streaks: stretch noise along one angle
    sk = fbm(WH // 10, WW // 2, 9, ((3, 1.0), (9, .6))); sk = cv2.resize(sk, (WW, WH), interpolation=cv2.INTER_CUBIC)
    tex = (.90 + .22 * st) * (.94 + .12 * sk)
    seeds = np.zeros((WH, WW), np.float32); ys = rng.integers(0, WH, 1400); xs = rng.integers(0, WW, 1400)
    for y, x in zip(ys, xs): cv2.circle(seeds, (int(x), int(y)), int(rng.integers(1, 3)), 1.0, -1, cv2.LINE_AA)
    T = T * (tex[..., None] + .12 * seeds[..., None])
    Lf = L.astype(np.float32) / 255; dist = cv2.distanceTransform((L < 60).astype(np.uint8), cv2.DIST_L2, 3)
    T *= (1 - .38 * np.exp(-dist / 5.0))[..., None]
    T = T * (glass[..., None] > 127)
    gm = glass > 127
    # ---------------------------------------------------------------- the wall: warm grey ashlar, courses and staggered joints, mortar
    stone = np.zeros((WH, WW, 3), np.float32); course = 150; yy = 0; r = 0
    base_c = np.array([0.40, 0.36, 0.34], np.float32)
    while yy < WH:
        x = -rng.integers(0, 300);
        while x < WW:
            bw = int(rng.integers(230, 390)); tone = rng.uniform(.80, 1.12); tint = rng.uniform(-.04, .04)
            cv2.rectangle(stone, (x, yy), (x + bw, yy + course), tuple(float(v) for v in (base_c * tone + np.array([tint, 0, -tint], np.float32))), -1)
            x += bw
        yy += course; r += 1
    sn = cv2.resize(fbm(WH // 6, WW // 6, 21, ((3, 1.0), (9, .6), (24, .4))), (WW, WH), interpolation=cv2.INTER_CUBIC)
    stone *= (.82 + .36 * sn)[..., None]
    # mortar: darker lines where the block rectangles meet
    edge = cv2.Canny(np.clip(stone[..., 0] * 255, 0, 255).astype(np.uint8), 8, 20); edge = cv2.dilate(edge, np.ones((3, 3), np.uint8)); stone[edge > 0] *= .58
    stone = cv2.GaussianBlur(stone, (0, 0), 1.1)
    # the splayed reveal: a lighter band round every opening, fading into the wall
    op = (glass > 127).astype(np.uint8); reveal = cv2.GaussianBlur(cv2.dilate(op, np.ones((2 * 46 + 1, 2 * 46 + 1), np.uint8)).astype(np.float32), (0, 0), 26)
    stone *= (1 + .35 * np.clip(reveal - .15, 0, 1))[..., None]
    # ---------------------------------------------------------------- the floor: large irregular flagstones (never the wall's running bond), 0.35 px per design px
    FS = .35; fw, fh = int(6000 * FS), int(2600 * FS)
    seeds_xy = [];
    for gy in range(-1, 8):
        for gx in range(-1, 12):
            seeds_xy.append((gx * 190 + rng.uniform(-60, 60) + (95 if gy % 2 else 0), gy * 120 + rng.uniform(-30, 30)))
    sx = np.array(seeds_xy, np.float32); H0 = np.arange(fh, dtype=np.float32)[:, None]; X0 = np.arange(fw, dtype=np.float32)[None, :]
    best = np.full((fh, fw), 1e9, np.float32); second = np.full((fh, fw), 1e9, np.float32); idx = np.zeros((fh, fw), np.int32)
    for k, (px, py) in enumerate(sx):
        d = np.sqrt((X0 - px) ** 2 + ((H0 - py) * 1.45) ** 2)
        m1 = d < best; second = np.where(m1, best, np.minimum(second, d)); idx = np.where(m1, k, idx); best = np.where(m1, d, best)
    gap = np.clip((second - best) / 5.0, 0, 1)
    tone = (rng.uniform(.75, 1.1, len(sx)))[idx]; tint = rng.uniform(-.03, .03, len(sx))[idx]
    fl = np.stack([.205 * tone - tint, .185 * tone, .182 * tone + tint], -1).astype(np.float32)
    fn = cv2.resize(fbm(fh // 4, fw // 4, 31, ((3, 1.0), (10, .6))), (fw, fh), interpolation=cv2.INTER_CUBIC)
    floor = fl * (.85 + .3 * fn[..., None]) * (.30 + .70 * gap[..., None]) * (1 - .0 * gap[..., None])
    np.save(f"{out}/T.npy", np.clip(T, 0, 255).astype(np.uint8)); np.save(f"{out}/L.npy", L); np.save(f"{out}/G.npy", G); np.save(f"{out}/LAB.npy", LAB); np.save(f"{out}/GLASS.npy", glass)
    np.save(f"{out}/STONE.npy", np.clip(stone[..., ::-1] * 255, 0, 255).astype(np.uint8)); np.save(f"{out}/FLOOR.npy", np.clip(floor[..., ::-1] * 255, 0, 255).astype(np.uint8))
    json.dump(dict(WW=WW, WH=WH, ROSE_C=ROSE_C, ROSE_R=ROSE_R, EYE_R=EYE_R, LX=LX, LW=LW, MED_Y=MED_Y, MED_R=MED_R, PANE=PANE, SPRING=SPRING, APEX=APEX, LBOT=LBOT, FS=FS, FLOOR_W=6000, FLOOR_H=2600), open(f"{out}/meta.json", "w"))
    print("baked", out)

# ------------------------------------------------------------------------------------------------ icons (pieces of glass + lead, grisaille for fine lines)
def mic(poly, disc, trace, cx, cy):
    disc((cx, cy - 46), 38, PAL["gold"], 6, lab=0); disc((cx, cy - 46), 30, PAL["white2"], 4)
    for k in range(-2, 3): trace([(cx + k * 11, cy - 74), (cx + k * 11, cy - 18)], 2); trace([(cx - 28, cy - 46 + k * 11), (cx + 28, cy - 46 + k * 11)], 2)
    poly([(cx - 24, cy - 10), (cx + 24, cy - 10), (cx + 20, cy + 4), (cx - 20, cy + 4)], PAL["murrey"], 5)
    poly([(cx - 16, cy + 4), (cx + 16, cy + 4), (cx + 11, cy + 74), (cx - 11, cy + 74)], PAL["indigo2"], 5)
    poly([(cx - 11, cy + 74), (cx + 11, cy + 74), (cx + 8, cy + 82), (cx - 8, cy + 82)], PAL["gold"], 4)
def book(poly, disc, trace, cx, cy):
    poly([(cx, cy - 36), (cx - 78, cy - 52), (cx - 78, cy + 38), (cx, cy + 56)], PAL["white2"], 6)
    poly([(cx, cy - 36), (cx + 78, cy - 52), (cx + 78, cy + 38), (cx, cy + 56)], PAL["white"], 6)
    poly([(cx - 4, cy - 36), (cx + 4, cy - 36), (cx + 4, cy + 56), (cx - 4, cy + 56)], PAL["gold"], 3)
    for k in range(4):
        y = cy - 22 + k * 19; trace([(cx - 66, y - 8 + k * 0), (cx - 14, y + 3)], 2); trace([(cx + 14, y + 3), (cx + 66, y - 8)], 2)
    poly([(cx - 78, cy + 38), (cx - 84, cy + 46), (cx - 4, cy + 66), (cx, cy + 56)], PAL["ruby"], 5); poly([(cx + 78, cy + 38), (cx + 84, cy + 46), (cx + 4, cy + 66), (cx, cy + 56)], PAL["ruby2"], 5)
def tv(poly, disc, trace, cx, cy):
    poly([(cx - 74, cy - 46), (cx + 74, cy - 46), (cx + 74, cy + 50), (cx - 74, cy + 50)], PAL["murrey"], 7)
    poly([(cx - 60, cy - 34), (cx + 46, cy - 34), (cx + 46, cy + 38), (cx - 60, cy + 38)], PAL["sky"], 6)
    poly([(cx - 60, cy - 34), (cx - 20, cy - 34), (cx - 60, cy + 6)], PAL["white2"], 4)
    for k in range(3): disc((cx + 60, cy - 18 + k * 22), 6, PAL["gold"], 3)
    poly([(cx - 6, cy - 46), (cx - 44, cy - 84), (cx - 40, cy - 88), (cx, cy - 50)], PAL["gold"], 4); poly([(cx + 6, cy - 46), (cx + 44, cy - 84), (cx + 40, cy - 88), (cx, cy - 50)], PAL["gold"], 4)
    poly([(cx - 50, cy + 50), (cx - 40, cy + 66), (cx - 30, cy + 66), (cx - 34, cy + 50)], PAL["indigo2"], 4); poly([(cx + 50, cy + 50), (cx + 40, cy + 66), (cx + 30, cy + 66), (cx + 34, cy + 50)], PAL["indigo2"], 4)
def talk(poly, disc, trace, cx, cy):
    poly([(cx - 78, cy - 54), (cx + 28, cy - 54), (cx + 28, cy + 14), (cx - 38, cy + 14), (cx - 64, cy + 40), (cx - 58, cy + 14), (cx - 78, cy + 14)], PAL["gold"], 6)
    poly([(cx - 20, cy - 20), (cx + 78, cy - 20), (cx + 78, cy + 50), (cx + 60, cy + 50), (cx + 66, cy + 74), (cx + 36, cy + 50), (cx - 20, cy + 50)], PAL["white2"], 6)
    for k in range(3): disc((cx - 56 + k * 22, cy - 20), 5, PAL["ruby"], 3); disc((cx + 8 + k * 22, cy + 15), 5, PAL["indigo2"], 3)

if __name__ == "__main__": main(sys.argv[1])
