"""The episode's loudness envelope at 100 Hz (dB of the RMS in each 10 ms), used by cuts.py to find the real pauses.

    python3 -I shorts/tools/make_env.py      ->  s4e5/.cache/env100.npy
"""
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
EP = os.path.join(ROOT, ".cache", "episode.mp4")

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", EP, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], check=True, capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
h = 160
n = len(x) // h
db = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)
np.save(os.path.join(ROOT, ".cache", "env100.npy"), db.astype(np.float32))
print("env100:", len(db) / 100.0, "s")
