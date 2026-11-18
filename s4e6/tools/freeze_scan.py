#!/usr/bin/env python3
"""Find frozen stretches in the guest's tile of a Zoom-layout episode and report them per Short.

    python3 -I tools/freeze_scan.py [episode.mp4]     # scans (about 2 min, cached in .cache/freeze_*.npy), prints the report

A tile counts as frozen when the picture does not change between frames (mean absolute difference of a 160x90 grey copy
< 0.05). A talking person is never that still, so a frozen tile while the audio runs is a freeze in the file, not in the cutting.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, ".cache", "episode.mp4")
CACHE = os.path.dirname(EP)
FPS, THR = 30, 0.05
HOST, GUEST = (26, 191), (653, 191)      # tile origins in the 1280x720 frame


def scan():
    w, h = 160, 90
    cmd = ["ffmpeg", "-v", "error", "-i", EP, "-filter_complex",
           f"[0:v]split[a][b];[a]crop=600:290:{HOST[0]}:{HOST[1]},scale={w}:{h},format=gray[h];[b]crop=600:290:{GUEST[0]}:{GUEST[1]},scale={w}:{h},format=gray[g];[h][g]hstack",
           "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    prev, dh, dg = None, [], []
    while True:
        b = p.stdout.read(w * h * 2)
        if len(b) < w * h * 2:
            break
        a = np.frombuffer(b, np.uint8).reshape(h, 2 * w).astype(np.int16)
        if prev is not None:
            d = np.abs(a - prev)
            dh.append(d[:, :w].mean())
            dg.append(d[:, w:].mean())
        prev = a
    np.save(os.path.join(CACHE, "freeze_dh.npy"), np.array(dh, np.float32))
    np.save(os.path.join(CACHE, "freeze_dg.npy"), np.array(dg, np.float32))


def runs(d, min_s):
    z = d < THR
    out, i = [], 0
    while i < len(z):
        if z[i]:
            j = i
            while j < len(z) and z[j]:
                j += 1
            if (j - i) >= min_s * FPS:
                out.append((i / FPS, j / FPS))
            i = j
        else:
            i += 1
    return out


def main():
    if not os.path.exists(os.path.join(CACHE, "freeze_dg.npy")):
        scan()
    dg, dh = np.load(os.path.join(CACHE, "freeze_dg.npy")), np.load(os.path.join(CACHE, "freeze_dh.npy"))
    rg, rh = runs(dg, 1.0), runs(dh, 1.0)
    print(f"episode {len(dg) / FPS:.0f}s: guest tile still in {100 * (dg < THR).mean():.1f}% of frames, {len(rg)} stretches >= 1 s ({sum(b - a for a, b in rg):.0f} s); "
          f"host tile {100 * (dh < THR).mean():.1f}% of frames, {len(rh)} stretches >= 1 s")
    for k in range(1, 7):
        p = os.path.join(ROOT, "shorts", f"short{k}", "takes.json")
        if not os.path.exists(p):
            continue
        d = json.load(open(p))
        msgs = []
        for t in d["takes"]:
            if t["who"] != "guest":
                continue
            for a, b in rg:
                lo, hi = max(a, t["g0"]), min(b, t["g1"])
                if hi - lo >= 1.0:
                    msgs.append(f"{t['m0'] + lo - t['g0']:.1f}-{t['m0'] + hi - t['g0']:.1f} s")
        print(f"short{k} ({d['dur']:.1f} s): " + ("clean" if not msgs else "guest frozen at " + ", ".join(msgs)))


if __name__ == "__main__":
    main()
