"""The S4E5 recap's segments: (cut in, cut out, framing, chapter) on the episode timeline, in seconds.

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
    (28.00, 41.80, "solo", 0),        # Andrea: "Joining me is my guest, Erica McLain. She is a former Olympian ... former Facebook and Google product leader."
    (2129.08, 2145.84, "guest", 1),   # "that's why I say design is not decor, it's biology. Because every sensory thing ... affecting you chemically. It measurably is."
    (656.12, 666.70, "guest", 2),     # "when you understand the real scientific impact of design ... nothing about ... your taste, your style needs to change at all."
    (1990.36, 2001.66, "guest", 3),   # "in grade school they taught you we have five senses ... Really, we have eight primary ones."
    (2499.10, 2511.52, "guest", 4),   # "what I like to just call conversation zones. So maybe you have a pair of chairs ... a table of maybe four chairs around it."
    (2527.52, 2531.80, "guest", 4),   # "That's where putting a tablecloth down can help because it's noise dampening."
    (2630.70, 2638.24, "guest", 5),   # "just kind of look out for those cues ... or even go back out in your car and just sit for a moment, and that's okay."
    (2812.90, 2818.17, "host", 5),    # Andrea: "So here, there's one tip, right? If you feel that way, step away."
    (2930.36, 2936.15, "guest", 6),   # "what I want everyone to feel comfortable and safe doing is honoring yourself."
    (2952.10, 2957.45, "guest", 6),   # "There's literally a science behind how you're feeling. And then there are steps you can take."
    (2967.66, 2970.80, "guest", 6),   # "There's nothing wrong with you. So honor yourself."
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
