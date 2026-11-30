"""holiday_art.py: a pine garland, hanging baubles and pine boughs with fairy lights, drawn in code (PIL, 2x supersampled) so the trailer and its thumbnail match the episode thumbnail's dressing.
No pictures are used or generated: every needle is a stroked line.   RGBA uint8 (H, W, 4)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
NEEDLES = [(24, 60, 40), (30, 74, 48), (38, 88, 56), (48, 104, 64), (60, 120, 74)]
def _bezier(p0, p1, p2, n):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)
def bough(draw, pts, thick, rng, S, out_sign=1, density=13):
    """pine needles along a path: a dark core strand, then three layers of needle fans (dark under-layer first, lighter tips last)"""
    d = np.gradient(pts, axis=0); ang = np.arctan2(d[:, 1], d[:, 0])
    draw.line([(x * S, y * S) for x, y in pts], fill=(18, 44, 30, 255), width=int(thick * .42 * S))
    for layer in range(3):
        for i, (x, y) in enumerate(pts):
            for _ in range(density):
                a = ang[i] + rng.choice([-1, 1]) * rng.uniform(.30, 1.5); L = thick * rng.uniform(.65, 1.25) * (1 - .22 * layer)
                x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L; col = NEEDLES[min(4, layer + int(rng.integers(0, 3)))]
                draw.line([(x * S, y * S), (x2 * S, y2 * S)], fill=col + (255,), width=max(3, int(thick * .085 * S)))
def lights(draw, glow, pts, n, rng, S, r=5):
    cols = [(255, 214, 130), (255, 236, 190), (255, 176, 120), (255, 214, 130)]
    for i in rng.choice(len(pts), min(n, len(pts)), replace=False):
        x, y = pts[i] + rng.normal(0, 7, 2); c = cols[int(rng.integers(len(cols)))]
        glow.ellipse(((x - r * 4.2) * S, (y - r * 4.2) * S, (x + r * 4.2) * S, (y + r * 4.2) * S), fill=c + (170,))
        draw.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=c + (255,)); draw.ellipse(((x - r * .45) * S, (y - r * .5) * S, (x + r * .2) * S, (y + r * .1) * S), fill=(255, 255, 255, 230))
def bauble(draw, x, y, r, kind, S):
    """a hanging ornament: gold cap, sphere with a soft gradient and a window highlight"""
    base = {"gold": (236, 196, 96), "ruby": (186, 34, 56), "cream": (244, 232, 208)}[kind]; dark = tuple(int(c * .52) for c in base); cx, cy = x, y + r
    for k in range(24, 0, -1):
        f = k / 24; rr = r * f; ox, oy = -r * .28 * (1 - f), -r * .32 * (1 - f); col = tuple(int(dark[i] + (base[i] - dark[i]) * (1 - f) ** 0.8 + 60 * (1 - f) ** 3) for i in range(3))
        draw.ellipse(((cx + ox - rr) * S, (cy + oy - rr) * S, (cx + ox + rr) * S, (cy + oy + rr) * S), fill=tuple(min(255, c) for c in col) + (255,))
    draw.ellipse(((cx - r * .5) * S, (cy - r * .62) * S, (cx - r * .12) * S, (cy - r * .22) * S), fill=(255, 250, 240, 175)); draw.rectangle(((cx - r * .2) * S, (y - r * .18) * S, (cx + r * .2) * S, (y + r * .12) * S), fill=(214, 176, 96, 255))
def garland(W, H, k=1.0, seed=3, x0=None, x1=None, y0=0, sag=70, baubles=((.40, "gold", 30, 78), (.68, "ruby", 27, 104)), thick=46):
    """a swag across the top between x0 and x1 (default: the whole width), baubles at fractions along it: (t, kind, radius, string length)"""
    S = 2; rng = np.random.default_rng(seed); x0 = -30 if x0 is None else x0; x1 = W + 30 if x1 is None else x1
    L = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L); G = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); g = ImageDraw.Draw(G)
    pts = _bezier((x0, y0 + 6 * k), ((x0 + x1) / 2, y0 + sag * 2 * k), (x1, y0 + 6 * k), int((x1 - x0) / 4)); th = thick * k
    bough(d, pts, th, rng, S, density=7); lights(d, g, pts, max(10, int((x1 - x0) / 70)), rng, S)
    for t, kind, r, ln in baubles:
        i = int(t * (len(pts) - 1)); x, y = pts[i]; d.line([(x * S, y * S), (x * S, (y + ln * k) * S)], fill=(214, 176, 96, 255), width=int(2 * S)); bauble(d, x, y + ln * k, r * k, kind, S)
    G = G.filter(ImageFilter.GaussianBlur(10 * S)); sh = L.split()[3].filter(ImageFilter.GaussianBlur(7 * S)).point(lambda v: int(v * .55)); out = Image.new("RGBA", L.size, (0, 0, 0, 0)); out.paste((8, 2, 10, 255), (0, int(9 * S * k)), sh)
    out = Image.alpha_composite(out, G); out = Image.alpha_composite(out, L); return np.asarray(out.resize((W, H), Image.LANCZOS))
def side_boughs(W, H, k=1.0, seed=11, x=None, y0=None, y1=None, reach=170):
    """pine boughs entering from the right edge with fairy lights (the edge of the tree in the episode thumbnail)"""
    S = 2; rng = np.random.default_rng(seed); x = W + 20 if x is None else x; y0 = int(H * .14) if y0 is None else y0; y1 = int(H * .96) if y1 is None else y1
    L = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L); G = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); g = ImageDraw.Draw(G); allp = []
    n = 6
    for i in range(n):
        yy = y0 + (y1 - y0) * i / (n - 1) + rng.normal(0, 14); rr = reach * k * rng.uniform(.8, 1.15); pts = _bezier((x, yy), (x - rr * .6, yy + rng.uniform(-30, 40) * k), (x - rr, yy + rng.uniform(10, 60) * k), 40)
        bough(d, pts, 40 * k, rng, S, density=6); allp.append(pts)
    allp = np.vstack(allp); lights(d, g, allp, 14, rng, S, r=4.6)
    G = G.filter(ImageFilter.GaussianBlur(9 * S)); sh = L.split()[3].filter(ImageFilter.GaussianBlur(6 * S)).point(lambda v: int(v * .5)); out = Image.new("RGBA", L.size, (0, 0, 0, 0)); out.paste((8, 2, 10, 255), (int(-6 * S), int(6 * S)), sh)
    out = Image.alpha_composite(out, G); out = Image.alpha_composite(out, L); return np.asarray(out.resize((W, H), Image.LANCZOS))
if __name__ == "__main__":
    import cv2
    W, H = 1280, 720; bg = np.zeros((H, W, 3), np.uint8); bg[:] = (66, 14, 60)
    for name, a in (("garland", garland(W, H, .75, x0=250, x1=920, sag=95)), ("side", side_boughs(W, H, .75))):
        al = a[..., 3:4] / 255.; bg = (a[..., :3] * al + bg * (1 - al)).astype(np.uint8)
    cv2.imwrite("/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad/ep4/art_test.jpg", bg[..., ::-1])
