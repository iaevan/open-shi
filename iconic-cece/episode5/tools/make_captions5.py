"""Captions (SRT + WebVTT) and the YouTube chapter list for Episode Five, at film times, from the word-timed transcripts (machine-transcribed; names, numbers and
spellings corrected by rule against the production's own scripts: proof-read before upload).
  python3 make_captions5.py <out_dir>"""
import json, os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e5common import EP, ASR
TL = json.load(open(f"{EP}/timeline.json")); B0, A0 = TL["B0"], TL["A0"]; GAPS = TL["gaps"]
ASR_OF = {"A01": "a01", "A02": "a02", "A03": "a03", "V01": "v01"}
FIX = [(r"\bto day\b", "today"), (r"\bto morrow\b", "tomorrow"), (r"\bmake up\b", "makeup"), (r"\bco ordinated\b", "coordinated"), (r"\bco founded\b", "co-founded"), (r"\bwell being\b", "well-being"),
       (r"\bgreat grandmother\b", "great-grandmother"), (r"\bdock worker\b", "dockworker"), (r"\bbest selling\b", "bestselling"), (r"\bseventy one\b", "seventy-one"),
       (r"\bHope Magazine\b", "HOPE Magazine"), (r"\bAt Hope\b", "At HOPE"), (r"\b[Ii]conic,? [Hh]er [Ss]tory\b", "ICONIC: HER STORY"),
       (r"\bLunis Albert Beyonce\b", "Lumis Albert Beyincé"), (r"\bCelestine Josephine Lacy\b", "Célestine Joséphine Lacy"), (r"\bBeyonce\b", "Beyoncé"), (r"\bMamma Tina\b", "Mama Tina"),
       (r"\bAgnes de Rayon\b", "Agnéz Deréon"), (r"\btribute to Agnes\b", "tribute to Agnéz"), (r"\bHouse of Dari[ae]n\b", "House of Deréon"), (r"\bname, Dari[ae]n\b", "name, Deréon"),
       (r"\b(Segred|Sekhed|Secred)\b", "Cécred"), (r"\bKnowles Rowland\b", "Knowles-Rowland"), (r"\bWaco Theater\b", "WACO Theater"), (r"\bblack identity\b", "Black identity"),
       (r"\bjanuary fourth, nineteen fifty four\b", "January 4, 1954"), (r"\bnineteen eighty six\b", "1986"), (r"\btwo thousand four\b", "2004"), (r"\btwo thousand five\b", "2005"), (r"\btwenty twenty four\b", "2024"),
       (r"\bStage I\b", "stage one"), (r"\bOprah's book club\b", "Oprah's Book Club"), (r"\bthe names she disliked\b", "the name she disliked"), (r"\bliked Over the Top\b", "liked over-the-top")]
def fixup(t):
    for a, b in FIX: t = re.sub(a, b, t)
    return t
def fix_words(W):
    """apply FIX across word boundaries (and cue breaks), keeping each word's time: the words a match spans are replaced by the corrected words, timed from the first"""
    for pat, rep in FIX:
        pos = 0
        while True:
            txt = " ".join(w for _, w in W); offs = []; o = 0
            for _, w in W: offs.append(o); o += len(w) + 1
            m = re.compile(pat).search(txt, pos)
            if not m: break
            i0 = max(i for i, o_ in enumerate(offs) if o_ <= m.start()); i1 = max(i for i, o_ in enumerate(offs) if o_ <= m.end() - 1)
            new = (txt[offs[i0]:m.start()] + m.expand(rep) + txt[m.end():offs[i1] + len(W[i1][1])]).split()
            W = W[:i0] + [(W[i0][0] + (W[i1][0] - W[i0][0]) * k / max(1, len(new) - 1), w) for k, w in enumerate(new)] + W[i1 + 1:]; pos = offs[i0] + len(" ".join(new))
    return W
def words(name): d = json.load(open(f"{ASR}/{name}.json")); return fix_words([(t, w) for s in d["segments"] for t, w in s["words"]])
def sentences(W, f, label=None, lo=-1, hi=1e9):
    out = []; cur = []
    W = [(t, w) for t, w in W if lo <= t <= hi]
    for i, (t, w) in enumerate(W):
        cur.append((t, w)); nxt = W[i + 1] if i + 1 < len(W) else None
        end_s = w.endswith((".", "?", "!")) and not re.fullmatch(r"(Dr|Mr|Mrs|St)\.", w) and (nxt is None or nxt[1][:1].isupper() or nxt[0] - t > 1.2 or nxt[1][:1] in "\"'")
        rest = next((j - i for j in range(i + 1, len(W)) if W[j][1].endswith((".", "?", "!"))), 99)             # words left in this sentence: never strand one or two
        n = len(" ".join(x for _, x in cur)); nn = n + 1 + len(nxt[1]) if nxt else 0
        if end_s or (nxt and nxt[0] - t > 1.5) or nn > 88 or (nn > 74 and rest > 3) or (w.endswith(",") and n >= 36 and rest > 3): out.append(cur); cur = []
    if cur: out.append(cur)
    for k in range(1, len(out)):                                              # a stranded word or two: take the previous cue's last three words with it
        if len(out[k]) <= 2 and len(out[k - 1]) > 5 and not out[k - 1][-1][1].endswith((".", "?", "!")) and out[k][0][0] - out[k - 1][-1][0] < 1.5: out[k - 1], out[k] = out[k - 1][:-3], out[k - 1][-3:] + out[k]
    cues = []
    for k, c in enumerate(out):
        t0 = f(c[0][0]) - 0.05; nt = f(out[k + 1][0][0]) if k + 1 < len(out) else 1e9; t1 = min(nt - 0.04, f(c[-1][0]) + 0.35 + 0.06 * len(c[-1][1])); cues.append([t0, t1, " ".join(w for _, w in c)])
    if label and cues: cues[0][2] = f"{label}: " + cues[0][2]
    return cues
def fB(t): return B0 + t + sum(g["length"] for g in GAPS if g["raw"] <= t)
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())

cues = sentences(words("opening"), lambda t: A0 + t)
WB = words("narration"); skip = []
for c in TL["chapters"]:                                                     # the recording speaks each chapter title: drop it there and show it once, as its proper title
    r = c["t"] - B0 - sum(g["length"] for g in GAPS if g["t0"] < c["t"]); tok = [norm(w) for w in c["title"].replace("—", " ").split() if norm(w)]
    best = max((sum(norm(WB[i + j][1]) == tok[j] for j in range(len(tok)) if i + j < len(WB)), i) for i in range(len(WB)) if r - 1.5 <= WB[i][0] <= r + 8)
    i = best[1]; assert best[0] >= len(tok) - 2, (c["title"], best, [w for _, w in WB[i:i + len(tok)]]); skip.append((WB[i][0] - .01, WB[i + len(tok) - 1][0] + .01))
    print(f"chapter {c['n']}: spoken title at {WB[i][0]:.2f} ({best[0]}/{len(tok)} words match): {' '.join(w for _, w in WB[i:i + len(tok)])}")
cues += sentences([(t, w) for t, w in WB if not any(a <= t <= b for a, b in skip)], fB)
for c in TL["chapters"]: cues.append([c["t"] + 0.1, c["t"] + 3.3, c["title"]])
for au in TL["audio"]:
    cues += sentences(words(ASR_OF[au["src"]]), lambda t, au=au: au["at"] + (t - au["ss"]), label="TINA KNOWLES", lo=au["ss"] - 0.05, hi=au["ss"] + au["dur"] - 0.05)
cues = [c for c in cues if c[1] - c[0] > 0.2]; cues.sort(key=lambda c: c[0])
for a, b in zip(cues, cues[1:]):
    if a[1] > b[0]: a[1] = b[0] - 0.03
def wrap(t, n=42):
    if len(t) <= n: return t
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); return " ".join(w[:k]) + "\n" + " ".join(w[k:])
def ts(t, vtt=False):
    ms = round(max(0, t) * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
out = sys.argv[1]; os.makedirs(out, exist_ok=True); stem = "ICONIC-Her-Story-E05-Tina-Knowles"
open(f"{out}/{stem}.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{wrap(t)}\n\n" for i, (a, b, t) in enumerate(cues, 1)))
open(f"{out}/{stem}.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{wrap(t)}\n\n" for a, b, t in cues))
ch = [(0.0, "Introduction: the woman behind the matriarch")] + [(c["t"], c["title"]) for c in TL["chapters"]] + [(TL["credits_t"], "Photo and media credits")]
open(f"{out}/chapters.txt", "w").write("\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {n}" for t, n in ch) + "\n")
print(len(cues), "cues;", "longest", max(len(c[2]) for c in cues), "chars")
