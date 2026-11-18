#!/usr/bin/env python3
"""Build the S4E6 recap reel (9:16, ~110 s) as a HyperFrames project in s4e6/recap/.

    python3 -I tools/segdefs.py           # the cut points (set by hand on the audio)
    python3 -I tools/prepare_recap.py     # cut the montage clip (needs ffmpeg + .cache/episode.mp4)
    python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
    python3 -I tools/build_recap.py       # write index.html, compositions/, backing track + sound effects

Episode 6: "The Art of Owning Your Brilliance", host Cheryl Pullins, guest Felicia Davis (House of Vocal Empowerment).
SEGMENTS come from tools/segdefs.py. Who speaks in each was checked on the video (the tiles) and by reading the transcript.
Felicia's picture freezes in stretches of the recording; every segment where she is on screen was chosen outside them (tools/freeze_scan.py).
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
    dict(num="01", title="Meet Felicia", color=MAGENTA),
    dict(num="02", title="One more year", color=DARK_ORANGE),
    dict(num="03", title="Who is that?", color=BLUE),
    dict(num="04", title="Every seat has a leader", color=DARK_TEAL),
    dict(num="05", title="Enforce your boundaries", color=ROSE),
    dict(num="06", title="Regulate, communicate, lead", color=DEEP_MAGENTA),
    dict(num="07", title="Stop putting it on pause", color=SLATE),
]
INK = {0: MAGENTA, 1: "#B9500F", 2: BLUE, 3: "#237A93", 4: "#C13D66", 5: DEEP_MAGENTA, 6: SLATE}
FIXES = {}  # nothing to respell: the ASR hears the names right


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


TEXT_FIXES = {(2, "when"): "The"}  # (segment, heard word) -> what was said (the ASR hears "when the second one" after the jump cut)
DROP = set()  # (segment, heard word, n-th occurrence): words the ASR heard that were not said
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
    S = segs  # S[0] Cheryl introduces Felicia, S[1..2] one more year / strokes / walk-talk-write, S[3] "who is that?", S[4] every seat has a leader,
    #           S[5..6] boundaries, S[7] regulate-communicate-lead, S[8..9] iterate / put it on pause (Felicia), S[10] Cheryl: just one thing

    # ---- 01 Meet Felicia: welcome sticker, then her credentials pop in as Cheryl says them
    t0 = ch[0]["t0"]
    t_fo, t_cr, t_jo = at(words, "founder", 0), at(words, "creator", 0), at(words, "John", 0)
    b.sticker(t0 + 0.3, t_fo - 0.45, "\U0001F44B\U0001F3FE", "Welcome, <em>Felicia Davis</em>", MAGENTA, w=960, size=38)
    b.confetti(t_fo - 0.1, 540, 1000, n=28, spread=380, seed=5, dur=1.5, gain=0.2)
    b.chips(t_fo - 0.45, ch[0]["t1"] - 0.1, "She is\u2026", [(t_fo, "Founder, House of Vocal Empowerment"), (t_cr, "Creator of Voice Sovereignty"), (t_jo, "John Maxwell Certified")],
            MAGENTA, INK[0])

    # ---- 02 one more year: the stakes, then the two strokes, then walk / talk / write again
    t1 = ch[1]["t0"]
    t_two = at(words, "two", 1)
    b.sticker(t1 + 0.3, t_two - 1.35, "\U0001F4BC", "Chasing <em>one more year</em>", DARK_ORANGE, w=900, size=40)
    b.stat(t_two - 1.05, S[1]["m1"] - 0.05, "\U0001F6A8", "2", "stress-induced strokes", DARK_ORANGE, INK[1], t_big=t_two - 0.35)
    b.sticker(S[2]["m0"] + 0.3, S[2]["m1"] - 0.05, "\U0001F331", "Learning to <em>walk, talk, write</em> again", DARK_ORANGE, w=1000, size=34)

    # ---- 03 who is that?
    t2 = ch[2]["t0"]
    t_who = at(words, "Who", 3)
    b.sticker(t2 + 0.25, t_who - 1.05, "\U0001F399\uFE0F", "Her voice came back <em>different</em>", BLUE, w=980, size=34)
    b.quote(t_who - 1.0, ch[2]["t1"] - 0.02, "Who <em>is that?</em>", "Felicia Davis", BLUE, INK[2], size=64)

    # ---- 04 every seat has a leader
    t3 = ch[3]["t0"]
    t_ev = at(words, "every", 4)
    b.sticker(t3 + 0.3, t_ev - 0.35, "\U0001F4BA", "No matter what <em>title</em> you hold", DARK_TEAL, w=940, size=38)
    b.quote(t_ev - 0.4, ch[3]["t1"] - 0.1, "Every seat <em>has a leader.</em>", "Felicia Davis", DARK_TEAL, INK[3], size=58)
    b.confetti(ch[3]["t1"] - 1.8, 540, 1000, n=26, spread=380, seed=6, dur=1.4, gain=0.16)

    # ---- 05 boundaries
    t4 = ch[4]["t0"]
    b.sticker(t4 + 0.3, S[5]["m1"] - 0.05, "\U0001F6E1\uFE0F", "Boundaries you <em>will and won't tolerate</em>", ROSE, w=1000, size=33)
    t_enf = at(words, "enforcing", 6)
    b.quote(t_enf - 1.1, ch[4]["t1"] - 0.1, "Are you <em>enforcing</em> them?", "Felicia Davis", ROSE, INK[4], size=56)

    # ---- 06 regulate, communicate, lead
    t5 = ch[5]["t0"]
    t_re, t_co, t_le = at(words, "regulate,", 7), at(words, "communicate,", 7), at(words, "lead.", 7)
    b.chips(t5 + 0.2, ch[5]["t1"] - 0.1, "Three pillars:", [(t_re, "Regulate"), (t_co, "Communicate"), (t_le, "Lead")], DEEP_MAGENTA, INK[5])
    b.confetti(ch[5]["t1"] - 2.0, 540, 1000, n=28, spread=380, seed=8, dur=1.5, gain=0.18)

    # ---- 07 stop putting it on pause
    t6 = ch[6]["t0"]
    t_its = at(words, "It's", 8)
    b.sticker(t6 + 0.3, t_its - 0.2, "\U0001F501", "Iterate your way <em>to success</em>", SLATE, w=940, size=38)
    b.quote(t_its - 0.1, S[8]["m1"] - 0.05, "It's not gonna be perfect, <em>and that is okay.</em>", "Felicia Davis", SLATE, INK[6], size=44)
    b.sticker(S[9]["m0"] + 0.1, S[9]["m1"] - 0.05, "\u23F8\uFE0F", "Stop putting it <em>on pause</em>", SLATE, w=940, size=40)
    b.sticker(S[10]["m0"] + 0.2, S[10]["m1"] - 0.05, "\u261D\U0001F3FE", "Just <em>one thing</em>", SLATE, w=760, size=44)
    b.confetti(ch[6]["t1"] - 2.4, 540, 1000, n=32, spread=380, seed=9, dur=1.5, gain=0.2)

    heroes = [find_in(words, "Felicia Davis,", 0),
              find_in(words, "one more year.", 1),
              find_in(words, "two stress-induced strokes", 1),
              find_in(words, "walk, talk, write,", 2),
              find_in(words, "Who is that?", 3),
              find_in(words, "Every seat has a leader.", 4),
              find_in(words, "will and will not tolerate,", 5),
              find_in(words, "are you enforcing those boundaries?", 6),
              find_in(words, "regulate, communicate, and lead.", 7),
              find_in(words, "and that is okay.", 8),
              find_in(words, "putting on pause.", 9),
              find_in(words, "Just one thing.", 10)]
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
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": "recap", "name": "S4E6 recap reel"}))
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
