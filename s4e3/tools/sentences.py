"""Print the S4E3 transcript as sentences with global timestamps.

    python3 -I tools/sentences.py FROM_S TO_S      (seconds on the stitched 12-chunk timeline)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OFFSETS = [0.0, 341.733, 683.733, 1025.733, 1361.733, 1703.733, 2045.733, 2381.733, 2723.733, 3065.733, 3401.766, 3743.766]


def load_all():
    words = []
    for i, off in enumerate(OFFSETS):
        p = os.path.join(HERE, "..", "transcripts", f"chunk{i:03d}.json")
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
