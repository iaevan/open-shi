import os, sys, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glass7 import *
from e7common import PH, EP
h = Hall()
im = cv2.imread(f"{PH}/H14.jpg").astype(np.float32) / 255; ih, iw = im.shape[:2]
cx, cy, hf = int(.50 * iw), int(.34 * ih), int(.40 * iw); eye = im[max(0, cy - hf):cy + hf, max(0, cx - hf):cx + hf]
h.set_eye(eye)
cv2.imwrite(f"{EP}/qa/gl/eye_src.jpg", (cv2.resize(eye, (400, 400)) * 255).astype(np.uint8))
cv2.imwrite(f"{EP}/qa/gl/_.jpg", np.zeros((2, 2, 3), np.uint8))
cv_ = cv2.imread(f"{PH}/D07.jpg").astype(np.float32) / 255; h.set_cover(cv_)
full = dict(amt=[0, 1, 1, 1, 1, 1] + [1] * 12 + [1, 1, 1], gain=5.0, eye=1.0)
shots = {
 "patch": (Cam((0, 330, 3300), 0, -16, 50), dict(full, sweep=1500, chairs=0, people=0)),
 "chairs": (Cam((0, 250, 3500), 0, -2, 46), dict(full, sweep=900, chairs=1, people=0)),
 "window": (Cam((0, 1500, 4200), 0, 12, 52), dict(full, sweep=0, chairs=1, people=0)),
 "rose": (Cam((0, 2650, 2800), 0, 5, 40), dict(full, sweep=0, chairs=0)),
 "full": (Cam((0, 260, 3500), 0, -2, 46), dict(full, sweep=0, chairs=1, people=1.0, pane=1.0)),
}
which = sys.argv[1:] or list(shots)
for k in which:
    cam, st = shots[k]; t0 = time.time(); f = h.render(cam, st, 3.0); print(k, round(time.time() - t0, 2), "s")
    cv2.imwrite(f"{EP}/qa/gl/{k}.jpg", (f * 255).astype(np.uint8))
