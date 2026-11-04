"""The S4E4 recap's segments: raw cut points (from the transcript), snapped onto the audio.

Each raw entry is (first_word_start, last_word_end, framing, chapter). Framing: solo = host alone, full frame (the
stream starts and ends with the host alone), host / guest = that person's tile in the side-by-side layout.
snapped() moves the in-point a hair before the first word and the out-point to where the last word stops sounding,
so nothing is clipped and no breath from the next sentence leaks in. The result is cached in segments_snapped.json.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
EP = os.path.join(ROOT, ".cache", "episode.mp4")

RAW = [
    (83.10, 96.70, "solo", 0),       # Cheryl introduces Michelle McCoy
    (210.06, 219.06, "guest", 1),    # "standing at the stove one night ... I had to go lay down."
    (239.64, 249.22, "guest", 1),    # "that night, God really got a hold of me ... my own Psalm 23 moment ... He made me lie down."
    (750.78, 754.62, "guest", 2),    # "a very big difference between functioning and flourishing."
    (849.54, 863.78, "guest", 2),    # "pushing through is not leadership ... depletion with a badge of honor"
    (886.86, 897.34, "guest", 3),    # "just because something is common doesn't mean it's normal ... your labs look fine"
    (1112.22, 1119.42, "guest", 4),  # "start with one thing: what is one thing that you want to notate about yourself?"
    (1166.80, 1171.76, "guest", 4),  # "It's data, it's information. And then you do that every day for seven days."
    (1405.64, 1410.20, "guest", 5),  # "if you want a calm morning, start at night."
    (1738.02, 1746.38, "guest", 5),  # "in peace I will lie down and sleep ... That's Psalm 4:8."
    (1859.90, 1869.82, "host", 6),   # Cheryl: "what's one manageable action a listener can take away for this week?"
    (2002.96, 2008.32, "guest", 6),  # "water before coffee, water before whatever it is that morning drink that you reach for."
    (2027.56, 2031.24, "guest", 6),  # "Water, first thing in the morning when you wake up."
]


def _envelope(t0, t1, sr=16000, hop=0.01):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t0, 0):.3f}", "-t", f"{t1 - max(t0, 0):.3f}", "-i", EP, "-vn", "-ac", "1",
                          "-ar", str(sr), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    h = int(sr * hop)
    n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)


def snap(g0, g1, words):
    first = min(words, key=lambda w: abs(w["start"] - g0))
    last = min(words, key=lambda w: abs(w["end"] - g1))
    i, j = words.index(first), words.index(last)
    a = first["start"] - 0.07
    if i and words[i - 1]["end"] > a:
        a = (words[i - 1]["end"] + first["start"]) / 2
    w0, w1 = last["start"], last["end"] + 0.1
    db = _envelope(w0 - 1.5, w1)
    k0 = int(round((w0 - max(w0 - 1.5, 0)) / 0.01))
    seg = db[k0:] if k0 < len(db) else db
    peak = np.max(seg)
    floor = np.percentile(db, 10)
    thr = max(floor + 10, peak - 30)
    voiced = np.where(seg > thr)[0]
    end = w0 + (voiced[-1] + 1) * 0.01 if len(voiced) else last["end"]
    b = min(end, last["end"]) + 0.11
    if j + 1 < len(words) and words[j + 1]["start"] < b:
        b = (last["end"] + words[j + 1]["start"]) / 2
    return round(float(a), 3), round(float(b), 3)


def snapped():
    from sentences import load_all
    cache = os.path.join(ROOT, "segments_snapped.json")
    if os.path.exists(cache):
        return [tuple(x) for x in json.load(open(cache))]
    words = load_all()
    out = []
    for g0, g1, frame, ch in RAW:
        a, b = snap(g0, g1, words)
        out.append((a, b, frame, ch))
    json.dump(out, open(cache, "w"), indent=1)
    return out


if __name__ == "__main__":
    tot = 0
    for (g0, g1, f, c), (a, b, _, _) in zip(RAW, snapped()):
        tot += b - a
        print(f"ch{c} {f:5s} raw {g0:8.2f}-{g1:8.2f}  snapped {a:8.2f}-{b:8.2f}  {b - a:5.2f}s")
    print("montage", round(tot, 2), "s")
