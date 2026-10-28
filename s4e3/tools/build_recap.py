#!/usr/bin/env python3
"""Build the S4E3 recap reel (9:16, ~90 s) as a HyperFrames project in s4e3/recap/.

    python3 -I tools/prepare_recap.py     # cut the montage clip (needs ffmpeg + the stitched episode)
    python3 -I tools/build_recap.py       # write index.html, compositions/, music + sound effects

SEGMENTS are (global_start, global_end, framing, chapter) on the stitched 12-chunk episode timeline.
Who is speaking in each was checked by voice (tools/verify_speakers.py) and by reading the transcript.
"""
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from recap_lib import *  # noqa: F401,F403,E402
from recap_lib import (AQUA, BLUE, CREAM, CTA_LEN, MAGENTA, ORANGE, PEACH, PLUM, ROSE, SLATE, STING, Beats, Sfx,  # noqa: E402
                       build_groups, find, norm, t_of, write_backdrop, write_beats, write_captions, write_chapters,
                       write_cta, write_index, write_sting, write_stage)
from sentences import load_all  # noqa: E402

# (start, end, framing, chapter index). framing: solo = host alone full frame; host / guest = that person's tile
SEGMENTS = [
    (41.30, 57.55, "solo", 0),        # Andrea introduces Shawn Cunningham
    (509.95, 522.75, "guest", 1),     # "is your name on this seat?" ... "It was Wolf Blitzer."
    (567.45, 574.60, "guest", 1),     # "I want to be like you" ... "You're going to make it."
    (1059.20, 1067.30, "guest", 2),   # "You have worth, you have value."
    (1404.40, 1417.15, "host", 3),    # Andrea: "I can mentor you, but you've got to drive the bus."
    (1461.75, 1465.35, "host", 3),    # "He believed in me before I believed in myself."
    (1896.05, 1902.15, "guest", 4),   # "I humbled myself to sit down ... with this 20-year-old"
    (2016.75, 2021.90, "guest", 4),   # "Can someone teach me and be willing to do that?"
    (3375.45, 3383.20, "guest", 5),   # "We need to show up for each other, celebrate each other"
]

CHAPTERS = [
    dict(num="01", title="Meet Shawn", color=MAGENTA),
    dict(num="02", title="You're in my seat", color=BLUE),
    dict(num="03", title="You have worth", color="#D4601E"),
    dict(num="04", title="Drive the bus", color="#2F8FA8"),
    dict(num="05", title="Humble yourself", color=ROSE),
    dict(num="06", title="Show up for each other", color=SLATE),
]

FIXES = {"Sean": "Shawn"}  # the stream's speech-to-text hears "Shawn" as "Sean"
INK = {0: MAGENTA, 1: BLUE, 2: "#B9500F", 3: "#237A93", 4: "#C13D66", 5: SLATE}


def cfg_for(offs):
    segs = []
    for (g0, g1, frame, ch), (m0, m1, gain) in zip(SEGMENTS, offs):
        segs.append(dict(g0=g0, g1=g1, frame=frame, ch=ch, m0=STING + m0, m1=STING + m1,
                         who="host" if frame in ("solo", "host") else "guest"))
    chapters = []
    for k, c in enumerate(CHAPTERS):
        mine = [s for s in segs if s["ch"] == k]
        chapters.append({**c, "t0": mine[0]["m0"], "t1": mine[-1]["m1"]})
    montage_dur = offs[-1][1]
    return segs, chapters, montage_dur


def map_words(segs):
    """Transcript words inside each segment, on the recap's clock."""
    allw = load_all()
    out = []
    for si, s in enumerate(segs):
        for w in allw:
            if w["start"] >= s["g0"] - 0.001 and w["start"] < s["g1"] - 0.2:
                t = w["text"]
                base = t.strip(".,?!")
                if base in FIXES:
                    t = FIXES[base] + t[len(base):]
                out.append({"text": t, "start": round(w["start"] - s["g0"] + s["m0"], 3),
                            "end": round(min(w["end"], s["g1"]) - s["g0"] + s["m0"], 3), "seg": si})
    return out


def main():
    offs = json.load(open(os.path.join(ROOT, "recap", "segments.json")))
    segs, chapters, montage_dur = cfg_for(offs)
    dur = round(STING + montage_dur + CTA_LEN, 3)
    out = os.path.join(ROOT, "recap")
    os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
    words = map_words(segs)
    sfx = Sfx()
    b = Beats(dur, sfx)
    T = lambda p, near: t_of(words, p, near)
    ch = chapters

    # ---- 01 Meet Shawn: welcome sticker, then her three roles pop in as Andrea says them
    t0 = ch[0]["t0"]
    b.sticker(t0 + 0.7, t0 + 5.2, "👋🏾", "Welcome, <em>Shawn Cunningham</em>", MAGENTA, w=940, size=38)
    b.confetti(T("Cunningham.", t0 + 4.0) - 0.2, 540, 1000, n=34, spread=380, seed=5, dur=1.5, gain=0.2)
    t_s, t_l, t_b = T("storyteller,", t0 + 7), T("leader,", t0 + 9), T("bridge", t0 + 10)
    b.chips(t_s - 0.35, ch[0]["t1"] - 0.1, "She is a…", [(t_s, "Storyteller"), (t_l, "Leader"), (t_b, "Bridge builder")],
            MAGENTA, INK[0])

    # ---- 02 the seat story
    t1 = ch[1]["t0"]
    b.sticker(t1 + 1.1, t1 + 5.2, "🏛️", "White House intern, <em>press room</em>", BLUE, w=900, size=36)
    t_wolf = T("Blitzer.", t1 + 10)
    b.sticker(t_wolf - 1.0, t_wolf + 3.0, "📺", "Wolf Blitzer · <em>CNN</em>", BLUE, w=780, size=40)
    t_make = T("make", ch[1]["t1"] - 2.0)
    b.quote(t_make - 3.4, ch[1]["t1"] - 0.1, "You’re going to <em>make it.</em>", "Wolf Blitzer, to a young intern", BLUE, INK[1], size=56)

    # ---- 03 you have worth
    t2 = ch[2]["t0"]
    b.quote(t2 + 0.6, ch[2]["t1"] - 0.1, "You have <em>worth.</em> You have <em>value.</em>", "Shawn Cunningham", "#D4601E", INK[2], size=54)

    # ---- 04 drive the bus (Andrea's own mentor story)
    t3 = ch[3]["t0"]
    t_bus = T("drive", t3 + 11)
    bus_seg, bel_seg = segs[4], segs[5]
    b.quote(t_bus - 6.5, bus_seg["m1"] - 0.05, "I can mentor you, but you’ve got to <em>drive the bus.</em>", "A mentor to Andrea", "#2F8FA8", INK[3], size=48)
    b.sticker(bel_seg["m0"] + 0.1, bel_seg["m1"] - 0.05, "💛", "He believed in me <em>before I did</em>", "#2F8FA8", w=900, size=36)

    # ---- 05 humble yourself
    t4 = ch[4]["t0"]
    b.sticker(t4 + 0.9, t4 + 6.0, "🙋🏾‍♀️", "Over 40, learning from a <em>20-year-old</em>", ROSE, w=960, size=34)
    seg4b = [s for s in segs if s["ch"] == 4][1]
    t_hum, t_dk, t_teach = seg4b["m0"] + 0.3, T("don't", seg4b["m0"] + 1.0), T("teach", seg4b["m0"] + 3.5)
    b.chips(seg4b["m0"] + 0.15, ch[4]["t1"] - 0.1, "To keep growing:", [(t_hum, "Humble yourself"), (t_dk, "Say “I don’t know”"), (t_teach, "Ask: teach me")],
            ROSE, INK[4])

    # ---- 06 show up for each other
    t5 = ch[5]["t0"]
    b.quote(t5 + 0.7, ch[5]["t1"] - 0.1, "We need to <em>show up</em> for each other.", "Shawn Cunningham", SLATE, INK[5], size=50)
    b.confetti(ch[5]["t1"] - 2.2, 540, 1000, n=32, spread=380, seed=9, dur=1.5, gain=0.2)

    heroes = [find(words, "make room for others.", t0 + 9)]
    for ph, near in (("Wolf Blitzer.", t1 + 10), ("make it.", ch[1]["t1"] - 2), ("worth,", t2 + 3),
                     ("drive the bus.", t3 + 12), ("before I believed in myself.", ch[3]["t1"] - 2),
                     ("someone teach me", t4 + 9), ("celebrate each other,", t5 + 5)):
        try:
            heroes.append(find(words, ph, near))
        except AssertionError:
            pass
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
               punches=punches, music_vol=0.4)

    write_backdrop(cfg, out)
    write_chapters(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, b)
    write_sting(cfg, out)
    write_cta(cfg, out)
    write_index(cfg, out)
    for name in ("hyperframes.json", "AGENTS.md", "CLAUDE.md", "package.json"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": "recap", "name": "S4E3 recap reel"}))
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    for name in ("gsap.min.js", "logo.png"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, "assets", name))

    # music (dry, ducked under the voice) + sfx
    from synth_audio import voice_activity, write_music, write_sfx
    act = voice_activity(os.path.join(out, "assets", "montage.mp4"), dur - STING)
    act = np.concatenate([np.zeros(int(round(STING / 0.01))), act])[: int(dur / 0.01) + 2]
    write_music(os.path.join(out, "assets", "music.m4a"), dur, 1, activity=act)
    write_sfx(os.path.join(out, "assets", "sfx.m4a"), dur, sfx.events)
    json.dump({"dur": dur, "chapters": chapters, "words": words, "groups": groups, "sfx": sfx.events},
              open(os.path.join(out, "build_report.json"), "w"))
    print(f"recap: {dur:.2f}s total (sting {STING}s + montage {montage_dur:.2f}s + cta {CTA_LEN}s), "
          f"{len(groups)} caption groups, {len(sfx.events)} sfx")


if __name__ == "__main__":
    main()
