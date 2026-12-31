"""Cuts each pane of the window from a supplied photograph, the way a glazier would: the figure is divided into pieces that follow its own edges,
the face is one piece, and the painted detail ("grisaille") is the photograph's own light and shade.  Nothing is generated.
  python3 -I glass_prep.py <media_dir> [panes.json]        media_dir holds p/ from prep.py; writes media_dir/g/<pane>.json and <pane>.png"""
import json, os, sys
import cv2, numpy as np

media = sys.argv[1]; spec = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "panes.json")
META = json.load(open(f"{media}/p/meta.json")); os.makedirs(f"{media}/g", exist_ok=True)
SEG_W, PAINT_W, SPACING = 640, 1000, 80

def crop_rect(m, aspect, zoom, fx=None, top=None):
    """the part of the photograph a pane shows: from just above the hair down through `zoom` of the figure, centred on the face"""
    bx, by, bw, bh = m["box"]; f = m["face"] or [bx + bw * .35, by, bw * .3, bh * .15]
    ch = bh * zoom * 1.08; cw = ch * aspect
    cx = fx * m["w"] if fx is not None else (f[0] + f[2] / 2) * .65 + (bx + bw / 2) * .35
    y0 = top * m["h"] if top is not None else max(by - ch * .07, -ch * .07)
    if zoom >= .99 and by + bh >= m["h"] - 4: y0 = m["h"] - ch          # the figure runs off the bottom of the photograph: stand the pane on that edge
    return [cx - cw / 2, y0, cw, ch]

def warp(img, r, W, H, interp=cv2.INTER_AREA, border=0):
    x, y, w, h = r; k = W / w
    M = np.float32([[k, 0, -x * k], [0, k, -y * k]])
    if k < .7:   # area-average first, then place
        small = cv2.resize(img, None, fx=k * 1.4, fy=k * 1.4, interpolation=cv2.INTER_AREA)
        M = np.float32([[1 / 1.4, 0, -x * k], [0, 1 / 1.4, -y * k]])
        return cv2.warpAffine(small, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=border)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=border)

def luma(a): return a[..., 0] * .114 + a[..., 1] * .587 + a[..., 2] * .299

def enrich(bgr, sat, gain=1.0):
    hsv = cv2.cvtColor(np.clip(bgr, 0, 255).astype(np.uint8).reshape(1, 1, 3), cv2.COLOR_BGR2HSV).astype(np.float32)[0, 0]
    hsv[1] = min(255, hsv[1] * sat); hsv[2] = min(255, max(hsv[2] * gain, 58 + hsv[2] * .62))     # glass lets light through: no piece is black
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8).reshape(1, 1, 3), cv2.COLOR_HSV2BGR)[0, 0].astype(np.float32)

def slic(lab, mask, S, m=11.0, iters=6):
    """compact superpixels inside `mask`: pieces a glass cutter could actually cut (rounded, following colour edges)"""
    H, W = mask.shape
    cs = []
    for row, y in enumerate(np.arange(S * .5, H, S * .87)):
        for x in np.arange(S * (.25 if row % 2 else .75), W, S):
            if mask[int(y), int(x)]: cs.append([x, y, *lab[int(y), int(x)]])
    cs = np.array(cs, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # bend the ruler: glaziers cut long flowing shapes that hang like the cloth, not a honeycomb
    rng = np.random.default_rng(int(mask.sum()) % 99991)
    def noise(cell):
        g = rng.random((H // cell + 3, W // cell + 3)).astype(np.float32) - .5
        return cv2.resize(g, ((W // cell + 3) * cell, (H // cell + 3) * cell), interpolation=cv2.INTER_CUBIC)[cell:cell + H, cell:cell + W]
    wx = xx + noise(int(S * 1.5)) * S * 1.5 + noise(int(S * .7)) * S * .35
    wy = yy + noise(int(S * 1.5)) * S * 1.5 + noise(int(S * .7)) * S * .35
    ix, iy = cs[:, 0].astype(int), cs[:, 1].astype(int); cs[:, 0], cs[:, 1] = wx[iy, ix], wy[iy, ix]
    for _ in range(iters):
        best = np.full((H, W), 1e18, np.float32); out = np.zeros((H, W), np.int32)
        for i, (cx, cy, l, a, b) in enumerate(cs):
            x0, x1 = max(0, int(cx - 2.2 * S)), min(W, int(cx + 2.2 * S) + 1); y0, y1 = max(0, int(cy - 2.6 * S)), min(H, int(cy + 2.6 * S) + 1)
            if x1 <= x0 or y1 <= y0: continue
            d = ((lab[y0:y1, x0:x1] - np.array([l, a, b], np.float32)) ** 2 * np.array([.35, 1, 1], np.float32)).sum(-1) / (m * m) + ((wx[y0:y1, x0:x1] - cx) ** 2 * 1.5 + (wy[y0:y1, x0:x1] - cy) ** 2 * .7) / (S * S) * 1.3
            better = d < best[y0:y1, x0:x1]; best[y0:y1, x0:x1][better] = d[better]; out[y0:y1, x0:x1][better] = i + 1
        out[~mask] = 0
        for i in range(len(cs)):
            ys, xs = np.nonzero(out == i + 1)
            if len(xs): cs[i] = [wx[ys, xs].mean(), wy[ys, xs].mean(), *lab[ys, xs].mean(0)]
    return out

def smooth_labels(lab, W, H, sigma):
    """upscale a label map and round every boundary off: each pixel takes the label whose blurred mask is strongest there"""
    best = np.zeros((H, W), np.float32); out = np.zeros((H, W), np.int32); big = cv2.resize(lab.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    pad = int(sigma * 3) + 1
    for L in np.unique(big):
        ys, xs = np.nonzero(big == L)
        x0, x1, y0, y1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1), max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
        m = cv2.GaussianBlur((big[y0:y1, x0:x1] == L).astype(np.float32), (0, 0), sigma)
        better = m > best[y0:y1, x0:x1]; best[y0:y1, x0:x1][better] = m[better]; out[y0:y1, x0:x1][better] = L
    return out

def build(p):
    m = META[p["photo"]]; aspect = p["aspect"]
    r = [0, 0, m["w"], m["h"]] if p.get("fit") == "contain" else crop_rect(m, aspect, p.get("zoom", 1.0), p.get("fx"), p.get("top"))
    if p.get("fit") == "contain": aspect = m["w"] / m["h"]
    im = cv2.imread(f"{media}/p/{p['photo']}.jpg"); a = cv2.imread(f"{media}/p/{p['photo']}_a.png", 0)
    SW, SH = SEG_W, int(round(SEG_W / aspect)); PW, PH = PAINT_W, int(round(PAINT_W / aspect))
    big = warp(im, r, PW, PH); alpha = warp(a, r, PW, PH)
    out = {"photo": p["photo"], "crop": r, "aspect": aspect, "pieces": [], "face": None, "fit": p.get("fit")}
    if m["face"]:
        fx, fy, fw, fh = m["face"]; out["face"] = [(fx - r[0]) / r[2], (fy - r[1]) / r[3], fw / r[2], fh / r[3]]
    if p.get("plain"):                      # the photograph as supplied, only framed
        valid = warp(np.full(a.shape, 255, np.uint8), r, PW, PH, border=0)
        cv2.imwrite(f"{media}/g/{p['id']}.png", np.dstack([big, valid]))
        json.dump(out, open(f"{media}/g/{p['id']}.json", "w")); return out
    sim = cv2.resize(big, (SW, SH), interpolation=cv2.INTER_AREA); sa = cv2.resize(alpha, (SW, SH), interpolation=cv2.INTER_AREA)
    flat = cv2.bilateralFilter(cv2.bilateralFilter(sim, 11, 50, 11), 11, 40, 11)
    fg = sa > 128
    lab3 = cv2.cvtColor(flat, cv2.COLOR_BGR2LAB).astype(np.float32)
    face_mask = np.zeros((SH, SW), bool); faces = None
    if m["face"]:
        k = SW / r[2]; fx, fy, fw, fh = m["face"]
        cx, cy = (fx + fw / 2 - r[0]) * k, (fy + fh * .50 - r[1]) * k; ax, ay = fw * k * .54, fh * k * .55
        el = np.zeros((SH, SW), np.uint8); cv2.ellipse(el, (int(cx), int(cy)), (int(ax), int(ay)), 0, 0, 360, 1, -1)
        face_mask = (el > 0) & fg; faces = (cx, cy, ax, ay)
    S = p.get("spacing", SPACING)
    labels = slic(lab3, fg & ~face_mask, S)
    labels[face_mask] = int(labels.max()) + 1
    face_label = int(labels.max()) if faces else -1
    # drop splinters: a piece too small to cut joins its neighbour
    for L in range(1, int(labels.max()) + 1):
        ys, xs = np.nonzero(labels == L)
        if 0 < len(xs) < S * S * .16: labels[ys, xs] = 0
    for _ in range(int(S)):
        hole = (labels == 0) & fg
        if not hole.any(): break
        d = cv2.dilate(labels.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
        labels = np.where(hole, d, labels)
    big_lab = smooth_labels(np.where(fg, labels, 0), PW, PH, 6.0)
    fga = alpha > 128
    # colour and painted detail
    soft = cv2.bilateralFilter(big, 9, 35, 7).astype(np.float32); Lsoft = luma(soft); Lbig = luma(big.astype(np.float32))
    soft_lab = cv2.cvtColor(np.clip(soft, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    skin = None
    if face_label > 0 and (big_lab == face_label).any():
        skin = np.median(soft_lab[big_lab == face_label], axis=0)
    paint = soft.copy()
    rng = np.random.default_rng(sum(p["id"].encode()))
    k2 = PW / SW
    for L in np.unique(big_lab):
        if L == 0: continue
        ys, xs = np.nonzero(big_lab == L)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        mask = (big_lab[y0:y1, x0:x1] == L)
        pix = soft[y0:y1, x0:x1][mask]
        med = np.median(pix, axis=0)
        cx, cy = float(xs.mean()), float(ys.mean())
        natural = L == face_label
        if skin is not None and not natural:
            dE = np.linalg.norm((np.median(soft_lab[y0:y1, x0:x1][mask], axis=0) - skin) * np.array([.45, 1, 1]))
            natural = dE < 13 and abs(cy - faces[1] * k2) < faces[3] * k2 * 5.5
        v = 1.0 + float(rng.uniform(-.09, .11))          # each sheet of glass has its own thickness
        if natural:
            vals = pix if L == face_label else pix * (1.0 + (v - 1) * .3)
        else:
            base = enrich(med, p.get("sat", 1.24), 1.06 * v)
            ratio = np.clip((Lsoft[y0:y1, x0:x1][mask] + 18) / (float(luma(med)) + 18), .55, 1.4)[:, None] ** .85
            vals = base * ratio
        sub = paint[y0:y1, x0:x1]; sub[mask] = vals
        # the painter's matting: darker toward the lead
        if L != face_label:
            mm = np.pad(mask.astype(np.uint8), 2)
            dist = cv2.distanceTransform(mm, cv2.DIST_L2, 3)[2:-2, 2:-2]
            edge = 1.0 - .24 * np.clip(1.0 - dist / 26.0, 0, 1) ** 1.6
            sub[mask] *= edge[mask][:, None]
        poly_m = cv2.dilate(np.pad(mask.astype(np.uint8), 4), np.ones((5, 5), np.uint8))
        cs, _ = cv2.findContours(poly_m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cs: continue
        c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 3.0, True)[:, 0]
        out["pieces"].append({"p": [[round(float(x - 4 + x0) / PW, 4), round(float(y - 4 + y0) / PH, 4)] for x, y in c], "cx": round(cx / PW, 4), "cy": round(cy / PH, 4)})
    # trace lines: the dark strokes a glass painter adds (difference of Gaussians of the photograph)
    g1 = cv2.GaussianBlur(Lbig, (0, 0), 1.3); g2 = cv2.GaussianBlur(Lbig, (0, 0), 2.2)
    line = np.clip((g2 - g1 - 2.0) / 8.0, 0, 1)[..., None]
    paint = paint * (1 - line * .5) + np.array([14, 22, 40], np.float32) * line * .5
    cv2.imwrite(f"{media}/g/{p['id']}.png", np.dstack([np.clip(paint, 0, 255), alpha.astype(np.float32)]).astype(np.uint8))
    # the lead: one clean network along every boundary, heavier round the figure (drawn at twice the size for smooth edges)
    lab2x = smooth_labels(np.where(fg, labels, 0), PW * 2, PH * 2, 11.0)
    b = np.zeros(lab2x.shape, np.uint8)
    b[:-1][lab2x[:-1] != lab2x[1:]] = 1; b[:, :-1][lab2x[:, :-1] != lab2x[:, 1:]] = 1
    silb = np.zeros_like(b); f2 = (lab2x > 0).astype(np.uint8)
    silb[:-1][f2[:-1] != f2[1:]] = 1; silb[:, :-1][f2[:, :-1] != f2[:, 1:]] = 1
    lead = cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) | cv2.dilate(silb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
    lead = cv2.resize(lead * 255, (PW, PH), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"{media}/g/{p['id']}_lead.png", lead)
    json.dump(out, open(f"{media}/g/{p['id']}.json", "w"))
    return out

panes = json.load(open(spec))
for p in panes:
    o = build(p); print(p["id"], p["photo"], len(o["pieces"]), "pieces", [round(v) for v in o["crop"]])
