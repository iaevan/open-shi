"""Captions (SRT + WebVTT) and the YouTube chapter list for Episode Seven, at film times.
The text is the approved narration script itself (not a machine transcript), cut into cues at its sentences; each word is timed from the narration's own word timings (plan7).
Chapter titles are on screen and are not spoken, so they are not captioned.  The series title line in the slot after the opening chapter is captioned from the word times Parakeet found in it (offsets in seconds from the start of the line).
  python3 -I make_captions7.py <out_dir>"""
import os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan7 as P

cues = []
for b in P.BEATS:
    i = b["i"]; ws = [(w, P.BS[i] + t0, P.BS[i] + t1) for w, t0, t1 in P.WORDS[i]["words"]]; txt = b["text"].split(); assert len(txt) == len(ws), i
    ws = [(txt[k], t0, t1) for k, (_, t0, t1) in enumerate(ws)]; cur = []; sents = []
    for k, w in enumerate(ws):
        cur.append(w)
        if w[0].endswith((".", "?", "!")) and not re.fullmatch(r"(Dr|Mr|Mrs|Ms|St)\.", w[0]): sents.append(cur); cur = []
    if cur: sents.append(cur)
    for s in sents:                                                   # a long sentence breaks near its middle at a comma, if it has one
        parts = [s]
        if len(" ".join(w for w, _, _ in s)) > 84:
            commas = [k for k, (w, _, _) in enumerate(s[:-2]) if w.endswith(",") and k >= 2]
            if commas:
                mid = len(s) / 2; k = min(commas, key=lambda k: abs(k + 1 - mid)); parts = [s[:k + 1], s[k + 1:]]
        for q in parts: cues.append([q[0][1] - .05, q[-1][2] + .3, " ".join(w for w, _, _ in q)])
TL0 = P.build()["title_line"]["t0"]
for a, b, t in ((-.05, 1.5, "I'm Cheryl Pullins."), (1.63, 4.4, "This is ICONIC: HER STORY."), (4.43, 7.1, "And this is the story of Ms. Pat.")): cues.append([TL0 + a, TL0 + b, t])
cues.sort(key=lambda c: c[0])
for a, b in zip(cues, cues[1:]):
    if a[1] > b[0] - .03: a[1] = b[0] - .03
def wrap(t, n=42):
    if len(t) <= n: return t
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); return " ".join(w[:k]) + "\n" + " ".join(w[k:])
def ts(t, vtt=False):
    ms = round(max(0, t) * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
out = sys.argv[1]; os.makedirs(out, exist_ok=True); stem = "ICONIC-Her-Story-E07-Ms-Pat"
open(f"{out}/{stem}.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{wrap(t)}\n\n" for i, (a, b, t) in enumerate(cues, 1)))
open(f"{out}/{stem}.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{wrap(t)}\n\n" for a, b, t in cues))
ch = [(0.0, P.TITLES[0])] + [(c["card0"], c["title"]) for c in P.CH[1:]] + [(P.CRED0, "Credits")]
open(f"{out}/chapters.txt", "w").write("\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {n}" for t, n in ch) + "\n")
print(len(cues), "cues;", "longest", max(len(c[2]) for c in cues), "chars;", "longest cue", round(max(c[1] - c[0] for c in cues), 1), "s")
