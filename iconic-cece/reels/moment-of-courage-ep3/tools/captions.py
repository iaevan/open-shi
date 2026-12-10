"""Word-synced caption phrases from an ASR run of the cut mix (out/mix.wav, reel clock).

usage: python3 -I tools/captions.py .cache/mix_asr.json
writes captions.json (phrases with word times, for the page) and out/captions.srt (upload with the reel).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
words = json.load(open(sys.argv[1]))

FIX = {"ask.": "act,", "She": "she", "65.": "65."}    # the recogniser hears "act" as "ask"; the film's captions say act
# phrase breaks: the first word of each phrase, by its order in the mix (ASR text, before FIX)
BREAKS = ["There", "required", "when", "To", "whether", "Marla", "Marla,", "I", "She", "And", "you", "I", "She",
          "then", "I", "when"]
GOLD = {"courage", "beginner", "chosen", "chances", "breathing", "late", "act"}

# split into phrases by walking BREAKS in order
phrases, cur, bi = [], [], 0
for w in words:
    if bi < len(BREAKS) and w["text"] == BREAKS[bi]:
        if cur:
            phrases.append(cur)
        cur, bi = [], bi + 1
    cur.append(w)
phrases.append(cur)
assert bi == len(BREAKS), f"only {bi} of {len(BREAKS)} breaks matched"

out = []
for p in phrases:
    ws = []
    for w in p:
        t = FIX.get(w["text"], w["text"])
        key = re.sub(r"[^a-z]", "", t.lower())
        ws.append({"t": t, "a": round(w["start"], 3), "b": round(w["end"], 3), "gold": key in GOLD})
    out.append({"a": ws[0]["a"], "b": ws[-1]["b"], "words": ws})
# each phrase stays until the next one starts (no flicker), but the last one ends with the speech
for i in range(len(out) - 1):
    out[i]["b"] = out[i + 1]["a"]
json.dump(out, open(os.path.join(HERE, "captions.json"), "w"), indent=1)


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
with open(os.path.join(HERE, "captions.srt"), "w") as f:
    for i, p in enumerate(out, 1):
        f.write(f"{i}\n{ts(p['a'])} --> {ts(p['b'])}\n{' '.join(w['t'] for w in p['words'])}\n\n")
for p in out:
    print(f"{p['a']:6.2f}-{p['b']:6.2f}  " + " ".join(("*" if w["gold"] else "") + w["t"] for w in p["words"]))
