"""The S4E4 recap's segments: (cut in, cut out, framing, chapter) on the episode timeline, in seconds.

Framing: solo = host alone, full frame (the stream starts and ends with the host alone); host / guest = that person's tile
in the side-by-side layout.

Cut points were set by hand on the audio, not on the ASR word times: Parakeet's word times abut (a word's end is the next
word's start, pauses included) and drift by up to ~0.5 s on some words, so cutting on them either leaks the next word's first
syllable or clips the last one. `python3 -I tools/segdefs.py strip T0 T1` prints the audio envelope (20 ms per character,
' ' silence, '.' room tone / breath, '-' tail, '#' speech) so every in- and out-point sits in a real pause, with the transcript
words listed beside it. The rendered audio was then transcribed again and compared with the caption text (see README).
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, ".cache", "episode.mp4")

CUTS = [
    (83.00, 96.62, "solo", 0),       # Cheryl: "And our guest today is Michelle McCoy ... high-functioning fatigue strategist."
    (209.90, 218.52, "guest", 1),    # "I remember when I was standing at the stove one night cooking dinner ... go lay down."
    (239.50, 248.78, "guest", 1),    # "But that night, God really got a hold of me ... my own Psalm 23 moment ... He made me lie down."
    (750.82, 754.60, "guest", 2),    # "There's a very big difference between functioning and flourishing."
    (849.40, 863.82, "guest", 2),    # "I learned this that pushing through is not leadership ... depletion with a badge of honor title, right?"
    (886.85, 897.00, "guest", 3),    # "just because something is common doesn't mean it's normal ... your labs look fine doesn't mean you are fine."
    (1112.08, 1119.00, "guest", 4),  # "And so start with one thing: what is one thing that you want to notate about yourself?"
    (1166.85, 1171.20, "guest", 4),  # "It's data, it's information. And then you do that every day for seven days."
    (1405.52, 1409.70, "guest", 5),  # "I always say: if you want a calm morning, start at night."
    (1737.97, 1746.12, "guest", 5),  # "in peace I will lie down and sleep. For you alone, Lord, make me dwell in safety. That's Psalm 4:8."
    (1859.38, 1867.84, "host", 6),   # Cheryl: "And what's one manageable action a listener can take away for this week?"
    (2002.82, 2008.40, "guest", 6),  # "water before coffee, water before whatever it is that morning drink that you reach for."
    (2027.40, 2030.55, "guest", 6),  # "Water, first thing in the morning when you wake up."
]


def snapped():
    return list(CUTS)


def _envelope(t0, t1, sr=16000, hop=0.01):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t0, 0):.3f}", "-t", f"{t1 - max(t0, 0):.3f}", "-i", EP, "-vn", "-ac", "1",
                          "-ar", str(sr), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    h = int(sr * hop)
    n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)


def strip(t0, t1):
    db = _envelope(t0, t1)
    out = ""
    for i in range(0, len(db) - 1, 2):
        v = max(db[i], db[i + 1])
        out += " " if v < -58 else "." if v < -45 else "-" if v < -32 else "#"
    return out


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "strip":
        t0, t1 = float(sys.argv[2]), float(sys.argv[3])
        s = strip(t0, t1)
        for k in range(0, len(s), 50):
            print(f"{t0 + k * 0.02:8.2f} {s[k:k + 50]}")
    else:
        tot = 0
        for a, b, f, c in CUTS:
            tot += b - a
            print(f"ch{c} {f:5s} {a:8.2f}-{b:8.2f}  {b - a:5.2f}s")
        print("montage", round(tot, 2), "s")
