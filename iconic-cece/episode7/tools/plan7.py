"""The edit of Episode Seven (second cut) as data: where every card, paragraph of narration and shot sits in the film, with each shot anchored to a spoken word (words.json from the narration beats).
Every picture is made from the supplied photographs and clips (v2shots.py / treat7.py), in the four print languages: stained glass (the opening and the close), woodcut (Chapter 2 and 5, the second in colour),
halftone (Chapter 3) and silkscreen (Chapter 4).  Import this for the timeline (the mix and the captions do), or run it to write $ICONIC_WORK/ep7/timeline.json and print the chapter times.
All times are absolute film seconds."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import EP, W, H, CLIPS_SRC

BEATS = json.load(open(f"{EP}/narr/beats.json"))["beats"]; WORDS = json.load(open(f"{EP}/narr/words.json"))["beats"]
TITLE_LINE = json.load(open(f"{EP}/narr/beats.json")).get("title_line") or {}
TITLES = ["The Laugh That Opens the Door", "Finding a Place to Speak", "Learning What the Room Will Hear", "Bringing Her Story to the Screen", "Recognizing the Good in the Life We Have", "A Voice She Can Call Her Own"]
STING_IN, STING_OUT = 8.4, 12.8                      # the series bumper and outro, as supplied
CARD, LEAD, GAP, TAIL = 4.6, .7, .45, 2.2             # chapter card, quiet before the first word, space between paragraphs, breath after a chapter
SLOT_LEAD = .8                                       # the series title card: a beat of music, then Cheryl Pullins's own sign-off
TITLE_SLOT = SLOT_LEAD + TITLE_LINE.get("dur", 7.22) + 1.3
NAME_AT_OFF = SLOT_LEAD + 6.0                        # "Ms. Pat" is spoken 6.24 s into the sign-off
END_TAIL, CRED_CARD, CRED_ROLL = 3.6, 6.5, 13.5

# ------------------------------------------------------------------------------------------------ layout
BS, BE, CH = {}, {}, []                              # beat start / end, chapter records
cur = STING_IN
for ch in range(6):
    first = next(b["i"] for b in BEATS if b["chapter"] == ch); last = max(b["i"] for b in BEATS if b["chapter"] == ch)
    card0 = cur; card1 = cur + CARD; cur = card1 + LEAD
    for b in BEATS:
        if b["chapter"] != ch: continue
        BS[b["i"]] = cur; BE[b["i"]] = cur + b["dur"]; cur += b["dur"] + (GAP if b["i"] != last else 0)
    tail = 1.0 if ch == 0 else (END_TAIL if ch == 5 else TAIL); end = BE[last] + tail
    CH.append(dict(n=ch, title=TITLES[ch], card0=card0, card1=card1, first=first, last=last, narr0=BS[first], narr1=BE[last], end=end)); cur = end
    if ch == 0: SLOT0 = cur; cur += TITLE_SLOT; SLOT1 = cur
CRED0 = cur; ROLL0 = CRED0 + CRED_CARD; OUT0 = ROLL0 + CRED_ROLL; TOTAL = OUT0 + STING_OUT

def _norm(s): return re.sub(r"[^a-z0-9\-']", "", s.lower())
def A(b, word, nth=0, end=False):
    """absolute time of a spoken word in beat b (its start, or its end)"""
    n = 0
    for w, t0, t1 in WORDS[b]["words"]:
        if _norm(w) == _norm(word):
            if n == nth: return BS[b] + (t1 if end else t0)
            n += 1
    raise KeyError(f"{word!r} not in beat {b}")

# ------------------------------------------------------------------------------------------------ helpers
CREAM, GOLD, INK, MAG, PLUM = (250, 238, 214), (214, 176, 96), (20, 10, 22), (178, 32, 111), (74, 32, 72)
SH_INK = (4, 5, INK, .9)
def tx(text, t, x=960, y=900, size=110, font="Cinzel_Variable:700", col=CREAM, mode="slam", t1=None, shadow=SH_INK, rot=0.0, track=.05, out=.3):
    """a word or line that arrives on a spoken word (kinetic type, treat7.kin)"""
    d = dict(text=text, t0=t, x=x, y=y, size=size, font=font, col=col, mode=mode, shadow=shadow, rot=rot, track=track, out=out)
    if t1 is not None: d["t1"] = t1
    return d
def SL(text, t, x=960, y=900, size=130, col=CREAM, rot=0.0, **kw):
    kw.setdefault("shadow", (5, 6, INK, .92))
    return tx(text, t, x, y, size, "AlfaSlabOne_Regular", col, rot=rot, track=.02, **kw)    # slab, for the woodcut / silkscreen chapters
def BS_(text, t, x=960, y=900, size=130, col=CREAM, **kw): return tx(text, t, x, y, size, "BigShouldersDisplay_Variable:800", col, track=.03, **kw)         # condensed, for the halftone dossier

S = []
def run(items, end, tr=None):
    """items: (t0, id, kind, params [, transition]); each shot lasts until the next one starts, the last until `end`.  A transition blends the previous shot into this one."""
    for i, it in enumerate(items):
        t0, sid, k, p = it[:4]; trn = it[4] if len(it) > 4 else tr
        t1 = items[i + 1][0] if i + 1 < len(items) else end
        sh = dict(id=sid, k=k, t0=round(t0, 3), t1=round(t1, 3), p=p)
        if trn and i > 0: sh["tr"] = trn
        S.append(sh)
INK_TR = dict(kind="ink", dur=.7); DOT_TR = dict(kind="dots", dur=.8); BAR_TR = dict(kind="bars", dur=.6); SHARD_TR = dict(kind="shards", dur=.9); FLASH_TR = dict(kind="flash", dur=.7)
LTS = []
def lt(t0, t1, l1, l2): LTS.append(dict(t0=t0, t1=t1, l1=l1, l2=l2))
def cam(t0, t1, a, b): return [(t0, a), (t1, b)]

# ================================================================================================ Chapter 1: the glass (a laugh in a hall)
def ch1():
    c = CH[0]; T0 = c["card1"]; a = lambda b, w, n=0: A(b, w, n); lau = a(0, "laugh")
    wm = [a(3, "stand-up"), a(3, "books"), a(3, "television"), a(3, "conversations")]
    panels = [dict(pid="D06", face=.50, dy=.04), dict(pid="D04", face=.50, dy=.04), dict(pid="D07", crop=(.5, .5, 1.0)), dict(pid="K01", crop=(.5, .78, .85)), dict(pid="D01", face=.55, dy=.02), dict(pid="H12", face=.40, dy=.05)]
    for i, d in enumerate(panels):
        if 1 <= i <= 4: w = wm[i - 1]; d["light"] = [(0, .22), (w - .25, .22), (w + .2, 1.45), (w + 1.5, 1.0)]
        else: d["light"] = [(0, .22), (wm[0] - 1.5, .22), (wm[0] - .6, .9)]
    pw_, gap = 520, 90; CW = len(panels) * pw_ + (len(panels) + 1) * gap; px = lambda i: (gap + i * (pw_ + gap) + pw_ / 2) / CW
    cam3 = [(a(3, "She") - .2, (px(0) + .06, .5, 1.0)), (wm[0], (px(1), .5, 1.0)), (wm[1], (px(2), .5, 1.0)), (wm[2], (px(3), .5, 1.0)), (wm[3], (px(4), .5, 1.0)), (a(3, "in") - .1, (px(4) + .04, .5, 1.04))]
    for i, (n, w) in enumerate(zip(("STAND-UP", "BOOKS", "TELEVISION", "CONVERSATIONS"), wm)): panels[i + 1]["label"] = (n, w - .05, 50)
    pw5 = [dict(pid="H11", face=.42, dy=.06), dict(pid="H06", face=.40, dy=.04), dict(pid="H13", face=.42, dy=.05)]
    for i, d in enumerate(pw5): w = a(5, ("personal", "questions", "familiar")[i]); d["light"] = [(0, .2), (w - .2, .2), (w + .3, 1.35), (w + 1.5, 1.0)]
    items = [
        (T0, "g00", "gphoto", dict(pid="H14", face=.40, dx=.22, assemble=(T0 + .2, lau + .5), light=[(0, 1.0), (lau - .05, 1.0), (lau + .15, 1.7), (lau + .9, 1.0)], texts=[tx("LAUGH", lau, 430, 905, 150)], size=34, cam=cam(T0, BS[1], (.5, .5, 1.0), (.52, .5, 1.1)))),
        (BS[1], "g01", "gbank", dict(panels=[dict(pid="H11", face=.42, dy=.06, light=[(0, .15), (a(1, "People"), .15), (a(1, "People") + .4, 1.0)]),
                                              dict(pid="H06", face=.40, dy=.04, light=[(0, .15), (a(1, "settle"), .15), (a(1, "settle") + .4, 1.0)]),
                                              dict(pid="H13", face=.42, dy=.05, light=[(0, .15), (a(1, "chairs"), .15), (a(1, "chairs") + .4, 1.0)])], gap=110, pw=560, ph=880,
                                      cam=[(BS[1], (.5, .5, 1.12)), (a(1, "Someone") - .2, (.5, .5, .98))])),
        (a(1, "Someone") - .1, "g02", "gphoto", dict(pid="H05", face=.34, dx=-.2, assemble=(0, 0), clear=(a(1, "recognizes"), a(1, "recognizes") + 1.4), seed=5, light=[(0, .9), (a(1, "recognizes"), 1.5), (a(1, "recognizes") + 1.2, 1.0)],
                                                       texts=[tx("RECOGNIZES", a(1, "recognizes"), 1400, 480, 104), tx("A DETAIL FROM", a(1, "detail"), 1400, 600, 56, col=GOLD, mode="rise", track=.2), tx("HER OWN LIFE", a(1, "life."), 1400, 680, 56, col=GOLD, mode="rise", track=.2)])),
        (a(1, "subject") - .1, "g03", "gphoto", dict(pid="H08", face=.28, dx=.2, seed=7, palette="jewel", light=[(0, 1.0), (a(1, "felt"), .5), (a(1, "difficult") + .3, .38), (a(1, "spoken") - .2, .6), (a(1, "spoken"), 1.6), (a(1, "spoken") + 1.0, 1.1)])),
        (BS[2], "g04", "gphoto", dict(pid="H10", face=.30, dx=-.18, seed=2, assemble=(BS[2], BS[2] + .5), clear=(a(2, "ability"), a(2, "ability") + 1.1), texts=[tx("MS. PAT", a(2, "Ms."), 1420, 560, 170, mode="slam"), tx("HAS BUILT A CAREER", a(2, "built"), 1420, 720, 52, track=.22, col=CREAM, mode="rise")]), SHARD_TR),
        (BS[3], "g05", "gphoto", dict(pid="H02", face=.30, dx=-.20, seed=4, texts=[tx("DIRECT.", a(3, "direct,"), 1430, 440, 118), tx("PERSONAL.", a(3, "personal,"), 1430, 590, 118), tx("HER OWN.", a(3, "her"), 1430, 740, 118, col=GOLD)]), SHARD_TR),
        (a(3, "She") - .2, "g06", "gbank", dict(panels=panels, gap=gap, pw=pw_, ph=860, cam=cam3)),
        (a(3, "in") - .1, "g07", "gphoto", dict(pid="H12", face=.24, dx=.18, seed=6, palette="jewel", light=[(0, .5), (a(3, "close"), 1.0)], clear=(a(3, "together"), a(3, "together") + 1.2))),
        (BS[4], "gl2", "glass", dict(cam=[(BS[4], (0, 1850, 5000), 0, 0, 52), (BE[4] + .3, (0, 2650, 2800), 0, 5, 40)], amt={**{str(i): [(0, 1.0)] for i in range(1, 21)}, "0": [(0, 0.0)]},
                                     st={"eye": [(0, 1.0)], "tint": [(0, (1.0, .9, .72))], "exp": [(0, 1.1)]}, eyes=[(0, "portrait")], chairs=1), FLASH_TR),
        (BS[5], "g08", "gphoto", dict(pid="H04", face=.16, seed=9, palette="jewel", assemble=(BS[5], BS[5] + .9), light=[(0, .8), (a(5, "changes"), 1.3), (a(5, "circumstance"), .8)], texts=[tx("THE PUBLIC STORY", a(5, "public"), 960, 230, 84, mode="rise", track=.2, col=CREAM)]), SHARD_TR),
        (a(5, "personal") - .15, "g09", "gbank", dict(panels=pw5, gap=130, pw=560, ph=880, cam=[(a(5, "personal") - .15, (.5, .5, 1.12)), (a(5, "how") - .1, (.5, .5, 1.0))],
                                                       texts=[tx("MANY WOMEN", a(5, "many"), 960, 1010, 58, mode="rise", track=.22, col=GOLD)])),
        (a(5, "how"), "g10", "gphoto", dict(pid="D01", face=.30, dx=.05, seed=8, texts=[tx("CARE FOR A FAMILY", a(5, "care"), 960, 960, 84)])),
        (a(5, "how", 1), "g11", "gphoto", dict(pid="H07", face=.18, dx=-.05, dy=.0, seed=10, texts=[tx("MOVE FORWARD", a(5, "move"), 960, 960, 84)], cam=cam(a(5, "how", 1), a(5, "how", 2), (.5, .5, 1.0), (.5, .46, 1.12)))),
        (a(5, "how", 2), "g12", "gphoto", dict(pid="H08", face=.27, dx=-.17, seed=11, clear=(a(5, "joy"), a(5, "joy") + 1.3), light=[(0, 1.0), (a(5, "joy"), 1.8), (a(5, "joy") + 1.2, 1.0)],
                                                texts=[tx("RECOGNIZE", a(5, "recognize"), 1450, 480, 100), tx("JOY", a(5, "joy"), 1450, 650, 190, col=GOLD)])),
        (BS[6], "inc", "incised", dict(lines=["THERE WILL BE", "LAUGHTER HERE."], size=150, band=[BS[6] - .3, BS[7] + 2.4], gild=a(6, "laughter"))),
        (BS[7] + 2.4, "g13", "gphoto", dict(pid="H13", face=.22, dx=.0, seed=12, texts=[tx("THE LIFE SHE HAS BUILT", a(7, "life"), 960, 960, 70, mode="rise", track=.2, col=GOLD)], assemble=(BS[7] + 2.4, BS[7] + 3.0)), SHARD_TR),
        (a(7, "built") - .1, "g14", "gphoto", dict(pid="H14", face=.34, dx=.0, seed=3, clear=(a(7, "built") + .1, a(7, "built") + 1.3))),
    ]
    run(items, c["end"])

# ================================================================================================ Chapter 2: the woodcut (finding a place to speak)
WOOD = [(244, 190, 60), (214, 80, 60), (110, 30, 90)]
WOOD2 = [(240, 214, 150), (200, 90, 50), (84, 34, 70)]
def wcam(t0, t1, z0=.80, z1=.86, cx=1152, cy=648): return [(t0, (cx, cy, z0)), (t1, (cx, cy, z1))]
def ch2():
    c = CH[1]; T0 = c["card1"]; a = lambda b, w, n=0: A(b, w, n)
    ps = lambda t0, d=.8, g=.2: [t0 + .1 + i * (d + g) for i in range(4)]
    items = [
        (T0, "w01", "wood", dict(kind="name", flip=a(8, "Ms."), cam=wcam(T0, BS[9], .78, .82), cap=dict(text="PATRICIA WILLIAMS", t=a(8, "Patricia")))),
        (BS[9], "w02", "wood", dict(kind="skyline", rev=BS[9] + .05, cam=wcam(BS[9], a(9, "responsibilities") - .1, .84, .96), cap=dict(text="ATLANTA", t=a(9, "Atlanta"))), INK_TR),
        (a(9, "responsibilities") - .1, "w03", "reduct", dict(pid="H06", face=.30, dx=.12, pal=WOOD, passes=ps(a(9, "responsibilities") - .1, .6, .1), pass_dur=.6, seed=3), INK_TR),
        (BS[10], "w04", "reduct", dict(pid="H10", face=.34, dx=-.16, pal=WOOD, passes=ps(BS[10], .6, .12), pass_dur=.6, seed=4,
                                         texts=[SL("COMEDY", a(10, "comedy"), 1400, 560, 150), SL("& WRITING", a(10, "writing."), 1400, 720, 100, col=(250, 214, 140))]), INK_TR),
        (BS[11], "w05", "reduct", dict(pid="H05", face=.20, dx=.0, pal=WOOD2, passes=ps(BS[11], 1.0, .25), pass_dur=1.0, seed=5, cam=cam(BS[11], a(11, "center"), (.5, .5, 1.0), (.52, .42, 1.1))), INK_TR),
        (a(11, "center") - .1, "w06", "reduct", dict(pid="D04", face=.30, dx=.1, pal=WOOD, passes=ps(a(11, "center") - .1, .6, .1), pass_dur=.6, seed=6, lift=.7), INK_TR),
        (BS[12], "w07", "wood", dict(kind="stage", rev=BS[12] + .05, cam=wcam(BS[12], a(12, "became"), .84, .94), cap=None), INK_TR),
        (a(12, "became"), "w08", "reduct", dict(pid="H02", face=.30, dx=-.12, pal=WOOD2, passes=ps(a(12, "became"), .5, .1), pass_dur=.5, seed=7, texts=[SL("AN IMPORTANT", a(12, "important"), 1450, 520, 84), SL("STEP", a(12, "step"), 1450, 690, 170, col=(250, 214, 140))]), INK_TR),
        (BS[13], "w09", "reduct", dict(pid="H14", face=.30, dx=-.08, pal=WOOD, passes=ps(BS[13], .5, .1), pass_dur=.5, seed=8,
                                         texts=[SL("A SMALL AMOUNT", a(13, "small"), 1500, 410, 60, mode="type"), SL("OF TIME.", a(13, "time"), 1500, 485, 60, mode="type"), SL("A DIRECT", a(13, "direct"), 1500, 690, 60, mode="type", col=(250, 214, 140)), SL("RESPONSE.", a(13, "response."), 1500, 765, 60, mode="type", col=(250, 214, 140))]), INK_TR),
        (a(13, "The"), "w10", "wood", dict(kind="room", rev=a(13, "The"), rev_dur=1.8, cam=[(a(13, "The"), (1152, 780, .88)), (BS[14], (1152, 640, .96))], cap=None), INK_TR),
        (BS[14], "w11", "reduct", dict(pid="D03", face=.26, dx=-.05, pal=WOOD2, passes=ps(BS[14], .5, .1), pass_dur=.5, seed=9, lift=.7, texts=[SL("DEMANDING", a(14, "demanding"), 500, 960, 86, rot=-2), SL("CLARIFYING", a(14, "clarifying."), 1420, 960, 86, rot=2, col=(250, 214, 140))]), INK_TR),
        (BS[15], "w12", "reduct", dict(pid="H01", face=.30, dx=.1, pal=WOOD, passes=ps(BS[15], .5, .1), pass_dur=.5, seed=10, texts=[SL("A FORM", a(15, "form"), 470, 560, 130), SL("OF HER OWN", a(15, "speaking"), 470, 720, 90, col=(250, 214, 140))]), INK_TR),
        (BS[16], "w13", "reduct", dict(pid="H13", face=.22, dx=-.1, pal=WOOD2, passes=ps(BS[16], .5, .1), pass_dur=.5, seed=11, texts=[SL("PRIVATE", a(16, "private"), 1500, 520, 120, col=PLUM, rot=-2, shadow=None)]), INK_TR),
        (a(16, "into") - .1, "w14", "reduct", dict(pid="H09", face=.26, dx=.0, pal=WOOD, passes=[a(16, "into") - .1], pass_dur=.5, seed=12, peel=(a(16, "public"), a(16, "public") + 1.5), texts=[SL("PUBLIC", a(16, "public"), 480, 520, 130, rot=-2, t1=a(16, "public") + 1.4)], cam=cam(a(16, "into"), c["end"], (.5, .5, 1.0), (.5, .46, 1.1))), INK_TR),
    ]
    run(items, c["end"])

# ================================================================================================ Chapter 3: the halftone (learning what the room will hear)
HT = lambda t0: t0
def ch3():
    c = CH[2]; T0 = c["card1"]; a = lambda b, w, n=0: A(b, w, n); bar0 = c["card0"]; rec = a(19, "recognize")
    court = "MSPI_302_Safaree_Touch"; anoth = "MSPI_301_Another_Man"
    items = [
        (T0, "h01", "cmyk", dict(pid="D02", face=.34, swell=(T0 + .1, T0 + 2.2), texts=[BS_("STAND-UP COMEDY", a(17, "Stand-up"), 480, 880, 120, col=CREAM, shadow=(3, 4, INK, .6))]), None),
        (a(17, "rhythm") - .3, "h02", "half", dict(kind="numerals", hits=[a(17, "rhythm"), a(17, "emphasis,"), a(17, "moment")], bar_t0=bar0), DOT_TR),
        (BS[18], "h03", "cmyk", dict(pid="H10", face=.30, dx=-.16, swell=(BS[18], BS[18] + 1.0), texts=[BS_("PERFORMING", a(18, "performing"), 1450, 600, 160, col=PLUM, shadow=None)]), DOT_TR),
        (a(18, "appearances") - .1, "h04", "clipfx", dict(clip=anoth, src=9.5, fx="half", pitch=11, flash=True), DOT_TR),
        (BS[19], "h05", "cmyk", dict(pid="H02", face=.32, dx=.16, swell=(BS[19], BS[19] + .8), texts=[BS_("STARTLING", a(19, "startling,"), 540, 520, 150, col=CREAM, shadow=(3, 4, INK, .6)), BS_("SPECIFIC.", a(19, "specific."), 540, 680, 150, col=GOLD, shadow=(3, 4, INK, .6))]), DOT_TR),
        (a(19, "A"), "h06", "cmyk", dict(pid="D04", crop=(.50, .74, .46), swell=(a(19, "A"), a(19, "A") + .6), texts=[BS_("A HOUSEHOLD", a(19, "household,"), 960, 930, 100, col=CREAM, shadow=(3, 4, INK, .5))]), None),
        (a(19, "relationship,") - .1, "h07", "cmyk", dict(pid="D01", crop=(.45, .36, .85), swell=(a(19, "relationship,"), a(19, "relationship,") + .6), texts=[BS_("A RELATIONSHIP", a(19, "relationship,"), 960, 930, 100, col=CREAM, shadow=(3, 4, INK, .5))]), None),
        (a(19, "familiar"), "h08", "clipfx", dict(clip=anoth, src=3.0, fx="half", pitch=11, texts=[BS_("A SOCIAL RULE", a(19, "rule"), 960, 930, 100, col=CREAM, shadow=(3, 4, INK, .5))]), None),
        (rec - .2, "h09", "half", dict(kind="zoom", pid="H10", crop=[.50, .26, .80], cx=.47, cy=.24, zoom=[(rec - .2, 1.2), (rec + .1, 2.7)], ignite=rec + .1, spread=BS[20] - rec - .2), DOT_TR),
        (BS[20], "h10", "cmyk", dict(pid="H14", face=.36, dx=.0, swell=(BS[20], BS[20] + .6), pulse=[(a(20, "connection.") - .1, 0), (a(20, "connection.") + .1, 1), (a(20, "connection.") + .8, 0)], texts=[BS_("RECOGNITION", a(20, "recognition"), 960, 960, 130, col=CREAM, shadow=(3, 4, INK, .5))]), DOT_TR),
        (BS[21], "h11", "half", dict(kind="beat", pid="H12", crop=[.52, .30, .78], bar_t0=bar0, pitch=15), DOT_TR),
        (a(21, "and"), "h12", "clipfx", dict(clip=court, src=11.0, fx="half", pitch=11, flash=True, texts=[BS_("THE AUDIENCE", a(21, "audience"), 1400, 930, 100, col=CREAM, shadow=(3, 4, INK, .5))]), DOT_TR),
        (BS[22], "h13", "cmyk", dict(pid="H08", face=.30, dx=.12, swell=(BS[22], BS[22] + .6), texts=[BS_("QUICKLY", a(22, "quickly."), 560, 760, 150, col=CREAM, shadow=(3, 4, INK, .6))]), DOT_TR),
        (a(22, "The"), "h14", "half", dict(kind="proofs", pid="H12", crop=[.52, .30, .78], pan=[(a(22, "The"), 0), (BS[23] + 2.0, 330)]), DOT_TR),
        (BS[23] + 2.0, "h15", "cmyk", dict(pid="H10", face=.28, dx=.14, swell=(BS[23] + 2.0, BS[23] + 2.6), texts=[BS_("PROFESSIONAL", a(23, "professional"), 540, 560, 130, col=CREAM, shadow=(3, 4, INK, .6)), BS_("COMEDIAN", a(23, "comedian,"), 540, 720, 130, col=CREAM, shadow=(4, 5, INK, .85))]), DOT_TR),
        (a(23, "with"), "h16", "cmyk", dict(pid="H06", face=.30, dx=-.14, swell=(a(23, "with"), a(23, "with") + .6), texts=[BS_("A CRAFT", a(23, "craft"), 1420, 560, 150, col=CREAM, shadow=(3, 4, INK, .6))]), DOT_TR),
        (BS[24], "h17", "cmyk", dict(pid="H03", face=.24, dx=.0, swell=(BS[24], BS[24] + .6), texts=[BS_("THE PUBLIC PERSONA", a(24, "persona"), 960, 960, 80, col=CREAM, shadow=(3, 4, INK, .5))]), DOT_TR),
        (a(24, "particular") - .2, "h18", "cmyk", dict(pid="H02", crop=(.435, .245, .24), swell=(a(24, "particular") - .2, a(24, "particular") + .4), pulse=[(a(24, "voice.") - .2, 0), (a(24, "voice.") + .1, 1), (a(24, "voice.") + .9, 0)], texts=[BS_("A PARTICULAR VOICE", a(24, "voice."), 960, 960, 90, col=CREAM, shadow=(3, 4, INK, .5))]), None),
        (BS[25], "h19", "half", dict(kind="stamp", pid="H02", crop=[.52, .30, .80], word="WORK", hit=a(25, "work")), DOT_TR),
        (a(25, "in"), "h20", "clipfx", dict(clip=anoth, src=18.0, fx="half", pitch=11, texts=[BS_("DIFFERENT ROOMS", a(25, "rooms"), 960, 930, 100, col=CREAM, shadow=(3, 4, INK, .5))]), DOT_TR),
        (a(25, "through"), "h21", "cmyk", dict(pid="H13", face=.22, dx=.0, swell=(a(25, "through"), a(25, "through") + .7), texts=[BS_("DIFFERENT FORMATS", a(25, "formats"), 960, 960, 90, col=CREAM, shadow=(3, 4, INK, .6))]), DOT_TR),
    ]
    run(items, c["end"])
    lt(a(18, "appearances"), BS[19], "Ms. Pat Settles It", "Ms. Pat presiding · BET+ excerpt (permission pending)")
    lt(a(21, "and"), BS[22], "Ms. Pat Settles It", "Audience · BET+ excerpt (permission pending)")

# ================================================================================================ Chapter 4: the silkscreen (the books and the shows)
def ch4():
    c = CH[3]; T0 = c["card1"]; a = lambda b, w, n=0: A(b, w, n)
    ar = a(26, "Rabbit,"); sh_t = a(28, "Show"); st = a(31, "Settles"); push0 = st - .9; clip0 = st + .5; clip1 = clip0 + 3.0
    ink2 = [(40, 22, 40), (150, 30, 100), (230, 120, 40), (240, 190, 80), (250, 238, 214)]
    ink3 = [(30, 20, 60), (74, 32, 72), (178, 32, 111), (232, 150, 50), (250, 226, 170)]
    items = [
        (T0, "s01", "silk", dict(kind="rabbit", prog=[(T0, 0.0), (ar - .4, 9.0), (ar + 1.2, 99.0), (BE[26], 99.0)], settle=BE[26] - .3, scale=[(T0, .58), (BE[26], .66)], x=[(0, 0)], y=[(0, 0)], rot=[(T0, -1.2), (BE[26], 0.0)])),
        (BS[27], "s02", "silkp", dict(pid="H01", face=.34, dx=-.14, inks=ink2, passes=[BS[27] + .1 + .5 * i for i in range(5)], texts=[SL("A BOOK", a(27, "book"), 1450, 520, 170), SL("A SUSTAINED FORM", a(27, "sustained"), 1450, 700, 70, col=(250, 214, 140))]), BAR_TR),
        (a(27, "allowing"), "s03", "silkp", dict(pid="H03", face=.14, dx=.0, inks=ink3, passes=[a(27, "allowing") + .1 + .4 * i for i in range(5)], texts=[SL("BEYOND THE", a(27, "beyond"), 480, 520, 90), SL("STAND-UP SET", a(27, "stand-up"), 480, 640, 90, col=(250, 214, 140))]), BAR_TR),
        (BS[28], "s04", "clipfx", dict(clip="MSPI_301_Tommie_Lee_Smoke", src=3.0, fx="silk", inks=ink2, texts=[SL("TELEVISION", a(28, "television"), 1380, 930, 100)], cam=cam(BS[28], a(28, "The", 1), (.5, .5, 1.0), (.5, .5, 1.08))), BAR_TR),
        (a(28, "The", 1) - .1, "s05", "silk", dict(kind="show", prog=[(a(28, "The", 1) - .1, 0.0), (a(28, "The", 1) + 1.3, 99.0), (BE[29], 99.0)], settle=sh_t - .3, art=sh_t - .1, scale=[(a(28, "The", 1) - .1, .58), (BS[29], .64)], x=[(0, 0)], y=[(0, 0)], rot=[(0, 0)]), BAR_TR),
        (BS[29], "s06", "silkp", dict(pid="K01", crop=(.5, .66, .95), inks=ink2, passes=[BS[29] + .1 + .5 * i for i in range(5)], cam=cam(BS[29], BS[30], (.5, .5, 1.0), (.5, .55, 1.12)), texts=[SL("A STORY OTHERS", a(29, "story"), 960, 160, 80), SL("CAN PERFORM", a(29, "perform."), 960, 260, 80, col=(250, 214, 140))]), BAR_TR),
        (BS[30], "s07", "silk", dict(kind="exploded", name="show", pal=0, t_open=BS[30] + .2, t_close=a(30, "A", 1) - .3), BAR_TR),
        (a(30, "A", 1), "s08", "silkp", dict(pid="H05", face=.14, inks=ink3, passes=[a(30, "A", 1) + .1 + .5 * i for i in range(5)], texts=[SL("SHAPED INTO", a(30, "shaped"), 480, 560, 90), SL("A LARGER NARRATIVE", a(30, "narrative."), 480, 680, 70, col=(250, 214, 140))]), BAR_TR),
        (BS[31], "sk4", "silk", dict(kind="settles", prog=[(BS[31], 0.0), (BS[31] + 2.0, 99.0)], settle=BS[31] + 2.6, scale=[(BS[31], .56), (push0, .62), (clip0 - .1, 2.5), (clip1, 2.5), (clip1 + .3, .66)],
                                      clip=f"{CLIPS_SRC}/MSPI_301_Tommie_Lee_Smoke_16x9.mp4", clip_src=13.6, clip_t0=clip0, clip_t1=clip1), BAR_TR),
        (clip1 + .2, "s09", "clipfx", dict(clip="MSPI_301_Another_Man", src=10.0, fx="silk", inks=ink3, texts=[SL("ANOTHER FORMAT", a(31, "format."), 1360, 930, 100)]), BAR_TR),
        (a(32, "professional") - .25, "s10", "silkp", dict(pid="H11", face=.22, inks=ink2, passes=[a(32, "professional") + .1 + .35 * i for i in range(5)], texts=[SL("A PROFESSIONAL LIFE", a(32, "professional"), 960, 160, 84), SL("GROWING ACROSS PLATFORMS", a(32, "platforms."), 960, 270, 60, col=(250, 214, 140))]), BAR_TR),
        (BS[33], "s11", "silkp", dict(pid="D04", face=.30, dx=-.15, inks=ink3, passes=[BS[33] + .1 + .45 * i for i in range(5)], texts=[SL("A STAGE", a(33, "stage"), 1450, 560, 150)]), BAR_TR),
        (a(33, "was"), "s12", "clipfx", dict(clip="MSPI_302_Safaree_Touch", src=12.0, fx="silk", inks=ink2, texts=[SL("BOOKS AND", a(33, "books"), 1370, 850, 90), SL("RECURRING PROGRAMS", a(33, "programs."), 1370, 960, 62, col=(250, 214, 140))]), BAR_TR),
        (BS[34], "sk5", "silk", dict(kind="wall", scale=[(BS[34], .64), (BE[34], .54)], xs=[(0, 600)], pan=[(BS[34], -300), (BS[34] + 2.5, 0)],
                                      pal=[[(0, 0), (a(34, "forms"), 0), (a(34, "forms") + .05, 1), (a(34, "continued"), 1), (a(34, "continued") + .05, 0)], [(0, 1), (a(34, "forms"), 1), (a(34, "forms") + .05, 2), (a(34, "continued"), 2), (a(34, "continued") + .05, 0)], [(0, 2), (a(34, "forms"), 2), (a(34, "forms") + .05, 0), (a(34, "continued"), 0), (a(34, "continued") + .05, 0)]]), BAR_TR),
    ]
    run(items, c["end"])
    lt(clip0 + .1, clip1, "Ms. Pat Settles It", "Ms. Pat presiding · BET+ excerpt (permission pending)")
    lt(sh_t + .3, sh_t + 4.5, "The Ms. Pat Show", "Season key art, BET+ (permission pending)")
    lt(clip1 + .4, a(32, "professional") - .3, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")
    lt(BS[29] + .3, BS[29] + 4.0, "The Ms. Pat Show", "Season key art, BET+ (permission pending)")
    lt(BS[28] + .2, a(28, "The", 1) - .3, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")
    lt(a(33, "was") + .2, BS[34] - .2, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")

# ================================================================================================ Chapter 5: the colour reduction print (the good in the life we have)
CP = [(250, 214, 140), (178, 32, 111), (74, 32, 72)]
CP2 = [(236, 232, 190), (214, 96, 56), (60, 40, 90)]
def ch5():
    c = CH[4]; T0 = c["card1"]; a = lambda b, w, n=0: A(b, w, n)
    ps = lambda t0, d=.5, g=.1: [t0 + .1 + i * (d + g) for i in range(4)]
    inks = [(40, 22, 40), (74, 32, 72), (178, 32, 111), (232, 160, 70), (250, 226, 170)]
    pause = a(42, "pause")
    items = [
        (T0, "r01", "reduct", dict(pid="D04", face=.30, dx=-.12, pal=CP, passes=ps(T0), seed=14, lift=.7, texts=[SL("PUBLIC", a(35, "public"), 1450, 480, 120, col=(250, 214, 140)), SL("CONVERSATIONS", a(35, "conversations"), 1450, 620, 84)])),
        (a(35, "make"), "r02", "reduct", dict(pid="H14", face=.36, dx=.1, pal=CP2, passes=ps(a(35, "make")), seed=15, texts=[SL("EVERYDAY", a(35, "everyday"), 520, 440, 120, col=(250, 214, 140)), SL("VIVID", a(35, "vivid."), 520, 650, 230, col=(178, 32, 111), shadow=(6, 7, INK, .75))])),
        (BS[36], "r03", "clipfx", dict(clip="MSPI_301_Another_Man", src=11.0, fx="silk", inks=inks, texts=[SL("AN ORDINARY", a(36, "ordinary"), 1400, 830, 80), SL("DISAGREEMENT", a(36, "disagreement"), 1400, 930, 80, col=(250, 214, 140))]), INK_TR),
        (a(36, "become") - .1, "r04", "reduct", dict(pid="H05", face=.20, dx=.0, pal=CP, passes=ps(a(36, "become") - .1), seed=16, texts=[SL("A STORY", a(36, "story."), 380, 520, 110), SL("A SMALL DETAIL", a(36, "detail"), 400, 690, 62, col=(250, 214, 140))], cam=cam(a(36, "become") - .1, BS[37], (.5, .5, 1.0), (.52, .44, 1.1))), INK_TR),
        (BS[37], "r05", "reduct", dict(pid="H13", face=.24, dx=.12, pal=CP2, passes=ps(BS[37]), seed=17, texts=[SL("THE SEASON", a(37, "season,"), 560, 560, 110)]), INK_TR),
        (a(37, "when") - .1, "r06", "reduct", dict(pid="D01", face=.30, dx=.0, pal=CP, passes=ps(a(37, "when") - .1), seed=18, lift=.7, texts=[SL("GATHER", a(37, "gather"), 960, 930, 150, col=(250, 214, 140))]), INK_TR),
        (BS[38], "t00", "typecard", dict(ground="paper", tone=(236, 224, 196), texts=[SL("THE HUMOR", a(38, "humor"), 960, 430, 200, col=INK, rot=-2, shadow=None), SL("IN THE FAMILIAR", a(38, "familiar:"), 960, 650, 120, col=MAG, rot=-2, shadow=None)]), INK_TR),
        (a(38, "the", 2) - .1, "t01", "typecard", dict(ground="paper", tone=(244, 236, 216), texts=[SL("A GAME", a(38, "game"), 960, 480, 330, col=INK, rot=-3, shadow=None), SL("IS PLAYED", a(38, "played,"), 1100, 760, 150, col=MAG, rot=-3, shadow=None)]), INK_TR),
        (a(38, "the", 3) - .1, "t02", "typecard", dict(ground="paper", tone=(222, 190, 120), texts=[SL("THE KITCHEN", a(38, "kitchen,"), 960, 580, 200, col=INK, rot=2, shadow=None), SL("CONVERSATION", a(38, "conversation"), 960, 300, 100, col=PLUM, rot=2, shadow=None)]), INK_TR),
        (a(38, "difference") - .1, "t03", "typecard", dict(ground="paper", tone=(240, 170, 190), texts=[SL("WHAT WE PLANNED", a(38, "planned"), 960, 380, 130, col=INK, rot=-2, shadow=None), SL("WHAT HAPPENS", a(38, "happens."), 960, 690, 165, col=(150, 20, 90), rot=2, shadow=None)]), INK_TR),
        (BS[39], "r07", "reduct", dict(pid="H02", face=.30, dx=.0, pal=CP, passes=ps(BS[39], .4, .05), pass_dur=.4, seed=19, drain=(a(39, "quieter") - .2, a(39, "quieter") + 1.3), texts=[SL("A QUIETER QUESTION", a(39, "quieter"), 960, 960, 90, col=CREAM)]), INK_TR),
        (BS[40], "t04", "typecard", dict(ground="paper", tone=(244, 236, 216), texts=[SL("ARE WE MAKING ROOM", a(40, "Are"), 960, 380, 100, col=INK, mode="type", shadow=None), SL("TO ENJOY THE PEOPLE", a(40, "enjoy"), 960, 520, 100, col=INK, mode="type", shadow=None), SL("AND EXPERIENCES", a(40, "experiences"), 960, 660, 100, col=INK, mode="type", shadow=None), SL("WE VALUE?", a(40, "value?"), 960, 800, 130, col=MAG, mode="type", shadow=None)]), INK_TR),
        (BS[41], "t05", "checklist", dict(rows=[dict(text="THE NEXT RESPONSIBILITY", t=BS[41] + .3, tick=a(41, "managing")), dict(text="THE NEXT RESPONSIBILITY", t=BS[41] + .6, tick=a(41, "next") + .1), dict(text="THE NEXT RESPONSIBILITY", t=BS[41] + .9, tick=a(41, "responsibility,") + .1),
                                           dict(text="ENJOY", t=a(41, "enjoyment") - .1, hot=True, sink=(a(41, "postpone."), a(41, "postpone.") + 1.2))], x=330, y=360, dy=190, size=84), INK_TR),
        (BS[42], "r08", "reduct", dict(pid="H04", face=.16, dx=.0, pal=CP, passes=ps(BS[42], .4, .05), pass_dur=.4, seed=20, lift=.75, drain=(pause - .3, pause + 1.2), cam=cam(BS[42], BS[43], (.5, .5, 1.0), (.5, .46, 1.12))), INK_TR),
        (BS[43], "r09", "reduct", dict(pid="H06", face=.30, dx=.12, pal=CP2, passes=ps(BS[43], .45, .08), pass_dur=.45, seed=21, texts=[SL("NEW POSSIBILITIES", a(43, "possibilities."), 960, 985, 80, col=(250, 214, 140))]), INK_TR),
        (a(43, "A", 1) - .1, "r10", "reduct", dict(pid="H09", face=.28, dx=-.14, pal=CP, passes=ps(a(43, "A", 1) - .1, .4, .05), pass_dur=.4, seed=22, texts=[SL("A SHARED", a(43, "shared"), 1450, 480, 120), SL("LAUGH", a(43, "laugh"), 1450, 640, 170, col=(250, 214, 140))]), INK_TR),
        (BS[44], "r11", "reduct", dict(pid="H01", face=.32, dx=-.1, pal=CP2, passes=ps(BS[44], .5, .08), pass_dur=.5, seed=23, peel=(a(44, "fuller"), a(44, "fuller") + 1.5), texts=[SL("A FULLER LIFE", a(44, "fuller"), 1440, 560, 110, t1=a(44, "fuller") + 1.4)]), INK_TR),
    ]
    run(items, c["end"])
    lt(BS[36] + .2, a(36, "A", 1) - .2, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")

# ================================================================================================ Chapter 6: the glass again (a voice she can call her own)
def ch6():
    c = CH[5]; T0 = c["card1"]; a = lambda b, w, n=0: A(b, w, n); am = a(45, "American")
    p45 = [dict(pid="H11", face=.30, dy=.05, light=[(0, .5)]), dict(pid="D07", crop=(.5, .5, 1.0), assemble=(am - .3, am + 2.2), light=[(0, .7), (am, 1.2), (am + 2.5, 1.0)], clear=(a(45, "continuing") + 1.0, a(45, "continuing") + 2.4)), dict(pid="H12", face=.30, dy=.05, light=[(0, .5)])]
    p46 = [dict(pid="H11", face=.30, dy=.05), dict(pid="H12", face=.30, dy=.05), dict(pid="H13", face=.30, dy=.0)]
    for d, w in zip(p46, ("families", "stability", "well-being.")): d["light"] = [(0, .42), (a(46, w) - .2, .42), (a(46, w) + .3, 1.4), (a(46, w) + 1.6, 1.0)]
    p51 = [dict(pid=pid, face=.28, dy=.04, light=[(0, .45), (BS[51] + 2.2 + .25 * i, .45), (BS[51] + 2.8 + .25 * i, 1.2), (BS[51] + 4.0, 1.0)]) for i, pid in enumerate(("H13", "H05", "D02", "H12", "H06", "D06", "H03"))]
    items = [
        (T0, "q01", "gbank", dict(panels=p45, gap=120, pw=560, ph=900, cam=[(T0, (.5, .5, 1.1)), (BS[46], (.5, .5, 1.0))], texts=[tx("A SECOND MEMOIR", a(45, "second"), 960, 1000, 64, mode="rise", track=.22, col=GOLD)])),
        (a(45, "continuing") + .4, "q02", "gphoto", dict(pid="H09", face=.28, dx=-.14, seed=13, palette="jewel", light=[(0, 1.0), (a(45, "change"), 1.5), (a(45, "success."), 1.0)], texts=[tx("CHANGE", a(45, "change"), 1450, 540, 130), tx("& SUCCESS", a(45, "success."), 1450, 700, 90, col=CREAM)]), SHARD_TR),
        (BS[46], "q03", "gphoto", dict(pid="H06", face=.30, dx=.15, seed=14, assemble=(BS[46], BS[46] + 1.0), texts=[tx("THE FOUNDATION", a(46, "foundation"), 540, 600, 96)]), SHARD_TR),
        (a(46, "helping") - .1, "q04", "gbank", dict(panels=p46, gap=130, pw=560, ph=820, cam=[(a(46, "helping") - .1, (.5, .5, 1.12)), (BE[46], (.5, .5, 1.0))],
                                                     texts=[tx("FAMILIES", a(46, "families"), 960, 1026, 56, mode="rise", track=.22, col=GOLD, t1=a(46, "stability") - .55), tx("STABILITY", a(46, "stability"), 960, 1026, 56, mode="rise", track=.22, col=GOLD, t1=a(46, "well-being.") - .55), tx("WELL-BEING", a(46, "well-being."), 960, 1026, 56, mode="rise", track=.22, col=GOLD)]), SHARD_TR),
        (BS[47], "gl3", "glass", dict(cam=[(BS[47], (0, 330, 4100), 0, 0, 52), (BE[47], (0, 1900, 3600), 0, 8, 44)], amt={**{str(i): [(0, 1.0)] for i in range(1, 21)}, "0": [(0, 0.0)]},
                                      st={"eye": [(0, 1.0)], "tint": [(0, (1.0, .9, .72))], "exp": [(0, 1.15)], "people": [(BS[47], 0.0), (BE[47], .5)]}, eyes=[(0, "portrait")], chairs=1), FLASH_TR),
        (BS[48], "q05", "gphoto", dict(pid="H10", face=.28, dx=.16, seed=15, palette="jewel", clear=(a(48, "simple."), a(48, "simple.") + 1.2), light=[(0, 1.0), (a(48, "change"), 1.6), (a(48, "change") + 1.2, 1.0)], texts=[tx("CHANGE,", a(48, "change"), 520, 560, 120), tx("NOT PRETENDING", a(48, "pretending"), 520, 700, 64, col=CREAM, mode="rise", track=.2)]), SHARD_TR),
        (BS[49], "q06", "gphoto", dict(pid="H05", face=.26, dx=-.15, seed=16, texts=[tx("A SKILL", a(49, "skill,"), 1430, 540, 120)]), SHARD_TR),
        (a(49, "accept") - .1, "q07", "gphoto", dict(pid="H03", face=.20, dx=.15, seed=17, texts=[tx("AN OPPORTUNITY", a(49, "opportunity,"), 520, 560, 84)]), SHARD_TR),
        (a(49, "and") - .1, "q08", "gphoto", dict(pid="H12", face=.20, dx=-.15, seed=18, texts=[tx("KEEP WORKING", a(49, "keep"), 1440, 560, 90)]), SHARD_TR),
        (BS[50], "q09", "gphoto", dict(pid="H14", face=.42, dx=.0, seed=19, voice=(50, .9), voice_t0=BS[50], light=[(0, 1.0)], size=34, texts=[tx("HER OWN VOICE", a(50, "voice"), 960, 960, 100)]), FLASH_TR),
        (BS[51], "q10", "gbank", dict(panels=p51, gap=100, pw=520, ph=860, cam=[(BS[51], (.22, .5, 1.1)), (BS[51] + 4.0, (.5, .5, .9)), (BE[51], (.5, .5, .72))], texts=[tx("MANY WOMEN", a(51, "many"), 960, 1020, 56, mode="rise", track=.22, col=GOLD)]), SHARD_TR),
        (BS[52], "q11", "gphoto", dict(pid="H12", face=.24, dx=.2, seed=20, assemble=(BS[52], BS[52] + .6), light=[(0, .62)], texts=[tx("WHAT HAVE YOU LEARNED", a(52, "What"), 700, 430, 66, mode="type"), tx("THAT SOMEONE ELSE", a(52, "someone"), 700, 530, 66, mode="type"), tx("MIGHT RECOGNIZE?", a(52, "recognize?"), 700, 630, 66, mode="type", col=GOLD)]), SHARD_TR),
        (a(52, "What", 1) - .1, "q12", "gphoto", dict(pid="H03", face=.20, dx=-.2, seed=21, light=[(0, .9)], texts=[tx("WHAT ABILITY HAVE", a(52, "ability"), 1240, 430, 66, mode="type"), tx("YOU NOT YET TAKEN", a(52, "not"), 1240, 530, 66, mode="type"), tx("SERIOUSLY?", a(52, "seriously?"), 1240, 630, 66, mode="type", col=GOLD)]), SHARD_TR),
        (a(52, "Where") - .1, "q13", "gphoto", dict(pid="H08", face=.26, dx=.18, seed=22, clear=(a(52, "joy"), a(52, "joy") + 1.4), light=[(0, 1.0), (a(52, "joy"), 1.7), (a(52, "joy") + 1.2, 1.0)],
                                                     texts=[tx("WHERE IS THERE ROOM", a(52, "Where"), 640, 380, 62, mode="type"), tx("FOR JOY", a(52, "joy"), 640, 520, 150, col=GOLD), tx("IN THE LIFE YOU", a(52, "life"), 640, 640, 62, mode="type"), tx("ARE BUILDING NOW?", a(52, "building"), 640, 730, 62, mode="type")]), SHARD_TR),
        (BS[53], "q14", "gphoto", dict(pid="H14", face=.40, dx=.22, assemble=(BS[53], BS[53] + 1.2), seed=3, size=34, light=[(0, 1.0), (a(53, "laugh") - .05, 1.0), (a(53, "laugh") + .15, 1.7), (a(53, "laugh") + .9, 1.0)], texts=[tx("LAUGH", a(53, "laugh"), 590, 600, 190)]), SHARD_TR),
        (BS[54], "gl6", "glass", dict(cam=[(BS[54], (0, 1900, 3600), 0, 8, 44), (BE[54], (0, 2650, 2900), 0, 5, 40), (BS[55] + .5, (0, 2450, 3300), 0, 5, 42)],
                                      amt={**{str(i): [(0, 1.0)] for i in range(1, 21)}, "0": [(0, 0.0)]}, st={"eye": [(0, 1.0)], "people": [(BS[54], 0.0), (BE[54] + 1.0, 1.0)], "tint": [(0, (1.0, .88, .66))], "exp": [(0, 1.15)]}, eyes=[(0, "laugh")], chairs=1), FLASH_TR),
        (BS[55], "gl7", "glass", dict(cam=[(BS[55], (0, 2450, 3300), 0, 5, 42), (BE[55], (0, 250, 3500), 0, -2, 46), (c["end"], (0, 330, 4500), 0, 0, 54)],
                                      amt={**{str(i): [(0, 1.0)] for i in range(1, 21)}, "0": [(0, 0.0)]}, st={"eye": [(0, 1.0)], "people": [(0, 1.0)], "tint": [(0, (1.0, .88, .66))], "exp": [(0, 1.15), (BE[55], 1.15), (c["end"], .9)]}, eyes=[(0, "laugh")], chairs=1)),
    ]
    run(items, c["end"])

# ------------------------------------------------------------------------------------------------ cards, lower thirds, credits
CREDITS_CARD = dict(lines=[["Photography", "Portraits supplied by HOPE Media Group"], ["Archival Footage & Key Art", "BET+ (permission pending)"], ["Book Cover", "Ms. American Dream (permission pending)"]],
                    note="Individual credits and licensing details appear in the video description.", producers="Angelia Stone & Cheryl Pullins", copyright="© 2026 HOPE Media Group")
CREDITS_ROLL = [dict(title="PHOTOGRAPHY", lines=["Portraits of Ms. Pat: supplied by HOPE Media Group (approved magazine headshots)", "Show and book imagery: rights holders in the video description (permission pending)"]),
                dict(title="ARCHIVAL FOOTAGE", lines=["Ms. Pat Settles It: excerpts supplied for HOPE Magazine, BET+ (permission pending)", "The Ms. Pat Show, Season 5: key art, BET+ (permission pending)"]),
                dict(title="NARRATION", lines=["Cheryl Pullins (opening and sign-off: voice model supplied by the team)", "Chapters two to six: temporary stand-in voice (Kokoro-82M, Apache-2.0) until the recorded narration is delivered"]),
                dict(title="MUSIC", lines=['"She Is Unapologetically Iconic," the official ICONIC: Her Story theme (instrumental)']),
                dict(title="SOUND", lines=["Sound effects: sfx-kit (CC0)", "Room tone and stone hall: synthesised for this film"]),
                dict(title="PICTURE", lines=["Every picture made from the supplied photographs and clips, in code: stained glass, woodcut, halftone and silkscreen", "Type: Playfair Display, Montserrat, Alfa Slab One, Cinzel, Big Shoulders Display", "All typefaces under the SIL Open Font License"]),
                dict(title="SOFTWARE", lines=["lemo-opuscar (style grammars), video-shotcraft (shot craft), librosa (beat grid), FFmpeg, NumPy, OpenCV"])]

def cards():
    out = [dict(id="sting_in", k="sting", which="intro", t0=0.0, t1=STING_IN)]
    out.append(dict(id="title", k="X", t0=SLOT0, t1=SLOT1, name_at=SLOT0 + NAME_AT_OFF))
    for c in CH: out.append(dict(id=f"card{c['n']}", k="C", t0=c["card0"], t1=c["card1"], title=c["title"]))
    out.append(dict(id="cred_card", k="credits_card", t0=CRED0, t1=ROLL0, props=CREDITS_CARD)); out.append(dict(id="cred_roll", k="credits_roll", t0=ROLL0, t1=OUT0, sections=CREDITS_ROLL))
    out.append(dict(id="sting_out", k="sting", which="outro", t0=OUT0, t1=TOTAL)); return out

def build():
    S.clear(); LTS.clear(); ch1(); ch2(); ch3(); ch4(); ch5(); ch6()
    allshots = cards() + [dict(s) for s in S]; allshots.sort(key=lambda s: s["t0"])
    return dict(total=TOTAL, fps=30, chapters=[dict(n=c["n"], title=c["title"], t=c["card0"]) for c in CH], beats=[dict(i=b["i"], t0=BS[b["i"]], t1=BE[b["i"]], chapter=b["chapter"], text=b["text"]) for b in BEATS],
                shots=allshots, lower_thirds=list(LTS), slot=[SLOT0, SLOT1], cred=[CRED0, ROLL0, OUT0], title_line=dict(t0=SLOT0 + SLOT_LEAD, dur=TITLE_LINE.get("dur", 7.22)))

if __name__ == "__main__":
    tl = build(); json.dump(tl, open(f"{EP}/timeline.json", "w"), indent=1)
    for c in CH: print(f"chapter {c['n'] + 1} {c['title']:42s} card {c['card0']:7.2f}  narration {c['narr0']:7.2f}-{c['narr1']:7.2f}  end {c['end']:7.2f}")
    print(f"slot {SLOT0:.2f}-{SLOT1:.2f}  credits {CRED0:.2f}  roll {ROLL0:.2f}  outro {OUT0:.2f}  total {TOTAL:.2f} s = {int(TOTAL // 60)}:{TOTAL % 60:05.2f}")
    ss = sorted(tl["shots"], key=lambda s: s["t0"]); bad = [(a["id"], b["id"]) for a, b in zip(ss[:-1], ss[1:]) if abs(a["t1"] - b["t0"]) > 1e-3]
    print("shots", len(ss), "gaps/overlaps:", bad)
    pic = [s for s in ss if s["k"] not in ("sting", "C", "X", "credits_card", "credits_roll")]; d = [s["t1"] - s["t0"] for s in pic]
    print(f"picture shots {len(pic)}, mean {sum(d) / len(d):.1f} s, longest {max(d):.1f} s ({max(pic, key=lambda s: s['t1'] - s['t0'])['id']}), shortest {min(d):.1f} s")
