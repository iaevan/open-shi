#!/usr/bin/env python3
"""Build the S4E4 recap reel (9:16, ~115 s) as a HyperFrames project in s4e4/recap/.

    python3 -I tools/segdefs.py           # snap the cut points onto the audio (cached)
    python3 -I tools/prepare_recap.py     # cut the montage clip (needs ffmpeg + .cache/episode.mp4)
    python3 -I tools/build_recap.py       # write index.html, compositions/, backing track + sound effects

Episode 4: "The Art of Restoring Your Energy", host Cheryl Pullins, guest Michelle McCoy (Treasured Wellness).
SEGMENTS come from tools/segdefs.py. Who speaks in each was checked by reading the transcript and by voice (verify_speakers).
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
    dict(num="01", title="Meet Michelle", color=MAGENTA),
    dict(num="02", title="Her Psalm 23 moment", color=BLUE),
    dict(num="03", title="More than functioning", color=DARK_ORANGE),
    dict(num="04", title="Common isn't normal", color=ROSE),
    dict(num="05", title="Start with one thing", color=DARK_TEAL),
    dict(num="06", title="Start at night", color=SLATE),
    dict(num="07", title="Water first", color=DEEP_MAGENTA),
]
INK = {0: MAGENTA, 1: BLUE, 2: "#B9500F", 3: "#C13D66", 4: "#237A93", 5: SLATE, 6: DEEP_MAGENTA}
FIXES = {}  # nothing to correct in this transcript's captions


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


TEXT_FIXES = {(9, "But"): "That's", (2, "he"): "He"}  # (segment, heard word) -> what she said
MOVE_BACK = {(12, "for,")}  # a word stamped just after the cut that is really the last word of the previous segment


def map_words(segs):
    """Caption words for each segment on the recap's clock.

    Both the text and the timing come from a transcription of the cut montage itself (transcripts/montage.json, made by
    `tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json`): the long-file word times drift (a sentence's last word
    is often stamped late, with the pause that follows), the short cut file's do not. A word belongs to the segment whose
    in-point it follows (words are assigned on the cut points, 0.1 s early, so a late-stamped last word stays with its sentence).
    """
    mont = json.load(open(os.path.join(ROOT, "transcripts", "montage.json")))
    out = []
    for si, s in enumerate(segs):
        m0 = s["m0"] - STING
        m_next = segs[si + 1]["m0"] - STING if si + 1 < len(segs) else 1e9
        for w in mont:
            if m0 - 0.1 <= w["start"] < m_next - 0.1:
                t = w["text"]
                base = t.strip(".,?!")
                fix = TEXT_FIXES.get((si, base)) or FIXES.get(base)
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
    S = segs  # S[0] intro, S[1..2] stove / psalm, S[3..4] flourish / pushing, S[5] common, S[6..7] one thing / seven days,
    #           S[8..9] calm morning / psalm 4:8, S[10] Cheryl's question, S[11..12] water

    # ---- 01 Meet Michelle: welcome sticker, then her credentials pop in as Cheryl says them
    t0 = ch[0]["t0"]
    b.sticker(t0 + 0.4, t0 + 4.6, "👋🏾", "Welcome, <em>Michelle McCoy</em>", MAGENTA, w=960, size=38)
    b.confetti(at(words, "Wellness.", 0) - 0.1, 540, 1000, n=30, spread=380, seed=5, dur=1.5, gain=0.2)
    t_bc, t_hc, t_fs = at(words, "board-certified", 0), at(words, "health", 0), at(words, "high-functioning", 0)
    b.chips(t_bc - 0.35, ch[0]["t1"] - 0.1, "She is a…", [(t_bc, "Board-certified"), (t_hc, "Health coach"), (t_fs, "Fatigue strategist")],
            MAGENTA, INK[0])

    # ---- 02 her Psalm 23 moment
    t1 = ch[1]["t0"]
    b.sticker(t1 + 0.6, t1 + 4.8, "🍳", "One night, <em>at the stove</em>", BLUE, w=860, size=40)
    t_ps = at(words, "Psalm", 2)
    b.quote(t_ps - 3.0, ch[1]["t1"] - 0.1, "My own <em>Psalm 23</em> moment.", "Michelle McCoy", BLUE, INK[1], size=58)

    # ---- 03 more than functioning
    t2 = ch[2]["t0"]
    b.sticker(t2 + 0.3, S[3]["m1"] - 0.05, "🌴", "Functioning ≠ <em>flourishing</em>", DARK_ORANGE, w=940, size=40)
    t_lead, t_sus, t_dep = at(words, "leadership.", 4), at(words, "sustainable.", 4), at(words, "depletion", 4)
    b.chips(at(words, "pushing", 4) - 0.35, ch[2]["t1"] - 0.1, "Pushing through is…",
            [(t_lead - 0.3, "Not leadership"), (t_sus - 0.3, "Not sustainable"), (t_dep, "Depletion with a badge of honor")],
            DARK_ORANGE, INK[2])

    # ---- 04 common isn't normal
    t3 = ch[3]["t0"]
    b.sticker(t3 + 0.35, t3 + 4.9, "🩺", "Common doesn't mean <em>normal</em>", ROSE, w=960, size=38)
    t_labs = at(words, "labs", 5)
    b.quote(t_labs - 0.8, ch[3]["t1"] - 0.1, "Just because your labs look fine <em>doesn't mean you are fine.</em>", "Michelle McCoy", ROSE, INK[3], size=46)
    b.confetti(ch[3]["t1"] - 1.9, 540, 1000, n=26, spread=380, seed=7, dur=1.4, gain=0.18)

    # ---- 05 start with one thing
    t4 = ch[4]["t0"]
    b.sticker(t4 + 0.7, S[6]["m1"] + 0.6, "📝", "Pick <em>one thing</em> to notice", DARK_TEAL, w=900, size=40)
    t_seven = at(words, "seven", 7)
    b.stat(t_seven - 1.0, ch[4]["t1"] - 0.05, "📅", "7 days", "Write it down, every day", DARK_TEAL, INK[4], t_big=t_seven - 0.75)

    # ---- 06 start at night
    t5 = ch[5]["t0"]
    b.sticker(S[8]["m0"] + 0.5, S[8]["m1"] - 0.05, "🌙", "Calm morning? <em>Start at night</em>", SLATE, w=960, size=36)
    b.quote(at(words, "peace", 9) - 0.6, ch[5]["t1"] - 0.1, "In peace I will <em>lie down and sleep.</em>", "Psalm 4:8", SLATE, INK[5], size=54)

    # ---- 07 water first
    t6 = ch[6]["t0"]
    b.sticker(S[10]["m0"] + 0.5, S[10]["m1"] - 0.1, "🗓️", "One <em>manageable action</em> this week", DEEP_MAGENTA, w=960, size=36)
    t_w = at(words, "water", 11)
    b.sticker(t_w - 0.15, S[11]["m1"] - 0.05, "💧", "Water <em>before coffee</em>", DEEP_MAGENTA, w=860, size=42)
    b.sticker(S[12]["m0"] + 0.2, S[12]["m1"] - 0.05, "☀️", "First thing, <em>every morning</em>", DEEP_MAGENTA, w=900, size=40)
    b.confetti(ch[6]["t1"] - 2.0, 540, 1000, n=32, spread=380, seed=9, dur=1.5, gain=0.2)

    heroes = [find_in(words, "high-functioning fatigue strategist.", 0),
              find_in(words, "God really got a hold of me.", 2),
              find_in(words, "Lie down.", 2),
              find_in(words, "functioning and flourishing.", 3),
              find_in(words, "not leadership.", 4),
              find_in(words, "badge of honor title,", 4),
              find_in(words, "common doesn't mean it's normal.", 5),
              find_in(words, "doesn't mean you are fine.", 5),
              find_in(words, "every day for seven days.", 7),
              find_in(words, "start at night.", 8),
              find_in(words, "lie down and sleep.", 9),
              find_in(words, "water before coffee,", 11),
              find_in(words, "when you wake up.", 12)]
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
    cfg = dict(dur=dur, montage_dur=montage_dur, chapters=chapters, segments=segs, words=words, groups=groups,
               punches=punches, music_vol=1.0)

    write_backdrop(cfg, out)
    write_chapters(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, b)
    write_sting(cfg, out)
    write_cta(cfg, out)
    write_index(cfg, out)
    for name in ("hyperframes.json", "AGENTS.md", "CLAUDE.md", "package.json"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": "recap", "name": "S4E4 recap reel"}))
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    for name in ("gsap.min.js", "logo.png"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, "assets", name))

    # backing track (ducked under the voice) + soft sound effects
    from recap_audio import write_music, write_sfx
    write_music(os.path.join(out, "assets"), dur, os.path.join(out, "assets", "montage.mp4"), STING)
    write_sfx(os.path.join(out, "assets", "sfx.m4a"), dur, sfx.events)
    json.dump({"dur": dur, "chapters": chapters, "words": words, "groups": groups, "sfx": sfx.events},
              open(os.path.join(out, "build_report.json"), "w"))
    print(f"recap: {dur:.2f}s total (sting {STING}s + montage {montage_dur:.2f}s + cta {CTA_LEN}s), "
          f"{len(groups)} caption groups, {len(sfx.events)} sfx")


if __name__ == "__main__":
    main()
