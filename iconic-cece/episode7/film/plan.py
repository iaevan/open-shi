#!/usr/bin/env python3
"""The edit of the film as data: where every card, paragraph of narration and shot sits, each shot starting on a spoken word
(words.json from the narration beats).  Writes timeline.json.  All times are absolute film seconds.

usage: plan.py <narr_dir> <out_timeline.json>"""
import json, re, sys

NARR, OUT = sys.argv[1], sys.argv[2]
BEATS = json.load(open(f"{NARR}/beats.json"))["beats"]
WORDS = json.load(open(f"{NARR}/words.json"))["beats"]
TITLE_LINE = json.load(open(f"{NARR}/beats.json")).get("title_line") or {}
TITLES = ["The Laugh That Opens the Door", "Finding a Place to Speak", "Learning What the Room Will Hear", "Bringing Her Story to the Screen",
          "Recognizing the Good in the Life We Have", "A Voice She Can Call Her Own"]
FPS = 30
STING_IN, STING_OUT = 8.4, 12.8                       # the series bumper and outro
CARD, LEAD, GAP, TAIL = 4.6, .7, .45, 1.8             # chapter card, quiet before the first word, between paragraphs, breath after a chapter
SLOT_LEAD = .8                                        # the series title card: a beat of music, then Cheryl Pullins's sign-off
TITLE_SLOT = SLOT_LEAD + TITLE_LINE.get("dur", 7.22) + 1.3
END_TAIL, CRED_CARD, CRED_ROLL = 4.6, 6.5, 13.5

BS, BE, CH = {}, {}, []
SLOT = [0, 0]
cur = STING_IN
for ch in range(6):
    mine = [b for b in BEATS if b["chapter"] == ch]
    card0 = cur; cur = card0 + CARD; body0 = cur; cur += LEAD
    for i, b in enumerate(mine):
        BS[b["i"]] = cur; BE[b["i"]] = cur + b["dur"]; cur += b["dur"] + (GAP if i < len(mine) - 1 else 0)
    end = cur + (1.0 if ch == 0 else END_TAIL if ch == 5 else TAIL)
    CH.append(dict(n=ch, title=TITLES[ch], card0=card0, body0=body0, end=end)); cur = end
    if ch == 0:
        SLOT = [cur, cur + TITLE_SLOT]; cur += TITLE_SLOT
CRED0 = cur; ROLL0 = CRED0 + CRED_CARD; OUT0 = ROLL0 + CRED_ROLL; TOTAL = OUT0 + STING_OUT


def _n(s): return re.sub(r"[^a-z0-9\-']", "", s.lower())


def A(b, word, nth=0, end=False):
    """absolute time of a spoken word in beat b (its start, or its end)"""
    n = 0
    for w, t0, t1 in WORDS[b]["words"]:
        if _n(w) == _n(word):
            if n == nth: return BS[b] + (t1 if end else t0)
            n += 1
    raise KeyError(f"{word!r} #{nth} not in beat {b}")


def _sentences(b):
    out, cur = [], []
    for w, t0, t1 in WORDS[b]["words"]:
        cur.append((w, t0, t1))
        if re.search(r"[.?!]$", w) and not re.fullmatch(r"(Ms|Mr|Mrs|Dr|St)\.", w):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def at(b, k, word=None, nth=0, end=False):
    """absolute time of a word inside sentence k of beat b; without a word, the start (or end) of the sentence"""
    sent = _sentences(b)[k]
    if word is None: return round(BS[b] + (sent[-1][2] if end else sent[0][1]), 3)
    n = 0
    for w, t0, t1 in sent:
        if _n(w) == _n(word):
            if n == nth: return round(BS[b] + (t1 if end else t0), 3)
            n += 1
    raise KeyError(f"{word!r} #{nth} not in beat {b} sentence {k}: " + " ".join(x[0] for x in sent))


SHOTS, LT = [], []


def lower(t0, t1, l1, l2): LT.append(dict(t0=round(t0, 3), t1=round(t1, 3), l1=l1, l2=l2))


def run(ch, items):
    """items: (t0, scene, params[, transition]).  A shot lasts until the next one starts; the last one until the chapter ends.
    Times are cut 0.12 s ahead of the word, so the picture is already there when it is heard."""
    c = CH[ch]
    for i, it in enumerate(items):
        t0 = c["body0"] if i == 0 else it[0] - .12
        t1 = items[i + 1][0] - .12 if i + 1 < len(items) else c["end"]
        sh = dict(id=f"c{ch + 1}_{i + 1:02d}", ch=ch, s=it[1], t0=round(t0, 3), t1=round(t1, 3), p=it[2] if len(it) > 2 else {})
        if len(it) > 3: sh["tr"] = it[3]
        if t1 - t0 < .5: raise ValueError(f"shot {sh['id']} too short: {t1 - t0:.2f}")
        SHOTS.append(sh)


def R(t):
    """round a cue time kept inside params"""
    return round(t, 3)


INKC = "#150d12"
AM, MG = "#E08A2E", "#B2206F"


# ===================================================================== Chapter 1: stained glass (a laugh in a stone hall)
def ch1():
    b = 0
    a = lambda k, w=None, n=0, **kw: at(b, k, w, n, **kw)
    run(0, [
        (0, "open", dict(on=a(0, "laugh"), lines=[["A LAUGH", a(0, "laugh")], ["can change the atmosphere", a(0, "can")], ["of a conversation", a(0, "of")]]), "black"),
        (a(1), "settle", dict(cue=[a(1, "People"), a(1, "settle"), a(1, "chairs.")]), "cross"),
        (a(2), "macro", dict(pane="laugh", ground="cobalt", at=[[.50, .15], [.50, .23]], z=[2.5, 2.9], sweep=a(2, "recognizes"),
                             text=[["A DETAIL FROM HER OWN LIFE", a(2, "detail"), 960, 990, 46]]), "cross"),
        (a(3), "lancet", dict(pane="h01", ground="purple", light=[[0, .07], [a(3, "difficult"), .2], [a(3, "spoken"), 1.05]], cam=[1.0, 1.14], side="right",
                              text=[["SOMETHING THAT CAN", a(3, "can"), 1400, 500, 60], ["BE SPOKEN ABOUT", a(3, "spoken"), 1400, 600, 76]]), "cross"),
        (a(4), "lancet", dict(pane="h02", ground="ruby", build=[a(4), a(4, "ability.") + .2], light=[[0, .95]], cam=[1.08, .98], side="left",
                              text=[["MS. PAT", a(4, "Ms."), 530, 540, 150], ["has built a career", a(4, "built"), 530, 640, 52, "it"]]), "shard"),
        (a(5), "lancet", dict(pane="l2", ground="green", light=[[0, 1.0]], cam=[1.5, 1.62], focus=-215, side="right", text=[["DIRECT", a(5, "direct,"), 1430, 580, 150]]), "shard"),
        (a(5, "personal,"), "lancet", dict(pane="l5", ground="teal", light=[[0, 1.0]], cam=[1.62, 1.5], focus=-230, side="left", text=[["PERSONAL", a(5, "personal,"), 490, 580, 130]]), "flash"),
        (a(5, "and"), "lancet", dict(pane="h09", ground="amber", light=[[0, 1.0]], cam=[1.0, 1.1], side="right",
                                     text=[["UNMISTAKABLY", a(5, "unmistakably"), 1420, 500, 92], ["HER OWN", a(5, "her", 1), 1420, 660, 140]]), "flash"),
        (a(6), "six", dict(mode="words", words=[a(6, "stand-up"), a(6, "books"), a(6, "television"), a(6, "conversations")],
                           labels=["STAND-UP", "BOOKS", "TELEVISION", "CONVERSATIONS"]), "cross"),
        (a(6, "in"), "pair", dict(panes=["l1", "l3"], grounds=["amber", "cobalt"], cue=[a(6, "humor"), a(6, "hard")], text=["HUMOR", "HARD EXPERIENCE"]), "shard"),
        (a(7), "framed", dict(photo="H09", world="glass", side="left", z=[1.0, 1.07],
                              text=[["For this portrait,", a(7, "For"), 1350, 370, 50, "it"], ["THE WOMAN", a(7, "woman"), 1350, 490, 108],
                                    ["WHO TURNED HER VOICE", a(7, "turn"), 1350, 600, 48], ["INTO WORK", a(7, "work"), 1350, 672, 48], ["and kept building a life", a(7, "continued"), 1350, 780, 46, "it"]]), "cross"),
        (a(8), "sun", dict(pane="h11", words=[["MAJOR CHANGES", a(8, "major")], ["IN CIRCUMSTANCE", a(8, "circumstance.")]]), "cross"),
        (a(9), "six", dict(mode="truck", cue=[a(9, "personal"), a(9, "familiar")], text=["THE PERSONAL QUESTIONS", "remain familiar to many women"]), "cross"),
        (a(9, "how"), "lancet", dict(pane="h04", ground="teal", light=[[0, .15], [a(9, "family,"), 1.05]], cam=[1.04, 1.14], side="right",
                                     text=[["HOW TO", a(9, "how"), 1400, 470, 66], ["CARE FOR", a(9, "care"), 1400, 600, 112], ["A FAMILY", a(9, "family,"), 1400, 720, 112]]), "shard"),
        (a(9, "how", 1), "lancet", dict(pane="l4", ground="green", light=[[0, .15], [a(9, "forward,"), 1.05]], cam=[1.14, 1.04], side="left",
                                        text=[["HOW TO", a(9, "how", 1), 520, 470, 66], ["MOVE", a(9, "move"), 520, 600, 124], ["FORWARD", a(9, "forward,") - .4, 520, 730, 124]]), "shard"),
        (a(9, "and"), "framed", dict(photo="H08", world="glass", side="right", z=[1.0, 1.1],
                                     text=[["and how to recognize", a(9, "recognize"), 600, 440, 54, "it"], ["JOY", a(9, "joy"), 600, 650, 250], ["when it arrives", a(9, "arrives."), 600, 830, 54, "it"]]), "flash"),
        (a(10), "stone", dict(words=[a(10, "There"), a(10, "will"), a(10, "be"), a(10, "laughter"), a(10, "here.")]), "cross"),
        (a(11), "pullback", dict(cue=[a(11, "decisions"), a(11, "effort"), a(11, "life")]), "cross"),
    ])


# ===================================================================== Chapter 2: woodcut (finding a place to speak)
def ch2():
    b = 1
    a = lambda k, w=None, n=0, **kw: at(b, k, w, n, **kw)
    T0 = round(CH[1]["body0"], 3)
    run(1, [
        (0, "wood", dict(fig=dict(photo="H10", x=1340, y=370, fw=330, carve=[T0, T0 + 2.8]), cam=[[1330, 400, 1.9], [960, 540, 1.0]], camT=[T0, T0 + 3.4], sun=[1340, 400],
                         planks=[["PATRICIA", a(0, "Patricia"), 540, 310, 140], ["WILLIAMS", a(0, "Williams"), 540, 510, 140], ["KNOWN AS  MS. PAT", a(0, "Ms."), 520, 800, 80]]), "black"),
        (a(1), "wood", dict(plate=MG, sun=[960, 560], sunAt=a(1, "difficult"), planks=[["OFFICIAL BIOGRAPHY", a(1, "official"), 960, 230, 60], ["difficult early years", a(1, "difficult"), 960, 880, 62]],
                            types=[["ATLANTA", a(1, "Atlanta") - .35, 960, 660, 330, "center"]]), "peel"),
        (a(1, "and"), "wood", dict(fig=dict(photo="H03", x=600, y=330, fw=250, carve=[a(1, "and"), a(1, "mother.") - .2]), cam=[[960, 540, 1.0], [900, 520, 1.08]], sun=[600, 420],
                                   planks=[["THE RESPONSIBILITIES", a(1, "responsibilities"), 1330, 450, 70], ["SHE CARRIED", a(1, "carried"), 1330, 600, 80], ["AS A YOUNG MOTHER", a(1, "young"), 1330, 800, 70]]), "peel"),
        (a(2), "wood", dict(fig=dict(photo="H02", x=900, y=520, fw=700, carve=[a(2), a(2) + 2.4], macro=True), cam=[[900, 400, 1.45], [900, 520, 1.0]],
                            planks=[["THE MATERIAL", a(2, "material") - .55, 1440, 900, 88]]), "cut"),
        (a(2, "she"), "wood", dict(fig=dict(photo="H02", x=580, y=340, fw=300), cam=[[820, 470, 1.18], [960, 540, 1.0]], sun=[580, 420],
                                   planks=[["COMEDY", a(2, "comedy"), 1370, 420, 170], ["& WRITING", a(2, "writing."), 1370, 670, 130]]), "cut"),
        (a(3), "wpair", dict(photo="H09", planks=[["NOT A CATALOG", a(3, "catalog"), 1340, 460, 86], ["OF PAINFUL EVENTS", a(3, "painful"), 1340, 610, 66]], head=["We can acknowledge the difficulty", a(3, "acknowledge")]), "peel"),
        (a(4), "wood", dict(fig=dict(photo="H01", x=960, y=300, fw=300, carve=[a(4), a(4, "story") + .4]), cam=[[960, 420, 1.3], [960, 540, 1.0]], sun=[960, 420], sunAt=a(4, "woman"),
                            planks=[["THE WOMAN", a(4, "woman"), 440, 560, 88], ["DOING SOMETHING", a(4, "doing"), 1500, 690, 66], ["WITH THE LIFE", a(4, "life"), 1500, 830, 66]]), "cut"),
        (a(5), "wmic", dict(carve=[a(5), a(5, "try") + .2], spread=a(5, "open"), planks=[["OPEN", a(5, "open"), 80, 250], ["MIC", a(5, "mic"), 80, 460]], foot=["AN IMPORTANT STEP", a(5, "important")]), "peel"),
        (a(6), "wclock", dict(spin=[a(6, "small"), a(6, "time")], rings=a(6, "response."),
                              planks=[["A SMALL AMOUNT", a(6, "small"), 1330, 340, 88], ["OF TIME", a(6, "time"), 1330, 490, 88], ["A DIRECT RESPONSE", a(6, "direct"), 1330, 780, 80]]), "cut"),
        (a(7), "wsplit", dict(cue=[a(7, "connect"), a(7, "or"), a(7, "not.")]), "cut"),
        (a(8), "wood", dict(fig=dict(photo="H06", x=1360, y=330, fw=290, carve=[a(8), a(8, "comedy,") + .3]), cam=[[1100, 520, 1.12], [960, 540, 1.0]], sun=[1360, 420],
                            planks=[["LEARNING COMEDY", a(8, "comedy,"), 580, 250, 76], ["DEMANDING", a(8, "demanding"), 580, 560, 130], ["CLARIFYING", a(8, "clarifying."), 580, 810, 130]]), "peel"),
        (a(9), "wood", dict(fig=dict(photo="H02", x=560, y=330, fw=310, carve=[a(9), a(9, "form") + .2]), cam=[[960, 540, 1.0], [880, 520, 1.1]], voice=[a(9, "speaking"), 560, 420],
                            planks=[["HER WAY", a(9, "way"), 1400, 420, 110], ["OF SPEAKING", a(9, "speaking"), 1400, 590, 96], ["REACHES PEOPLE", a(9, "reach"), 1400, 840, 70]]), "cut"),
        (a(10), "wblock", dict(photo="H10", x=1300, y=380, fw=330, pull=a(10, "public"), planks=[["PRIVATE EXPERIENCE", a(10, "private"), 510, 420, 66], ["A PUBLIC CRAFT", a(10, "public"), 510, 640, 92]]), "cut"),
        (a(10, "shaped"), "framed", dict(photo="H10", world="paper", side="right", z=[1.0, 1.08],
                                         text=[["shaped through the work of", a(10, "work"), 640, 430, 58, "it"], ["TELLING IT", a(10, "telling"), 640, 590, 140], ["TO AN AUDIENCE", a(10, "audience."), 640, 710, 66]]), "peel"),
    ])


# ===================================================================== Chapter 3: the halftone dossier (learning what the room will hear)
def ch3():
    b = 2
    a = lambda k, w=None, n=0, **kw: at(b, k, w, n, **kw)
    run(2, [
        (0, "dhero", dict(photo="D02", side="left", head=[["STAND-UP", a(0, "Stand-up")], ["COMEDY", a(0, "comedy")]], kicker="CHAPTER FILE \u00b7 THE CRAFT", note=["requires more than an unusual story", a(0, "more")]), "black"),
        (a(1), "dossier", dict(cue=[a(1, "rhythm,"), a(1, "emphasis,"), a(1, "moment"), a(1, "ready")], beat="2", b0=round(BS[2], 3)), "paper"),
        (a(2), "dhero", dict(photo="D04", side="right", head=[["PERFORMING", a(2, "performing")]], kicker="HOW HER VOICE DEVELOPED", note=["and through appearances", a(2, "appearances")]), "paper"),
        (a(2, "that"), "dclip", dict(clip="another", src=0.1, head=["WIDER AUDIENCES", a(2, "wider")], tag="EXHIBIT 04 \u00b7 AN APPEARANCE"), "flash"),
        (a(3), "dslam", dict(photo="H02", word="STARTLING", hit=a(3, "startling,"), sub="her humor can be"), "cut"),
        (a(3, "but"), "dloupe", dict(photo="H14", word="SPECIFIC", hit=a(3, "specific."), sub="but it is also"), "paper"),
        (a(4), "dcards", dict(cards=[["A HOUSEHOLD", a(4, "household,"), "H06"], ["A RELATIONSHIP", a(4, "relationship,"), "D01"], ["A SOCIAL RULE", a(4, "rule") - .35, "D04"]]), "paper"),
        (a(4, "make"), "dclip", dict(clip="safaree", src=22.0, head=["RECOGNIZE", a(4, "recognize")], tag="EXHIBIT 05 \u00b7 THE ROOM"), "flash"),
        (a(5), "dlink", dict(photo="H12", words=[["RECOGNITION", a(5, "recognition")], ["CONNECTION", a(5, "connection.")]]), "paper"),
        (a(6), "dstamp", dict(photo="H06", word="WORK", hit=a(6, "work"), sub="for the performer"), "cut"),
        (a(6, "making"), "dnotes", dict(notes=[["how to tell the story", a(6, "tell")], ["what the audience needs", a(6, "needs")], ["in order to follow", a(6, "follow.")]]), "paper"),
        (a(7), "dclip", dict(clip="another", src=21.0, head=["A LAUGH, QUICKLY", a(7, "quickly.")], tag="EXHIBIT 06 \u00b7 TIMING"), "flash"),
        (a(8), "dresolve", dict(photo="H09", t=[a(8), a(8, "time.")], head=["THE ABILITY TO EARN IT", a(8, "ability")], sub=["DEVELOPS OVER TIME", a(8, "develops")]), "paper"),
        (a(9), "framed", dict(photo="H12", world="dossier", side="left", z=[1.0, 1.08],
                              text=[["MS. PAT", a(9, "Ms."), 1300, 330, 110], ["PROFESSIONAL", a(9, "professional"), 1300, 500, 124], ["COMEDIAN", a(9, "comedian,"), 1300, 640, 124], ["with a craft that deserves attention", a(9, "craft"), 1300, 770, 42, "it"]]), "paper"),
        (a(10), "dvoice", dict(photo="H02", beat="2", b0=round(BS[2], 3), head=[["THE PUBLIC PERSONA", a(10, "persona")], ["A PARTICULAR VOICE", a(10, "particular")]]), "cut"),
        (a(11), "dboard", dict(mode="work", cue=[a(11, "continuing"), a(11, "voice"), a(11, "effectively,")]), "paper"),
        (a(11, "rooms"), "dclip", dict(clip="tommie", src=13.4, head=["DIFFERENT ROOMS", a(11, "rooms")], tag="EXHIBIT 07 \u00b7 ROOMS"), "flash"),
        (a(11, "through"), "dboard", dict(mode="formats", cue=[a(11, "formats"), a(11, "kinds"), a(11, "performance.")]), "paper"),
    ])
    lower(a(2, "that") + .15, a(3) - .4, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")
    lower(a(4, "make") + .15, a(5) - .4, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")
    lower(a(7) + .15, a(8) - .3, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")
    lower(a(11, "rooms") + .15, a(11, "through") - .35, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")


# ===================================================================== Chapter 4: silkscreen (the book and the shows)
def ch4():
    b = 3
    a = lambda k, w=None, n=0, **kw: at(b, k, w, n, **kw)
    T0 = round(CH[3]["body0"], 3)
    run(3, [
        (0, "rabbit", dict(t=[T0 + .1, a(0, "Rabbit,"), a(0, "memoir.")], year=a(0, "2017,")), "black"),
        (a(1), "sbook", dict(cue=[a(1, "readers"), a(1, "sustained")]), "pull"),
        (a(1, "allowing"), "stime", dict(cue=[a(1, "beyond"), a(1, "set.")], photo="h10"), "pull"),
        (a(2), "stv", dict(clip="another", src=12.0, words=[["HER TELEVISION WORK", a(2, "television")], ["A BIGGER AUDIENCE", a(2, "audience")]]), "pull"),
        (a(3), "skeyart", dict(cue=[a(3, "Show"), a(3, "life"), a(3, "sitcom.")]), "pull"),
        (a(4), "sexplode", dict(sep="rabbit", words=[["PERSONAL EXPERIENCE", a(4, "personal")], ["A STORY OTHERS CAN PERFORM", a(4, "story")]]), "pull"),
        (a(5), "swords", dict(words=[["CHARACTERS", a(5, "characters,")], ["RELATIONSHIPS", a(5, "relationships,")], ["RHYTHM", a(5, "rhythm")]], head="A SCENE NEEDS"), "pull"),
        (a(6), "sgrow", dict(sep="h05", words=[["A REMEMBERED EVENT", a(6, "remembered")], ["A LARGER NARRATIVE", a(6, "larger")]]), "pull"),
        (a(7), "ssettles", dict(sep="h11", cue=[a(7, "extended"), a(7, "Settles"), a(7, "It,")]), "pull"),
        (a(7, "bringing"), "stv", dict(clip="safaree", src=11.0, words=[["HER COMIC PERSPECTIVE", a(7, "perspective")], ["ANOTHER FORMAT", a(7, "format.")]]), "cut"),
        (a(8), "swall", dict(mode="grow", cue=[a(8, "projects"), a(8, "platforms.")]), "pull"),
        (a(9), "sstage", dict(sep="h10", words=[["A VOICE ON A STAGE", a(9, "voice")], ["NOW REACHING PEOPLE", a(9, "reaching")]]), "pull"),
        (a(9, "through"), "swall", dict(mode="through", cue=[a(9, "books"), a(9, "recurring")]), "pull"),
        (a(10), "schange", dict(cue=[a(10, "forms"), a(10, "changed.")]), "cut"),
        (a(11), "framed", dict(photo="H05", world="silk", side="right", z=[1.0, 1.09],
                               text=[["THE RECOGNIZABLE", a(11, "recognizable"), 620, 450, 76], ["POINT OF VIEW", a(11, "point"), 620, 590, 108], ["continued to connect them", a(11, "continued"), 620, 710, 52, "it"]]), "pull"),
    ])
    lower(a(2) + .15, a(3) - .4, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")
    lower(a(3, "Show") + .2, a(4) - .4, "The Ms. Pat Show", "Season 5 key art, BET+ (permission pending)")
    lower(a(7, "bringing") + .2, a(8) - .4, "Ms. Pat Settles It", "BET+ excerpt (permission pending)")


# ===================================================================== Chapter 5: woodcut, two warm plates (the good in the life we have)
def ch5():
    b = 4
    a = lambda k, w=None, n=0, **kw: at(b, k, w, n, **kw)
    T0 = round(CH[4]["body0"], 3)
    run(4, [
        (0, "wood", dict(fig=dict(photo="D04", x=1360, y=360, fw=300, carve=[T0, T0 + 2.6]), cam=[[1200, 440, 1.3], [960, 540, 1.0]], camT=[T0, T0 + 4.0], plate=AM, warm=True,
                         planks=[["PUBLIC", a(0, "public"), 500, 300, 130], ["CONVERSATIONS", a(0, "conversations"), 500, 490, 86]]), "black"),
        (a(0, "comes"), "wood", dict(plate=MG, sun=[960, 620], sunAt=a(0, "everyday") - .2, planks=[["her ability to make", a(0, "ability"), 960, 170, 56], ["EVERYDAY EXPERIENCE", a(0, "everyday"), 960, 330, 80]],
                                     types=[["VIVID", a(0, "vivid."), 960, 820, 420, "center"]]), "peel"),
        (a(1), "wbubbles", dict(cue=[a(1, "disagreement"), a(1, "become"), a(1, "story.")]), "cut"),
        (a(2), "wood", dict(fig=dict(photo="H05", x=600, y=340, fw=300, carve=[a(2), a(2, "household") + .3]), cam=[[900, 500, 1.15], [960, 540, 1.0]], plate=AM, warm=True, sun=[600, 420], burst=a(2, "laughter."),
                            planks=[["A SMALL DETAIL", a(2, "detail"), 1380, 330, 92], ["A ROOM", a(2, "room"), 1380, 590, 120], ["LAUGHING", a(2, "laughter."), 1380, 820, 140]]), "peel"),
        (a(3), "wseason", dict(photo="H13", carve=[a(3), a(3, "quality") + 1.2], planks=[["THE SEASON", a(3, "season,"), 500, 300, 104], ["PEOPLE GATHER", a(3, "gather"), 500, 560, 90], ["FAMILY ROUTINES", a(3, "family"), 500, 800, 80]]), "peel"),
        (a(4), "wood", dict(plate=AM, sun=[960, 540], sunAt=a(4, "humor"), planks=[["We can think about", a(4, "think"), 960, 160, 56]],
                            types=[["THE HUMOR IN", a(4, "humor"), 960, 470, 180, "center"], ["THE FAMILIAR", a(4, "familiar:"), 960, 760, 180, "center"]]), "cut"),
        (a(4, "the", 2), "wobject", dict(obj="cards", planks=[["THE WAY A GAME", a(4, "way"), 1340, 430, 96], ["IS PLAYED", a(4, "played,") - .55, 1340, 630, 120]]), "cut"),
        (a(4, "the", 3), "wobject", dict(obj="kettle", planks=[["THE CONVERSATION", a(4, "conversation"), 560, 390, 76], ["THAT STARTS", a(4, "starts"), 560, 560, 92], ["IN THE KITCHEN", a(4, "kitchen,"), 560, 760, 96]]), "cut"),
        (a(4, "the", 5), "wplanned", dict(cue=[a(4, "planned"), a(4, "and"), a(4, "actually"), a(4, "happens.")]), "cut"),
        (a(5), "wood", dict(fig=dict(photo="H04", x=960, y=250, fw=170, carve=[a(5), a(5, "question") + .3], sp=4.4), cam=[[960, 560, 1.0], [960, 290, 2.0]], mono=True,
                            planks=[["A QUIETER QUESTION", a(5, "quieter"), 960, 950, 52]]), "black"),
        (a(6), "wask", dict(words=[["ARE WE MAKING ROOM", a(6, "Are"), 130, INKC], ["TO ENJOY THE PEOPLE", a(6, "enjoy"), 122, INKC], ["AND EXPERIENCES", a(6, "experiences"), 122, INKC], ["WE VALUE?", a(6, "value?") - .25, 210, MG]]), "cut"),
        (a(7), "wlist", dict(rows=[["THE NEXT RESPONSIBILITY", a(7, "accustomed"), a(7, "managing")], ["AND THE NEXT ONE", a(7, "next"), a(7, "next") + .35], ["AND THE NEXT", a(7, "responsibility,"), a(7, "responsibility,") + .45]],
                             last=["ENJOYMENT", a(7, "enjoyment"), a(7, "postpone.")]), "peel"),
        (a(8), "framed", dict(photo="D02", world="paper", side="left", z=[1.0, 1.08],
                              text=[["Ms. Pat\u2019s story", a(8, "Ms."), 1330, 370, 62, "it"], ["PAUSE", a(8, "pause"), 1330, 560, 200], ["AND CONSIDER THE LIFE", a(8, "consider"), 1330, 690, 54], ["AROUND THE WORK", a(8, "around"), 1330, 770, 54]]), "peel"),
        (a(9), "wood", dict(fig=dict(photo="H08", x=1250, y=380, fw=210, carve=[a(9), a(9, "create") + .3], sp=5.0), cam=[[1250, 420, 1.5], [960, 540, 1.0]], plate=AM, warm=True, sun=[1250, 420], burst=a(9, "new"),
                            planks=[["A CAREER", a(9, "career"), 500, 380, 120], ["NEW POSSIBILITIES", a(9, "possibilities."), 520, 660, 74]]), "cut"),
        (a(10), "wood", dict(fig=dict(photo="H14", x=640, y=380, fw=330, carve=[a(10), a(10, "shared") + .5]), cam=[[960, 540, 1.0], [860, 500, 1.12]], plate=MG, warm=True, sun=[640, 420],
                             planks=[["A SHARED LAUGH", a(10, "shared"), 1420, 400, 82], ["AN ORDINARY", a(10, "ordinary"), 1420, 640, 94], ["EVENING", a(10, "evening"), 1420, 800, 120]]), "peel"),
        (a(11), "wood", dict(fig=dict(photo="H01", x=960, y=290, fw=290, carve=[a(11), a(11, "attention") + .2]), cam=[[960, 430, 1.25], [960, 540, 1.0]], plate=AM, warm=True, sun=[960, 420], sunAt=a(11, "story"),
                             planks=[["A WOMAN BUILDING", a(11, "woman"), 460, 640, 62], ["A FULLER LIFE", a(11, "fuller"), 1440, 800, 92]]), "cut"),
    ])


# ===================================================================== Chapter 6: stained glass again (a voice she can call her own)
def ch6():
    b = 5
    a = lambda k, w=None, n=0, **kw: at(b, k, w, n, **kw)
    run(5, [
        (0, "lancet", dict(pane="l6", ground="amber", light=[[0, .06], [a(0, "second"), 1.0]], cam=[.95, 1.26], focus=20, side="right",
                           text=[["A SECOND MEMOIR", a(0, "second"), 1420, 430, 60], ["MS. AMERICAN", a(0, "American"), 1420, 570, 96], ["DREAM", a(0, "Dream,"), 1420, 700, 132]]), "black"),
        (a(0, "continuing"), "sun", dict(pane="h09", words=[["CHANGE", a(0, "change")], ["AND SUCCESS", a(0, "success.")]]), "cross"),
        (a(1), "lancet", dict(pane="l5", ground="cobalt", light=[[0, .5], [a(1, "foundation"), 1.05]], build=[a(1), a(1, "foundation")], cam=[1.0, 1.08], side="left",
                              text=[["HER OFFICIAL WEBSITE", a(1, "official"), 520, 450, 46], ["A FOUNDATION", a(1, "foundation"), 520, 590, 88]]), "shard"),
        (a(1, "helping"), "trio", dict(panes=["l1", "l3", "l4"], grounds=["ruby", "teal", "green"], cue=[a(1, "families"), a(1, "stability"), a(1, "well-being.")], text=["FAMILIES", "STABILITY", "WELL-BEING"]), "shard"),
        (a(2), "six", dict(mode="widen", cue=[a(2, "beyond"), a(2, "television"), a(2, "joke.")], text=["THE PORTRAIT REACHES BEYOND", "one role, or one memorable joke"]), "cross"),
        (a(3), "sun", dict(pane="h01", words=[["THE POSSIBILITY", a(3, "possibility")], ["OF CHANGE", a(3, "change")]], small=["without pretending the past was simple", a(3, "without")]), "cross"),
        (a(4), "lancet", dict(pane="h02", ground="purple", light=[[0, 1.0]], build=[a(4), a(4, "unfamiliar.")], cam=[1.1, .98], side="right",
                              text=[["DEVELOP A SKILL", a(4, "develop"), 1420, 420, 72], ["ACCEPT", a(4, "accept"), 1420, 560, 72], ["AN OPPORTUNITY", a(4, "opportunity,"), 1420, 650, 72], ["KEEP WORKING", a(4, "keep"), 1420, 800, 72]]), "shard"),
        (a(5), "macro", dict(pane="l2", ground="green", at=[[.50, .17], [.50, .22]], z=[2.6, 2.2], sweep=a(5, "voice"),
                             text=[["HER OWN VOICE", a(5, "voice"), 960, 940, 92], ["what she wants to carry forward", a(5, "carry"), 960, 1030, 40]]), "cross"),
        (a(6), "framed", dict(photo="H13", world="glass", side="left", z=[1.0, 1.08],
                              text=[["MS. PAT\u2019S STORY", a(6, "Ms."), 1340, 470, 82], ["is particular to her", a(6, "particular"), 1340, 590, 60, "it"]]), "cross"),
        (a(7), "six", dict(mode="light", cue=[a(7, "The"), a(7, "questions"), a(7, "reach"), a(7, "many"), a(7, "women."), a(7, "women.") + .35], text=["THE QUESTIONS IT RAISES", "can reach many women"]), "cross"),
        (a(8), "ask", dict(pane="l3", ground="ruby", lines=[["What have you learned", a(8, "What")], ["that someone else", a(8, "someone")], ["might recognize?", a(8, "recognize?")]], side="right"), "cross"),
        (a(9), "ask", dict(pane="l1", ground="cobalt", lines=[["What ability", a(9, "What")], ["have you not yet", a(9, "have")], ["taken seriously?", a(9, "taken")]], side="left"), "shard"),
        (a(10), "ask", dict(pane="h11", ground="amber", lines=[["Where is there room for joy", a(10, "Where")], ["in the life you are", a(10, "life")], ["building now?", a(10, "building")]], side="right"), "shard"),
        (a(11), "open", dict(on=a(11, "laugh"), lines=[["THE LAUGH", a(11, "laugh")], ["with which", a(11, "with")], ["we began", a(11, "began.")]], lit0=.45), "cross"),
        (a(12), "trio", dict(panes=["l2", "laugh", "l5"], grounds=["green", "cobalt", "teal"], cue=[a(12, "profession,"), a(12, "audience,"), a(12, "speak.")], text=["A PROFESSION", "A CONNECTION", "A WAY TO SPEAK"]), "shard"),
        (a(13), "six", dict(mode="last", cue=[a(13, "Ms."), a(13, "voice"), a(13, "place"), a(13, "room.")], text=["MS. PAT HAS GIVEN THAT VOICE", "a place in the room"]), "black"),
        (a(14), "finale", dict(listen=a(14, "listen.")), "cross"),
    ])


for f in (ch1, ch2, ch3, ch4, ch5, ch6): f()

tl = dict(fps=FPS, total=round(TOTAL, 3),
          chapters=[dict(n=c["n"], title=c["title"], card0=R(c["card0"]), body0=R(c["body0"]), end=R(c["end"])) for c in CH],
          beats=[dict(i=b["i"], chapter=b["chapter"], t0=R(BS[b["i"]]), t1=R(BE[b["i"]]), text=b["text"]) for b in BEATS],
          slot=[R(SLOT[0]), R(SLOT[1])], title_line=dict(t0=R(SLOT[0] + SLOT_LEAD), dur=TITLE_LINE.get("dur", 7.22)), name_at=R(SLOT[0] + SLOT_LEAD + 4.4),
          sting_in=STING_IN, cred=[R(CRED0), R(ROLL0), R(OUT0)], shots=SHOTS, lower_thirds=LT)
json.dump(tl, open(OUT, "w"), indent=1)
for c in CH:
    n = sum(1 for s in SHOTS if s["ch"] == c["n"]); d = c["end"] - c["body0"]
    print(f"chapter {c['n'] + 1} {c['title']:42s} card {c['card0']:7.2f}  body {c['body0']:7.2f}-{c['end']:7.2f}  {n:3d} shots, {d / n:.1f} s each")
ls = [s["t1"] - s["t0"] for s in SHOTS]
print(f"total {TOTAL:.2f} s = {int(TOTAL // 60)}:{TOTAL % 60:05.2f}; {len(SHOTS)} shots, shortest {min(ls):.2f}, longest {max(ls):.2f}; credits {CRED0:.2f}")
for s in SHOTS:
    if s["t1"] - s["t0"] > 8 or s["t1"] - s["t0"] < 1.2: print("  check length", s["id"], s["s"], round(s["t1"] - s["t0"], 2))
