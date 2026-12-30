"""Captions (SRT + WebVTT) for Episode Four from the transcripts (Parakeet word times) at film times; machine-transcribed, corrected by rule: proof-read before upload.
  python3 make_captions4.py <out_dir>"""
import json, os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e4common import EP, ASR
TL = json.load(open(f"{EP}/timeline.json")); B0, A0 = TL["B0"], TL["A0"]; GAPS = TL["gaps"]
FIX = [(r"\bto day\b", "today"), (r"\bground breaking\b", "groundbreaking"), (r"\bHope\b", "HOPE"), (r"\biconic her story\b", "ICONIC: Her Story"), (r"\bour next iconic Her Story\b", "our next ICONIC: Her Story"), (r"\bblack\b", "Black"), (r"\bGaspy\b", "Gasby"), (r"\bGasby\b", "Gasby"),
       (r"\bSchneierson\b", "Shnayerson"), (r"\bModelling\b", "Modeling"), (r"\bprogramme\b", "program"), (r"\bfebruary twenty twenty\b", "February 2020"), (r"\btwo thousand one\b", "2001"), (r"\btwo thousand nine\b", "2009"), (r"\bB's\b", "B.’s"), (r"Cook's Southern Style", "Cooks Southern-Style"),
       (r"\bBea\b", "B."), (r"Philadelphia South Philly to be exact I", "Philadelphia, South Philly to be exact, I"), (r"\bDC\b", "D.C."), (r"\bSouthern style\b", "Southern-style")]
def fixup(t):
    for a, b in FIX: t = re.sub(a, b, t)
    return re.sub(r"\bB\.\s+(?=[A-Z])", "B. ", t)
def words(name): d = json.load(open(f"{ASR}/{name}.json")); return [(t, w) for s in d["segments"] for t, w in s["words"]]
def sentences(W, f, label=None, lo=-1, hi=1e9):
    out = []; cur = []; 
    for i, (t, w) in enumerate(W):
        if t < lo or t > hi: continue
        cur.append((t, w))
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_s = w.endswith((".", "?", "!")) and not re.fullmatch(r"(B|Dr|Mr|Mrs|St)\.", w) and (nxt is None or nxt[1][:1].isupper() or nxt[0] - t > 1.2 or nxt[1][:1] in "\"'")
        if end_s or len(cur) >= 12 or (w.endswith(",") and len(cur) >= 7): out.append(cur); cur = []
    if cur: out.append(cur)
    cues = []
    for k, c in enumerate(out):
        t0 = f(c[0][0]) - 0.05; nt = f(out[k + 1][0][0]) if k + 1 < len(out) else 1e9; t1 = min(nt - 0.04, f(c[-1][0]) + 0.35 + 0.06 * len(c[-1][1])); txt = fixup(" ".join(w for _, w in c)); cues.append([t0, t1, txt])
    if label and cues: cues[0][2] = f"{label}: " + cues[0][2]
    return cues
def fB(t): return B0 + t + sum(g["length"] for g in GAPS if g["raw"] <= t)
cues = []
cues += sentences(words("intro"), lambda t: A0 + t)
WB = [(t, w) for t, w in words("narration")]
titles = {t["n"]: t for t in TL["chapters"]}
def drop_titles(W):                                                                                                        # the recording speaks each chapter title: show it once, as its proper title
    skip = [(0.2, 2.1), (86.1, 88.2), (168.2, 170.6), (259.8, 261.8), (350.6, 352.5), (438.2, 440.6)]; return [(t, w) for t, w in W if not any(a - 0.01 <= t <= b for a, b in skip)]
cues += sentences(drop_titles(WB), fB)
for c in TL["chapters"]: cues.append([c["t"] + 0.1, c["t"] + 3.3, c["title"]])
for s in TL["shots"]:
    au = s.get("audio")
    if not au: continue
    name = "v03" if au["src"] == "V03" else "V02"; W = words(name); lo, hi = au["ss"] - 0.05, au["ss"] + au["dur"] - 0.05
    cues += sentences(W, lambda t, au=au: au["at"] + (t - au["ss"]), label="B. SMITH", lo=lo, hi=hi)
cues = [c for c in cues if c[1] - c[0] > 0.2]; cues.sort(key=lambda c: c[0])
for a, b in zip(cues, cues[1:]):
    if a[1] > b[0]: a[1] = b[0] - 0.03
def wrap(t, n=42):
    if len(t) <= n: return t
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); return " ".join(w[:k]) + "\n" + " ".join(w[k:])
def ts(t, vtt=False):
    ms = round(max(0, t) * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
open(f"{out}/ICONIC-Her-Story-E04-B-Smith.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{wrap(t)}\n\n" for i, (a, b, t) in enumerate(cues, 1)))
open(f"{out}/ICONIC-Her-Story-E04-B-Smith.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{wrap(t)}\n\n" for a, b, t in cues))
ch = [(0.0, "Introduction: the holiday season and B. Smith")] + [(c["t"], c["title"]) for c in TL["chapters"]] + [(TL["credits_t"], "Photo and media credits")]
open(f"{out}/chapters.txt", "w").write("\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {n}" for t, n in ch) + "\n")
print(len(cues), "cues;", "longest", max(len(c[2]) for c in cues), "chars"); [print(f"{c[0]:7.2f}-{c[1]:7.2f} {c[2][:90]}") for c in cues[:6]]
