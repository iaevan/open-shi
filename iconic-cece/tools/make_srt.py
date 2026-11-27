"""Subtitles (SRT + WebVTT) for ICONIC: HER STORY.

Narration cues use the script's *written* text (numerals, punctuation) with timings from aligning the spoken
tokens to the speech-recognition word times of the generated audio. CeCe's soundbites use the caption chunks
from plan.py. usage: python3 make_srt.py <out_basename>
"""
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from script_data import BEATS, text as written, tts as spoken

TL = json.load(open(f"{WORK}/timeline.json")); QA = json.load(open(f"{WORK}/narr/qa.json"))
SEG = {s["id"]: s for s in TL["segments"]}
MAXC = 84

def norm(s): return re.findall(r"[a-z0-9']+", s.lower().replace("-", " ").replace("’", "'"))

def split_marked(src, seps):
    """split marked text after any char in `seps` followed by a space, ignoring {a|b} groups."""
    out, cur, depth = [], "", 0
    for i, ch in enumerate(src):
        cur += ch
        if ch == "{": depth += 1
        elif ch == "}": depth -= 1
        elif depth == 0 and ch in seps and i + 1 < len(src) and src[i + 1] == " ":
            out.append(cur.strip()); cur = ""
    if cur.strip(): out.append(cur.strip())
    return out

def pieces(marked):
    """sentences, then comma groups so each cue stays <= MAXC characters."""
    cues = []
    for sent in split_marked(marked, ".?!"):
        if len(written(sent)) <= MAXC: cues.append(sent); continue
        parts = split_marked(sent, ",:;"); cur = ""
        for p in parts:
            if cur and len(written(cur + " " + p)) > MAXC: cues.append(cur); cur = p
            else: cur = (cur + " " + p).strip()
        if cur: cues.append(cur)
    return cues

def token_times(bid):
    """for each spoken token of the beat -> (start, end) seconds in the generated audio."""
    ref = norm(spoken(next(t for b, _, t in BEATS if b == bid)))
    ws = QA[bid]["words"]; hyp, owner = [], []
    for k, w in enumerate(ws):
        for t in norm(w["text"]): hyp.append(t); owner.append(k)
    sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False); pos = [None] * len(ref)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        for i in range(i1, i2):
            if op == "equal": pos[i] = j1 + (i - i1)
            elif j2 > j1: pos[i] = j1 + min(j2 - j1 - 1, int((i - i1) * (j2 - j1) / max(1, i2 - i1)))
    last = 0
    for i in range(len(pos)):                                       # fill any gaps from the neighbours
        if pos[i] is None: pos[i] = last
        last = pos[i]
    return [(ws[owner[min(p, len(owner) - 1)]]["start"], ws[owner[min(p, len(owner) - 1)]]["end"]) for p in pos], len(ref)

cues = []
for bid, ch, marked in BEATS:
    if bid not in SEG: continue
    tt, ntok = token_times(bid); t0 = SEG[bid]["t0"]; i = 0
    for p in pieces(marked):
        n = len(norm(spoken(p))); a = tt[min(i, ntok - 1)][0]; b = tt[min(i + n - 1, ntok - 1)][1]; i += n
        cues.append((t0 + a, t0 + b + 0.12, written(p)))
for o in TL["overlays"]:
    if o["kind"] == "sbquote":
        for c in o["chunks"]: cues.append((c["t0"], c["t1"], "“" + c["text"] + "”" if False else c["text"]))
cues.sort()
for k in range(len(cues) - 1):                                      # never overlap the next cue
    if cues[k][1] > cues[k + 1][0] - 0.04: cues[k] = (cues[k][0], max(cues[k][0] + .3, cues[k + 1][0] - 0.04), cues[k][2])

def two_lines(s):
    if len(s) <= 42: return s
    mid = len(s) // 2; k = min((m.start() for m in re.finditer(" ", s)), key=lambda x: abs(x - mid)); return s[:k] + "\n" + s[k + 1:]
def ts(t, sep): ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}{sep}{ms%1000:03d}"
base = sys.argv[1]
with open(base + ".srt", "w") as f:
    for n, (a, b, s) in enumerate(cues, 1): f.write(f"{n}\n{ts(a, ',')} --> {ts(b, ',')}\n{two_lines(s)}\n\n")
with open(base + ".vtt", "w") as f:
    f.write("WEBVTT\n\n")
    for a, b, s in cues: f.write(f"{ts(a, '.')} --> {ts(b, '.')}\n{two_lines(s)}\n\n")
print(len(cues), "cues ->", base + ".srt/.vtt;", "longest cue %.1fs" % max(b - a for a, b, _ in cues))
