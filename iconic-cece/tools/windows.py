"""Find the clean window of every scene used by the plan.

The sample's own edit has dissolves and sub-second flashes at scene edges that the coarse scene list
merged into the neighbouring scene. For each scene we compare every frame (10 fps) with the scene's
middle frame (HSV histogram correlation) and keep the contiguous run around the middle that still
matches. usage: python3 windows.py -> WORK/windows.json {scene: [start, end]}
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from prep_clips import clip_shots

TL = json.load(open(f"{WORK}/timeline.json")); SC = json.load(open(f"{WORK}/work/scenes.json"))
TH = 0.62

def hist(f):
    h = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [8, 8, 4], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(h, h).flatten()

def window(i):
    a, b = SC[i]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", SAMPLE, "-an", "-vf", "fps=15,scale=128:72",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    n = len(raw) // (128 * 72 * 3)
    if n < 6: return i, [a, b], 1.0, []
    fr = np.frombuffer(raw[:n * 128 * 72 * 3], np.uint8).reshape(n, 72, 128, 3); c = n // 2
    # 1) dissolve / similarity window around the middle (HSV histogram correlation)
    hs = [hist(f) for f in fr]; cors = np.array([cv2.compareHist(hs[c], h, cv2.HISTCMP_CORREL) for h in hs])
    lo = c
    while lo > 0 and cors[lo - 1] >= TH: lo -= 1
    hi = c
    while hi < n - 1 and cors[hi + 1] >= TH: hi += 1
    # 2) hard cuts: spikes in the frame-to-frame difference (works on dark footage too)
    g = fr.mean(axis=3); d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)); thr = max(9.0, 3.5 * float(np.median(d)))
    cuts = [k + 1 for k in range(len(d)) if d[k] > thr]
    bounds = [0] + cuts + [n]; segs = list(zip(bounds[:-1], bounds[1:]))
    seg = next(((s0, s1) for s0, s1 in segs if s0 <= c < s1), segs[0])
    if seg[1] - seg[0] < 18:                              # middle sits in a sliver (<1.2 s): take the longest run instead
        seg = max(segs, key=lambda x: x[1] - x[0])
    s0, e0 = max(lo, seg[0]), min(hi, seg[1] - 1)
    if e0 - s0 + 1 < 9: s0, e0 = seg[0], seg[1] - 1       # intersection too small: trust the hard-cut segment alone
    if e0 - s0 + 1 < 9: s0, e0 = 0, n - 1                 # very short scene: use as is
    return i, [round(a + s0 / 15, 2), round(a + (e0 + 1) / 15, 2)], float(cors.min()), [round(a + k / 15, 1) for k in cuts]

if __name__ == "__main__":
    scenes = sorted({s["ref"] for s in clip_shots(TL)})
    out = {}
    with ThreadPoolExecutor(4) as ex:
        for i, w, mn, cuts in ex.map(window, scenes):
            out[str(i)] = w
            a, b = SC[i]
            if w[0] - a > 0.25 or b - w[1] > 0.25 or cuts:
                print(f"scene {i:3d}: {a:7.1f}-{b:7.1f} ({b-a:4.1f}s) -> clean {w[0]:7.1f}-{w[1]:7.1f} ({w[1]-w[0]:4.1f}s)  cuts at {cuts}")
    json.dump(out, open(f"{WORK}/windows.json", "w"))
    print(len(out), "scenes analysed")
