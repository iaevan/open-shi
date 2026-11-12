"""Caption words for a Short: the episode transcript's text, timed by transcribing the cut voice.

heard (Parakeet on shorts/short<N>/assets/voice.m4a) gives accurate times for the cut audio, but sometimes mishears a word
(e.g. "labs are" -> "laughter"); the transcript has the right words. Both are matched by sequence: matched words take the heard
timing, anything else is spread evenly over the gap between its matched neighbours.
"""
import difflib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cuts  # noqa: E402

n = lambda t: "".join(c for c in t.lower() if c.isalnum())
# transcript slips fixed in the captions (word as transcribed -> as said)
FIXES = {"intraception,": "interoception,"}
# (short id, word as transcribed, n-th occurrence in the Short) -> as said
FIX_AT = {(2, "want", 0): "walk"}


def caption_words(short, heard):
    exp = []
    import defs
    for a, b, who in short["takes"]:
        s = cuts.sentences()
        exp += [dict(w) for w in cuts.words()[s[a][0]:s[b][1] + 1]][defs.SKIP_LEAD.get((a, b), 0):]
    E = [n(w["text"]) for w in exp]
    H = [n(w["text"]) for w in heard]
    sm = difflib.SequenceMatcher(None, E, H, autojunk=False)
    out = [None] * len(exp)
    for op, i0, i1, j0, j1 in sm.get_opcodes():
        if op == "equal":
            for k in range(i1 - i0):
                out[i0 + k] = (heard[j0 + k]["start"], heard[j0 + k]["end"])
    # fill gaps
    i = 0
    while i < len(out):
        if out[i] is None:
            j = i
            while j < len(out) and out[j] is None:
                j += 1
            t0 = out[i - 1][1] if i else 0.0
            t1 = out[j][0] if j < len(out) else heard[-1]["end"]
            if t1 <= t0:
                t1 = t0 + 0.2 * (j - i)
            step = (t1 - t0) / (j - i)
            for k in range(i, j):
                out[k] = (t0 + (k - i) * step, t0 + (k - i + 1) * step)
            i = j
        else:
            i += 1
    words = []
    seen = {}
    for w, (a, b) in zip(exp, out):
        t = w["text"]
        k = seen.get(t, 0)
        seen[t] = k + 1
        t = FIX_AT.get((short["id"], t, k)) or FIXES.get(t, t)
        words.append({"text": t, "start": round(a, 3), "end": round(max(b, a + 0.08), 3)})
    # keep monotonic, no overlaps
    for k in range(1, len(words)):
        if words[k]["start"] < words[k - 1]["start"]:
            words[k]["start"] = words[k - 1]["start"] + 0.01
    return words
