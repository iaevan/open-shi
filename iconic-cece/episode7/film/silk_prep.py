"""Colour separations for the screen prints: a photograph reduced to a few flat inks taken from its own colours, one mask per pull.
  python3 -I silk_prep.py <media_dir> [seps.json]
Writes media/s/<id>_<n>.png (mask of pull n, lightest ink first; each pull also lies under the darker ones, so a slipped register
never leaves a gap) and media/s/<id>.json {inks, w, h, face}."""
import json, os, sys
import cv2
import numpy as np

media = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
SEPS = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "seps.json")))
META = json.load(open(f"{media}/p/meta.json"))
os.makedirs(f"{media}/s", exist_ok=True)

for p in SEPS:
    n, k = p["photo"], p.get("inks", 8)
    x, y, w, h = p["crop"]
    W = p.get("width", 1100); s = W / w; H = int(round(h * s))
    img = cv2.imread(f"{media}/p/{n}.jpg")[y:y + h, x:x + w]
    a = cv2.imread(f"{media}/p/{n}_a.png", 0)[y:y + h, x:x + w]
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    img = cv2.bilateralFilter(cv2.bilateralFilter(img, 9, 34, 7), 9, 26, 7)          # flatten texture, keep edges
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab[..., 0] = cv2.createCLAHE(clipLimit=1.4, tileGridSize=(6, 6)).apply(lab[..., 0].astype(np.uint8))
    inside = a > 127
    fx, fy, fw, fh = META[n]["face"]
    face = np.zeros((H, W), np.uint8)
    cv2.ellipse(face, (int((fx + fw / 2 - x) * s), int((fy + fh * .52 - y) * s)), (int(fw * s * .56), int(fh * s * .6)), 0, 0, 360, 255, -1)
    # the face is given more say in the choice of inks, so it gets the steps it needs
    pix = lab[inside]; wt = np.where((face > 0)[inside], p.get("faceWeight", 5), 1)
    sample = np.repeat(pix, wt, axis=0)[:: max(1, int(wt.sum()) // 60000)]
    cv2.setRNGSeed(7)
    _, _, C = cv2.kmeans(sample, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, .4), 6, cv2.KMEANS_PP_CENTERS)
    C = C[np.argsort(-C[:, 0])]
    d = np.stack([((lab - c) ** 2 * np.array([1.0, 1.3, 1.3], np.float32)).sum(-1) for c in C], -1)
    lbl = d.argmin(-1)
    # round the edges of each ink the way a cut stencil would be
    soft = np.stack([cv2.GaussianBlur((lbl == i).astype(np.float32), (0, 0), 1.7) for i in range(k)], -1)
    lbl = soft.argmax(-1)
    inks = []
    for i, c in enumerate(C):
        c = c.copy(); c[1:] = 128 + (c[1:] - 128) * p.get("chroma", 1.08); c[2] = max(c[2], p.get("warm", 138))   # no cold inks
        bgr = cv2.cvtColor(np.clip(c, 0, 255).reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_LAB2BGR)[0, 0]
        inks.append("#%02x%02x%02x" % (int(bgr[2]), int(bgr[1]), int(bgr[0])))
    am = a.astype(np.float32) / 255
    for i in range(k):
        m = cv2.GaussianBlur((lbl >= i).astype(np.float32), (0, 0), .8)
        m = np.clip((m - .5) * 2.2 + .5, 0, 1) * np.clip((am - .5) * 3 + .5, 0, 1)
        rgba = np.full((H, W, 4), 255, np.uint8); rgba[..., 3] = (m * 255).astype(np.uint8)
        cv2.imwrite(f"{media}/s/{p['id']}_{i}.png", rgba)
    json.dump({"inks": inks, "w": W, "h": H, "face": [(fx - x) * s, (fy - y) * s, fw * s, fh * s]}, open(f"{media}/s/{p['id']}.json", "w"))
    print(p["id"], n, W, H, inks)
