#!/usr/bin/env python3
"""Build the S4E9 recap reel (9:16, ~117 s) as a HyperFrames project in s4e9/recap/.

    python3 -I tools/segdefs.py           # the cut points (set by hand on the audio)
    python3 -I tools/prepare_recap.py     # cut the montage clip (needs ffmpeg + .cache/episode.mp4)
    python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
    python3 -I tools/build_recap.py       # write index.html, compositions/, backing track + sound effects

Episode 9: "The Art of Reinvention", host Cheryl Pullins, guest Hyacinth Tucker ("the Laundry Fairy Godmother": U.S. Army veteran, founder and CEO of The Laundry Basket).
SEGMENTS come from tools/segdefs.py. Who speaks in each was checked on the video (the tiles) and by reading the transcript.
This recording has no frozen stretch of the guest's picture (tools/freeze_scan.py: 1.5% of the guest tile's frames are still, none for as long as a second).
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from recap_lib import *  # noqa: F401,F403,E402
from recap_lib import (AQUA, BLUE, CREAM, CTA_LEN, MAGENTA, ORANGE, PEACH, PLUM, ROSE, SLATE, STING, Beats, Sfx,  # noqa: E402
                       build_groups, norm, t_of, write_backdrop, write_beats, write_captions, write_chapters,
                       write_cta, write_index, write_sting)
from segdefs import snapped  # noqa: E402

SEGMENTS = snapped()  # (global_start, global_end, framing, chapter)

DARK_TEAL = "#2F8FA8"
DARK_ORANGE = "#D4601E"
DEEP_MAGENTA = "#8E2A6F"
CHAPTERS = [
    dict(num="01", title="Meet Hyacinth", color=MAGENTA),
    dict(num="02", title="The fairy godmother", color=DARK_TEAL),
    dict(num="03", title="Not starting over", color=BLUE),
    dict(num="04", title="Three categories", color=DARK_ORANGE),
    dict(num="05", title="100% of your bad days", color=ROSE),
    dict(num="06", title="Your story, your edge", color=DEEP_MAGENTA),
    dict(num="07", title="One step this week", color=SLATE),
]
INK = {0: MAGENTA, 1: "#237A93", 2: BLUE, 3: "#B9500F", 4: "#C13D66", 5: DEEP_MAGENTA, 6: SLATE}
FIXES = {}  # the name, as the ASR spells it -> as it is written (Parakeet spells Hyacinth, Tucker and Laundry Basket right on the cut audio)


def cfg_for(offs):
    segs = []
    for (g0, g1, frame, ch), (m0, m1, gain) in zip(SEGMENTS, offs):
        segs.append(dict(g0=g0, g1=g1, frame=frame, ch=ch, m0=STING + m0, m1=STING + m1,
                         who="host" if frame in ("solo", "host") else "guest"))
    chapters = []
    for k, c in enumerate(CHAPTERS):
        mine = [s for s in segs if s["ch"] == k]
        chapters.append({**c, "t0": mine[0]["m0"], "t1": mine[-1]["m1"]})
    return segs, chapters, offs[-1][1]


# what the recogniser heard on the cut audio -> what was said (checked against the long-file transcript, which hears these words in context)
TEXT_FIXES = {(1, "walk"): "walked", (4, "Wasn't"): "I wasn't", (5, "separate"): "to separate"}   # (segment, heard word) -> what was said
FIX_NTH = {(8, "to", 0): "could"}   # (segment, heard word, n-th occurrence) -> what was said: "or what is it to be?" is "or what it could be?"
DROP = {(8, "is", 0)}   # (segment, heard word, n-th occurrence): words the ASR heard that were not said
MOVE_BACK = set()   # a word stamped just after the cut that is really the last word of the previous segment


def map_words(segs):
    """Caption words for each segment on the recap's clock.

    Both the text and the timing come from a transcription of the cut montage itself (transcripts/montage.json, made by
    `tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json`): the long-file word times drift (a sentence's last word
    is often stamped late, with the pause that follows), the short cut file's do not. A word belongs to the segment whose
    in-point it follows (words are assigned on the cut points, 0.1 s early, so a late-stamped last word stays with its sentence).
    """
    mont = json.load(open(os.path.join(ROOT, "transcripts", "montage.json")))
    out = []
    seen = {}
    for si, s in enumerate(segs):
        m0 = s["m0"] - STING
        m_next = segs[si + 1]["m0"] - STING if si + 1 < len(segs) else 1e9
        for w in mont:
            if m0 - 0.1 <= w["start"] < m_next - 0.1:
                t = w["text"]
                base = t.strip(".,?!")
                nth = seen.get((si, base), 0)
                seen[(si, base)] = nth + 1
                if (si, base, nth) in DROP:
                    continue
                fix = FIX_NTH.get((si, base, nth)) or TEXT_FIXES.get((si, base)) or FIXES.get(base)
                if fix:
                    t = fix + t[len(base):]
                seg = si - 1 if (si, w["text"]) in MOVE_BACK else si
                end_cap = segs[seg]["m1"] + 0.1
                out.append({"text": t, "start": round(w["start"] + STING, 3),
                            "end": round(min(max(w["end"], w["start"] + 0.08) + STING, end_cap), 3), "seg": seg})
    return out


def find_in(words, phrase, seg):
    """(first, last) word index of `phrase` inside segment `seg`."""
    target = [norm(p) for p in phrase.split()]
    idx = [i for i, w in enumerate(words) if w["seg"] == seg]
    for a in range(len(idx) - len(target) + 1):
        if all(norm(words[idx[a + k]]["text"]) == target[k] for k in range(len(target))):
            return idx[a], idx[a + len(target) - 1]
    raise AssertionError(f"phrase {phrase!r} not in segment {seg}")


def at(words, phrase, seg):
    return words[find_in(words, phrase, seg)[0]]["start"]


def end_of(words, phrase, seg):
    return words[find_in(words, phrase, seg)[1]]["end"]


def main():
    offs = json.load(open(os.path.join(ROOT, "recap", "segments.json")))
    segs, chapters, montage_dur = cfg_for(offs)
    dur = round(STING + montage_dur + CTA_LEN, 3)
    out = os.path.join(ROOT, "recap")
    os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
    words = map_words(segs)
    sfx = Sfx()
    b = Beats(dur, sfx)
    ch = chapters
    S = segs  # S[0] Cheryl introduces Hyacinth, S[1..3] the friend's living room and the fairy godmother, S[4] not starting over, S[5] the three categories,
    #           S[6] a hundred percent of your bad days, S[7] the story is the advantage, S[8] one step, S[9] Cheryl signs off

    # ---- 01 Meet Hyacinth: welcome sticker, then her titles pop in as Cheryl says them
    t0 = ch[0]["t0"]
    t_al, t_la, t_ar, t_th = at(words, "also", 0), at(words, "Laundry", 0), at(words, "U.S.", 0), at(words, "Thank", 0)
    b.sticker(t0 + 0.25, t_al - 0.15, "\U0001F44B\U0001F3FE", "Meet <em>Hyacinth Tucker</em>", MAGENTA, w=900, size=38)
    b.chips(t_al + 0.05, t_th + 0.05, "Also known as\u2026", [(t_la, "The Laundry Fairy Godmother"), (t_ar, "U.S. Army veteran")], MAGENTA, INK[0])
    b.sticker(t_th + 0.1, S[0]["m1"] + 0.1, "\U0001F396\uFE0F", "Thank you <em>for your service</em>", MAGENTA, w=940, size=38)
    b.confetti(at(words, "Godmother", 0) + 0.1, 540, 1000, n=26, spread=380, seed=5, dur=1.5, gain=0.2)

    # ---- 02 the fairy godmother: a friend's living room, "I would pay for it", and the name
    t1 = ch[1]["t0"]
    b.sticker(S[1]["m0"] + 0.2, S[1]["m1"] - 0.05, "\U0001F9FA", "A friend's <em>living room</em>", DARK_TEAL, w=900, size=38)
    b.sticker(S[2]["m0"] + 0.2, S[2]["m1"] - 0.05, "\U0001F4B8", "A friend says: <em>\u201cI would pay for it\u201d</em>", DARK_TEAL, w=1000, size=34)
    b.sticker(S[3]["m0"] + 0.15, S[3]["m1"] - 0.05, "\U0001F9DA\U0001F3FE", "The <em>Laundry Fairy Godmother</em> is born", DARK_TEAL, w=1000, size=34)
    b.confetti(at(words, "fairy", 3) - 0.1, 540, 1000, n=22, spread=380, seed=6, dur=1.4, gain=0.16)

    # ---- 03 not starting over
    t2 = ch[2]["t0"]
    t_js = at(words, "I was just", 4)
    t_an = at(words, "And all", 4)
    b.quote(S[4]["m0"] + 0.1, t_js - 0.05, "I wasn't <em>starting over.</em>", "Hyacinth Tucker", BLUE, INK[2], size=58)
    b.sticker(t_js, t_an - 0.05, "\U0001F4D6", "Just <em>a different chapter</em>", BLUE, w=940, size=38)
    b.sticker(t_an, S[4]["m1"] + 0.05, "\U0001F9F0", "Years of <em>accumulating capabilities</em>", BLUE, w=1000, size=34)

    # ---- 04 three categories: the three words pop in as she says them, then one card for each
    t3 = ch[3]["t0"]
    t_id, t_ca, t_en = at(words, "identity", 5), at(words, "capability", 5), at(words, "environment", 5)
    t_so = at(words, "So the identity", 5)
    t_and = at(words, "And then the capability", 5)
    t_bu = at(words, "But the environment", 5)
    b.chips(at(words, "three", 5) - 0.3, t_so - 0.1, "Her three categories:", [(t_id, "Identity"), (t_ca, "Capability"), (t_en, "Environment")], DARK_ORANGE, INK[3])
    b.sticker(t_so, t_and - 0.05, "\U0001FA9E", "Identity: <em>how you see yourself</em>", DARK_ORANGE, w=960, size=36)
    b.sticker(t_and, t_bu - 0.05, "\U0001F6E0\uFE0F", "Capability: <em>what you're equipped to do</em>", DARK_ORANGE, w=1000, size=33)
    b.sticker(t_bu, S[5]["m1"] + 0.05, "\U0001F331", "Environment: <em>room to flourish</em>", DARK_ORANGE, w=960, size=36)

    # ---- 05 a hundred percent of your bad days
    t4 = ch[4]["t0"]
    t_hp = at(words, "100% of your bad days.", 6)
    t_ye = at(words, "you are still here.", 6)
    b.sticker(S[6]["m0"] + 0.2, t_hp - 0.7, "\U0001F4AA\U0001F3FE", "Her reminder <em>to herself</em>", ROSE, w=900, size=38)
    b.quote(t_hp - 0.65, t_ye - 0.1, "You have lived through <em>100% of your bad days.</em>", "Hyacinth Tucker", ROSE, INK[4], size=50)
    b.sticker(t_ye, S[6]["m1"] + 0.1, "\u2728", "<em>You are still here</em>", ROSE, w=900, size=38)
    b.confetti(t_ye + 0.1, 540, 1000, n=26, spread=380, seed=8, dur=1.5, gain=0.18)

    # ---- 06 your story, your edge
    t5 = ch[5]["t0"]
    t_al2 = at(words, "All these parts", 7)
    t_so2 = at(words, "So, your uniqueness", 7)
    b.sticker(S[7]["m0"] + 0.2, t_al2 - 0.05, "\U0001F4BC", "What's your <em>competitive advantage?</em>", DEEP_MAGENTA, w=1000, size=34)
    b.quote(t_al2 - 0.05, t_so2 - 0.1, "All these parts of my story <em>are my competitive advantage.</em>", "Hyacinth Tucker", DEEP_MAGENTA, INK[5], size=46)
    b.sticker(t_so2, S[7]["m1"] + 0.1, "\U0001F50E", "Your uniqueness <em>may be hiding in your story</em>", DEEP_MAGENTA, w=1000, size=33)

    # ---- 07 one step this week
    t6 = ch[6]["t0"]
    t_bt = at(words, "But if you're doing", 8)
    b.sticker(S[8]["m0"] + 0.2, at(words, "Because you could", 8) - 0.05, "\U0001F9ED", "Her one step: <em>picture your reinvention</em>", SLATE, w=1000, size=34)
    b.quote(t_bt - 0.1, S[8]["m1"] + 0.15, "In five years from now, <em>is that where you want to be?</em>", "Hyacinth Tucker", SLATE, INK[6], size=44)
    b.sticker(S[9]["m0"] + 0.4, S[9]["m1"] - 0.05, "\u2728", "See you <em>next time</em>", SLATE, w=900, size=36)
    b.confetti(ch[6]["t1"] - 2.2, 540, 1000, n=32, spread=380, seed=9, dur=1.5, gain=0.2)

    heroes = [find_in(words, "Laundry Fairy Godmother,", 0),
              find_in(words, "U.S. Army veteran.", 0),
              find_in(words, "clothes everywhere.", 1),
              find_in(words, "I would pay for it.", 2),
              find_in(words, "became her fairy godmother.", 3),
              find_in(words, "iwasn't starting over,", 4),   # "I wasn't" is one caption token (see TEXT_FIXES)
              find_in(words, "a different chapter", 4),
              find_in(words, "accumulating capabilities.", 4),
              find_in(words, "identity, capability, and environment.", 5),
              find_in(words, "100% of your bad days.", 6),
              find_in(words, "you are still here.", 6),
              find_in(words, "are my competitive advantage.", 7),
              find_in(words, "hiding in the parts of your story", 7),
              find_in(words, "is that where you want to be?", 8),
              find_in(words, "what makes you happy?", 8),
              find_in(words, "we'll see you.", 9)]
    heroes = sorted(set(heroes))
    groups = build_groups(words, heroes)
    for g in groups:
        if g["hero"]:
            sfx.add(g["start"] + 0.02, "thud", 0.14)
    # chapter flood wipes, slam thuds, the sting and the call to action
    for k, c in enumerate(chapters):
        if k:
            sfx.add(c["t0"] - 0.2, "whoosh", 0.22)
        sfx.add(c["t0"] + 0.02, "thud", 0.18)
    sfx.add(0.55, "whoosh", 0.2)
    sfx.add(1.0, "shimmer", 0.16)
    sfx.add(0.85, "thud", 0.2)
    sfx.add(dur - CTA_LEN - 1.0, "swell", 0.2)
    sfx.add(dur - CTA_LEN - 0.1, "thud", 0.26)
    sfx.add(dur - CTA_LEN + 0.6, "shimmer", 0.2)
    sfx.add(dur - CTA_LEN + 1.45, "pop_high", 0.22)

    punches = [(c["t0"] + 1.3, c["t0"] + 4.3, 1.06) for c in chapters[1:]]
    bubble = []   # while the guest is on the big frame, the host's face rides on its bottom-right corner as a circle
    for sg in segs:
        if sg["frame"] == "guest":
            if bubble and abs(bubble[-1][1] - sg["m0"]) < 0.05:
                bubble[-1][1] = sg["m1"]
            else:
                bubble.append([sg["m0"], sg["m1"]])
    cfg = dict(dur=dur, montage_dur=montage_dur, chapters=chapters, segments=segs, words=words, groups=groups,
               punches=punches, music_vol=1.0, bubble=bubble, bubble_name="CHERYL")

    write_backdrop(cfg, out)
    write_chapters(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, b)
    write_sting(cfg, out)
    write_cta(cfg, out)
    write_index(cfg, out)
    for name in ("hyperframes.json", "AGENTS.md", "CLAUDE.md", "package.json"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": "recap", "name": "S4E9 recap reel"}))
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    for name in ("gsap.min.js", "logo.png"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, "assets", name))

    # backing track (the ElevenLabs bed, ducked under the voice) + soft sound effects
    from recap_audio import write_music, write_sfx
    write_music(os.path.join(out, "assets"), dur, os.path.join(out, "assets", "montage.mp4"), STING)
    write_sfx(os.path.join(out, "assets", "sfx.m4a"), dur, sfx.events)
    json.dump({"dur": dur, "chapters": chapters, "words": words, "groups": groups, "sfx": sfx.events},
              open(os.path.join(out, "build_report.json"), "w"))
    print(f"recap: {dur:.2f}s total (sting {STING}s + montage {montage_dur:.2f}s + cta {CTA_LEN}s), "
          f"{len(groups)} caption groups, {len(sfx.events)} sfx")


if __name__ == "__main__":
    main()
