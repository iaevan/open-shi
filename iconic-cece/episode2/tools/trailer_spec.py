"""The 30-second Episode Two trailer ("sizzle"): ONE timeline shared by the picture (trailer.py) and the sound (mix_trailer.py).
All times are film seconds (0 .. DUR).

Music = the series' official theme "She Is Unapologetically Iconic" (sting/music/official):
  0.0 - 8.8   instrumental version, its own intro swell + first groove, ending on a bar line   (file 1.81 -> 10.61 s)
  8.8 - 30.0  vocal version from the final chorus: the sung hook "Unapologetically iconic" x4, the breakdown, the return,
              the build and the song's own final hit  (file 161.11 -> end).  The two versions are never layered (their grids drift),
              they are joined at a bar line (kick grid of both files measured with a low-pass onset detector).
Voice = Cheryl Pullins' two episode recordings (cold open, closing chapter) + Viola's own words from the interview insert IV1, all unchanged
        except for pauses that are shortened (never a word)."""
FPS = 30
DUR = 30.0
BEAT = 0.6985                      # 86 bpm
J = 8.8                            # film time of the drop: bar line of the instrumental (file 10.61 s) = chorus downbeat of the vocal file (file 161.18 s)
INST = (1.81, 10.61)               # instrumental excerpt (file seconds) played at film 0 .. J
VOC0 = 161.11                      # vocal file position at film J - 0.07 (a 70 ms fade-in); the kick of the chorus lands on J
VOC_J = 161.18
BREAK0 = J + (170.96 - VOC_J)      # 18.58  band cuts out (vocal file 170.96): the breakdown
RETURN = J + (174.44 - VOC_J)      # 22.06  the return
HIT = J + (180.03 - VOC_J)         # 27.65  the song's final hit (the kick grid; the loudest hit peaks ~0.15 s later)

# voice cut-outs: (file, raw start, raw end) -> film start.  film = raw - shift
VOICE = {
    "q":   dict(file="Viola_Davis_Intro.mp3", a=6.42, b=8.90, film=0.30),     # "What does it mean to be seen?"        film = raw - 6.12
    "not": dict(file="Viola_Davis_Intro.mp3", a=9.42, b=15.55, film=2.87),     # "Not simply noticed, not simply recognized, but truly seen."   film = raw - 6.55
    "end": dict(file="Viola_Davis_Full.mp3", a=1086.47, b=1091.40, film=22.31),  # "finally recognizing the power of the woman you have always been."  film = raw - 1064.16
}
# Viola (IV1.wav, 13.5 s clip of the interview insert): "...you are invisible."  /  "Nobody sees you."   (clip-relative seconds)
IV_A = (8.865, 10.10)              # "you are invisible."   (energy: "that" ends 8.84, "you" starts ~8.92)
IV_B = (11.55, 13.48)              # "Nobody sees you."
IV_AT_A = BREAK0 + 0.04            # film time where IV_A starts
IV_GAP = 0.30                      # shortened pause (was 1.35 s) - hidden by a dip through black
IV_AT_B = IV_AT_A + (IV_A[1] - IV_A[0]) + IV_GAP

# picture ---------------------------------------------------------------------------------------------------------------------------
# kind: still|clip|black ; id: still id (pid()) or clip name ; ss: start second inside the clip ; fx,fy: face focus (fraction of the source)
# z0,z1: zoom at start/end of the shot ; xf: dissolve length from the previous shot (0 = cut) ; fin/fout: fade from/to black ; look: grade
b = BEAT
SHOTS = [
    # --- 0.0 - 8.8  the question  (instrumental swell, Cheryl)
    dict(t0=0.00, t1=2.95, kind="still", id="L_pt_pink", fx=.46, fy=.46, z0=1.00, z1=1.10, fin=.6),
    dict(t0=2.95, t1=4.95, kind="still", id="L_pt_curly", fx=.50, fy=.44, z0=1.02, z1=1.12, xf=.40),
    dict(t0=4.95, t1=7.00, kind="still", id="L_pt_afro", fx=.50, fy=.45, z0=1.00, z1=1.10, xf=.40),
    dict(t0=7.00, t1=J,    kind="still", id="72", fx=.50, fy=.38, z0=1.00, z1=1.16, xf=.40, look="eyes", alt={"9x16": dict(id="L_pt_studio", fx=.5, fy=.44, z0=1.0, z1=1.1, look="warm"), "1x1": dict(id="L_pt_studio", fx=.5, fy=.44, z0=1.0, z1=1.1, look="warm")}),
    # --- 8.8 - 18.58  the hook "Unapologetically iconic": film and ceremony footage on the beat
    dict(t0=J,          t1=J + 2 * b,  kind="clip", id="DB9", ss=1.10, fx=.42, fy=.36, z0=1.00, z1=1.08),
    dict(t0=J + 2 * b,  t1=J + 4 * b,  kind="clip", id="HE5", ss=0.00, fx=.62, fy=.36, z0=1.00, z1=1.08),
    dict(t0=J + 4 * b,  t1=J + 5 * b,  kind="clip", id="HT1", ss=3.00, fx=.50, fy=.32, z0=1.00, z1=1.06),
    dict(t0=J + 5 * b,  t1=J + 6 * b,  kind="clip", id="FE5", ss=0.15, fx=.55, fy=.34, z0=1.00, z1=1.06),
    dict(t0=J + 6 * b,  t1=J + 7 * b,  kind="clip", id="WK3", ss=1.40, fx=.50, fy=.36, z0=1.00, z1=1.06),
    dict(t0=J + 7 * b,  t1=J + 8 * b,  kind="clip", id="FE4", ss=2.50, fx=.35, fy=.34, z0=1.00, z1=1.06),
    dict(t0=J + 8 * b,  t1=J + 9 * b,  kind="still", id="69", fx=.50, fy=.30, z0=1.00, z1=1.08),                         # TONY
    dict(t0=J + 9 * b,  t1=J + 10 * b, kind="clip", id="EM3", ss=1.60, fx=.50, fy=.32, z0=1.00, z1=1.06),                 # EMMY
    dict(t0=J + 10 * b, t1=J + 11 * b, kind="clip", id="OS3", ss=2.80, fx=.50, fy=.36, z0=1.00, z1=1.06),                 # OSCAR
    dict(t0=J + 11 * b, t1=J + 12 * b, kind="still", id="L_pt_black", fx=.50, fy=.46, z0=1.00, z1=1.08),                 # GRAMMY
    dict(t0=J + 12 * b, t1=J + 12.5 * b, kind="clip", id="HT7", ss=0.80, fx=.50, fy=.32, z0=1.00, z1=1.05),
    dict(t0=J + 12.5 * b, t1=J + 13 * b, kind="clip", id="DB4", ss=0.30, fx=.40, fy=.36, z0=1.00, z1=1.05),
    dict(t0=J + 13 * b, t1=J + 13.5 * b, kind="clip", id="WK2", ss=3.60, fx=.66, fy=.34, z0=1.00, z1=1.05),
    dict(t0=J + 13.5 * b, t1=BREAK0,    kind="clip", id="FE6", ss=1.00, fx=.40, fy=.36, z0=1.00, z1=1.05),
    # --- 18.58 - 22.06  breakdown: Viola in her own voice.  IV1 shows Viola 0.3-10.28 s and 12.91-13.48 s; between them it cuts to the interviewer (a listener
    #     reaction) while Viola keeps talking - for "Nobody sees you." we stay on Viola instead (a Doubt still), then return to her face on the last word.
    dict(t0=BREAK0, t1=IV_AT_A + (IV_A[1] - IV_A[0]), kind="clip", id="IV1", ss=IV_A[0] - .04, fx=.5, fy=.42, z0=1.04, z1=1.12, look="cold", fout=.20, alt={"9x16": dict(fx=.62, fy=.55)}),
    dict(t0=IV_AT_A + (IV_A[1] - IV_A[0]), t1=IV_AT_B - .12, kind="black"),
    dict(t0=IV_AT_B - .12, t1=IV_AT_B + (12.91 - IV_B[0]), kind="still", id="85", fx=.50, fy=.43, z0=1.00, z1=1.10, look="cold", fin=.14),
    dict(t0=IV_AT_B + (12.91 - IV_B[0]), t1=RETURN, kind="clip", id="IV1", ss=12.91, fx=.5, fy=.42, z0=1.14, z1=1.20, look="cold", alt={"9x16": dict(fx=.62, fy=.55, z0=1.0, z1=1.06)}),
    # --- 22.06 - 27.65  the build: Cheryl, "the woman you have always been"
    dict(t0=RETURN,       t1=RETURN + 2 * b, kind="still", id="L_pt_dark", fx=.50, fy=.52, z0=1.00, z1=1.12),
    dict(t0=RETURN + 2 * b, t1=RETURN + 4 * b, kind="still", id="90", fx=.50, fy=.13, z0=1.00, z1=1.14),
    dict(t0=RETURN + 4 * b, t1=RETURN + 6 * b, kind="still", id="76", fx=.52, fy=.22, z0=1.00, z1=1.14),
    dict(t0=RETURN + 6 * b, t1=HIT,            kind="still", id="L_pt_gown", fx=.50, fy=.52, z0=1.00, z1=1.16),
]
# the end card starts on the hit (picture of the last shot is replaced by it)

# overlays (text): kind: kick|title|... see trailer.py ;  t0,t1 film seconds
TEXT = [
    dict(t0=0.50, t1=2.85, k="question"),
    dict(t0=2.95, t1=4.95, k="line", text="Not simply noticed,"),
    dict(t0=4.95, t1=7.10, k="line", text="not simply recognized,"),
    dict(t0=7.10, t1=J + .35, k="line", text="but truly", gold="SEEN."),
    dict(t0=J + .10, t1=J + 3.5 * b, k="lyric"),
    dict(t0=J + 4 * b, t1=J + 5 * b, k="tag", kick="HOW TO GET AWAY WITH MURDER"),
    dict(t0=J + 8 * b, t1=J + 9 * b, k="word", text="TONY"),
    dict(t0=J + 9 * b, t1=J + 10 * b, k="word", text="EMMY"),
    dict(t0=J + 10 * b, t1=J + 11 * b, k="word", text="OSCAR"),
    dict(t0=J + 11 * b, t1=J + 12 * b, k="word", text="GRAMMY"),
    dict(t0=IV_AT_A - .05, t1=IV_AT_A + 1.35, k="quote", text="“You are invisible.”"),
    dict(t0=IV_AT_B - .05, t1=RETURN + .10, k="quote", text="“Nobody sees you.”", attrib=True),
    dict(t0=VOICE["end"]["film"] + .15, t1=RETURN + 2.1 * b, k="line", text="Finally recognizing", small=True),
    dict(t0=RETURN + 2.1 * b, t1=RETURN + 4.1 * b, k="line", text="the power of the woman", small=True),
    dict(t0=RETURN + 4.1 * b, t1=HIT - .05, k="line", text="you have", gold="ALWAYS BEEN.", small=True),
]
FLASH = [(J, .55, .32), (RETURN, .32, .22), (HIT, .88, .45)]     # (film time, strength, decay seconds)
CARD_T = HIT                                                       # end card
