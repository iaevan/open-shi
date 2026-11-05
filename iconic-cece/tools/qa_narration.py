"""Transcribe every narration beat with Parakeet and diff against the script.

usage: PARAKEET_DIR=... python3 -I qa_narration.py <beats_dir> <out.json>
Writes word-level timings per beat (used later for subtitles) and a match score.
"""
import json, os, re, subprocess, sys, difflib
import numpy as np, sherpa_onnx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script_data import BEATS, tts

MODEL = os.environ["PARAKEET_DIR"]; SR = 16000
rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=f"{MODEL}/encoder.int8.onnx", decoder=f"{MODEL}/decoder.int8.onnx",
    joiner=f"{MODEL}/joiner.int8.onnx", tokens=f"{MODEL}/tokens.txt",
    model_type="nemo_transducer", num_threads=4)

def norm(s):
    s = s.lower().replace("-", " ").replace("’", "'")
    return re.findall(r"[a-z0-9']+", s)

out = {}
for bid, ch, t in BEATS:
    p = f"{sys.argv[1]}/{bid}.mp3"
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    s = rec.create_stream(); s.accept_waveform(SR, a); rec.decode_stream(s); r = s.result
    toks, ts = list(r.tokens), list(r.timestamps)
    words = []
    for tok, tt_ in zip(toks, ts):
        if tok.startswith((" ", "▁")) or not words:
            words.append({"text": tok.strip().lstrip("▁"), "start": float(tt_)})
        else:
            words[-1]["text"] += tok
    for i, w in enumerate(words):
        w["end"] = words[i + 1]["start"] if i + 1 < len(words) else len(a) / SR
    hyp = " ".join(w["text"] for w in words)
    ref_w, hyp_w = norm(tts(t)), norm(hyp)
    ratio = difflib.SequenceMatcher(None, ref_w, hyp_w).ratio()
    diffs = [(op, " ".join(ref_w[i1:i2]), " ".join(hyp_w[j1:j2]))
             for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref_w, hyp_w).get_opcodes() if op != "equal"]
    out[bid] = {"dur": len(a) / SR, "asr": hyp, "ratio": ratio, "diffs": diffs, "words": words}
    flag = "" if ratio >= 0.95 else "  <-- CHECK"
    print(f"{bid} {len(a)/SR:6.2f}s match {ratio:.3f}{flag}")
    for d in diffs:
        print("     ", d)
json.dump(out, open(sys.argv[2], "w"), indent=1)
