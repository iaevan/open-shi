"""The S4E7 recap's segments: (cut in, cut out, framing, chapter) on the episode timeline, in seconds.

Every segment where Dr. Kudzai is on screen was checked against tools/freeze_scan.py: her picture is live in all of them (no still frames),
because in the stretches where it freezes the recording only refreshes it about every second or two. Host segments are solo (full frame) or the host's tile.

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
    (32.13, 36.12, "solo", 0),        # Andrea: "Joining me today is Dr. Kudzai Dombo."
    (41.09, 56.78, "solo", 0),        # "She's a board certified OBGYN and also a menopause specialist. She's redefining menopause care through a global lens ... culture."
    (325.36, 338.68, "guest", 1),     # "...being able to hold a space for women to understand that, you know, like your body isn't failing you. It's just a biological process."
    (346.31, 349.54, "guest", 1),     # "It doesn't have to mean doom and gloom."
    (673.31, 688.09, "guest", 2),     # "And what the findings revealed is that, on average, Black women enter menopause about 1.2 years earlier. They have more severe symptoms ... 10 years, compared to about 6.5 ..."
    (930.65, 940.62, "guest", 3),     # "And I think also, when you go to your clinician, it's important to go as prepared as you can."
    (1575.86, 1580.19, "host", 4),    # Andrea, after reading a list: "That's 30 things that are on this list."
    (1580.97, 1582.87, "guest", 4),   # "And there are probably 70 other ones."
    (1584.04, 1589.20, "guest", 4),   # "Just so that you know, ... to date they say that there are at least 100."
    (2597.02, 2612.76, "guest", 5),   # "Like saying these things out loud really gives other women power ... Because you can't get help if you don't name it."
    (3548.68, 3552.46, "guest", 6),   # "Sis, it's a beautiful journey. You know, it's a beautiful journey."
    (3582.30, 3590.73, "guest", 6),   # "And I think it's a lot of fun when you're around other women who are also along the same path. It can be the best time of your life."
    (3680.52, 3685.01, "solo", 6),    # Andrea: "So until next time, stay bold, stay brilliant, stay beautiful."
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
