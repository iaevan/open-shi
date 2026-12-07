"""story5.py: the storyboard of Episode Five (Tina Knowles) as data.  Times are seconds in the recording they belong to: "O" = the host's opening voiceover,
"N" = the episode narration.  plan5.py turns them into film time (the first-person excerpts are inserted at the narration's pauses).

Shot kinds
  T  the light table: cam = [(t, target, move_seconds)], loupe = [(t_in, t_out, target, R, M)], tags = [(t, t_out, target, lines, side, lead)], light = [(t, level)]
     targets: ("o", object, fx, fy, zoom) | ("tape", age, zoom, dy) | ("xy", x, y, zoom); tag/loupe targets: ("o", object, fx, fy) | ("tape", age)
     a time may be ("g", s): s seconds into the excerpt that falls inside this shot
  D  a double exposure: layers = [dict(shape, clip=(footage, start_s), t_in, t_out, keys=[(t, cx, cy, h)], develop, fill=(zoom, fx, fy), lamps)], label
     (layer times are relative to the shot's start; t_out None = to the end)
  C  a chapter card (the series template) ; X  the series title card
Every on-screen word comes from the narration script, the source guide, or the speaker's own recorded words.
"""
from world5 import tape_x, TAPE_Y

CHAPTERS = {1: "The Story Behind the Family Photograph", 2: "The Women Who Came Before", 3: "A Business Built With Her Hands", 4: "The Work Behind the Performance",
            5: "A Fashion House Named for Her Mother", 6: "Still Becoming: Life After Sixty", 7: "The Woman Within the Role"}

# ----------------------------------------------------------------------------------------------------------- tag text helpers
def H_(s): return (s, "head")
def S_(s): return (s, "sub")
def M_(s): return (s, "mono")
ILL = "ILLUSTRATIVE FOOTAGE"

# ----------------------------------------------------------------------------------------------------------- the first-person excerpts (inserted at the narration's pauses)
# id: after (narration second), src recording, window (s), how it is shown
GAPS = [
    dict(id="E1", at=113.55, src="A03", ss=53.15, se=63.9, who="TINA KNOWLES  ·  READING FROM MATRIARCH", source="Matriarch audiobook  ·  Penguin Random House Audio"),
    dict(id="E2", at=189.95, src="A03", ss=126.05, se=136.2, who="TINA KNOWLES  ·  READING FROM MATRIARCH", source="Matriarch audiobook  ·  Penguin Random House Audio"),
    dict(id="E3", at=279.0, src="V01", ss=175.5, se=185.3, lt=("TINA KNOWLES", "CBS Mornings")),
    dict(id="E4", at=397.65, src="A01", ss=2072.35, se=2083.45, who="TINA KNOWLES", source="The Oprah Podcast  ·  Oprah's Book Club"),
    dict(id="E5", at=418.85, src="A02", ss=196.9, se=205.1, who="TINA KNOWLES", source="NPR  ·  Morning Edition"),
    dict(id="E6", at=629.35, src="V01", ss=193.75, se=198.62, lt=("TINA KNOWLES", "CBS Mornings")),
    dict(id="E7", at=644.15, src="A01", ss=3111.4, se=3121.95, who="TINA KNOWLES  ·  READING FROM MATRIARCH", source="The Oprah Podcast  ·  Oprah's Book Club"),
    dict(id="E9", at=789.5, src="A02", ss=378.7, se=389.0, who="TINA KNOWLES", source="NPR  ·  Morning Edition"),
]
# where each transcript slip lies on the table (centre, rotation)
SLIPS = {"E4": (-80, 1250, -2.0), "E5": (-60, 2150, 1.5), "E7": (3250, -2700, 1.2), "E9": (2400, 3500, -1.5)}

# ----------------------------------------------------------------------------------------------------------- card cues (recording, second): the row appears
CUES = {"n1": ("O", 76.8), "n2": ("O", 78.1), "n3": ("O", 79.5), "q1": ("N", 70.6),
        "lu1": ("N", 101.7), "lu2": ("N", 105.7), "lu3": ("N", 108.9), "ce1": ("N", 123.1), "ce2": ("N", 126.3), "li1": ("N", 136.2), "li4": ("N", 138.8), "li2": ("N", 141.3), "li3": ("N", 144.3),
        "rc1": ("N", 148.6), "rc2": ("N", 150.4), "rc3": ("N", 152.2), "rc4": ("N", 155.9), "qs1": ("N", 247.4), "qs1b": ("N", 249.3), "qs2": ("N", 251.5), "qs3": ("N", 254.5), "qs3b": ("N", 256.2),
        "lg1": ("N", 313.4), "lg2": ("N", 314.9), "lg3": ("N", 316.1), "lg4": ("N", 318.0), "sh1": ("N", 413.2), "sh2": ("N", 413.9), "sh3": ("N", 414.8),
        "jo1": ("N", 419.2), "jo2": ("N", 421.1), "md1": ("N", 465.2), "md2": ("N", 467.5), "md3": ("N", 469.0), "md4": ("N", 486.2),
        "ho1": ("N", 495.8), "ho2": ("N", 500.9), "ho3": ("N", 504.5), "g1": ("N", 514.0), "g2": ("N", 515.2), "g3": ("N", 516.4), "cc1": ("N", 525.3), "dr1": ("N", 529.4), "dr2": ("N", 533.0),
        "cm1": ("N", 547.0), "cm2": ("N", 549.3), "cm3": ("N", 550.7), "dg1": ("N", 648.5), "dg2": ("N", 646.8), "dg3": ("N", 662.7),
        "ft1": ("N", 722.3), "ft2": ("N", 723.3), "ft3": ("N", 724.3), "ft4": ("N", 726.1), "kp1": ("N", 747.8), "kp2": ("N", 749.1), "kp3": ("N", 750.4),
        "ak1": ("N", 766.8), "ak2": ("N", 769.3), "ak3": ("N", 771.8), "ak3b": ("N", 773.4)}

# ----------------------------------------------------------------------------------------------------------- shots
def T(rec, t, cam, loupe=(), tags=(), light=None, slide=None): return dict(k="T", rec=rec, t=t, cam=cam, loupe=list(loupe), tags=list(tags), light=light, slide=slide)
def D(rec, t, layers, label=ILL, label2=None): return dict(k="D", rec=rec, t=t, layers=layers, label=label, label2=label2)
def L(shape, clip, ss, t_in=0.0, t_out=None, keys=None, develop=.25, fill=(1.0, .5, .5), lamps=(), h=820, cx=960, cy=540, fade=.9):
    return dict(shape=shape, clip=(clip, ss), t_in=t_in, t_out=t_out, keys=keys or [(0.0, cx, cy, h), (40.0, cx, cy, h * 1.06)], develop=develop, fill=fill, lamps=list(lamps), fade=fade)
def C(rec, t, n): return dict(k="C", rec=rec, t=t, n=n)

SHOTS = [
    # ================================================================== COLD OPEN (the host's opening voiceover)
    T("O", 0.0, cam=[(0.0, ("tape", 70.0, 1.55, -70), 0), (3.7, ("tape", 71.0, 1.45, -150), 1.1), (5.2, ("tape", 71.0, 1.05, -330), 1.6), (7.4, ("tape", 32.0, .86, -370), 2.4), (13.0, ("xy", 300, 80, .40), 2.2)],
      loupe=[(0.55, 3.5, ("tape", 70.0), 118, 2.1), (3.7, 7.2, ("tape", 71.0), 118, 2.1)],
      tags=[(1.0, 3.6, ("tape", 70.0), [H_("AT SEVENTY"), S_("helped launch a new beauty brand")], "r", (90, -170)),
            (4.6, 7.3, ("tape", 71.0), [H_("AT SEVENTY-ONE"), S_("a bestselling author")], "r", (90, -170)),
            (9.9, 12.9, ("tape", 32.0), [H_("1986  ·  AGE 32"), S_("Headliners, her own salon")], "r", (110, -150))],
      light=[(-0.6, 0.0), (-0.45, .55), (-0.38, .2), (-0.3, 1.0)]),
    D("O", 15.8, [L("text:GALVESTON", "B02_01", 2.0, keys=[(0, 960, 520, 300), (11.5, 960, 530, 318)], fill=(1.0, .5, .55))], label="PORT OF GALVESTON, TEXAS  ·  MODERN FOOTAGE"),
    D("O", 27.3, [L("arch", "B03_03", 12.0, t_in=0, t_out=3.4, h=800), L("dressform", "B04_05", 4.0, t_in=2.4, t_out=7.0, develop=None, h=800, fill=(1.6, .5, .62)),
                  L("spool", "B04_03", 2.0, t_in=6.1, t_out=9.2, develop=None, h=780), L("oval", "B06_06", 2.0, t_in=8.0, t_out=None, develop=None, h=820)]),
    T("O", 37.5, cam=[(37.5, ("o", "REF02", .5, .5, 1.0), 0), (42.5, ("o", "REF02", .42, .4, 1.2), 4.0)], tags=[(38.5, 42.5, ("o", "REF02", .17, .3), [H_("TINA KNOWLES"), S_("with her daughter Beyoncé")], "l", (-200, -60))]),
    D("O", 47.5, [L("oval", "B02_04", 4.0, keys=[(0, 960, 540, 800), (8.0, 960, 540, 860)], fill=(1.1, .5, .45))]),
    D("O", 55.4, [L("book", "B05_04", 6.0, t_out=6.6, h=560, keys=[(0, 960, 560, 560), (12.1, 960, 560, 600)]), L("oval", "B05_05", 15.4, t_in=5.6, develop=None, h=820, fill=(1.6, .62, .7), keys=[(0, 960, 540, 820), (7.0, 960, 540, 850)])]),
    T("O", 67.5, cam=[(67.5, ("o", "REF03", .55, .45, 1.15), 0), (71.4, ("o", "NAME", .5, .5, 1.25), 1.6)], tags=[(68.3, 71.1, ("o", "REF03", .25, .62), [H_("BILLBOARD"), H_("WOMEN IN MUSIC"), S_("2025")], "l", (-120, 140))]),
    dict(k="X", rec="O", t=82.4, name_at=85.3),

    # ================================================================== CHAPTER 1
    C("N", 0.0, 1),
    T("N", 3.1, cam=[(3.1, ("o", "REF05", .5, .5, .95), 0), (7.0, ("o", "REF05", .62, .4, 1.25), 4.5)],
      loupe=[(7.5, 11.9, ("o", "REF05", .71, .235), 150, 1.9)],
      tags=[(8.6, 12.0, ("o", "REF05", .71, .235), [H_("TINA KNOWLES"), S_("a family portrait")], "r", (60, 230))]),
    D("N", 12.2, [L("frame", "B01_05", 1.0, h=760, fill=(1.0, .5, .5))]),
    T("N", 20.5, cam=[(20.5, ("o", "REF05", .97, .5, 1.3), 0), (21.6, ("o", "P11", .2, .55, 1.25), 2.0), (24.6, ("o", "REF01", .5, .45, 1.0), 2.4),
                      (31.6, ("xy", -900, 30, .55), 2.0), (33.2, ("xy", 400, 30, .55), 3.6), (37.0, ("o", "COVER", .5, .5, .95), 1.8), (39.5, ("o", "COVER", .5, .45, 1.15), 4.6)],
      tags=[(26.0, 31.4, ("o", "REF01", .5, .17), [H_("TINA KNOWLES"), S_("with young Beyoncé")], "r", (300, -40)),
            (33.4, 39.0, ("o", "HEAD", .5, .3), [H_("BUSINESS")], "r", (60, -190)), (34.2, 39.0, ("o", "P13", .5, .2), [H_("DESIGN")], "r", (60, -200)),
            (35.1, 39.0, ("o", "P04", .5, .2), [H_("COMMUNITY WORK")], "r", (60, -210)), (37.6, 43.8, ("o", "COVER", .97, .3), [H_("AUTHOR"), S_("Matriarch, a memoir")], "r", (90, -40))]),
    D("N", 44.1, [L("oval", "B01_01", 3.0, keys=[(0, 960, 540, 2600), (3.4, 960, 540, 830), (13.4, 960, 540, 870)], develop=None, fill=(1.0, .5, .5))]),
    T("N", 57.5, cam=[(57.5, ("xy", -1290, -2690, .95), 0), (59.0, ("xy", -1290, -2690, 1.05), 2.0)], tags=[(58.2, 60.8, ("o", "P02", .75, .78), [H_("TINA KNOWLES"), S_("2008")], "l", (-150, 50))]),
    D("N", 60.9, [L("house", "B06_05", 1.0, h=820, fill=(1.1, .5, .52))]),
    T("N", 70.6, cam=[(70.6, ("o", "QUESTION", .5, .5, 1.3), 0), (74.2, ("o", "CBS", .5, .5, 1.05), 1.8)],
      tags=[(75.2, 78.3, ("o", "CBS", .45, .06), [H_("CBS MORNINGS"), S_("Tina Knowles with Oprah Winfrey")], "r", (60, -130))]),
    D("N", 78.4, [L("frame", "B02_03", 1.0, h=700, fill=(1.0, .5, .45))], label="PORT ARANSAS, TEXAS  ·  MODERN FOOTAGE  ·  ILLUSTRATIVE"),

    # ================================================================== CHAPTER 2
    C("N", 88.3, 2),
    T("N", 90.9, cam=[(90.9, ("o", "REF05", .85, .5, .9), 0), (91.4, ("xy", 1950, -1450, 1.0), 1.6), (93.7, ("o", "P11", .45, .82, 1.3), 1.4), (100.8, ("o", "P11", .5, .5, 1.0), 1.0),
                      (101.5, ("o", "LUMIS", .5, .5, 1.2), 1.8), (105.6, ("o", "P14", .5, .45, 1.1), 1.6)],
      slide=[("P11", 91.2, 92.6, (1950, -1450, 3.0))],
      loupe=[(93.9, 100.6, ("o", "P11", .42, .905), 150, 2.0)],
      tags=[(96.1, 100.9, ("o", "P11", .62, .3), [H_("BORN 4 JANUARY 1954"), S_("Celestine Ann Beyoncé")], "r", (360, -40)), (99.2, 100.9, ("o", "P11", .62, .52), [H_("THE YOUNGEST OF SEVEN")], "r", (360, 60)),
            (106.3, 108.8, ("o", "P14", .5, .2), [H_("AGNÉZ DERÉON"), S_("her mother, a seamstress")], "r", (330, -40))]),
    D("N", 108.9, [L("text:GALVESTON", "B02_01", 30.0, keys=[(0, 960, 540, 300), (("g", .2), 960, 545, 312), (("g", 1.6), 960, 300, 220), (30.0, 960, 300, 228)], fill=(1.0, .5, .6))],
      label="PORT OF GALVESTON, TEXAS  ·  MODERN FOOTAGE"),
    T("N", 113.8, cam=[(113.8, ("o", "P08", .5, .5, 1.05), 0), (121.6, ("o", "CELESTINE", .5, .5, 1.25), 1.6), (132.7, ("o", "LINDA", .5, .5, 1.25), 1.6), (147.8, ("o", "RECORDS", .5, .5, 1.25), 1.6),
                       (159.4, ("o", "P15", .5, .5, 1.05), 1.8), (164.0, ("o", "P15", .55, .42, 1.3), 6.0)],
      tags=[(114.8, 121.5, ("o", "P08", .5, .25), [H_("MATRIARCH"), S_("pages from the memoir")], "r", (330, -90)),
            (161.6, 171.9, ("o", "P15", .52, .3), [H_("BEYONCÉ AND SOLANGE")], "r", (360, -80))]),
    D("N", 172.2, [L("spool", "B04_07", 2.0, t_out=6.0, h=800, fill=(1.1, .5, .5)), L("dressform", "B04_02", 3.0, t_in=5.1, develop=None, h=820, fill=(1.05, .55, .5))]),
    D("N", 183.7, [L("frame", "B02_02", .5, h=640, cx=1340, cy=520, keys=[(0, 960, 540, 700), (("g", .2), 960, 540, 720), (("g", 1.6), 1360, 520, 600), (30, 1360, 520, 620)], fill=(1.0, .5, .5))],
      label="SOUTH TEXAS COAST  ·  ILLUSTRATIVE FOOTAGE"),
    D("N", 190.2, [L("house", "B01_01", 18.0, h=800, fill=(1.05, .5, .55))]),
    T("N", 196.4, cam=[(196.4, ("o", "COVER", .5, .5, .9), 0), (199.6, ("o", "COVER", .5, .62, 1.15), 2.5), (205.4, ("tape", 71.0, .9, -220), 2.2), (207.9, ("tape", 50.0, .9, -220), 4.4)],
      loupe=[(200.0, 205.2, ("o", "COVER", .5, .905), 150, 1.8)],
      tags=[(197.4, 205.0, ("o", "COVER", .9, .15), [H_("MATRIARCH"), S_("a memoir by Tina Knowles")], "r", (110, -80))]),
    D("N", 212.5, [L("oval", "B06_04", 0.0, t_out=10.4, h=820), L("oval", "B01_03", 1.0, t_in=9.4, develop=None, h=820)]),
    D("N", 233.7, [L("book", "B05_01", 1.5, t_out=7.6, h=560, keys=[(0, 960, 560, 560), (14, 960, 560, 600)]), L("book", "B05_03", 6.0, t_in=6.6, develop=None, h=580, keys=[(0, 960, 560, 580), (8, 960, 560, 600)])]),
    T("N", 247.4, cam=[(247.4, ("o", "QUESTIONS", .5, .5, 1.15), 0), (258.4, ("xy", 7150, -2075, .62), 2.2), (262.5, ("o", "LINDA", .5, .5, 1.0), 3.0)]),
    D("N", 268.9, [L("frame", "B01_04", 2.0, h=700, fill=(1.0, .5, .5))]),
    T("N", 273.7, cam=[(273.7, ("o", "CBS", .5, .5, .95), 0), (("g", 0.0), ("o", "CBS", .5, .5, 1.38), 1.4)]),

    # ================================================================== CHAPTER 3
    C("N", 279.5, 3),
    D("N", 282.8, [L("arch", "B03_02", 1.0, t_out=4.9, h=820, lamps=[(.5, .03, 1.0), (.2, .12, 1.3), (.8, .12, 1.6), (.06, .3, 1.9), (.94, .3, 2.2)]),
                   L("arch", "B03_04", 0.5, t_in=4.3, t_out=11.3, develop=None, h=820), L("arch", "B03_03", 1.0, t_in=10.7, develop=None, h=820, keys=[(0, 960, 540, 830), (9.6, 960, 540, 1500)])]),
    T("N", 303.1, cam=[(303.1, ("o", "HEAD", .5, .72, .98), 0), (309.3, ("o", "LEDGER", .5, .5, 1.15), 2.0)],
      tags=[(304.4, 309.0, ("tape", 32.0), [H_("1986"), S_("age 32")], "r", (90, -110))]),
    D("N", 321.3, [L("frame", "B03_05", .5, h=700)]),
    D("N", 328.4, [L("arch", "B03_01", 1.0, h=820, lamps=[(.5, .03, .6), (.15, .14, .9), (.85, .14, 1.2)])]),
    T("N", 336.9, cam=[(336.9, ("o", "P04", .5, .5, 1.0), 0), (339.0, ("o", "P04", .4, .3, 1.35), 3.0), (341.4, ("tape", 56.0, .8, -250), 1.6), (343.4, ("tape", 32.0, .8, -250), 3.6), (347.8, ("o", "HEAD", .5, .5, 1.15), 2.0)],
      tags=[(337.6, 341.2, ("o", "P04", .4, .1), [H_("BEYONCÉ COSMETOLOGY"), H_("CENTER"), S_("2010")], "r", (60, -50))]),
    D("N", 353.7, [L("frame", "B03_06", 0.0, t_out=5.2, h=700), L("frame", "B03_01", 12.0, t_in=4.3, develop=None, h=700)]),
    D("N", 362.5, [L("house", "B06_01", .2, t_out=7.6, h=800), L("dressform", "B04_01", 1.0, t_in=7.0, develop=None, h=820, fill=(1.5, .7, .42))]),

    # ================================================================== CHAPTER 4
    C("N", 383.2, 4),
    T("N", 385.7, cam=[(385.7, ("o", "P13", .5, .5, 1.0), 0), (390.6, ("o", "P13", .45, .5, 1.2), 2.0), (("g", 0.0), ("o", "E4", .5, .5, 1.15), 1.4), (397.8, ("o", "P13", .5, .45, 1.1), 1.6), (399.4, ("o", "P13", .5, .45, 1.3), 3.0)],
      loupe=[(391.1, 396.6, ("o", "P13", .36, .5), 150, 1.9)],
      tags=[(386.5, 391.0, ("o", "P13", .7, .12), [H_("DESTINY'S CHILD"), S_("backstage, 2001")], "r", (300, -60))],
      slide=[("E4", ("g", -.2), ("g", .4), None)]),
    D("N", 402.4, [L("dressform", "B04_04", 1.0, h=820, fill=(1.45, .42, .74))]),
    T("N", 409.4, cam=[(409.4, ("o", "SHAPE", .5, .5, 1.25), 0), (("g", 0.0), ("o", "E5", .5, .5, 1.2), 1.4), (418.9, ("o", "JOHNNY", .5, .5, 1.2), 1.8)],
      slide=[("E5", ("g", -.2), ("g", .4), None)]),
    D("N", 425.7, [L("frame", "B04_06", 3.0, t_out=7.6, h=700), L("dressform", "B04_05", 14.0, t_in=6.8, t_out=15.4, develop=None, h=820, fill=(1.6, .5, .66)), L("spool", "B04_07", 9.0, t_in=14.6, develop=None, h=800, keys=[(0, 960, 540, 800), (2.2, 960, 540, 820), (10.2, 960, 540, 2400)])]),
    T("N", 451.0, cam=[(451.0, ("o", "P12", .5, .5, 1.05), 0), (461.7, ("o", "MOTHERDES", .5, .5, 1.2), 1.8)],
      tags=[(451.8, 461.4, ("o", "P12", .5, .12), [H_("BEYONCÉ AND SOLANGE"), S_("as children")], "r", (330, -60))]),
    D("N", 470.5, [L("frame", "B04_03", 6.0, h=700)]),
    T("N", 482.0, cam=[(482.0, ("o", "MOTHERDES", .5, .5, 1.05), 0), (483.0, ("o", "MOTHERDES", .5, .6, 1.25), 4.0)]),

    # ================================================================== CHAPTER 5
    C("N", 492.5, 5),
    T("N", 495.8, cam=[(495.8, ("o", "HOD", .5, .5, 1.2), 0), (504.4, ("o", "P14", .5, .5, 1.0), 2.0), (509.0, ("o", "GEN3", .5, .5, 1.2), 1.8), (517.7, ("o", "P03", .5, .45, 1.0), 1.8),
                       (523.4, ("o", "CECRED", .5, .5, 1.2), 2.0), (529.1, ("o", "DEREON", .5, .5, 1.2), 1.8)],
      tags=[(519.0, 523.2, ("o", "P03", .97, .6), [H_("MISS TINA"), S_("a clothing line with an"), S_("emphasis on size inclusion")], "r", (60, -40)),
            (505.4, 508.8, ("o", "P14", .5, .2), [H_("AGNÉZ DERÉON")], "r", (330, -40))]),
    D("N", 538.4, [L("spool", "B04_03", 18.5, t_out=4.0, h=800), L("dressform", "B04_02", 10.0, t_in=3.3, develop=None, h=820)]),
    T("N", 545.3, cam=[(545.3, ("o", "COMMUNITY", .5, .5, 1.2), 0)]),
    D("N", 552.3, [L("oval", "B06_03", 1.0, h=820)]),

    # ================================================================== CHAPTER 6
    C("N", 559.6, 6),
    T("N", 563.0, cam=[(563.0, ("tape", 56.0, .75, -260), 0), (567.0, ("tape", 60.0, 1.35, -80), 3.2), (572.1, ("tape", 61.0, 1.35, -80), 1.0), (575.0, ("tape", 63.0, 1.35, -80), 1.2),
                       (579.4, ("tape", 70.0, 1.35, -80), 1.6), (586.8, ("tape", 71.0, 1.05, -300), 1.6), (594.4, ("xy", 1700, 200, .5), 2.4)],
      loupe=[(570.4, 594.2, ("tape", 60.0), 118, 2.1)],
      tags=[(571.0, 586.4, ("tape", 60.0), [H_("SIXTY")], "r", (60, -150)), (572.5, 586.4, ("tape", 61.0), [H_("61"), S_("married again")], "r", (60, 130)),
            (575.4, 586.4, ("tape", 63.0), [H_("63"), S_("co-founded WACO Theater Center")], "r", (60, -170)), (579.8, 586.4, ("tape", 70.0), [H_("70"), S_("helped launch Cécred")], "l", (-60, 140)),
            (587.3, 594.2, ("tape", 71.0), [H_("71"), S_("published Matriarch: a bestseller,"), S_("an Oprah's Book Club selection")], "r", (360, -200))]),
    T("N", 596.7, cam=[(596.7, ("o", "P05", .5, .5, .95), 0), (598.0, ("o", "P05", .5, .35, 1.2), 6.0)],
      tags=[(597.6, 604.2, ("o", "P05", .97, .3), [H_("TINA KNOWLES"), S_("HollyRod DesignCare"), S_("gala, 2023")], "r", (60, -40))]),
    D("N", 604.4, [L("oval", "B05_02", 2.0, t_out=9.2, h=820), L("book", "B05_04", 46.0, t_in=8.6, develop=None, h=560, keys=[(0, 960, 560, 560), (12, 960, 560, 590)])]),
    T("N", 624.1, cam=[(624.1, ("o", "CBS", .5, .5, .95), 0), (("g", 0.0), ("o", "CBS", .5, .5, 1.38), 1.2), (629.5, ("o", "CBS", .5, .5, 1.1), 2.0), (637.6, ("o", "E7", .5, .5, 1.12), 1.8)],
      tags=[(630.0, 637.4, ("o", "CBS", .45, .06), [H_("CBS MORNINGS")], "r", (60, -130))],
      slide=[("E7", 636.8, 637.6, None)]),
    T("N", 644.5, cam=[(644.5, ("o", "DIAGNOSIS", .5, .5, 1.15), 0)]),
    D("N", 653.0, [L("oval", "B05_05", 2.0, h=820, fill=(1.2, .3, .55))]),
    T("N", 666.1, cam=[(666.1, ("o", "REF07", .5, .5, .95), 0), (667.6, ("o", "REF07", .55, .45, 1.2), 6.0)],
      tags=[(667.2, 674.0, ("o", "REF07", .97, .28), [H_("TINA KNOWLES"), S_("celebrating Matriarch,"), S_("2025")], "r", (60, -40))]),
    D("N", 674.3, [L("book", "B05_04", 30.0, t_out=13.2, h=560, keys=[(0, 960, 560, 560), (13, 960, 560, 600)])]),
    D("N", 687.0, [L("house", "B06_02", .5, t_out=10.6, h=800), L("oval", "B02_04", 16.0, t_in=10.0, develop=None, h=820)]),
    T("N", 704.4, cam=[(704.4, ("o", "P09", .5, .5, 1.0), 0), (705.5, ("o", "P09", .5, .5, 1.2), 9.0), (715.2, ("o", "FOUR", .5, .5, 1.2), 1.8)],
      tags=[(705.2, 714.9, ("o", "P09", .5, .2), [H_("MATRIARCH"), S_("pages from the memoir")], "r", (330, -90))]),

    # ================================================================== CHAPTER 7
    C("N", 728.9, 7),
    T("N", 731.6, cam=[(731.6, ("o", "P10", .5, .5, 1.0), 0), (733.0, ("o", "P10", .45, .5, 1.25), 9.0), (745.0, ("o", "KEEP", .5, .5, 1.2), 1.8)],
      tags=[(732.8, 744.8, ("o", "P10", .25, .1), [H_("TINA KNOWLES"), S_("with Matriarch, 2025")], "r", (330, -50))]),
    D("N", 752.6, [L("oval", "B06_06", 5.0, h=820)]),
    T("N", 766.8, cam=[(766.8, ("o", "ASK", .5, .5, 1.2), 0)]),
    D("N", 775.2, [L("book", "B05_02", 14.0, h=560, keys=[(0, 960, 560, 560), (14, 960, 560, 600)], fill=(1.2, .5, .45))]),
    T("N", 788.6, cam=[(788.6, ("o", "E9", .5, .5, 1.15), 0)], slide=[("E9", ("g", -.4), ("g", .2), None)]),
    D("N", 789.9, [L("oval", "B01_01", 25.0, t_out=7.0, h=820), L("frame", "B01_02", .5, t_in=6.4, develop=None, h=700)]),
    T("N", 802.3, cam=[(802.3, ("o", "HEAD", .5, .5, .85), 0), (803.6, ("o", "HEAD", .5, .5, .85), .1), (804.6, ("o", "P13", .5, .5, .85), 1.0), (805.8, ("o", "P04", .5, .5, .85), 1.0),
                       (807.6, ("o", "COVER", .5, .5, .95), 1.5), (811.9, ("o", "REF05", .55, .45, 1.0), 2.4), (814.8, ("o", "REF05", .7, .3, 1.3), 2.2), (823.0, ("xy", 1950, -600, .128), 3.0), (826.4, ("o", "P06", .5, .45, 1.05), 3.6)],
      loupe=[(815.4, 822.6, ("o", "REF05", .71, .235), 150, 1.9)],
      tags=[(803.6, 811.0, ("o", "HEAD", .5, .25), [H_("OPENED A SALON")], "r", (60, -250)), (804.9, 811.0, ("o", "P13", .35, .025), [H_("DESIGNED CLOTHES")], "r", (60, -150)),
            (806.2, 811.0, ("o", "P04", .55, .03), [H_("PURSUED HER OWN WORK")], "r", (60, -130)), (808.7, 811.5, ("o", "COVER", .07, .085), [H_("HER NAME ON THE COVER")], "l", (-120, 40)),
            (817.5, 822.2, ("o", "REF05", .71, .235), [H_("A MOTHER")], "r", (170, -130)), (818.9, 822.2, ("o", "REF05", .71, .235), [H_("A CREATOR")], "r", (200, -20)),
            (820.2, 822.2, ("o", "REF05", .71, .235), [H_("A BUSINESSWOMAN")], "r", (180, 95)), (821.4, 822.2, ("o", "REF05", .71, .235), [H_("AN AUTHOR")], "r", (120, 200))],
      light=[(830.6, 1.0), (831.4, 0.0)]),
]
