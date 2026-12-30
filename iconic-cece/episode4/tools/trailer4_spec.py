"""The 30-second Episode Four trailer: ONE timeline shared by the picture (trailer4.py), the sound (mix_trailer4.py) and the captions (make_trailer_captions4.py).  Film seconds, 0 .. DUR.
Music = the series' official theme "She Is Unapologetically Iconic": the instrumental for the first 8.8 s, then the vocal version from its final chorus (sung hook "Unapologetically iconic"), joined on a bar line
(same cut as the Episode Two and Three trailers).  Voices, all unchanged except for shortened pauses: the host's cold open (A), B. Smith herself from the 2009 NPR conversation (N) and the narration (B)."""
FPS = 30; DUR = 30.0; BEAT = 0.6985; J = 8.8
INST = (1.81, 10.61); VOC0 = 161.11; VOC_J = 161.18
BREAK0 = J + (170.96 - VOC_J); RETURN = J + (174.44 - VOC_J); HIT = J + (180.03 - VOC_J)         # 18.58, 22.06, 27.65
VOICE = {   # file key (A = Intro B Smith.mp3, B = Episode 4 B Smith.mp3, N = NPR Weekend Edition Sunday 2009), raw start/end seconds in that file -> film start
    "q":   dict(file="A", a=0.00,   b=2.85,   film=0.30),     # "There's something special about the holiday season."
    "t":   dict(file="A", a=3.00,   b=5.62,   film=3.15),     # "It's a time when we gather around the table,"
    "r":   dict(file="A", a=5.62,   b=7.80,   film=5.80),     # "reconnect with the people we love,"  (cut in the silence before "prepare", which starts at 7.89)
    "map": dict(file="N", a=364.88, b=368.30, film=18.62),    # B. Smith: "a map, and then you take that map and you go where you want to go with it."
    "end": dict(file="B", a=520.70, b=525.45, film=22.72),    # "a sense of occasion, and a place in the story of how we live."
}
WHO = "B. SMITH"; WHO_SRC = "NPR · 2009"
CARD = ("EPISODE FOUR", "B. SMITH", "A Place at the Table")
b = BEAT
SHOTS = [   # kind photo (key in story4.PH) | clip (video id, start second in it) ; fx, fy focus ; z0,z1 push ; fin fade from black ; look warm|cold
    dict(t0=0.00, t1=2.95, kind="clip", vid="V06", ss=45.0, fin=.6),
    dict(t0=2.95, t1=5.80, kind="clip", vid="V07", ss=90.0, xf=.35),
    dict(t0=5.80, t1=J,    kind="clip", vid="V06", ss=1740.0, xf=.35),
    dict(t0=J,           t1=J + 2 * b,  kind="photo", key="vega", fy=.42),
    dict(t0=J + 2 * b,   t1=J + 4 * b,  kind="clip", vid="V06", ss=420.0),
    dict(t0=J + 4 * b,   t1=J + 5 * b,  kind="photo", key="hancock", fy=.38),
    dict(t0=J + 5 * b,   t1=J + 6 * b,  kind="clip", vid="V01", ss=96.0),
    dict(t0=J + 6 * b,   t1=J + 7 * b,  kind="photo", key="orange_c", fy=.4),
    dict(t0=J + 7 * b,   t1=J + 8 * b,  kind="clip", vid="V08", ss=4.0),
    dict(t0=J + 8 * b,   t1=J + 9 * b,  kind="photo", key="essence", fy=.3),                     # MODEL
    dict(t0=J + 9 * b,   t1=J + 10 * b, kind="photo", key="awning", fy=.5),                      # RESTAURATEUR
    dict(t0=J + 10 * b,  t1=J + 11 * b, kind="clip", vid="V08", ss=680.0),                       # TV HOST  (B. Smith with Style)
    dict(t0=J + 11 * b,  t1=J + 12 * b, kind="photo", key="cooks", fy=.5),                       # AUTHOR
    dict(t0=J + 12 * b,  t1=J + 12.5 * b, kind="photo", key="barboza", fy=.4),
    dict(t0=J + 12.5 * b, t1=J + 13 * b, kind="clip", vid="V06", ss=605.0),
    dict(t0=J + 13 * b,  t1=BREAK0,     kind="clip", vid="V07", ss=1960.6),
    dict(t0=BREAK0, t1=RETURN, kind="photo", key="cream", fy=.42, z0=1.0, z1=1.1, look="cold", fout=.18),                                  # B. Smith, in her own voice
    dict(t0=RETURN,           t1=RETURN + 2 * b, kind="photo", key="silver", fy=.4),
    dict(t0=RETURN + 2 * b,   t1=RETURN + 4 * b, kind="clip", vid="V06", ss=2700.0),
    dict(t0=RETURN + 4 * b,   t1=RETURN + 6 * b, kind="photo", key="gala", fy=.45),
    dict(t0=RETURN + 6 * b,   t1=HIT,            kind="photo", key="roses", fy=.5),
]
def vf(name, raw): return VOICE[name]["film"] + raw - VOICE[name]["a"]
TEXT = [
    dict(t0=0.45, t1=2.90, k="line", text="There's something special", gold="ABOUT THE HOLIDAY SEASON."),
    dict(t0=3.15, t1=5.75, k="line", text="It's a time when we gather", gold="AROUND THE TABLE,"),
    dict(t0=5.85, t1=J - .06, k="line", text="reconnect with", gold="THE PEOPLE WE LOVE,"),
    dict(t0=J + .12, t1=J + 2 * b - .04, k="lyric"),
    dict(t0=J + 10 * b, t1=J + 11 * b, k="tag", kick="B. SMITH WITH STYLE"),
    dict(t0=J + 8 * b,  t1=J + 9 * b,  k="word", text="MODEL"),
    dict(t0=J + 9 * b,  t1=J + 10 * b, k="word", text="RESTAURATEUR"),
    dict(t0=J + 10 * b, t1=J + 11 * b, k="word", text="TV HOST"),
    dict(t0=J + 11 * b, t1=J + 12 * b, k="word", text="AUTHOR", pos={"16x9": dict(cx=.85, cy=.5, maxw=.28), "9x16": dict(cy=.80), "1x1": dict(cy=.885)}),   # beside / below the book cover, never over its printed title
    dict(t0=BREAK0 + .08, t1=RETURN + .10, k="quote2", lines=["“…a map, and then you take that map", "and you go where you want to go with it.”"], attrib=True),
    dict(t0=vf("end", 520.70) + .05, t1=vf("end", 522.30), k="line", text="a sense of occasion,", small=True),
    dict(t0=vf("end", 522.34), t1=HIT - .05, k="line", text="and a place in the", gold="STORY OF HOW WE LIVE.", small=True),
]
FLASH = [(J, .55, .32), (RETURN, .32, .22), (HIT, .88, .45)]
CARD_T = HIT
SFX = [  # real catalogue sounds (trailer_sfx/*.mp3): name, film time, dB re. a -3 dBFS peak, seconds used (from the start, or tail=True: the last seconds ending at the time)
    dict(name="riser", t=J, db=-27, dur=2.1, tail=True), dict(name="boom", t=J, db=-23, dur=2.6), dict(name="twinkle", t=J + .05, db=-31, dur=2.4),
    dict(name="whoosh_soft", t=BREAK0 - .55, db=-27, dur=1.4, tail=True), dict(name="boom", t=RETURN, db=-28, dur=1.8),
    dict(name="boom", t=HIT + .04, db=-24, dur=2.6), dict(name="bells_festive", t=HIT + .28, db=-27, dur=2.6), dict(name="twinkle", t=HIT + .7, db=-30, dur=2.2),
]
