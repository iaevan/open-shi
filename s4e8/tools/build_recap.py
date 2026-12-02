#!/usr/bin/env python3
"""Build the S4E8 recap reel (9:16, ~120 s) as a HyperFrames project in s4e8/recap/.

    python3 -I tools/segdefs.py           # the cut points (set by hand on the audio)
    python3 -I tools/prepare_recap.py     # cut the montage clip (needs ffmpeg + .cache/episode.mp4)
    python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
    python3 -I tools/build_recap.py       # write index.html, compositions/, backing track + sound effects

Episode 8: "The Art of Giving", host Andrea Harrison, guest Brigadier General (Ret.) Twanda Young (leadership coach, author, CEO of LT3 Leadership Solutions).
SEGMENTS come from tools/segdefs.py. Who speaks in each was checked on the video (the tiles) and by reading the transcript.
General Young's picture freezes in stretches of the recording; every segment where she is on screen was chosen outside them (tools/freeze_scan.py).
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
    dict(num="01", title="Meet General Young", color=MAGENTA),
    dict(num="02", title="A cross, and a foundation", color=DARK_TEAL),
    dict(num="03", title="Give yourself grace", color=BLUE),
    dict(num="04", title="Be real", color=DARK_ORANGE),
    dict(num="05", title="What's your name?", color=ROSE),
    dict(num="06", title="Giving beyond money", color=DEEP_MAGENTA),
    dict(num="07", title="Hold the key", color=SLATE),
]
INK = {0: MAGENTA, 1: "#237A93", 2: BLUE, 3: "#B9500F", 4: "#C13D66", 5: DEEP_MAGENTA, 6: SLATE}
FIXES = {"Tawanda": "Twanda"}  # the name, as the ASR spells it -> as it is written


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
FIX_NTH = {}  # (segment, heard word, n-th occurrence) -> what was said
DROP = set()  # (segment, heard word, n-th occurrence): words the ASR heard that were not said
MOVE_BACK = {(8, "go.")}  # a word stamped just after the cut that is really the last word of the previous segment ("...and never let it go.")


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
    S = segs  # S[0] Andrea introduces General Young, S[1] a cross and a foundation, S[2..3] grace, S[4] be real, S[5] what's your name, S[6] giving,
    #           S[7] the key to your destiny, S[8] Andrea signs off

    # ---- 01 Meet General Young: welcome sticker, then her credentials pop in as Andrea says them
    t0 = ch[0]["t0"]
    t_re, t_sh, t_ar, t_th = at(words, "Retired", 0), at(words, "She", 0), at(words, "Army", 0), at(words, "thirty", 0)
    b.sticker(t0 + 0.25, t_sh - 0.55, "\U0001F44B\U0001F3FE", "Welcome, <em>General Young</em>", MAGENTA, w=960, size=38)
    b.confetti(t_re - 0.1, 540, 1000, n=26, spread=380, seed=5, dur=1.5, gain=0.2)
    b.chips(t_sh - 0.4, ch[0]["t1"] - 0.1, "She is\u2026", [(t_ar, "A U.S. Army officer"), (t_th, "33 years of service")], MAGENTA, INK[0])

    # ---- 02 a cross, and a foundation
    t1 = ch[1]["t0"]
    t_cr, t_fa, t_le = at(words, "cross", 1), at(words, "foundation", 1), at(words, "you can always", 1)
    b.sticker(t1 + 0.3, t_cr - 0.45, "\U0001F523", "One symbol <em>of who she is</em>", DARK_TEAL, w=940, size=38)
    b.quote(t_cr - 0.4, t_le - 0.1, "Faith is <em>the foundation.</em>", "Gen. Twanda Young", DARK_TEAL, INK[1], size=58)
    b.sticker(t_le - 0.05, S[1]["m1"] + 0.15, "\U0001F64F\U0001F3FE", "Lean back <em>on faith</em>", DARK_TEAL, w=960, size=38)
    b.confetti(ch[1]["t1"] - 1.8, 540, 1000, n=22, spread=380, seed=6, dur=1.4, gain=0.16)

    # ---- 03 give yourself grace
    t2 = ch[2]["t0"]
    b.quote(S[2]["m0"] + 0.15, S[2]["m1"] - 0.03, "Don't put me <em>on a pedestal.</em>", "Gen. Twanda Young", BLUE, INK[2], size=54)
    b.sticker(S[3]["m0"] + 0.2, S[3]["m1"] - 0.05, "\U0001F90D", "Grace for <em>yourself and others</em>", BLUE, w=940, size=38)

    # ---- 04 be real
    t3 = ch[3]["t0"]
    t_rl, t_rb, t_en, t_ap, t_lo = at(words, "real", 4), at(words, "reliable", 4), at(words, "encouraging", 4), at(words, "approachable", 4), at(words, "loyal", 4)
    b.chips(t_rl - 0.5, ch[3]["t1"] - 0.1, "Her checklist:", [(t_rl, "Real"), (t_rb, "Reliable"), (t_en, "Encouraging"), (t_ap, "Approachable"), (t_lo, "Loyal")], DARK_ORANGE, INK[3])

    # ---- 05 what's your name?
    t4 = ch[4]["t0"]
    t_no = at(words, "No", 5)
    b.sticker(t4 + 0.3, t_no - 0.5, "\U0001F4DE", "Her mom's answer: <em>what's your name?</em>", ROSE, w=1000, size=34)
    b.quote(t_no - 0.45, ch[4]["t1"] - 0.1, "No one gets to <em>determine your destiny.</em>", "Gen. Twanda Young", ROSE, INK[4], size=50)

    # ---- 06 giving beyond money
    t5 = ch[5]["t0"]
    t_co, t_sh, t_br = at(words, "Connecting", 6), at(words, "Sharing", 6), at(words, "brainstorm", 6)
    b.chips(t_co - 0.45, ch[5]["t1"] - 0.1, "Ways to give:", [(t_co, "Connect people to resources"), (t_sh, "Share your perspective"), (t_br, "Help brainstorm an idea")], DEEP_MAGENTA, INK[5])
    b.confetti(ch[5]["t1"] - 2.0, 540, 1000, n=26, spread=380, seed=8, dur=1.5, gain=0.18)

    # ---- 07 hold the key
    t6 = ch[6]["t0"]
    t_ke, t_ho = at(words, "key", 7), at(words, "hold", 7)
    b.sticker(S[7]["m0"] + 0.2, t_ke - 1.4, "\u2728", "Never let anyone <em>take it from you</em>", SLATE, w=980, size=34)
    b.quote(t_ke - 1.35, t_ho - 0.1, "Never give anyone <em>the key to your destiny.</em>", "Gen. Twanda Young", SLATE, INK[6], size=48)
    b.sticker(t_ho - 0.05, S[7]["m1"] + 0.3, "\U0001F511", "You hold that key. <em>Hold it tight.</em>", SLATE, w=980, size=36)
    b.sticker(S[8]["m0"] + 0.5, S[8]["m1"] - 0.05, "\u2728", "Stay <em>bold, brilliant, beautiful</em>", SLATE, w=980, size=34)
    b.confetti(ch[6]["t1"] - 2.2, 540, 1000, n=32, spread=380, seed=9, dur=1.5, gain=0.2)

    heroes = [find_in(words, "retired Brigadier General", 0),
              find_in(words, "thirty three years of military service.", 0),
              find_in(words, "a symbol of who I am,", 1),
              find_in(words, "faith is the foundation", 1),
              find_in(words, "lean back to your faith.", 1),
              find_in(words, "don't put me on a pedestal.", 2),
              find_in(words, "giving myself grace.", 3),
              find_in(words, "be real.", 4),
              find_in(words, "integrity and moral fiber", 4),
              find_in(words, "what's your name?", 5),
              find_in(words, "then act like one.", 5),
              find_in(words, "determine your destiny.", 5),
              find_in(words, "to become better.", 6),
              find_in(words, "the key to your destiny.", 7),
              find_in(words, "hold it tight", 7),
              find_in(words, "stay bold, stay brilliant, stay beautiful.", 8)]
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
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": "recap", "name": "S4E8 recap reel"}))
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
