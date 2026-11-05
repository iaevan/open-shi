"""QA of the finished MP4: transcribe its audio, then check every narration beat and soundbite is where the
timeline says it is and says what the script says.
usage: PARAKEET_DIR=... python3 -I qa_final.py <final.mp4>"""
import difflib, json, os, re, subprocess, sys
import numpy as np, sherpa_onnx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from script_data import BEATS, tts

TL = json.load(open(f"{WORK}/timeline.json")); SR = 16000
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
M = os.environ["PARAKEET_DIR"]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx",
        joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
def norm(s): return re.findall(r"[a-z0-9']+", s.lower().replace("-", " ").replace("’", "'"))
# transcribe window by window around each expected segment (+-0.4 s) so timing errors show up as misses
def asr(t0, t1):
    a = audio[int(max(0, t0) * SR):int(t1 * SR)]; s = rec.create_stream(); s.accept_waveform(SR, a); rec.decode_stream(s); return s.result.text
# normalise how the recogniser writes numbers/names so they compare with the script's spoken form
def canon(toks):
    t = " ".join(toks)
    for a, b in [("cece", "cc"), ("bebe", "bb"), ("beebe", "bb"), ("dolores", "delores")]: t = t.replace(a, b)
    return t.split()
bad = 0; rows = []
for seg in TL["segments"]:
    ref = canon(norm(tts(next(t for b, _, t in BEATS if b == seg["id"]))))
    hyp = canon(norm(asr(seg["t0"] - .4, seg["t0"] + seg["dur"] + .4)))
    r = difflib.SequenceMatcher(None, ref, hyp).ratio(); rows.append((seg["id"], r))
    if r < .80: bad += 1; print(f"  ?? {seg['id']}  {r:.2f}  heard: {' '.join(hyp)[:150]}")
for sb in TL["soundbites"]:
    ref = canon(norm(sb["text"])); hyp = canon(norm(asr(sb["t0"] - .3, sb["t0"] + sb["dur"] + .3)))
    r = difflib.SequenceMatcher(None, ref, hyp).ratio(); rows.append((sb["id"], r))
    print(f"  {sb['id']} {r:.2f}  heard: {' '.join(hyp)[:140]}")
rs = [r for _, r in rows]
print(f"{len(rows)} segments checked; mean match {np.mean(rs):.3f}; lowest {min(rows, key=lambda x: x[1])}; below 0.80: {bad}")
