#!/usr/bin/env python3
"""The 30-second Episode Seven trailer as data: lines, cuts, music and sound cues.  The picture (js/trailer.js), the mix (mix_trailer.py)
and the captions all read this one file, so a change here moves everything together.
  python3 trailer_spec.py <media_dir>     writes <media_dir>/trailer.json and copies the series lockup beside it"""
import json, shutil, sys
from pathlib import Path

DUR, FPS = 30.0, 30
DROP = 13.5        # the theme's chorus lands (a bar line)
J2 = 19.073        # second join: the theme's last break, two bars after the drop
RETURN = 21.163    # the voices return in the theme
HIT = 26.736       # the theme's final hit: the series lockup lands on it
STOPBAR = 11.334   # the instrumental stops here until the drop, so her line sits in silence
# instrumental verse into its stop bar, then the chorus, then the last break (the two theme files are different arrangements: joined at bar lines, never layered)
MUSIC = [(0.0, DROP, "inst", 59.466 - DROP), (DROP, J2, "voc", 57.957 - DROP), (J2, DUR, "voc", 172.362 - J2)]

# her lines: (id, narration file, in, out, where it starts in the trailer, caption, [(word as lettered, its time in the file)])
LINES = [
    ("laugh", "b00", .08, 3.50, .45, "A laugh can change the atmosphere of a conversation.",
     [("A", .14), ("LAUGH", .30), ("CAN", .78), ("CHANGE", 1.02), ("THE", 1.42), ("ATMOSPHERE", 1.58), ("OF", 2.30), ("A", 2.46), ("CONVERSATION.", 2.62)]),
    ("comedy", "b00", 19.62, 24.46, 4.55, "Her comedy is direct, personal, and unmistakably her own.",
     [("HER", 19.69), ("COMEDY", 19.81), ("IS", 20.37), ("DIRECT,", 20.52), ("PERSONAL,", 21.55), ("AND", 22.49), ("UNMISTAKABLY", 22.78), ("HER", 23.76), ("OWN.", 24.00)]),
    ("here", "b00", 58.12, 59.78, 11.40, "There will be laughter here.",
     [("THERE", 58.20), ("WILL", 58.42), ("BE", 58.60), ("LAUGHTER", 58.76), ("HERE", 59.28)]),
    ("joy", "b05", 60.68, 64.55, 19.35, "Where is there room for joy in the life you are building now?",
     [("Where", 60.75), ("is", 61.00), ("there", 61.24), ("room", 61.48), ("for", 61.80), ("joy", 62.04), ("in", 62.60), ("the", 62.84), ("life", 63.00), ("you", 63.32), ("are", 63.48), ("building", 63.64), ("now?", 64.20)]),
    ("story", "title", 4.40, 7.02, 23.86, "And this is the story of Ms. Pat.",
     [("And", 4.46), ("this", 4.68), ("is", 4.94), ("the", 5.36), ("story", 5.52), ("of", 6.00), ("Ms.", 6.20), ("Pat.", 6.50)]),
]

# the cuts: (start, scene, join from the shot before)
SHOTS = [
    (0.0, "laugh", "cut"), (4.46, "direct", "flash"), (6.42, "personal", "paper"), (7.62, "own", "pull"),
    (10.71, "here", "black"),
    (DROP, "standup", "flash"), (14.895, "rabbit", "pull"), (16.29, "show", "paper"), (17.686, "settles", "flash"),
    (J2, "question", "shard"), (23.72, "card", "cross"), (HIT, "lockup", "flash"),
]

CARD = dict(kicker="EPISODE SEVEN", name="MS. PAT", title="Finding Joy in the Life She Built")

# sound cues: (where the sound's own sync point falls, sfx-kit id, level in dB, playback rate)
SFX = [
    (.06, "foley-glass-slide", -24, .8), (.67, "shimmer-medium-bright", -25, 1.0),
    (4.46, "mechanical-shutter-light", -23, 1.0), (4.60, "foley-wood-slide", -24, .9), (5.38, "impact-light-firm", -20, .9),
    (6.42, "props-page-turn", -23, 1.0), (6.48, "foley-wood-touch", -20, 1.0),
    (7.62, "swish-medium", -23, .9), (7.75, "swish-soft", -27, 1.05), (8.93, "impact-light-firm", -21, 1.0),
    (10.71, "boom-hit-soft", -22, .8),
    (DROP, "boom-hit-soft", -15, 1.0), (DROP + .02, "shimmer-short-bright", -24, 1.0),
    (14.895, "swish-medium", -22, 1.0), (16.29, "props-page-turn", -22, 1.0), (16.45, "impact-light-firm", -22, 1.0),
    (17.686, "mechanical-shutter-light", -22, 1.0), (17.72, "shimmer-short-sparkle", -26, 1.0),
    (J2, "foley-glass-slide", -22, .9), (20.69, "shimmer-long-soft", -24, 1.0),
    (23.76, "whoosh-medium-soft", -25, .95), (HIT, "boom-hit-soft", -23, 1.0), (HIT + .05, "shimmer-long-bright", -23, 1.0), (27.7, "shimmer-long-soft", -27, .9),
]
# chisel taps on the stone, one to a word
SFX += [(11.40 + (t - 58.12), "foley-wood-touch", -19, 1.25 + .05 * i) for i, (_, t) in enumerate(LINES[2][6])]


def data():
    lines = [dict(id=i, file=f, t_in=a, t_out=b, at=t, text=c, words=[[w, round(t + (x - a), 3)] for w, x in ws], end=round(t + (b - a), 3))
             for i, f, a, b, t, c, ws in LINES]
    shots = [dict(t0=t, s=s, tr=j, t1=SHOTS[k + 1][0] if k + 1 < len(SHOTS) else DUR) for k, (t, s, j) in enumerate(SHOTS)]
    return dict(dur=DUR, fps=FPS, drop=DROP, j2=J2, ret=RETURN, hit=HIT, stopbar=STOPBAR, lines=lines, shots=shots, card=CARD)


if __name__ == "__main__":
    media = Path(sys.argv[1]); (media / "tr").mkdir(parents=True, exist_ok=True)
    (media / "trailer.json").write_text(json.dumps(data(), indent=1))
    kit = Path(__file__).resolve().parents[2] / "brand/kit/logos-svg"
    shutil.copy(kit / "ICONIC_logo_tagline_presented-by_for-dark-bg.svg", media / "tr/lockup.svg")   # outlines only, so it stays sharp at any size
    print("wrote", media / "trailer.json")
