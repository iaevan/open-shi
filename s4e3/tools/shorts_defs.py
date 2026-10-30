"""The six S4E3 Shorts: which stretches of the stitched episode they use, who is talking, and how they look.

Ranges are (global_start, global_end, speaker) on the stitched 12-chunk timeline and sit on transcript word
boundaries (see tools/sentences.py and tools/words.py). `snap()` tightens each cut onto the audio: it starts a
hair before the first word and ends right after the last word's voiced sound, so jump cuts carry no dead air.
Speaker = whose tile fills the frame ("host" Andrea Harrison, "guest" Shawn Cunningham); the other person's face
sits in the reaction bubble. Who speaks in each range was checked by voice (tools/verify_shorts.py).
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from recap_lib import BLUE, MAGENTA, ROSE, SLATE  # noqa: E402
from sentences import load_all  # noqa: E402

# speaker tiles (x, y, w, h) in the 1280x720 stream, and the square around each person's face for the bubble
TILE = {"host": (26, 191, 600, 338), "guest": (653, 191, 600, 338)}
FACE = {"host": (276, 203, 300, 300), "guest": (813, 191, 285, 285)}

# the stream's speech-to-text mishears a few things; these are fixed in the captions
FIXES = {"Sean": "Shawn", "Sean,": "Shawn,", "Bronskir": "Bronx girl", "Kinte": "Kente"}

SHORTS = {
    1: dict(slug="wolf-blitzer-seat", color=BLUE, ink="#3A5A99", music_variant=0,
            hook=("She sat in", "Wolf Blitzer’s seat"),
            ranges=[(449.23, 451.47, "guest"), (475.07, 478.85, "guest"), (494.21, 508.15, "guest"),
                    (509.99, 522.87, "guest"), (524.45, 531.89, "guest"), (542.87, 555.75, "guest"),
                    (565.19, 574.63, "guest")]),
    2: dict(slug="tired-of-figuring-it-out-alone", color=ROSE, ink="#C13D66", music_variant=1,
            hook=("Tired of figuring", "it out alone?"),
            ranges=[(3449.33, 3470.8, "host"), (3479.09, 3485.55, "guest"), (3486.51, 3499.47, "guest"),
                    (3500.69, 3505.49, "guest"), (3550.19, 3558.19, "guest"), (3581.81, 3587.17, "guest")]),
    3: dict(slug="stop-comparing-your-life", color=MAGENTA, ink=MAGENTA, music_variant=2,
            hook=("Stop comparing your life", "to their feed"), hook_size=60,
            subs=[("for the A, for", "for")],
            ranges=[(970.93, 985.7, "guest"), (999.11, 1018.7, "guest"), (1039.17, 1054.6, "guest"),
                    (1057.15, 1067.2, "guest")]),
    4: dict(slug="drive-the-bus", color="#2F8FA8", ink="#237A93", music_variant=3,
            hook=("Want a mentor?", "Drive the bus."), fixes={"Heard": "heard"},
            drop=[(1461.1, 1461.7)],
            ranges=[(1287.27, 1295.59, "host"), (1296.07, 1307.0, "host"), (1318.17, 1321.45, "host"),
                    (1353.39, 1361.63, "host"), (1380.0, 1392.11, "host"), (1400.79, 1417.4, "host"),
                    (1422.87, 1427.27, "host"), (1459.75, 1465.59, "host")]),
    5: dict(slug="success-vs-growing", color="#D4601E", ink="#B9500F", music_variant=4,
            hook=("Can success keep", "you from growing?"),
            fixes={"New": "new"},
            ranges=[(1490.61, 1504.29, "host"), (1523.73, 1532.93, "guest"), (1860.53, 1865.65, "guest"),
                    (1896.11, 1904.75, "guest"),
                    (1907.37, 1922.1, "guest"), (1940.79, 1946.93, "guest"), (2014.67, 2021.79, "guest")]),
    6: dict(slug="afraid-of-success", color=SLATE, ink=SLATE, music_variant=0,
            hook=("Afraid of success?", "You’re not alone."),
            ranges=[(2141.73, 2149.67, "guest"), (2153.9, 2175.75, "guest"), (2202.75, 2224.85, "guest")]),
}

# --------------------------------------------------------------------------- cut points

EP = os.path.join(ROOT, ".cache", "episode.mp4")


def _envelope(t0, t1, sr=16000, hop=0.01):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", EP, "-vn", "-ac", "1",
                          "-ar", str(sr), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    h = int(sr * hop)
    n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)


def snap(g0, g1, words):
    """Put a cut onto the audio: a hair before the first word, a hair after the last word stops sounding."""
    first = min(words, key=lambda w: abs(w["start"] - g0))
    last = min(words, key=lambda w: abs(w["end"] - g1))
    i, j = words.index(first), words.index(last)
    a = first["start"] - 0.07
    if i and words[i - 1]["end"] > a:
        a = (words[i - 1]["end"] + first["start"]) / 2
    # the transcript's word end can include a pause: find where the voice really stops
    w0, w1 = last["start"], last["end"] + 0.1
    db = _envelope(w0 - 1.5, w1)
    peak = np.max(db[int(1.5 / 0.01):])
    floor = np.percentile(db, 10)
    thr = max(floor + 10, peak - 30)
    voiced = np.where(db[int(1.5 / 0.01):] > thr)[0]
    end = w0 + (voiced[-1] + 1) * 0.01 if len(voiced) else last["end"]
    b = min(end, last["end"]) + 0.11
    if j + 1 < len(words) and words[j + 1]["start"] < b:
        b = (last["end"] + words[j + 1]["start"]) / 2
    return round(float(a), 3), round(float(b), 3)


def snapped():
    """{short: [(a, b, speaker), ...]} with cuts snapped to the audio (cached in shorts_ranges.json)."""
    path = os.path.join(ROOT, "shorts_ranges.json")
    if os.path.exists(path):
        return {int(k): [tuple(r) for r in v] for k, v in json.load(open(path)).items()}
    words = load_all()
    out = {}
    for n, cfg in SHORTS.items():
        rs = []
        for g0, g1, who in cfg["ranges"]:
            a, b = snap(g0, g1, words)
            rs.append((a, b, who))
        out[n] = rs
    json.dump({str(k): v for k, v in out.items()}, open(path, "w"), indent=1)
    return out


if __name__ == "__main__":
    r = snapped()
    for n, rs in r.items():
        print(n, round(sum(b - a for a, b, _ in rs), 1), "s", [(round(a, 2), round(b, 2)) for a, b, _ in rs])
