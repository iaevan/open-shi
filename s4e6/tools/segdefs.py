"""The S4E6 recap's segments: (cut in, cut out, framing, chapter) on the episode timeline, in seconds.

Every segment where Felicia is on screen was checked against tools/freeze_scan.py: her picture is live in all of them (no still frames),
because in the stretches where it freezes the recording only refreshes it about every 2 s. Host segments are solo (full frame).

Framing: solo = host alone, full frame (the stream starts and ends with the host alone: Felicia is not in the picture then); host / guest = that person's tile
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
    (79.80, 95.82, "solo", 0),        # Cheryl: "And my guest today is Felicia Davis, founder of the House of Vocal Empowerment, creator of the voice sovereignty methodology ... a John Maxwell Certified Consultant."
    (254.09, 269.64, "guest", 1),     # "Every year is like, okay, just get one more year, I need these bonuses. One more year, one more year, right? ... I ended up having two stress-induced strokes."
    (306.23, 311.86, "guest", 1),     # "The second one literally took me out. I had to learn how to walk, talk, write, and do all those things over again."
    (352.11, 358.50, "guest", 2),     # "...I would hear the words come out of my mouth and I would say, who is that?"
    (525.33, 539.11, "guest", 3),     # "...no matter what seat you sit in, no matter what title is attached to your name. Every seat has a leader. You are a leader."
    (722.71, 728.24, "guest", 4),     # "Having boundaries around what you will and will not tolerate, whether it's at home, whether it's at work, right?"
    (732.08, 738.19, "guest", 4),     # "A lot of people say they have boundaries, but my question is always ... Are you enforcing those boundaries?"
    (872.70, 883.82, "guest", 5),     # "Three pillars of regulate, communicate, and lead. So first you have to regulate, then you have to communicate, and then you lead. It has to happen in that order."
    (1652.43, 1664.81, "guest", 6),   # "I like to say, you're always gonna iterate your way to success ... It's not gonna be perfect, and that is okay."
    (1693.15, 1695.84, "guest", 6),   # "So just do the thing that you've been putting on pause."
    (1842.17, 1847.11, "solo", 6),    # Cheryl: "That's that for the thing that we've had on pause. Just one thing."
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
