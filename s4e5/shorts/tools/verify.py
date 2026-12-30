"""Transcribe each Short's cut voice (the captions' words and timing) and compare it with the episode transcript.

    PARAKEET_DIR=... python3 -I shorts/tools/verify.py [ids...]   ->  shorts/short<N>/words.json + a printed diff

The diff shows anything heard in the cut that the transcript does not have at that place (a leaked syllable, a breath read as a
word) or the other way round (a clipped last word): every Short must come back with no leak and no loss on its first and last
words before it is built.
"""
import difflib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import cuts  # noqa: E402
import defs  # noqa: E402

n = lambda t: "".join(c for c in t.lower() if c.isalnum())


def run(short):
    sid = short["id"]
    d = os.path.join(ROOT, "shorts", f"short{sid}")
    out = os.path.join(d, "words.json")
    subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "transcribe.py"), os.path.join(d, "assets", "voice.m4a"), out],
                   check=True, capture_output=True)
    heard = json.load(open(out))
    exp = []
    for a, b, who in short["takes"]:
        s = cuts.sentences()
        exp += [w["text"] for w in cuts.words()[s[a][0]:s[b][1] + 1]][defs.SKIP_LEAD.get((a, b), 0):]
    sm = difflib.SequenceMatcher(None, [n(x) for x in exp], [n(w["text"]) for w in heard], autojunk=False)
    print(f"short{sid} {short['slug']}: {len(exp)} expected / {len(heard)} heard words, match {sm.ratio():.3f}")
    for op, i0, i1, j0, j1 in sm.get_opcodes():
        if op != "equal":
            print(f"    {op:8s} expected {exp[i0:i1]}  heard {[w['text'] for w in heard[j0:j1]]} @ {heard[min(j0, len(heard) - 1)]['start']:.1f}s")


if __name__ == "__main__":
    only = {int(x) for x in sys.argv[1:]}
    for s in defs.SHORTS:
        if not only or s["id"] in only:
            run(s)
