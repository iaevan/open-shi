"""Word-level transcription with sherpa-onnx Parakeet TDT (same as "S4E1-main vid/tools/transcribe.py").

usage: PARAKEET_DIR=<model dir> python3 -I spotify/tools/transcribe.py <media> <out.json>   (THREADS=4 by default)
Output: [{"id": "w0", "text": "Hello", "start": 0.0, "end": 0.5}, ...]
"""
import json
import os
import subprocess
import sys

import numpy as np
import sherpa_onnx

# sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 from
# https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models
MODEL = os.environ.get("PARAKEET_DIR", "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
SR = 16000

media, out = sys.argv[1], sys.argv[2]
pcm = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", media, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
    check=True, capture_output=True).stdout
audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0

rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=f"{MODEL}/encoder.int8.onnx",
    decoder=f"{MODEL}/decoder.int8.onnx",
    joiner=f"{MODEL}/joiner.int8.onnx",
    tokens=f"{MODEL}/tokens.txt",
    model_type="nemo_transducer",
    num_threads=int(os.environ.get("THREADS", "4")),
)

# split at the quietest 20 ms frame in a window around every ~20 s
frame = SR // 50
energy = np.array([np.sqrt(np.mean(audio[i:i + frame] ** 2) + 1e-12)
                   for i in range(0, len(audio), frame)])
cuts = [0]
target = 20 * 50
while cuts[-1] + target + 5 * 50 < len(energy):
    lo, hi = cuts[-1] + target - 4 * 50, cuts[-1] + target + 4 * 50
    cuts.append(lo + int(np.argmin(energy[lo:hi])))
cuts.append(len(energy))

words = []
for a, b in zip(cuts, cuts[1:]):
    seg = audio[a * frame:b * frame]
    off = a * frame / SR
    s = rec.create_stream()
    s.accept_waveform(SR, seg)
    rec.decode_stream(s)
    r = s.result
    toks, ts = list(r.tokens), list(r.timestamps)
    durs = list(getattr(r, "durations", []) or [])
    for i, (tok, t) in enumerate(zip(toks, ts)):
        end = t + (durs[i] if i < len(durs) and durs[i] > 0 else 0.08)
        if tok.startswith(" ") or tok.startswith("▁") or not words or words[-1].get("_seg") != a:
            words.append({"text": tok.strip().lstrip("▁"), "start": off + t, "end": off + end, "_seg": a})
        else:
            words[-1]["text"] += tok
            words[-1]["end"] = off + end

words = [w for w in words if w["text"]]
for i, w in enumerate(words):
    w.pop("_seg", None)
    w["id"] = f"w{i}"
    w["start"] = round(w["start"], 3)
    # end at next word start when the token duration is unknown/short
    nxt = words[i + 1]["start"] if i + 1 < len(words) else w["end"]
    w["end"] = round(max(w["end"], min(nxt, w["start"] + 0.12)), 3)
json.dump([{"id": w["id"], "text": w["text"], "start": w["start"], "end": w["end"]} for w in words],
          open(out, "w"), indent=1)
print(" ".join(w["text"] for w in words))
