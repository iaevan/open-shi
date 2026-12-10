"""The S4E8 recap's segments: (cut in, cut out, framing, chapter) on the episode timeline, in seconds.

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
    (24.80, 41.21, "solo", 0),        # Andrea: "Joining me today is Retired Brigadier General Twanda Tia Young. She is a retired U.S. Army officer with 33 years of military service."
    (128.12, 145.31, "guest", 1),     # "If I could tell you five things about me and gave you a symbol of who I am, it would be a cross because they taught me that faith is the foundation ... You can always lean back to your faith."
    (401.94, 407.60, "guest", 2),     # "Don't put me on a pedestal, right? I will fall. I'm imperfect."
    (428.86, 436.77, "guest", 2),     # "Then we can roll together every day. Because that means I'm giving myself grace and, when necessary, I'm going to give you grace when needed."
    (616.88, 634.46, "guest", 3),     # "I say be real, be real, be reliable, be encouraging, be approachable. And be loyal to those values of integrity and moral fiber and character that you know is inside of you."
    (1412.06, 1426.60, "guest", 4),   # "She said, What's your name? I said, Twanda. Ignitia Williamson. She said, then act like one. No one gets to determine your destiny. Choose what you're going to do and whom you're going to be."
    (2751.81, 2764.12, "guest", 5),       # "Connecting people to someone to a resource that they need. Sharing your perspective on an idea to help someone brainstorm their idea to become better."
    (3593.90, 3606.85, "guest", 6),   # "Never let anyone take that from you. Never let anyone demean that. Never give anyone the key to your destiny. You hold that key, hold it tight, and never let it go."
    (3871.37, 3876.71, "solo", 6),    # Andrea: "So, until next time, stay bold, stay brilliant, stay beautiful."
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
