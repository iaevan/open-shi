"""Finish the ICONIC brand assets.   usage: python3 finish_assets.py <png_dir> <out_dir>
 1. gradient overlays are drawn here in numpy (exact, no dithering) and saved as EXACT palette PNGs (lossless, ~2 KB)
 2. cards/banner: Chromium layer (type + logos) composited over an exact plum radial gradient -> progressive JPEG
 3. flat-colour logos: 160-colour palette PNG with transparency (mean edge error < 1/255)"""
import base64, glob, os, struct, sys, zlib
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
INK, INK2, GOLD = (20, 10, 22), (37, 16, 40), (214, 176, 96)

def save_exact(rgba, path):
    flat = rgba.reshape(-1, 4); uniq, inv = np.unique(flat, axis=0, return_inverse=True); assert len(uniq) <= 256, len(uniq)
    p = Image.fromarray(inv.reshape(rgba.shape[:2]).astype(np.uint8), "P"); p.putpalette(uniq[:, :3].astype(np.uint8).flatten().tolist())
    p.save(path, optimize=True, transparency=bytes(uniq[:, 3].astype(np.uint8).tolist()))
    assert np.array_equal(np.array(Image.open(path).convert("RGBA")), rgba); return harden_png(path)

def worst_run(t, periods=range(1, 65)):
    """longest stretch of a base64 string that repeats itself with a period p <= 64 (a unit copied back to back); vectorised"""
    arr = np.frombuffer(t.encode(), np.uint8); best = 0
    for p in periods:
        if p >= len(arr): break
        eq = np.concatenate([[0], (arr[p:] == arr[:-p]).astype(np.int8), [0]]); d = np.diff(eq)
        starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        if len(starts): best = max(best, int((ends - starts).max()))
    return best

def _chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
def ambiguity(t, k=8):
    """share of positions (%) whose preceding k chars already occurred earlier followed by a different char: these are the places a
    hand-copied base64 string drifts. Logos sit at ~0.1 %, a plain palette gradient PNG at 4-7 %."""
    seen = {}; c = 0
    for i in range(k, len(t)):
        key = t[i - k:i]; s = seen.get(key)
        if s is not None and s != t[i]: c += 1
        seen[key] = t[i]
    return 100 * c / max(len(t), 1)
def _filtered(idx, fts):
    h, w = idx.shape; f = idx.astype(np.int16); out = np.empty((h, w + 1), np.uint8)
    for y in range(h):
        ft = int(fts[y]); out[y, 0] = ft
        if ft == 0: out[y, 1:] = idx[y]
        elif ft == 1: out[y, 1:] = np.concatenate([idx[y, :1], ((f[y, 1:] - f[y, :-1]) & 255).astype(np.uint8)])
        else: out[y, 1:] = idx[y] if y == 0 else ((f[y] - f[y - 1]) & 255).astype(np.uint8)
    return out.tobytes()
def _png(idx, pal, al, fts, level, strat):
    h, w = idx.shape; c = zlib.compressobj(level, zlib.DEFLATED, 15, 9, strat); z = c.compress(_filtered(idx, fts)) + c.flush()
    keep = int(np.max(np.nonzero(al < 255)[0])) + 1 if (al < 255).any() else 0
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0)) + _chunk(b"PLTE", pal.astype(np.uint8).tobytes())
            + (_chunk(b"tRNS", bytes(al[:keep].tolist())) if keep else b"") + _chunk(b"IDAT", z) + _chunk(b"IEND", b""))

def harden_png(path, tol=3):
    """Re-write a palette PNG so its base64 has no long repeated runs (they make hand-copying/uploading error-prone):
    unused palette entries dropped, palette sorted by alpha (opaque last, tRNS truncated), +-1 jitter on the RGB of partly-transparent
    entries that share a colour, and the filter/zlib settings searched for the least repetitive stream.
    Visually lossless (<= tol/255 on pixels that are already semi-transparent)."""
    im = Image.open(path); assert im.mode == "P"; ref = np.array(im.convert("RGBA")); px = np.array(im)
    pal = np.array(im.getpalette(), np.int16).reshape(-1, 3); al = np.full(len(pal), 255, np.uint8); t = np.frombuffer(im.info["transparency"], np.uint8); al[:len(t)] = t
    used = np.unique(px); pal, al = pal[used], al[used]; order = np.argsort(al, kind="stable")
    remap = np.zeros(256, np.uint8); remap[used[order]] = np.arange(len(used)); pal, al = pal[order].copy(), al[order]
    rng = np.random.default_rng(7); seen = {}
    for i in range(len(pal)): seen.setdefault(tuple(pal[i]), []).append(i)
    for idx in seen.values():
        if len(idx) > 1:
            for i in idx:
                if 0 < al[i] < 255: pal[i] = np.clip(pal[i] + rng.integers(-tol, tol + 1, 3), 0, 255)
    idx_img = remap[px]; h = idx_img.shape[0]; cands = []
    modes = [np.full(h, m) for m in (0, 1, 2)] + [np.random.default_rng(sd).integers(0, 3, h) for sd in range(6)]
    for fts in modes:
        for level in (9, 6):
            for strat in (zlib.Z_DEFAULT_STRATEGY, zlib.Z_FILTERED):
                d = _png(idx_img, pal, al, fts, level, strat); cands.append((ambiguity(base64.b64encode(d).decode()), len(d), d))
    def risk(c): t = base64.b64encode(c[2]).decode(); return (max(worst_run(t), 24), c[0] if c[0] > 0.5 else 0, c[1])   # run <= 24 chars and ambiguity <= 0.5 % count as clean: then smallest wins
    small = min(c[1] for c in cands); ok = [c for c in cands if c[1] <= max(1.6 * small, small + 1500)]; best = min(ok, key=risk)
    best = ((), best[2], best[0])
    open(path, "wb").write(best[1]); new = np.array(Image.open(path).convert("RGBA")).astype(int); vis = ref[..., 3] > 0
    assert np.abs(new[..., 3] - ref[..., 3]).max() == 0 and np.abs(new[..., :3] - ref[..., :3])[vis].max() <= tol, "harden_png drift"
    if best[2] > 1.5: print(f"  note: {os.path.basename(path)} base64 copy-ambiguity {best[2]:.1f} %")
    return len(best[1])

def save_jpeg(img, path, q=68):
    """Progressive q68 4:2:0 JPEG. PIL's q68 chroma table is 63 in 52 entries (a long repeated base64 run); vary those entries
    (finer quantisation, so never worse) and keep the seed that gives the least repetitive file."""
    import io
    t = Image.open(io.BytesIO(_probe(img, q))).quantization; luma, chroma = list(t[0]), list(t[1]); best = None
    for seed in range(12):
        rng = np.random.default_rng(seed); c2 = [int(v) if v < 63 else int(rng.integers(50, 64)) for v in chroma]
        b = io.BytesIO(); img.convert("RGB").save(b, "JPEG", qtables=[luma, c2], optimize=True, progressive=True, subsampling=2); r = worst_run(base64.b64encode(b.getvalue()).decode())
        if best is None or r < best[0]: best = (r, b.getvalue())
        if r <= 40: break
    open(path, "wb").write(best[1])
    if best[0] > 40: print(f"  note: {os.path.basename(path)} still has a {best[0]}-char repeated base64 run")
    return len(best[1])
def _probe(img, q):
    import io; b = io.BytesIO(); img.convert("RGB").save(b, "JPEG", quality=q, optimize=True, progressive=True, subsampling=2); return b.getvalue()

def piece(xs, ys):  # piecewise-linear
    return lambda t: np.interp(t, xs, ys)
def layer(w, h):  return np.zeros((h, w, 4), np.uint8)
def paint(a, y0, y1, x0, x1, color, alpha_rows=None, alpha=None):
    a[y0:y1, x0:x1, :3] = color
    a[y0:y1, x0:x1, 3] = (alpha if alpha is not None else alpha_rows[:, None]).astype(np.uint8) if alpha is not None else np.repeat(np.round(alpha_rows[:, None] * 255).astype(np.uint8), x1 - x0, 1)

def bottom_scrim(a, h_total, height):
    t = np.linspace(0, 1, height); al = piece([0, .52, 1], [0, .34, .86])(t)
    a[h_total - height:h_total, :, :3] = INK; a[h_total - height:h_total, :, 3] = np.repeat(np.round(al[:, None] * 255).astype(np.uint8), a.shape[1], 1)
def gold_bar(a, x, y, w, h): a[y:y + h, x:x + w] = GOLD + (255,)

sizes = {}
a = layer(1920, 1080); bottom_scrim(a, 1080, 400); gold_bar(a, 118, 1080 - 111 - 106, 5, 106); sizes["lower-third_plate.png"] = save_exact(a, f"{out}/lower-third_plate.png")
a = layer(1280, 720); x = np.linspace(0, 1, 1280); al = piece([0, .22, .68, 1], [.96, .94, 0, 0])(x)
a[:, :, :3] = INK2; a[:, :, 3] = np.repeat(np.round(al[None, :] * 255).astype(np.uint8), 720, 0); sizes["thumbnail-overlay_A_left-wash.png"] = save_exact(a, f"{out}/thumbnail-overlay_A_left-wash.png")
a = layer(1280, 720); bottom_scrim(a, 720, 300)
t = np.linspace(0, 1, 200); top = piece([0, .55, 1], [.84, .55, 0])(t)
a[:200, :, :3] = INK; a[:200, :, 3] = np.repeat(np.round(top[:, None] * 255).astype(np.uint8), 1280, 1); gold_bar(a, 60, 720 - 64 - 96, 5, 96)
sizes["thumbnail-overlay_B_top-bottom-scrims.png"] = save_exact(a, f"{out}/thumbnail-overlay_B_top-bottom-scrims.png")

def plum(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = np.sqrt(((x - .5 * w) / (.62 * w)) ** 2 + ((y - .46 * h) / (.78 * h)) ** 2)
    stops = np.array([[0x7b, 0x3b, 0x73], [0x5c, 0x28, 0x58], [0x2c, 0x12, 0x30]], np.float32)
    c = np.stack([np.interp(t, [0, .4, 1], stops[:, k]) for k in range(3)], -1); return Image.fromarray(np.clip(c + .5, 0, 255).astype(np.uint8))
for n in ("title-card", "end-card", "chapter-card_template", "youtube-banner_2560x1440"):
    top = Image.open(f"{src}/{n}.png").convert("RGBA"); bg = plum(*top.size).convert("RGBA"); bg.alpha_composite(top)
    sizes[n + ".jpg"] = save_jpeg(bg, f"{out}/{n}.jpg")
sizes["background_plum_1920x1080.jpg"] = save_jpeg(plum(1920, 1080), f"{out}/background_plum_1920x1080.jpg")
for f in sorted(glob.glob(src + "/*.png")):
    n = os.path.basename(f)
    if n in sizes or n.replace(".png", ".jpg") in sizes or n.startswith(("lower-third", "thumbnail-overlay", "title-card", "end-card", "chapter-card", "youtube-banner")): continue
    Image.open(f).convert("RGBA").quantize(colors=160, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f"{out}/{n}", optimize=True); sizes[n] = harden_png(f"{out}/{n}")
for n, s in sorted(sizes.items()): print(f"{n:56s} {s/1024:6.1f} KB")
print(f"total {sum(sizes.values())/1024:.0f} KB")
