"""Picture preparation for the lemo-opuscar cut of Episode Seven.  Every output is derived from a supplied photograph; nothing is generated.
  python3 -I prep.py <photos_dir> <models_dir> <out_dir>
photos_dir: the indexed stills written by ../tools/prep_photos7.py (H01.., D01.., K01).  models_dir: modnet.onnx (Xenova/modnet, Apache-2.0), yunet.onnx (opencv face detector, MIT).
For each still it writes  <id>.jpg (working copy), <id>_a.png (matte), <id>_cut.png (figure on transparency), <id>_tone.png and <id>_line.png (for the one-ink presses), <id>_skin.png (her own skin tone), and meta.json with the face box and the matte's bounding box."""
import json, os, sys
import cv2, numpy as np, onnxruntime as ort

photos, models, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
sess = ort.InferenceSession(f"{models}/modnet.onnx", providers=["CPUExecutionProvider"]); inp = sess.get_inputs()[0].name
meta = {}
LONG = 2400   # longest side of the working copies

def matte(im):
    h, w = im.shape[:2]; k = 1024 / max(h, w); W, H = int(w * k) // 32 * 32, int(h * k) // 32 * 32
    x = cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)
    x = ((x / 255 - .5) / .5).transpose(2, 0, 1)[None]
    a = sess.run(None, {inp: x})[0][0, 0]
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)

def face(im, a):
    k = 1200 / im.shape[0]; small = cv2.resize(im, None, fx=k, fy=k)
    d = cv2.FaceDetectorYN.create(f"{models}/yunet.onnx", "", (small.shape[1], small.shape[0]), .6)
    _, F = d.detect(small)
    F = sorted(F if F is not None else [], key=lambda r: -float(r[-1]))          # most certain first
    f = [[int(v / k) for v in r[:14]] for r in F]          # box, then eyes, nose and mouth corners
    f = [r for r in f if a[min(a.shape[0] - 1, max(0, r[1] + r[3] // 2)), min(a.shape[1] - 1, max(0, r[0] + r[2] // 2))] > .5]
    return f[0] if f else None

for fn in sorted(os.listdir(photos)):
    n, ext = os.path.splitext(fn)
    if ext.lower() != ".jpg": continue
    im = cv2.imread(f"{photos}/{fn}")
    k = LONG / max(im.shape[:2])
    if k < 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    a = matte(im); h, w = im.shape[:2]
    ys, xs = np.where(a > .5)
    box = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min()), int(ys.max() - ys.min())] if len(xs) else [0, 0, w, h]
    cv2.imwrite(f"{out}/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    a8 = (a * 255 + .5).astype(np.uint8)
    cv2.imwrite(f"{out}/{n}_a.png", a8)
    cv2.imwrite(f"{out}/{n}_cut.png", np.dstack([im, a8]))
    # a tone plate for the presses that print in one or a few inks: local contrast lifted so faces and folds hold
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    cl = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g)
    tone = cv2.addWeighted(g, .35, cl, .65, 0)
    tone = cv2.addWeighted(tone, 1.5, cv2.GaussianBlur(tone, (0, 0), 3), -.5, 0)
    cv2.imwrite(f"{out}/{n}_tone.png", np.dstack([tone, tone, tone, a8]))
    # the drawn lines of the picture (eyes, lips, the edge of a lapel): an extended difference of Gaussians, black on transparency
    gs = cv2.bilateralFilter(g, 7, 40, 5).astype(np.float32)
    s1 = cv2.GaussianBlur(gs, (0, 0), 2.0); s2 = cv2.GaussianBlur(gs, (0, 0), 3.4)
    ln = np.clip((s2 - s1 - 2.2) / 5.0, 0, 1) * (a > .5)
    cv2.imwrite(f"{out}/{n}_line.png", np.dstack([np.zeros((h, w, 3), np.uint8), (ln * 255).astype(np.uint8)]))
    # her own skin tone, for the presses that would otherwise print her on bare paper: a flat colour and where it goes
    found, skin_hex = face(im, a), None
    f = found[:4] if found else None
    if f is not None:
        fx, fy, fw, fh = f
        ex, ey, ex2, ey2, _, _, mx, my, mx2, my2 = found[4:14]
        lab = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 1.6), cv2.COLOR_BGR2LAB).astype(np.float32)
        ck = np.zeros((h, w), np.uint8)
        cv2.ellipse(ck, (fx + fw // 2, fy + int(fh * .58)), (int(fw * .34), int(fh * .24)), 0, 0, 360, 1, -1)
        ref = lab[(ck > 0) & (a > .6)]
        med = np.median(ref, axis=0)
        chroma = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128); mc = np.hypot(med[1] - 128, med[2] - 128)
        d = np.sqrt(((lab[..., 1] - med[1]) / 9) ** 2 + ((lab[..., 2] - med[2]) / 12) ** 2 + ((lab[..., 0] - med[0]) / 75) ** 2)
        sk = ((d < 1.35) & (a > .6)).astype(np.uint8)
        sk = cv2.morphologyEx(sk, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        holes, tree = cv2.findContours(sk, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)   # specular spots on a cheek or brow are skin too
        for i, c in enumerate(holes):
            if tree[0][i][3] >= 0 and cv2.contourArea(c) < fw * fh * .03: cv2.drawContours(sk, [c], -1, 1, -1)
        keep = np.zeros((h, w), np.uint8)                                          # teeth and the whites of the eyes stay paper
        for cx, cy in ((ex, ey), (ex2, ey2)): cv2.ellipse(keep, (cx, cy), (int(fw * .13), int(fh * .06)), 0, 0, 360, 1, -1)
        cv2.ellipse(keep, ((mx + mx2) // 2, (my + my2) // 2), (int(np.hypot(mx2 - mx, my2 - my) * .62), int(fh * .11)), float(np.degrees(np.arctan2(my2 - my, mx2 - mx))), 0, 360, 1, -1)
        white = (keep > 0) & (chroma < mc * .62) & (lab[..., 0] > med[0])
        sk[white] = 0
        wp = np.zeros((h, w, 4), np.uint8); wp[..., :3] = (216, 233, 242)           # paper, for presses that print a spot colour under the face
        wp[..., 3] = (np.clip(cv2.GaussianBlur(white.astype(np.float32), (0, 0), 1.2), 0, 1) * 255).astype(np.uint8)
        cv2.imwrite(f"{out}/{n}_white.png", wp)
        ov = np.zeros((h, w), np.uint8); cv2.ellipse(ov, (fx + fw // 2, fy + int(fh * .52)), (int(fw * .4), int(fh * .42)), 0, 0, 360, 1, -1)
        sk[(ov > 0) & (keep == 0) & (a > .6)] = 1                                  # inside the face, away from eyes and mouth, all of it is skin
        sk = cv2.GaussianBlur(sk.astype(np.float32), (0, 0), 2.2)
        lo, hi = np.percentile(ref[:, 0], [52, 80])
        col = np.median(im[(ck > 0) & (lab[..., 0] >= lo) & (lab[..., 0] <= hi)], axis=0).astype(np.uint8)
        rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = col; rgba[..., 3] = (np.clip(sk, 0, 1) * 255).astype(np.uint8)
        cv2.imwrite(f"{out}/{n}_skin.png", rgba)
        skin_hex = "#%02x%02x%02x" % (int(col[2]), int(col[1]), int(col[0]))
    cs, _ = cv2.findContours((a > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sil = [cv2.approxPolyDP(c, max(1.5, w / 900), True)[:, 0].tolist() for c in cs if cv2.contourArea(c) > w * h * .004]
    meta[n] = {"w": w, "h": h, "face": f, "box": box, "sil": sil, "skin": skin_hex}
    print(n, meta[n]["face"], box, len(sil))
json.dump(meta, open(f"{out}/meta.json", "w"))
