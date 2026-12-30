"""Transcribe a long narration with word timings (Parakeet via sherpa-onnx), splitting at the longest pauses so no word is cut.
usage: PARAKEET_DIR=... python3 -I asr_long.py <audio> <out.json>
out.json: {"duration": s, "segments": [{"t0","t1","words":[[t,word],...]}]}"""
import json, os, subprocess, sys
import numpy as np, sherpa_onnx
SR = 16000; src, out = sys.argv[1], sys.argv[2]; M = os.environ["PARAKEET_DIR"]
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; T = len(a) / SR
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx", joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
hop = int(SR * .02); env = np.sqrt(np.convolve(a[:len(a) // hop * hop].reshape(-1, hop) ** 2 @ np.ones(hop) / hop, np.ones(5) / 5, "same")); db = 20 * np.log10(env + 1e-7)   # 20 ms frames
thr = np.percentile(db, 20) + 3                                                            # "quiet" frame
cuts = [0.0]; t = 0.0
while t < T - 25:
    lo, hi = int((t + 12) / .02), int(min(T, t + 24) / .02); seg = db[lo:hi]
    # pick the centre of the longest quiet run in [t+12, t+24]; fall back to the quietest frame
    q = seg < thr; best = (0, None); i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i > best[0]: best = (j - i, (i + j) // 2)
            i = j
        else: i += 1
    k = best[1] if best[1] is not None else int(np.argmin(seg)); t = (lo + k) * .02; cuts.append(t)
cuts.append(T); segs = []
for t0, t1 in zip(cuts[:-1], cuts[1:]):
    st = rec.create_stream(); st.accept_waveform(SR, a[int(t0 * SR):int(t1 * SR)]); rec.decode_stream(st); r = st.result
    words = []; cur = ""; ws = None
    for tok, ts in zip(r.tokens, r.timestamps):
        if tok.startswith(" ") or cur == "":
            if cur: words.append([round(t0 + ws, 2), cur.strip()])
            cur = tok; ws = ts
        else: cur += tok
    if cur: words.append([round(t0 + ws, 2), cur.strip()])
    segs.append(dict(t0=round(t0, 2), t1=round(t1, 2), words=words)); print(f"[{t0:7.1f}-{t1:7.1f}] {' '.join(w for _, w in words)[:110]}", flush=True)
json.dump(dict(duration=T, segments=segs), open(out, "w"))
