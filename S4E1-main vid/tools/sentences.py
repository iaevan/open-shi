"""Print the episode transcript as sentences with global timestamps.

    python3 -I tools/sentences.py FROM_S TO_S      (seconds on the 6-chunk timeline)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OFFSETS = [0.0, 605.1, 1205.1, 1805.1, 2405.1, 3005.1]


def load_all():
    words = []
    for i, off in enumerate(OFFSETS):
        p = os.path.join(HERE, "..", "transcripts", f"chunk{i}.json")
        if not os.path.exists(p):
            continue
        for w in json.load(open(p)):
            words.append({"text": w["text"], "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3)})
    return words


if __name__ == "__main__":
    lo, hi = float(sys.argv[1]), float(sys.argv[2])
    cur = []
    for w in load_all():
        if w["end"] < lo or w["start"] > hi:
            continue
        cur.append(w)
        if w["text"][-1] in ".?!":
            print(f"{cur[0]['start']:7.1f}-{cur[-1]['end']:7.1f}  " + " ".join(x["text"] for x in cur))
            cur = []
    if cur:
        print(f"{cur[0]['start']:7.1f}-{cur[-1]['end']:7.1f}  " + " ".join(x["text"] for x in cur))
