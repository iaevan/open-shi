"""Word timings for the Episode Seven narration beats: Parakeet (sherpa-onnx) transcribes each beat WAV, and the recognised words are aligned to the script's own words
(difflib on normalised tokens), so the captions and the picture's anchors use the script's spelling with the audio's timing.  Unmatched script words get times interpolated between neighbours.
  PARAKEET_DIR=... python3 -I asr7.py <narr_dir>      reads beats.json + bNN.wav, writes words.json: {"beats":[{"i","chapter","t0","t1","words":[[text,t0,t1],...]}]} (times in seconds inside the beat)"""
import difflib, json, os, re, subprocess, sys
import numpy as np, sherpa_onnx
nd = sys.argv[1]; M = os.environ["PARAKEET_DIR"]; SR = 16000
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx", joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
SPOKEN = {"miz": "ms", "mizz": "ms"}
beats = json.load(open(f"{nd}/beats.json"))["beats"]; out = []; bad = 0
for b in beats:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{nd}/{b['file']}", "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; T = len(a) / SR
    st = rec.create_stream(); st.accept_waveform(SR, a); rec.decode_stream(st); r = st.result
    asr = []; cur = ""; ws = None
    for tok, ts in zip(r.tokens, r.timestamps):
        if tok.startswith(" ") or cur == "":
            if cur: asr.append((cur.strip(), ws))
            cur = tok; ws = ts
        else: cur += tok
    if cur: asr.append((cur.strip(), ws))
    script = b["text"].split(); sn = [norm(w) for w in script]; an = [SPOKEN.get(norm(w), norm(w)) for w, _ in asr]
    an = [{"ms": "ms"}.get(x, x) for x in an]
    t = [None] * len(script)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [("ms" if x in ("ms", "miz") else x) for x in sn], an, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1): t[i1 + k] = asr[j1 + k][1]
        elif tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1): t[i1 + k] = asr[j1 + k][1]
    miss = [i for i, x in enumerate(t) if x is None]
    if miss:                                                                              # interpolate between the nearest timed neighbours
        bad += len(miss); known = [(i, x) for i, x in enumerate(t) if x is not None] or [(0, 0.05), (len(script) - 1, T - .1)]
        for i in miss:
            lo = max([k for k in known if k[0] < i], default=(0, known[0][1])); hi = min([k for k in known if k[0] > i], default=(len(script) - 1, T - .1))
            t[i] = lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / max(1, hi[0] - lo[0])
    words = []
    for i, w in enumerate(script):
        t1 = t[i + 1] if i + 1 < len(script) else T - .05
        words.append([w, round(float(t[i]), 3), round(float(min(t1, t[i] + 1.2)), 3)])
    out.append(dict(i=b["i"], chapter=b["chapter"], dur=b["dur"], words=words)); print(b["i"], "words", len(script), "asr", len(asr), "unmatched", len(miss), flush=True)
json.dump(dict(beats=out), open(f"{nd}/words.json", "w")); print("total unmatched", bad)
# keep beats.json's per-sentence times in step with the recorded audio (first word start to the end of the last word's sound)
bj = json.load(open(f"{nd}/beats.json"))
for b, o in zip(bj["beats"], out):
    sents = []; k = 0
    for s in re.split(r"(?<=[.?!])\s+", b["text"].strip()):
        n = len(s.split()); ws = o["words"][k:k + n]; k += n
        if ws: sents.append(dict(text=s, t0=ws[0][1], t1=round(min(ws[-1][2], ws[-1][1] + .35 + .06 * len(ws[-1][0])), 3)))
    b["sentences"] = sents
json.dump(bj, open(f"{nd}/beats.json", "w"), indent=1)
