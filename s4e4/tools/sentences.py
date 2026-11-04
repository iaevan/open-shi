"""Print the S4E4 transcript as sentences with timestamps (seconds on the episode).

    python3 -I tools/sentences.py FROM_S TO_S
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_all():
    path = os.path.join(HERE, "..", "transcripts", "episode.json")
    return [{"text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in json.load(open(path))]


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
