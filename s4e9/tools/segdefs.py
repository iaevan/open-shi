"""The S4E9 recap's segments: (cut in, cut out, framing, chapter) on the episode timeline, in seconds.

Every segment where Hyacinth Tucker is on screen was checked against tools/freeze_scan.py: her picture is live in all of them (this recording has no frozen stretch longer than a second: 1.5% of the guest tile's frames are still). Host segments are solo (full frame) or the host's tile.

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
    (83.85, 97.76, "solo", 0),        # Cheryl: "Hyacinth Tucker, also known as the Laundry Fairy Godmother, is a US Army veteran. Thank you so much for your service."
    (275.24, 280.02, "guest", 1),     # "So I walked into her living room and there are clothes everywhere. And I mean everywhere."
    (313.81, 319.55, "guest", 1),     # "But she looks at me and she says, I wish there was someone that could come and take all these clothes and do it for me, and I would pay for it."
    (334.41, 339.235, "guest", 1),    # "And so I say, that's when I became her fairy godmother. And I said, okay, I'll help you and do that."
    (384.61, 394.07, "guest", 2),    # "I wasn't starting over, right? I was just entering a different chapter in my life. And all I've been doing over the past 50 odd years has just been accumulating capabilities."
    (705.885, 726.22, "guest", 3),     # "And so when I look at reinvention, I like to separate it into like three categories, right? And it's identity, capability, and environment. ..."
    (1406.81, 1418.32, "guest", 4),   # "You know, all the things that I've lived through, and I tell people that you have lived through a hundred percent of your bad days, you're still here ... right?"
    (1693.01, 1707.55, "guest", 5),   # "And I think for me, when I look at, you know, in business, they talk about like, what's your competitive advantage? All these parts of my story are my competitive advantage. So, your uniqueness may be hiding in the parts of your story that you've been trying to explain away."
    (1778.93, 1794.53, "guest", 6),   # "Think about what reinvention looks like for you or what it could be. Because you could be like, you're perfectly happy where you are. But if you're doing the same thing ... five years from now, is that where you want to be? Or is that what makes you happy?"
    (2023.00, 2028.85, "solo", 6),    # Cheryl: "Until next time, we'll see you."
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
