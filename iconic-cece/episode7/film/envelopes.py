"""Loudness of the narration at 30 values a second, per paragraph, for the things in the picture that move with her voice.
  python3 -I envelopes.py <narr_dir> <out.json>"""
import json, sys, wave
import numpy as np

narr, out = sys.argv[1:3]
E = {}
for b in json.load(open(f"{narr}/beats.json"))["beats"]:
    with wave.open(f"{narr}/{b['file']}") as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    hop = sr // 30
    r = np.array([np.sqrt(np.mean(x[i:i + hop * 2] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    top = np.percentile(r, 96)
    E[str(b["i"])] = [round(float(min(1, v / top)), 3) for v in r]
json.dump(E, open(out, "w"))
print({k: len(v) for k, v in E.items()})
