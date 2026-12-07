"""The 30-second Episode Five trailer as data: ONE timeline shared by the picture (trailer5.py), the sound (mix_trailer5.py) and the captions
(make_trailer_captions5.py).  Film seconds, 0 .. DUR.  It is cut in the episode's own language: one light table with the tailor's tape of her ages,
the loupe, catalogue labels on paper, a transcript slip typed as she speaks, a double exposure whose window is a word, a stitched gold rule.

The arc: the table light flickers on over the tape at 70 (the host: "At seventy..."), glides to 71 and the Matriarch cover ("At seventy-one..."), then the
camera rewinds along the tape to 32 and Headliners ("...a boss in her own right.") while the music stops dead; the sung hook drops ("Unapologetically
iconic, her fire divine") over four cuts on the beat; the song breaks and Tina Knowles herself says "I am 70 and I just learned that I am enough" on a slip
lying across the tape at 70; the host asks "Ladies, who says our best years have to be behind us?" as the camera pulls back over the whole table; the
song's final hit cuts to the stitched end card.

Music: the official theme "She Is Unapologetically Iconic".  The two supplied versions are different arrangements (they cannot be layered), so they are
joined only at bar lines: the instrumental to its own stop bar (silent), the vocal version's first chorus on the downbeat after it, then the vocal
version's last break, return and final hit.  Beat grids from librosa (theme 86 bpm)."""
import json, os
from e5common import EP, ASR, INTERVIEWS, OPEN_MP3

FPS = 30; DUR = 30.0
INST = f"{EP}/trailer/a/inst48.wav"; VOC = f"{EP}/trailer/a/voc48.wav"            # 48 kHz stereo decodes of the two official files
# music: (film t0, film t1, file, file second at film t0)
DROP = 13.5; J2 = 19.073; RETURN = 21.163; HIT = 26.736
MUSIC = [(0.0, DROP, "inst", 59.466 - DROP),                                     # instrumental 45.97 .. 59.47: verse, then its stop bar (silent from 57.3)
         (DROP, J2, "voc", 57.957 - DROP),                                         # vocal 57.96: "Unapologetically iconic, her fire divine,"
         (J2, DUR, "voc", 172.362 - J2)]                                           # vocal 172.36: the last break, the return (174.45), the final hit (180.03)
# voices: raw window in the recording -> film start
A01 = f"{INTERVIEWS}/A01_oprah_book_club_tina_knowles_full_podcast.mp3"
VOICE = {
    "open": dict(file=OPEN_MP3, asr="opening", a=0.00, b=12.95, film=0.60),        # "At seventy she helped launch a new beauty brand. At seventy-one, she became a bestselling author. And long before the world knew Beyoncé, she was already a boss in her own right."
    "tina": dict(file=A01, asr="a01", a=3111.45, b=3114.95, film=19.18, lvl=True),   # Tina Knowles, reading from Matriarch on The Oprah Podcast: "I am 70 and I just learned that I am enough."
    "ladies": dict(file=OPEN_MP3, asr="opening", a=67.45, b=71.25, film=22.83),    # "Ladies, who says our best years have to be behind us?"
}
def vf(name, raw): return VOICE[name]["film"] + raw - VOICE[name]["a"]
FIX = {"Beyonce,": "Beyoncé,", "one,": "one,", "seventy": "seventy"}
def words(name):
    v = VOICE[name]; d = json.load(open(f"{ASR}/{v['asr']}.json")); out = []
    for s in d["segments"]:
        for t, w in s["words"]:
            if v["a"] - .02 <= t <= v["b"] - .05: out.append((round(vf(name, t), 3), FIX.get(w, w)))
    # spelling as published: seventy-one, bestselling
    j = 0; res = []
    while j < len(out):
        t, w = out[j]
        if w == "seventy" and j + 1 < len(out) and out[j + 1][1] == "one,": res.append((t, "seventy-one,")); j += 2; continue
        if w == "best" and j + 1 < len(out) and out[j + 1][1] == "selling": res.append((t, "bestselling")); j += 2; continue
        res.append((t, w)); j += 1
    return res
def caption_groups():
    """the host's words, typed on a paper strip as she says them: one strip per sentence (the long one in two)"""
    W = words("open"); L = words("ladies"); groups = []; cur = []
    for t, w in W:
        cur.append((t, w))
        if w.endswith((".", "?")) or w == "Beyoncé,": groups.append(cur); cur = []
    if cur: groups.append(cur)
    groups.append(L); return groups
SLIP_WORDS = lambda: words("tina")

# ---------------------------------------------------------------------------------------------------------------- picture
# formats: zoom factor for the table camera (the 16:9 zooms are the reference), caption placement
FMT = {"16x9": dict(W=1920, H=1080, zk=1.0, cap_y=.93, cap_size=48, cap_w=.80, tag=(42, 33)),
       "9x16": dict(W=1080, H=1920, zk=.62, cap_y=.775, cap_size=50, cap_w=.88, tag=(40, 32)),
       "1x1":  dict(W=1080, H=1080, zk=.70, cap_y=.925, cap_size=40, cap_w=.90, tag=(34, 27))}
def H_(s): return (s, "head")
def S_(s): return (s, "sub")
def B_(s): return (s, "big")
ILL = "ILLUSTRATIVE FOOTAGE"
LIGHT = [(0.18, 0.0), (0.30, .55), (0.37, .2), (0.45, 1.0), (10.55, 1.0), (11.3, .80), (DROP - .03, .80), (DROP, 1.0)]    # flickers on; dims for the stop bar; full on the drop
# a table shot: cam = [(t, target, move_s)], targets ("tape", age, zoom, dy) | ("o", object, fx, fy, zoom) | ("xy", x, y, zoom); per-format overrides in alt[fmt]
SHOTS = [
    dict(k="T", t0=0.0, t1=DROP, cut=True, light=LIGHT,
         cam=[(0.0, ("tape", 70.0, 1.55, -60), 0), (0.6, ("tape", 70.25, 1.62, -60), 3.4), (4.15, ("o", "COVER", .5, .58, .86), 1.55),
              (7.95, ("tape", 32.0, .80, -350), 2.35), (10.3, ("tape", 32.0, .815, -350), 3.2)],
         loupe=[(0.95, 4.1, ("tape", 70.0), 118, 2.1), (10.45, DROP, ("tape", 32.0), 84, 2.0)],
         tags=[(1.55, 4.1, ("tape", 70.0), [H_("AT 70"), S_("Cécred, her beauty brand  ·  2024")], "r", (150, -75)),
               (5.25, 7.9, ("o", "COVER", .80, .18), [H_("AT 71"), S_("Matriarch, her memoir  ·  2025")], "r", (90, -80))],
         rings=[("HEAD", 312, 222, 292, 84, 11.72)],                              # a gold ring drawn round "Headliners" on "boss"
         mblur=[(8.05, 10.25)],
         alt={"9x16": dict(cam=[(0.0, ("tape", 71.35, 1.62, 120), 0), (0.6, ("tape", 71.55, 1.7, 120), 3.4), (4.15, ("o", "COVER", .5, .62, .8), 1.55),
                                (7.95, ("tape", 32.0, .94, -300), 2.35), (10.3, ("tape", 32.0, 1.0, -300), 3.2)],          # the whole Headliners card in frame; the loupe clear of the strip
                          tags=[(1.55, 4.1, ("tape", 70.0), [H_("AT 70"), S_("Cécred, her beauty brand"), S_("2024")], "r", (60, 120)),
                                (5.25, 7.9, ("o", "COVER", .15, .02), [H_("AT 71"), S_("Matriarch, her memoir"), S_("2025")], "r", (40, -140))]),
              "1x1": dict(cam=[(0.0, ("tape", 71.1, 1.55, -60), 0), (0.6, ("tape", 71.3, 1.62, -60), 3.4), (4.15, ("o", "COVER", .75, .55, .74), 1.55),
                               (7.95, ("tape", 32.0, .95, -330), 2.35), (10.3, ("tape", 32.0, 1.04, -330), 3.2)],
                         tags=[(1.55, 4.1, ("tape", 70.0), [H_("AT 70"), S_("Cécred, her beauty brand"), S_("2024")], "r", (150, -100)),
                               (5.25, 7.9, ("o", "COVER", .95, .2), [H_("AT 71"), S_("Matriarch, her memoir"), S_("2025")], "r", (40, -60))])}),
    # ---- the drop: four cuts on the beat (2 beats each)
    dict(k="T", t0=DROP, t1=14.90, cut=True, xin=0.0,
         cam=[(DROP, ("o", "P13", .65, .48, 1.06), 0), (DROP, ("o", "P13", .65, .48, 1.16), 1.45)],
         tags=[(DROP - .25, 14.90 + .35, ("o", "P13", .93, .12), [H_("DESTINY'S CHILD"), S_("she designed their"), S_("stage clothes")], "r", (40, -60))],
         alt={"9x16": dict(cam=[(DROP, ("o", "P13", .62, .5, 1.5), 0), (DROP, ("o", "P13", .62, .5, 1.68), 1.45)],
                           tags=[(DROP - .25, 14.90 + .35, ("o", "P13", .62, .14), [H_("DESTINY'S CHILD"), S_("she designed"), S_("their stage clothes")], "r", (40, -150))]),
              "1x1": dict(cam=[(DROP, ("o", "P13", .58, .5, 1.25), 0), (DROP, ("o", "P13", .58, .5, 1.4), 1.45)],
                          tags=[(DROP - .25, 14.90 + .35, ("o", "P13", .62, .14), [H_("DESTINY'S CHILD"), S_("she designed their"), S_("stage clothes")], "r", (40, -110))])}),
    dict(k="D", t0=14.90, t1=16.29, xin=0.0, shape="text:ICONIC", clip="B04_06_003.00_1.000", h=520, develop=14.90, fill=(1.05, .5, .45), label=ILL),
    dict(k="T", t0=16.29, t1=17.69, cut=True, xin=0.0,
         cam=[(16.29, ("o", "HOD", .5, .5, 1.12), 0), (16.29, ("o", "HOD", .5, .5, 1.24), 1.45)],
         alt={"9x16": dict(cam=[(16.29, ("o", "HOD", .5, .5, .9), 0), (16.29, ("o", "HOD", .5, .5, .96), 1.45)]),
              "1x1": dict(cam=[(16.29, ("o", "HOD", .5, .5, .98), 0), (16.29, ("o", "HOD", .5, .5, 1.06), 1.45)])}),
    dict(k="T", t0=17.69, t1=J2, cut=True, xin=0.0,
         cam=[(17.69, ("o", "P04", .66, .5, 1.0), 0), (17.69, ("o", "P04", .66, .5, 1.1), 1.45)],
         tags=[(17.69 - .25, J2 + .35, ("o", "P04", .88, .14), [H_("2010"), S_("the Beyoncé"), S_("Cosmetology Center")], "r", (40, -70))],
         alt={"9x16": dict(cam=[(17.69, ("o", "P04", .5, .5, 1.25), 0), (17.69, ("o", "P04", .5, .5, 1.38), 1.45)],
                           tags=[(17.69 - .25, J2 + .35, ("o", "P04", .5, .1), [H_("2010"), S_("the Beyoncé"), S_("Cosmetology Center")], "r", (40, -170))]),
              "1x1": dict(cam=[(17.69, ("o", "P04", .5, .5, 1.05), 0), (17.69, ("o", "P04", .5, .5, 1.16), 1.45)],
                          tags=[(17.69 - .25, J2 + .35, ("o", "P04", .5, .1), [H_("2010"), S_("the Beyoncé"), S_("Cosmetology Center")], "r", (40, -110))])}),
    # ---- the break: her own voice, typed on a slip lying across the tape at 70
    dict(k="T", t0=J2, t1=22.70, cut=True, xin=0.0,
         cam=[(J2, ("xy", 2480, 800, 1.13), 0), (J2, ("xy", 2480, 815, 1.22), 3.6)],
         loupe=[(19.50, 23.45, ("tape", 70.0), 100, 2.0)],
         alt={"9x16": dict(cam=[(J2, ("xy", 2480, 782, 1.0), 0), (J2, ("xy", 2480, 797, 1.05), 3.6)]),     # the cover, tape, slip, then the family print: the strip's lower edge ends just above its faces
              "1x1": dict(cam=[(J2, ("xy", 2480, 815, 1.0), 0), (J2, ("xy", 2480, 830, 1.07), 3.6)])}),
    # ---- the host's question while the camera pulls back over the table.  It zooms about the caption strip's lower edge ("pivot"): the table below
    #      that edge closes up towards it but never passes under the strip, so the faces in the family print and the portraits beneath stay
    #      uncovered; only the slip and the tape above slide under it, once they are small.  The last zoom keeps the frame inside the table.
    dict(k="T", t0=22.70, t1=HIT,
         cam=[(22.70, ("pivot", "cap", .175), 3.6)],
         alt={"9x16": dict(cam=[(22.70, ("pivot", "cap", .15), 3.6)]), "1x1": dict(cam=[(22.70, ("pivot", "cap", .175), 3.6)])}),
    dict(k="E", t0=HIT, t1=DUR, xin=0.0),
]
SLIP = dict(name="E7", cx=2480, cy=925, rot=-1.2, header="TINA KNOWLES  ·  READING FROM MATRIARCH", source="The Oprah Podcast  ·  Oprah's Book Club", slide_in=(J2 - .05, J2 + .45), t_out=60.0)
SLIP_ALT = {"9x16": {"from": (-1500, 40, -6)}}                                   # 9:16: slides in from the left, level with its place (from below it would cross the family print)
# cards on the table: rows typed long ago (the overview shows them complete), except House of Deréon, typed on the beat in its cut
CUE_NOW = {"ho1": 16.36, "ho2": 16.74, "ho3": 17.10}

# ---------------------------------------------------------------------------------------------------------------- sound effects (sfx-kit ids, CC0; SEW is the episode's own ElevenLabs sewing machine)
# (film t of the sound's sync point, id, dB, trim seconds or None)
SFX = [(0.30, "mechanical-switch-heavy", -17, None), (0.37, "mechanical-switch-light", -26, None),
       (1.37, "foley-glass-touch", -29, None), (1.57, "foley-card-touch", -31, None),
       (4.15 + .78, "whoosh-slow-soft", -35, None), (5.27, "foley-card-touch", -31, None),
       (7.98, "foley-fabric-slide", -27, None), (9.15, "whoosh-slow-medium", -29, None),
       (10.87, "foley-glass-touch", -29, None), (11.72, "writing-pen-draw", -27, .75),
       (DROP, "reverse-whoosh-medium-soft", -27, None), (DROP, "impact-deep-soft", -19, None), (DROP + .14, "foley-card-touch", -31, None),
       (14.90, "mechanical-shutter-heavy", -23, None), (16.29, "whoosh-fast-soft", -29, None),
       (16.36, "writing-pen-tick", -31, None), (16.74, "writing-pen-tick", -31, None), (17.10, "writing-pen-tick", -31, None),
       (17.69, "whoosh-fast-soft", -29, None), (17.82, "foley-card-touch", -31, None),
       (J2 - .02, "foley-paper-slide", -23, None), (19.92, "foley-glass-touch", -30, None),
       (22.70 + 1.8, "whoosh-slow-soft", -33, None),
       (HIT, "impact-deep-soft", -20, None), (HIT + .02, "shimmer-long-soft", -27, None), (HIT + .10, "SEW", -27, .95)]

# ---------------------------------------------------------------------------------------------------------------- the end card (the brand's end-card lockup, with the episode above a sewn rule)
CARD = dict(kicker="EPISODE FIVE  ·  TINA KNOWLES", title="The Woman Behind the Matriarch")
