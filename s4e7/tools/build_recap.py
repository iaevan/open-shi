#!/usr/bin/env python3
"""Build the S4E7 recap reel (9:16, ~115 s) as a HyperFrames project in s4e7/recap/.

    python3 -I tools/segdefs.py           # the cut points (set by hand on the audio)
    python3 -I tools/prepare_recap.py     # cut the montage clip (needs ffmpeg + .cache/episode.mp4)
    python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
    python3 -I tools/build_recap.py       # write index.html, compositions/, backing track + sound effects

Episode 7: "The Art of Simplicity", host Andrea Harrison, guest Dr. Kudzai Dombo (board certified OBGYN and menopause specialist).
SEGMENTS come from tools/segdefs.py. Who speaks in each was checked on the video (the tiles) and by reading the transcript.
Dr. Kudzai's picture freezes in short stretches of the recording; every segment where she is on screen was chosen outside them (tools/freeze_scan.py).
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
    dict(num="01", title="Meet Dr. Kudzai", color=MAGENTA),
    dict(num="02", title="Your body isn't failing you", color=DARK_TEAL),
    dict(num="03", title="What the data shows", color=BLUE),
    dict(num="04", title="Go in prepared", color=DARK_ORANGE),
    dict(num="05", title="At least 100 symptoms", color=ROSE),
    dict(num="06", title="Name it out loud", color=DEEP_MAGENTA),
    dict(num="07", title="A beautiful journey", color=SLATE),
]
INK = {0: MAGENTA, 1: "#237A93", 2: BLUE, 3: "#B9500F", 4: "#C13D66", 5: DEEP_MAGENTA, 6: SLATE}
FIXES = {"Kudze": "Kudzai"}  # the name, as the ASR spells it -> as it is written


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


TEXT_FIXES = {}  # (segment, heard word) -> what was said
FIX_NTH = {(4, "and", 1): "on"}  # (segment, heard word, n-th occurrence) -> what was said ("last longer, on average, 10 years")
DROP = {(1, "board", 0)}  # (segment, heard word, n-th occurrence): words the ASR heard that were not said (a doubled "board" on the jump-cut file)
MOVE_BACK = set()  # a word stamped just after the cut that is really the last word of the previous segment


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
    S = segs  # S[0..1] Andrea introduces Dr. Kudzai, S[2..3] your body isn't failing you, S[4] the data, S[5] go in prepared, S[6..8] 30 / 100 symptoms,
    #           S[9] name it out loud, S[10..11] a beautiful journey, S[12] Andrea signs off

    # ---- 01 Meet Dr. Kudzai: welcome sticker, then her credentials pop in as Andrea says them
    t0 = ch[0]["t0"]
    t_bo, t_me, t_gl = at(words, "certified", 1), at(words, "menopause", 1), at(words, "global", 1)
    b.sticker(t0 + 0.25, S[0]["m1"] - 0.05, "\U0001F44B\U0001F3FE", "Welcome, <em>Dr. Kudzai Dombo</em>", MAGENTA, w=980, size=36)
    b.confetti(t_bo - 0.1, 540, 1000, n=26, spread=380, seed=5, dur=1.5, gain=0.2)
    b.chips(t_bo - 0.45, ch[0]["t1"] - 0.1, "She is\u2026", [(t_bo, "Board certified OBGYN"), (t_me, "Menopause specialist"), (t_gl, "A global view of care")], MAGENTA, INK[0])

    # ---- 02 your body isn't failing you
    t1 = ch[1]["t0"]
    t_body = at(words, "body", 2)
    b.sticker(t1 + 0.25, t_body - 0.95, "\U0001F90D", "<em>Hormones aren't for everyone</em>", DARK_TEAL, w=980, size=34)
    b.quote(t_body - 0.9, S[2]["m1"] - 0.05, "Your body <em>isn't failing you.</em>", "Dr. Kudzai Dombo", DARK_TEAL, INK[1], size=58)
    b.sticker(S[3]["m0"] + 0.15, S[3]["m1"] - 0.05, "\U0001F33F", "No <em>doom and gloom</em>", DARK_TEAL, w=900, size=40)
    b.confetti(ch[1]["t1"] - 1.6, 540, 1000, n=22, spread=380, seed=6, dur=1.4, gain=0.16)

    # ---- 03 what the data shows
    t2 = ch[2]["t0"]
    t_12, t_sev, t_ten = at(words, "1.2", 4), at(words, "severe", 4), at(words, "10", 4)
    b.sticker(t2 + 0.25, t_12 - 1.0, "\U0001F52C", "Findings from the <em>SWAN study</em>", BLUE, w=980, size=34)
    b.stat(t_12 - 0.9, t_sev - 0.15, "\u23F3", "1.2 yrs", "earlier into menopause, on average", BLUE, INK[2], t_big=t_12 - 0.3)
    b.stat(t_ten - 1.2, ch[2]["t1"] - 0.1, "\U0001F4CA", "10 vs 6.5", "years of symptoms, on average", BLUE, INK[2], t_big=t_ten - 0.35)

    # ---- 04 go in prepared
    t3 = ch[3]["t0"]
    t_imp = at(words, "important", 5)
    b.sticker(t3 + 0.3, t_imp - 0.15, "\U0001FA7A", "At your next <em>appointment</em>", DARK_ORANGE, w=940, size=38)
    b.quote(t_imp - 0.1, ch[3]["t1"] - 0.1, "Go in <em>as prepared as you can.</em>", "Dr. Kudzai Dombo", DARK_ORANGE, INK[3], size=52)

    # ---- 05 at least 100 symptoms
    t4 = ch[4]["t0"]
    b.sticker(S[6]["m0"] + 0.3, S[6]["m1"] - 0.05, "\U0001F4DD", "A friend's list: <em>30 symptoms</em>", ROSE, w=980, size=34)
    t_least = at(words, "least", 8)
    b.sticker(S[7]["m0"] - 0.05, t_least - 1.05, "\u2795", "Probably <em>70 more</em>", ROSE, w=900, size=40)
    b.stat(t_least - 1.0, S[8]["m1"] - 0.05, "\U0001F4AF", "100+", "symptoms, to date", ROSE, INK[4], t_big=t_least - 0.6)

    # ---- 06 name it out loud
    t5 = ch[5]["t0"]
    t_bec = at(words, "Because", 9)
    b.sticker(t5 + 0.3, t_bec - 1.15, "\U0001F5E3\uFE0F", "Saying it out loud <em>gives other women power</em>", DEEP_MAGENTA, w=1000, size=32)
    b.quote(t_bec - 1.1, ch[5]["t1"] - 0.02, "You can't get help <em>if you don't name it.</em>", "Dr. Kudzai Dombo", DEEP_MAGENTA, INK[5], size=52)

    # ---- 07 a beautiful journey
    t6 = ch[6]["t0"]
    t_it = at(words, "It", 11)
    b.sticker(t6 + 0.3, S[10]["m1"] - 0.05, "\U0001F338", "Sis, it's <em>a beautiful journey</em>", SLATE, w=940, size=38)
    b.sticker(S[11]["m0"] + 0.2, t_it - 0.2, "\U0001F46D\U0001F3FE", "Fun with <em>other women</em>", SLATE, w=900, size=40)
    b.quote(t_it - 0.15, S[11]["m1"] - 0.05, "It can be <em>the best time of your life.</em>", "Dr. Kudzai Dombo", SLATE, INK[6], size=46)
    b.sticker(S[12]["m0"] + 0.15, S[12]["m1"] - 0.05, "\u2728", "Stay <em>bold, brilliant, beautiful</em>", SLATE, w=980, size=34)
    b.confetti(ch[6]["t1"] - 2.2, 540, 1000, n=32, spread=380, seed=9, dur=1.5, gain=0.2)

    heroes = [find_in(words, "Dr. Kudzai Dombo.", 0),
              find_in(words, "menopause specialist.", 1),
              find_in(words, "your body isn't failing you.", 2),
              find_in(words, "doom and gloom.", 3),
              find_in(words, "1.2 years earlier.", 4),
              find_in(words, "as prepared as you can.", 5),
              find_in(words, "at least a hundred.", 8),
              find_in(words, "you can't get help if you don't name it.", 9),
              find_in(words, "a beautiful journey.", 10),
              find_in(words, "the best time of your life.", 11),
              find_in(words, "stay bold, stay brilliant, stay beautiful.", 12)]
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
               punches=punches, music_vol=1.0, bubble=bubble, bubble_name="ANDREA")

    write_backdrop(cfg, out)
    write_chapters(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, b)
    write_sting(cfg, out)
    write_cta(cfg, out)
    write_index(cfg, out)
    for name in ("hyperframes.json", "AGENTS.md", "CLAUDE.md", "package.json"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": "recap", "name": "S4E7 recap reel"}))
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
