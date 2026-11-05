"""Write script/script.md (readable narration + sources) and script/youtube.md (title, description, chapters)
from the timeline, so the documents can never drift from the cut.   usage: python3 make_docs.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from script_data import BEATS, text as written, SOURCES, CHAPTERS

TL = json.load(open(f"{WORK}/timeline.json"))
SEG = {s["id"]: s for s in TL["segments"]}
def clock(t): m, s = divmod(int(round(t)), 60); return f"{m}:{s:02d}"
card = {c["key"]: c for c in TL["cards"]}

# ---------------------------------------------------------------- script.md
out = ["# ICONIC: HER STORY · Episode One · CeCe Winans: narration script\n",
       f"Runtime {clock(TL['duration'])} · {len([b for b in BEATS])} narration beats · {sum(len(written(t).split()) for _, _, t in BEATS)} narrated words\n",
       "Times are on the finished film. Soundbites are CeCe's own words, cut from the interview footage in the sample.\n"]
chap_names = {"open": "Cold open", "c1": "Chapter One · Before the World Knew Her", "c2": "Chapter Two · Finding Her Voice",
              "c3": "Chapter Three · The Woman Behind the Music", "c4": "Chapter Four · Life After Forty",
              "hope": "The HOPE Connection · 2006 → 2026", "close": "Closing"}
cur = None; sbs = {s["after"] if False else s["id"]: s for s in TL["soundbites"]}
after = {}
for s in TL["soundbites"]: after.setdefault(s["scene"], s)
import plan
sb_after = {v["after"]: k for k, v in plan.SOUNDBITES.items()}
for bid, ch, t in BEATS:
    if ch != cur: out.append(f"\n## {chap_names[ch]}\n"); cur = ch
    out.append(f"**{clock(SEG[bid]['t0'])}**  {written(t)}\n")
    if bid in sb_after:
        sb = next(s for s in TL["soundbites"] if s["id"] == sb_after[bid])
        out.append(f"**{clock(sb['t0'])}**  🎙 *CeCe Winans (interview footage):* “{sb['text']}”\n")
out += ["\n## Fact sources\n", "| Claim | Source |", "|---|---|"] + [f"| {k} | {v} |" for k, v in SOURCES.items()]
open(f"{REPO}/script/script.md", "w").write("\n".join(out))

# ---------------------------------------------------------------- youtube.md
chapters = [(0, "A voice you know"), (card["title"]["t0"], "ICONIC: Her Story · Episode One"),
            (card["c1"]["t0"], "Chapter One · Before the World Knew Her"), (card["c2"]["t0"], "Chapter Two · Finding Her Voice"),
            (card["c3"]["t0"], "Chapter Three · The Woman Behind the Music"), (card["c4"]["t0"], "Chapter Four · Life After Forty"),
            (card["hope"]["t0"], "The HOPE Connection · 2006 → 2026"), (SEG["b38"]["t0"], "What is a legacy?")]
chap_txt = "\n".join(f"{clock(t)} {n}" for t, n in chapters)
yt = f"""# YouTube: title, description, chapters

**Title** (65 characters)

```text
CeCe Winans: Before the World Knew Her | ICONIC: Her Story, Ep. 1
```

**Description**

```text
Before the Grammys, before the sold-out shows, before the world knew her name, there was Detroit.

ICONIC: HER STORY is a new original series from HOPE Media Group spotlighting remarkable women over 40. Episode One follows CeCe Winans from a church in Detroit to NPR's Tiny Desk, and to the cover of HOPE's 20th-anniversary issue, twenty years after she first appeared on our cover.

{chap_txt}

"Sometimes becoming is simply growing more fully into the woman you already are."

A woman's age doesn't make her story less relevant. It makes her story richer. Tell us in the comments: whose story should we tell next? 👇🏾

ICONIC: HER STORY | Bold. Brilliant. Beautiful.
Presented by HOPE Media Group
Created by Angelia Stone & Cheryl Pullins
Read more at myhopemag.com

#ICONICHerStory #CeCeWinans #HOPEMagazine #BoldBrilliantBeautiful #GospelMusic #WomenOver40
```

Upload `ICONIC-Her-Story-E01-CeCe-Winans.srt` as the English captions in YouTube Studio (Subtitles → Upload file → With timing).
Use `thumbnail.jpg` as the custom thumbnail.
"""
open(f"{REPO}/script/youtube.md", "w").write(yt)
print("wrote script.md and youtube.md"); print(chap_txt)
