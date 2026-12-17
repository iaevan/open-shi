"""The edit of Episode Seven as data: where every card, paragraph of narration and shot sits in the film, with each shot anchored to a spoken word (words.json from the narration beats).
Import this for the timeline (the mix and the captions do), or run it to write $ICONIC_WORK/ep7/timeline.json and print the chapter times.
All times are absolute film seconds."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import EP, W, H

BEATS = json.load(open(f"{EP}/narr/beats.json"))["beats"]; WORDS = json.load(open(f"{EP}/narr/words.json"))["beats"]
TITLES = ["The Laugh That Opens the Door", "Finding a Place to Speak", "Learning What the Room Will Hear", "Bringing Her Story to the Screen", "Recognizing the Good in the Life We Have", "A Voice She Can Call Her Own"]
STING_IN, STING_OUT = 8.4, 12.8                      # the series bumper and outro, as supplied
CARD, LEAD, GAP, TAIL = 4.6, .7, .45, 2.2             # chapter card, quiet before the first word, space between paragraphs, breath after a chapter
TITLE_SLOT = 6.5                                      # the series title card after the opening: Cheryl Pullins's own line goes here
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

# ------------------------------------------------------------------------------------------------ the glass hall (Chapters 1 and 6)
def petals(t0, t1, first=6, n=12, rise=.5):
    return {str(first + i): [(t0 + i * (t1 - t0) / n, 0.0), (t0 + i * (t1 - t0) / n + rise, 1.0)] for i in range(n)}

def glass_ch1():
    c = CH[0]; T0 = c["card1"]; shots = []
    a_laugh = A(0, "laugh"); amt = {"0": [(0, 0.0)]}
    amt["3"] = [(a_laugh, 0.0), (a_laugh + 2.2, .55), (BS[1] + 1.2, 1.0)]
    amt["2"] = [(BS[1] + 1.5, 0.0), (BS[1] + 4.0, 1.0)]; amt["4"] = amt["2"]
    amt["1"] = [(A(1, "recognizes"), 0.0), (A(1, "recognizes") + 2.2, 1.0)]; amt["5"] = amt["1"]
    amt["18"] = [(BS[2] - .1, 0.0), (BS[2] + 1.6, 1.0)]; amt["19"] = [(BS[2] - .1, 0.0), (BS[2] + 1.6, 1.0)]
    amt.update(petals(BS[4] + .4, BE[4] - 1.8, 6, 12))
    wd = [(A(3, "stand-up"), 1), (A(3, "books"), 2), (A(3, "television"), 3), (A(3, "conversations"), 4)]
    for w_t, i in wd:
        keys = amt[str(i)]
        if w_t > keys[-1][0]: amt[str(i)] = list(keys) + [(w_t - .3, 1.0), (w_t + .25, 1.7), (w_t + 1.7, 1.0)]
    cam = [(T0, (0, 260, 3900), 0, -5, 48), (BS[1], (0, 300, 3700), 0, -3, 48), (BS[1] + 7, (0, 700, 4000), 0, 5, 50), (BE[1], (0, 1200, 4200), 0, 10, 52),
           (BS[2] - .3, (0, 1850, 5000), 0, 0, 52), (BE[2] + .2, (0, 2650, 2800), 0, 5, 40), (BS[3] + .5, (0, 2650, 2800), 0, 5, 40), (A(3, "stand-up") - 1.4, (-688, 1200, 2700), 0, 0, 42),
           (A(3, "stand-up"), (-688, 1200, 2700), 0, 0, 42), (A(3, "books"), (-344, 1200, 2700), 0, 0, 42), (A(3, "television"), (0, 1200, 2700), 0, 0, 42), (A(3, "conversations"), (344, 1200, 2700), 0, 0, 42),
           (BE[3] + .2, (450, 1200, 2700), 0, 0, 42), (BS[4] + 2.2, (0, 1850, 5000), 0, 0, 52), (BE[4], (0, 1850, 5000), 0, 0, 52), (BS[5] + 2.6, (0, 250, 3500), 0, -2, 46), (BS[6], (0, 250, 3250), 0, -2, 46)]
    st = {"eye": [(BS[2], 0.0), (BS[2] + 1.4, 1.0)],
          "tint": [(BS[5], (1, 1, 1)), (A(5, "changes"), (1, 1, 1)), (A(5, "changes") + 1.6, (.72, .8, 1.0)), (A(5, "joy") - .3, (.8, .85, 1.0)), (A(5, "joy") + 1.6, (1.0, .9, .72))],
          "exp": [(BS[5], 1.0), (A(5, "changes") + 1.6, .78), (A(5, "joy") + 1.6, 1.12)]}
    shots.append(dict(id="gl1", k="glass", t0=T0, t1=BS[6], p=dict(cam=cam, amt=amt, st=st, eyes=[(BS[2] - .6, "laugh")], chairs=1)))
    inc_end = BS[7] + 2.4
    shots.append(dict(id="inc", k="incised", t0=BS[6], t1=inc_end, p=dict(lines=["THERE WILL BE", "LAUGHTER HERE."], size=150, band=[BS[6] - .3, inc_end], gild=A(6, "laughter"))))
    amt2 = {str(i): [(0, 1.0)] for i in range(0, 21)}; amt2["0"] = [(0, 0.0)]
    cam2 = [(inc_end, (0, 250, 3250), 0, -2, 46), (c["end"], (0, 330, 4100), 0, 0, 52)]
    shots.append(dict(id="gl2", k="glass", t0=inc_end, t1=c["end"], p=dict(cam=cam2, amt=amt2, st={"eye": [(0, 1.0)], "tint": [(0, (1.0, .9, .72))], "exp": [(0, 1.1)]}, eyes=[(0, "laugh")], chairs=1)))
    return shots

def glass_ch6():
    c = CH[5]; T0 = c["card1"]; shots = []; tint = (1.0, .88, .66)
    amt = {str(i): [(0, 1.0)] for i in range(1, 21)}; amt["0"] = [(0, 0.0)]; amt["20"] = [(0, 1.0)]
    amt["18"] = [(T0, 0.0), (BS[47] - .5, 0.0), (BS[47] + 1.2, 1.0)]
    am = A(45, "American")
    cam = [(T0, (0, 600, 4300), 0, 6, 50), (BS[45] + 1.5, (688, 1250, 2300), 0, 2, 40), (BE[45] + .4, (688, 1250, 2300), 0, 2, 40), (BE[46] - .5, (-100, 1300, 3000), 0, 3, 42),
           (BS[47] - .2, (0, 1900, 3500), 0, 8, 44), (BE[47], (0, 2650, 2900), 0, 5, 40), (BE[48], (0, 2300, 3600), 0, 6, 44),
           (BS[49], (0, 250, 3600), 0, -2, 46), (BE[51], (0, 250, 3300), 0, -2, 46), (BS[52], (-380, 260, 3500), 0, -2, 46), (BE[52], (380, 260, 3300), 0, -3, 46),
           (BS[53] - .2, (0, 1900, 3600), 0, 8, 44), (BE[53] + .3, (0, 2650, 2900), 0, 5, 40), (BE[54], (0, 2450, 3300), 0, 5, 42), (BS[55] + .5, (0, 250, 3500), 0, -2, 46), (BE[56] + 2.0, (0, 330, 4500), 0, 0, 54)]
    st = {"pane": [(am - .2, 0.0), (am + 4.2, 1.0)], "eye": [(0, 0.0), (BS[47] - .4, 0.0), (BS[47] + 1.2, 1.0), (BS[53] - .6, 1.0), (BS[53] - .5, 0.0), (BS[53] + .2, 1.0)],
          "people": [(BS[49], 0.0), (BE[51], 1.0)], "tint": [(0, tint)], "exp": [(0, 1.15), (BE[54], 1.15), (BE[56] + 1.0, .9)]}
    shots.append(dict(id="gl6", k="glass", t0=T0, t1=c["end"], p=dict(cam=cam, amt=amt, st=st, eyes=[(0, "portrait"), (BS[53] - .5, "laugh")], chairs=1)))
    return shots

# ------------------------------------------------------------------------------------------------ the woodcut (Chapter 2)
def wood_ch2():
    c = CH[1]; T0 = c["card1"]; S = []
    cam = lambda t0, t1, z0, z1, cx=1152, cy=648: [(t0, (cx, cy, z0)), (t1, (cx, cy, z1))]
    t_nb = A(10, "material") - .25
    S.append(dict(id="wd1", k="wood", t0=T0, t1=BS[9], p=dict(kind="name", flip=A(8, "Ms."), cam=cam(T0, BS[9], .78, .82), cap=dict(text="PATRICIA WILLIAMS", t=A(8, "Patricia")))))
    S.append(dict(id="wd2", k="wood", t0=BS[9], t1=t_nb, p=dict(kind="skyline", rev=BS[9] + .05, cam=cam(BS[9], t_nb, .84, .95), cap=dict(text="ATLANTA", t=A(9, "Atlanta")))))
    S.append(dict(id="wd3", k="wood", t0=t_nb, t1=BS[12], p=dict(kind="notebook", rev=t_nb + .05, cam=cam(t_nb, BS[12], .86, 1.0, 1080, 640))))
    t_mic = A(13, "words") - .2
    S.append(dict(id="wd4", k="wood", t0=BS[12], t1=t_mic, p=dict(kind="stage", rev=BS[12] + .05, cam=cam(BS[12], t_mic, .84, .94))))
    S.append(dict(id="wd5", k="wood", t0=t_mic, t1=BS[14], p=dict(kind="mic", rev=t_mic + .05, cam=cam(t_mic, BS[14], .9, 1.04))))
    S.append(dict(id="wd6", k="wood", t0=BS[14], t1=BS[16], p=dict(kind="room", rev=BS[14] + .05, rev_dur=2.4, cam=[(BS[14], (1152, 780, .88)), (BS[16], (1152, 560, .96))])))
    peel_t = A(16, "public")
    S.append(dict(id="wd7", k="wood", t0=BS[16], t1=c["end"], p=dict(kind="photo", kw=dict(photo="H05"), rev=BS[16] + .05, rev_dur=2.2, peel=peel_t, peel_dur=2.4, cam=cam(BS[16], c["end"], .80, .86))))
    return S

# ------------------------------------------------------------------------------------------------ the halftone press proof (Chapter 3)
def half_ch3():
    c = CH[2]; T0 = c["card1"]; S = []; bar0 = c["card0"]
    S.append(dict(id="ht1", k="half", t0=T0, t1=BS[18], p=dict(kind="numerals", hits=[A(17, "rhythm"), A(17, "emphasis"), A(17, "moment")], bar_t0=bar0)))
    S.append(dict(id="ht2", k="half", t0=BS[18], t1=BS[19], p=dict(kind="news", pid="H10", crop=[.50, .26, .80], swell_dur=3.8)))
    rec = A(19, "recognize")
    S.append(dict(id="ht3", k="half", t0=BS[19], t1=BS[21], p=dict(kind="zoom", pid="H10", crop=[.50, .26, .80], cx=.47, cy=.24, zoom=[(BS[19], 0.0), (rec - .2, 2.7)], ignite=rec + .1, spread=BS[21] - rec - .2)))
    S.append(dict(id="ht4", k="half", t0=BS[21], t1=BS[23], p=dict(kind="beat", pid="H14", crop=[.50, .40, .92], bar_t0=bar0, pitch=15)))
    S.append(dict(id="ht5", k="half", t0=BS[23], t1=BS[25], p=dict(kind="proofs", pid="H12", crop=[.52, .30, .78], pan=[(BS[23], 0), (BE[24], 430)])))
    S.append(dict(id="ht6", k="half", t0=BS[25], t1=c["end"], p=dict(kind="stamp", pid="H02", crop=[.52, .30, .80], word="WORK", hit=A(25, "work"))))
    return S

# ------------------------------------------------------------------------------------------------ the silkscreen poster series (Chapter 4)
def silk_ch4():
    c = CH[3]; T0 = c["card1"]; S = []
    ar = A(26, "Rabbit,")
    S.append(dict(id="sk1", k="silk", t0=T0, t1=BS[28], p=dict(kind="rabbit", prog=[(T0, 0.0), (ar - .4, 9.0), (ar + 1.6, 99.0), (BE[27], 99.0)], settle=BE[27], scale=[(T0, .58), (BS[28], .64)], x=[(0, 0)], y=[(0, 0)], rot=[(T0, -1.2), (BS[28], 0.0)])))
    sh_t = A(28, "Show")
    S.append(dict(id="sk2", k="silk", t0=BS[28], t1=BS[30], p=dict(kind="show", prog=[(BS[28], 0.0), (sh_t - .2, 99.0), (BE[29], 99.0)], settle=BE[29], art=sh_t - .1, scale=[(BS[28], .58), (BS[30], .64)], x=[(0, 0)], y=[(0, 0)], rot=[(0, 0)])))
    S.append(dict(id="sk3", k="silk", t0=BS[30], t1=BS[31], p=dict(kind="exploded", name="show", pal=0, t_open=BS[30] + .2, t_close=BE[30] - 2.0)))
    st = A(31, "Settles"); push0 = st - .9; clip0 = st + .8; clip1 = clip0 + 3.6; end = BS[32] + 1.5
    S.append(dict(id="sk4", k="silk", t0=BS[31], t1=end, p=dict(kind="settles", prog=[(BS[31], 0.0), (BS[31] + 2.3, 99.0)], settle=BS[31] + 3.0, scale=[(BS[31], .56), (push0, .62), (clip0 - .1, 2.5), (clip1, 2.5), (end, .66)],
                                                                 clip=f"{EP}/dbx_clips/x/MSPI_301_Tommie_Lee_Smoke_16x9.mp4", clip_src=13.6, clip_t0=clip0, clip_t1=clip1)))
    fm = A(34, "forms"); cn = A(34, "continued")
    pal = [[(0, 0), (fm, 0), (fm + .05, 1), (cn, 1), (cn + .05, 0)], [(0, 1), (fm, 1), (fm + .05, 2), (cn, 2), (cn + .05, 0)], [(0, 2), (fm, 2), (fm + .05, 0), (cn, 0), (cn + .05, 0)]]
    S.append(dict(id="sk5", k="silk", t0=end, t1=c["end"], p=dict(kind="wall", scale=[(end, .66), (BS[34], .54)], xs=[(0, 600)], pan=[(end, -600), (BS[33] + 1.5, 0)], pal=pal)))
    return S

# ------------------------------------------------------------------------------------------------ the engraving collage (Chapter 5)
FULL = [(-80, -80), (2000, -80), (2000, 1160), (-80, 1160)]
def coll_ch5():
    c = CH[4]; T0 = c["card1"]; S = []
    P = lambda col, pts, t0, frm=(0, -900), seed=3: dict(k="paper", t0=t0, pts=pts, col=col, seed=seed, **{"from": frm})
    from coll7 import PAPERS, blob
    pl, tl, cr, kr, sg, mu, rd, pk = (PAPERS[n] for n in ("plum", "teal", "cream", "kraft", "sage", "mustard", "red", "pink"))
    # K1: the table fills one torn sheet at a time; VIVID is cut from letters
    S.append(dict(id="cl1", k="collage", t0=T0, t1=BS[36], p=dict(items=[
        P(pl, [(-80, -80), (1180, -80), (1060, 1160), (-80, 1160)], T0 + .5, (-900, 0), 3), P(tl, [(860, -80), (2000, -80), (2000, 1160), (1000, 1160)], T0 + 1.5, (900, 0), 4),
        P(cr, blob(980, 560, 460, 330, seed=9), T0 + 2.6, (0, -900), 6),
        dict(k="ransom", t0=A(35, "public"), x=980, y=390, text="PUBLIC", size=100, step=.14), dict(k="ransom", t0=A(35, "everyday"), x=980, y=545, text="EVERYDAY", size=84, step=.12),
        dict(k="ransom", t0=A(35, "vivid"), x=980, y=722, text="VIVID", size=150, step=.16)])))
    # K2: two speech bubbles collide, then the household detail
    b36 = BS[36]; col_t = A(36, "story")
    S.append(dict(id="cl2", k="collage", t0=BS[36], t1=BS[37], p=dict(items=[
        P(mu, FULL, BS[36], (0, 0), 5), P(cr, blob(960, 540, 700, 400, seed=11), BS[36] + .1, (0, -900), 7),
        dict(k="sprite", name="bubble", col="pink", t0=A(36, "disagreement") - .3, x=620, y=470, s=1.3, enter="slide", **{"from": (-900, 0)}, rot=-4, move=(col_t, col_t + .4, 160, 0)),
        dict(k="sprite", name="bubble2", col="sage", t0=A(36, "disagreement") - .3, x=1300, y=470, s=1.3, enter="slide", **{"from": (900, 0)}, rot=5, move=(col_t, col_t + .4, -160, 0)),
        dict(k="sprite", name="kettle", col="red", t0=A(36, "household"), x=1500, y=820, s=1.0, enter="drop", rot=6),
        dict(k="sprite", name="cup", col="cream", t0=A(36, "detail"), x=1200, y=880, s=.9, enter="pop", rot=-8), dict(k="sprite", name="cup", col="teal", t0=A(36, "laughter"), x=360, y=870, s=.9, enter="pop", rot=7)])))
    # K3: the season; people gather
    S.append(dict(id="cl3", k="collage", t0=BS[37], t1=BS[38], p=dict(items=[
        P(tl, FULL, BS[37], (0, 0), 8), P(cr, blob(960, 560, 780, 420, seed=13), BS[37], (0, 900), 9),
        dict(k="clip", t0=BS[37] + .5, t_out=BS[37] + 6.5, pid="H13", crop=[.58, .31, .40], x=360, y=735, w=340, h=450, r0=BS[37] + 1.0, r1=A(37, "season"), rot=-3),
        dict(k="sprite", name="holly", col="sage", t0=A(37, "season"), x=520, y=400, s=1.5, enter="drop", rot=-8),
        dict(k="sprite", name="chair", col="mustard", t0=A(37, "gather"), x=1000, y=640, s=1.2, enter="slide", **{"from": (900, 0)}, rot=3),
        dict(k="sprite", name="chair", col="red", t0=A(37, "gather") + .5, x=1360, y=660, s=1.2, enter="slide", **{"from": (900, 0)}, rot=-4),
        dict(k="sprite", name="calendar", col="cream", t0=A(37, "routines"), x=1560, y=360, s=1.3, enter="pop", rot=5)])))
    # K4: the familiar: a game, the kitchen, what we planned
    S.append(dict(id="cl4", k="collage", t0=BS[38], t1=BS[39], p=dict(items=[
        P(kr, FULL, BS[38], (0, 0), 14), P(pk, blob(500, 540, 520, 420, seed=15), BS[38], (-900, 0), 16), P(sg, blob(1400, 560, 540, 400, seed=17), BS[38] + .3, (900, 0), 18),
        dict(k="sprite", name="domino", col="cream", t0=A(38, "game"), x=330, y=420, s=1.1, enter="pop", rot=-12), dict(k="sprite", name="domino", col="red", t0=A(38, "game") + .3, x=560, y=520, s=1.1, enter="pop", rot=20),
        dict(k="sprite", name="kettle", col="mustard", t0=A(38, "kitchen"), x=1180, y=520, s=1.2, enter="drop", rot=-3), dict(k="sprite", name="cup", col="cream", t0=A(38, "kitchen") + .35, x=1480, y=700, s=.9, enter="pop", rot=8),
        dict(k="sprite", name="lamp", col="red", t0=A(38, "planned"), x=1640, y=380, s=1.2, enter="drop", rot=-5), dict(k="sprite", name="clock", col="cream", t0=A(38, "happens"), x=900, y=840, s=1.0, enter="pop", rot=4)])))
    # K5: the question, typed
    S.append(dict(id="cl5", k="collage", t0=BS[39], t1=BS[41], p=dict(vig=True, table=[2, (150, 108, 80)], items=[
        P(PAPERS["ink"], blob(960, 560, 900, 520, seed=21, rough=.08), BS[39], (0, 0), 22), P(cr, [(330, 300), (1590, 280), (1600, 800), (320, 820)], A(39, "quieter"), (0, -900), 23),
        dict(k="slip", t0=BS[40], t_end=BE[40] - .4, x=960, y=540, text="ARE WE MAKING ROOM TO ENJOY THE PEOPLE AND EXPERIENCES WE VALUE?", size=54, rot=-1.0, wmax=1000)])))
    # K6: enjoyment slips forward on the calendar
    S.append(dict(id="cl6", k="collage", t0=BS[41], t1=BS[42], p=dict(items=[
        P(pl, FULL, BS[41], (0, 0), 24), P(cr, blob(960, 540, 640, 420, seed=25), BS[41], (0, 900), 26),
        dict(k="sprite", name="calendar", col="cream", t0=BS[41] + .5, x=960, y=520, s=1.9, enter="drop", rot=-2),
        dict(k="text", t0=A(41, "enjoyment"), x=880, y=560, text="enjoy", size=64, col=(178, 32, 111), font="PlayfairDisplay_700Bold_Italic", t_out=A(41, "postpone") + .2),
        dict(k="text", t0=A(41, "postpone"), x=1180, y=800, text="enjoy", size=64, col=(178, 32, 111), font="PlayfairDisplay_700Bold_Italic"),
        dict(k="sprite", name="clock", col="mustard", t0=A(41, "postpone"), x=1560, y=300, s=1.0, enter="pop", rot=6)])))
    # K7: the empty chair, pulled out
    ch = BS[42] + 2.0
    S.append(dict(id="cl7", k="collage", t0=BS[42], t1=BS[43], p=dict(table=[3, (120, 96, 90)], items=[
        P(PAPERS["ink"], FULL, BS[42], (0, 0), 27), P(PAPERS["plum"], blob(960, 600, 560, 340, seed=28), BS[42], (0, 900), 29),
        dict(k="sprite", name="chair", col="cream", t0=BS[42] + .3, x=960, y=540, s=1.9, enter="slide", **{"from": (1100, 0)}, rot=-2, move=(A(42, "pause"), A(42, "pause") + 1.0, -150, 40))])))
    # K8: the real photograph arrives as a halftone clipping that resolves to the print
    S.append(dict(id="cl8", k="collage", t0=BS[43], t1=c["end"], p=dict(items=[
        P(kr, FULL, BS[43], (0, 0), 30), P(tl, [(-80, -80), (900, -80), (800, 1160), (-80, 1160)], BS[43], (-900, 0), 31), P(cr, blob(1300, 560, 520, 420, seed=32), BS[43] + .2, (900, 0), 33),
        dict(k="clip", t0=BS[43] + .7, pid="H04", crop=[.52, .42, .46], x=900, y=560, w=620, h=860, r0=A(43, "shared"), r1=A(43, "shared") + 3.4, rot=-2),
        dict(k="sprite", name="clock", col="cream", t0=A(44, "Both"), x=1500, y=470, s=1.6, enter="pop", rot=3)])))
    return S

# ------------------------------------------------------------------------------------------------ cards, lower thirds, credits
def cards():
    out = [dict(id="sting_in", k="sting", which="intro", t0=0.0, t1=STING_IN)]
    out.append(dict(id="title", k="X", t0=SLOT0, t1=SLOT1, name_at=SLOT0 + 1.0))
    for c in CH: out.append(dict(id=f"card{c['n']}", k="C", t0=c["card0"], t1=c["card1"], title=c["title"]))
    out.append(dict(id="cred_card", k="credits_card", t0=CRED0, t1=ROLL0, props=CREDITS_CARD)); out.append(dict(id="cred_roll", k="credits_roll", t0=ROLL0, t1=OUT0, sections=CREDITS_ROLL))
    out.append(dict(id="sting_out", k="sting", which="outro", t0=OUT0, t1=TOTAL)); return out

CREDITS_CARD = dict(lines=[["Photography", "Portraits supplied by HOPE Media Group"], ["Archival Footage & Key Art", "BET+ (permission pending)"], ["Book Cover", "Ms. American Dream (permission pending)"]],
                    note="Individual credits and licensing details appear in the video description.", producers="Angelia Stone & Cheryl Pullins", copyright="© 2026 HOPE Media Group")
CREDITS_ROLL = [dict(title="PHOTOGRAPHY", lines=["Portraits of Ms. Pat: supplied by HOPE Media Group (approved magazine headshots)", "Show and book imagery: rights holders in the video description (permission pending)"]),
                dict(title="ARCHIVAL FOOTAGE", lines=["Ms. Pat Settles It: excerpt supplied for HOPE Magazine, BET+ (permission pending)", "The Ms. Pat Show, Season 5: key art, BET+ (permission pending)"]),
                dict(title="NARRATION", lines=["Temporary stand-in voice (Kokoro-82M, Apache-2.0) until the recorded narration is delivered"]),
                dict(title="MUSIC", lines=['"She Is Unapologetically Iconic," the official ICONIC: Her Story theme (instrumental)']),
                dict(title="SOUND", lines=["Sound effects: sfx-kit (CC0)", "Room tone and stone hall: synthesised for this film"]),
                dict(title="PICTURE", lines=["All pictures drawn in code: stained glass, woodcut, halftone, silkscreen and engraved collage", "Type: Playfair Display, Montserrat, Alfa Slab One, Cinzel, IM Fell English, Courier Prime", "All typefaces under the SIL Open Font License"]),
                dict(title="SOFTWARE", lines=["lemo-opuscar (style grammars), video-shotcraft (shot craft), librosa (beat grid), FFmpeg, NumPy, OpenCV"])]

def lower_thirds():
    return [dict(t0=sh["p"]["art"] + .4, t1=sh["p"]["art"] + 4.6, l1="The Ms. Pat Show", l2="Season key art, BET+ (permission pending)") for sh in (s for s in silk_ch4() if s["id"] == "sk2")] + \
           [dict(t0=s["p"]["clip_t0"] + .1, t1=s["p"]["clip_t1"], l1="Ms. Pat Settles It", l2="Ms. Pat presiding · BET+ excerpt") for s in silk_ch4() if s["id"] == "sk4"]

def build():
    shots = glass_ch1() + wood_ch2() + half_ch3() + silk_ch4() + coll_ch5() + glass_ch6()
    allshots = cards() + shots; allshots.sort(key=lambda s: s["t0"])
    return dict(total=TOTAL, fps=30, chapters=[dict(n=c["n"], title=c["title"], t=c["card0"]) for c in CH], beats=[dict(i=b["i"], t0=BS[b["i"]], t1=BE[b["i"]], chapter=b["chapter"], text=b["text"]) for b in BEATS],
                shots=allshots, lower_thirds=lower_thirds(), slot=[SLOT0, SLOT1], cred=[CRED0, ROLL0, OUT0])

if __name__ == "__main__":
    tl = build(); json.dump(tl, open(f"{EP}/timeline.json", "w"), indent=1)
    for c in CH: print(f"chapter {c['n'] + 1} {c['title']:42s} card {c['card0']:7.2f}  narration {c['narr0']:7.2f}-{c['narr1']:7.2f}  end {c['end']:7.2f}")
    print(f"slot {SLOT0:.2f}-{SLOT1:.2f}  credits {CRED0:.2f}  roll {ROLL0:.2f}  outro {OUT0:.2f}  total {TOTAL:.2f} s = {int(TOTAL // 60)}:{TOTAL % 60:05.2f}")
    ss = sorted(tl["shots"], key=lambda s: s["t0"]); bad = [(a["id"], b["id"]) for a, b in zip(ss[:-1], ss[1:]) if abs(a["t1"] - b["t0"]) > 1e-3]
    print("shots", len(ss), "gaps/overlaps:", bad)
