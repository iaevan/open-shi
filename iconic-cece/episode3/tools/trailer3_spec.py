"""The 30-second Episode Three trailer (Marla Gibbs, "It's Never Too Late"): ONE timeline shared by the picture (trailer3.py), the sound
(mix_trailer3.py) and the captions (make_trailer_captions3.py).  All times are film seconds (0 .. DUR).

Music = the series' official theme "She Is Unapologetically Iconic", the same cut as the Episode Two trailer (sting/music/official):
  0.0 - 8.8   instrumental version (file 1.81 -> 10.61 s), ending on a bar line
  8.8 - 30.0  vocal version from the final chorus: the sung hook "Unapologetically iconic", the breakdown, the return, the build, the final hit.
Voice = Cheryl Pullins' two Episode Three recordings (cold open, closing) + Marla Gibbs' own words from the PBS American Masters insert (B_late),
        every cut whole words, never retimed inside a word."""
FPS = 30
DUR = 30.0
BEAT = 0.6985                      # 86 bpm
J = 8.8                            # the drop (bar line shared by both versions of the theme)
INST = (1.81, 10.61)
VOC0 = 161.11
VOC_J = 161.18
BREAK0 = J + (170.96 - VOC_J)      # 18.58  band cuts out: the breakdown
RETURN = J + (174.44 - VOC_J)      # 22.06  the return
HIT = J + (180.03 - VOC_J)         # 27.65  the song's final hit

# Cheryl: (file, raw start, raw end) -> film start
VOICE = {
    "q":  dict(file="intro.mp3", a=0.00, b=2.62, film=0.30),              # "What does it take to become unforgettable?"
    "tl": dict(file="intro.mp3", a=50.18, b=53.56, film=3.15),            # "Marla Gibbs didn't follow Hollywood's traditional timeline."
    "nx": dict(file="intro.mp3", a=57.52, b=59.66, film=6.72),            # "talent has no expiration date"
    "end": dict(file="full_trim.mp3", a=1327.10, b=1331.02, film=22.70),  # "a woman whose story reminds us that it's never too late."
}
# Marla (B_late.wav = PBS American Masters 2015, clip-relative seconds; she retells a conversation):
#   "Do you think it's too late?"  I said, "Are you still breathing?"  She said, "Yeah."  I said, "Then it's not too late."
IV_CLIP = "B_late"
IV_Q = (7.32, 8.41); IV_A = (8.74, 9.64); IV_B = (10.84, 11.80)
IV_AT_Q = BREAK0 + .04
IV_AT_A = IV_AT_Q + (IV_Q[1] - IV_Q[0]) + .22
IV_AT_B = IV_AT_A + (IV_A[1] - IV_A[0]) + .25
IV = [(*IV_Q, IV_AT_Q), (*IV_A, IV_AT_A), (*IV_B, IV_AT_B)]

# words drawn on screen
Q_KICK, Q_LINE = "WHAT DOES IT TAKE", "to become unforgettable?"
WHO = "MARLA GIBBS"
CARD = ("EPISODE THREE", "MARLA GIBBS", "It's Never Too Late")

# picture: kind still|clip|black ; fx,fy face focus (fraction of the source) ; z0,z1 zoom ; xf dissolve ; fin/fout fade from/to black ; look grade
b = BEAT
D1 = IV_AT_Q + (IV_Q[1] - IV_Q[0]) + .03         # breakdown dips to black between Marla's sentences
D2 = IV_AT_A + (IV_A[1] - IV_A[0]) + .03
SHOTS = [
    # --- 0.0 - 8.8  the question (instrumental, Cheryl)
    dict(t0=0.00, t1=3.00, kind="still", id="L_hope_red3", fx=.48, fy=.50, z0=1.00, z1=1.10, fin=.6),
    dict(t0=3.00, t1=4.85, kind="still", id="L_5666", fx=.50, fy=.33, z0=1.02, z1=1.12, xf=.35),
    dict(t0=4.85, t1=6.70, kind="still", id="L_5682", fx=.30, fy=.40, z0=1.00, z1=1.10, xf=.35),
    dict(t0=6.70, t1=J,    kind="still", id="L_5690", fx=.50, fy=.25, z0=1.00, z1=1.12, xf=.35),
    # --- 8.8 - 18.58  the hook "Unapologetically iconic": the shows and the honours, on the beat
    dict(t0=J,           t1=J + 2 * b,   kind="clip", id="V3_01690", ss=0.30, fx=.32, fy=.40, z0=1.00, z1=1.08),
    dict(t0=J + 2 * b,   t1=J + 4 * b,   kind="clip", id="V12_00097", ss=1.55, fx=.62, fy=.72, z0=1.24, z1=1.30),
    dict(t0=J + 4 * b,   t1=J + 5 * b,   kind="clip", id="V12_01111", ss=0.40, fx=.48, fy=.40, z0=1.05, z1=1.10),     # THE JEFFERSONS
    dict(t0=J + 5 * b,   t1=J + 6 * b,   kind="still", id="L_5687", fx=.50, fy=.30, z0=1.00, z1=1.06, alt={"9x16": dict(fx=.80)}),                # 227 (cast photograph)
    dict(t0=J + 6 * b,   t1=J + 7 * b,   kind="clip", id="V9_00022", ss=1.00, fx=.62, fy=.40, z0=1.00, z1=1.06),
    dict(t0=J + 7 * b,   t1=J + 8 * b,   kind="clip", id="V3_05317", ss=0.80, fx=.50, fy=.40, z0=1.00, z1=1.06),
    dict(t0=J + 8 * b,   t1=J + 9 * b,   kind="still", id="L_5686", fx=.50, fy=.30, z0=1.00, z1=1.08),                 # FLORENCE
    dict(t0=J + 9 * b,   t1=J + 10 * b,  kind="clip", id="V3_02411", ss=0.60, fx=.62, fy=.35, z0=1.00, z1=1.06, alt={"9x16": dict(fx=.22), "1x1": dict(fx=.30)}),     # MARY
    dict(t0=J + 10 * b,  t1=J + 11 * b,  kind="clip", id="V5_00322", ss=1.00, fx=.36, fy=.40, z0=1.00, z1=1.06),     # EMMY NOMINEE
    dict(t0=J + 11 * b,  t1=J + 12 * b,  kind="clip", id="V7_00542", ss=0.80, fx=.45, fy=.45, z0=1.00, z1=1.05),     # WALK OF FAME
    dict(t0=J + 12 * b,  t1=J + 12.5 * b, kind="clip", id="V12_03263", ss=0.60, fx=.45, fy=.40, z0=1.00, z1=1.05),
    dict(t0=J + 12.5 * b, t1=J + 13 * b, kind="clip", id="V5_00432", ss=2.00, fx=.36, fy=.40, z0=1.00, z1=1.05),
    dict(t0=J + 13 * b,  t1=J + 13.5 * b, kind="still", id="L_5680", fx=.50, fy=.32, z0=1.00, z1=1.05),
    dict(t0=J + 13.5 * b, t1=BREAK0,     kind="clip", id="V4_00002", ss=2.00, fx=.45, fy=.25, z0=1.08, z1=1.12),
    # --- 18.58 - 22.06  breakdown: Marla in her own voice, one portrait pushing in, dipping through black between her sentences
    dict(t0=BREAK0, t1=D1, kind="still", id="L_5688", fx=.56, fy=.52, z0=1.02, z1=1.08, look="cold", fout=.14),
    dict(t0=D1, t1=IV_AT_A - .04, kind="black"),
    dict(t0=IV_AT_A - .04, t1=D2, kind="still", id="L_5688", fx=.56, fy=.52, z0=1.16, z1=1.22, look="cold", fin=.10, fout=.12),
    dict(t0=D2, t1=IV_AT_B - .04, kind="black"),
    dict(t0=IV_AT_B - .04, t1=RETURN, kind="still", id="L_5688", fx=.56, fy=.52, z0=1.30, z1=1.36, look="cold", fin=.10),
    # --- 22.06 - 27.65  the build: Cheryl, "a woman whose story reminds us that it's never too late"
    dict(t0=RETURN,         t1=RETURN + 2 * b, kind="still", id="L_5679", fx=.50, fy=.36, z0=1.00, z1=1.12),
    dict(t0=RETURN + 2 * b, t1=RETURN + 4 * b, kind="still", id="L_5696", fx=.70, fy=.25, z0=1.00, z1=1.12),
    dict(t0=RETURN + 4 * b, t1=RETURN + 6 * b, kind="still", id="L_3816", fx=.62, fy=.35, z0=1.00, z1=1.12),
    dict(t0=RETURN + 6 * b, t1=HIT,            kind="still", id="L_5664", fx=.42, fy=.30, z0=1.00, z1=1.14),
]

def vf(name, raw): return VOICE[name]["film"] + raw - VOICE[name]["a"]
TEXT = [
    dict(t0=0.45, t1=2.95, k="question"),
    dict(t0=3.10, t1=4.85, k="line", text="Marla Gibbs didn’t follow"),
    dict(t0=4.85, t1=6.66, k="line", text="Hollywood’s traditional", gold="TIMELINE."),
    dict(t0=6.70, t1=J + .35, k="line", text="Talent has", gold="NO EXPIRATION DATE."),
    dict(t0=J + .10, t1=J + 2 * b - .04, k="lyric"),
    dict(t0=J + 4 * b, t1=J + 5 * b, k="tag", kick="THE JEFFERSONS"),
    dict(t0=J + 5 * b, t1=J + 6 * b, k="tag", kick="227"),
    dict(t0=J + 8 * b, t1=J + 9 * b, k="word", text="FLORENCE"),
    dict(t0=J + 9 * b, t1=J + 10 * b, k="word", text="MARY"),
    dict(t0=J + 10 * b, t1=J + 11 * b, k="word", text="EMMY NOMINEE"),
    dict(t0=J + 11 * b, t1=J + 12 * b, k="word", text="WALK OF FAME"),
    dict(t0=IV_AT_Q - .02, t1=D1 - .02, k="quote", text="“Do you think it’s too late?”"),
    dict(t0=IV_AT_A - .02, t1=D2 - .02, k="quote", text="“Are you still breathing?”"),
    dict(t0=IV_AT_B - .02, t1=RETURN + .10, k="quote", text="“Then it’s not too late.”", attrib=True),
    dict(t0=vf("end", 1327.10), t1=vf("end", 1329.50), k="line", text="A woman whose story reminds us", small=True),
    dict(t0=vf("end", 1329.50), t1=HIT - .05, k="line", text="that it’s never", gold="TOO LATE.", small=True),
]
FLASH = [(J, .55, .32), (RETURN, .32, .22), (HIT, .88, .45)]
CARD_T = HIT
