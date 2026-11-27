"""Edit decision list for Episode Three - ICONIC: HER STORY - Marla Gibbs - "It's Never Too Late".
Same language as story2.py (Episode Two); every shot / overlay is anchored to a WORD of Cheryl Pullins' narration (ASR word times), never to a hard-coded time.
  A  cold open  <- Marla Intro.mp3                                  (1:37, ends "...And this is the story of Marla Gibbs.")  -> then the series intro sting
  B  chapters   <- Marla Gibbs Full Script.mp3 from 2:01.7           (the Full recording's opening chapter, which repeats the cold open, is not used)
Pictures: 29 archival stills (ids L_5662...; detail crops of the four-age collage L_5670_* and the Jeffersons cast photo L_5685_*) and footage cut from 15 videos (tools/clips3.py).
Footage is drawn from named POOLS (a clip is used once and only once); a 'scene' spreads a run of stills and clips over a stretch of narration.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP

def ph(a, p, **kw): return dict(k="ph", a=a, p=p, **kw)
def pair(a, p1, p2, **kw): return dict(k="pair", a=a, p=[p1, p2], **kw)
def ch(a, title, bg, **kw): return dict(k="chap", a=a, title=title, bg=bg, **kw)
def film(a, title, kick, sub, p, **kw): return dict(k="film", a=a, title=title, kick=kick, sub=sub, p=p, **kw)
def names(a, kick, lines, bg, **kw): return dict(k="names", a=a, kick=kick, lines=lines, bg=bg, **kw)
def credits(**kw): return dict(k="credits", a="credits", **kw)
def scene(a, b, items, **kw): return dict(k="scene", a=a, b=b, items=items, **kw)
def P(p, **kw): return dict(kind="p", id=p, **kw)                                   # a still
def V(c, **kw): return dict(kind="v", id=c, **kw)                                   # a named clip (silent b-roll)
def F(pool, **kw): return dict(kind="f", pool=pool, **kw)                           # the next unused clip of a pool
def gap(a, clip, kicker=None, title=None, sub=None, **kw): return dict(a=a, clip=clip, kicker=kicker, title=title, sub=sub, **kw)
def tag(a, kicker=None, title=None, sub=None, a2=None, d=4.6, **kw): return dict(k="tag", a=a, a2=a2, d=d, kicker=kicker, title=title, sub=sub, **kw)
def words(items, a2=None, d=2.5, **kw): return dict(k="words", items=items, a2=a2, d=d, **kw)
def stack(items, a2=None, d=2.5, **kw): return dict(k="stack", items=items, a2=a2, d=d, **kw)
def quote(a, a2, text, **kw): return dict(k="quote", a=a, a2=a2, text=text, **kw)
def big(a, text, small, sub=None, a2=None, d=5.0, **kw): return dict(k="big", a=a, a2=a2, d=d, big=text, small=small, sub=sub, **kw)

# ------------------------------------------------------------------------------------------------------------ the footage pools
MAN = json.load(open(f"{EP}/lib_manifest.json"))["clips"]
def _key(n): m = re.match(r"(V\d+[a-e]?)_(\d+)", n); return (m.group(1), int(m.group(2))) if m else (n, 0)
def pool(pred): return sorted([n for n, c in MAN.items() if pred(n, c)], key=_key)
def tg(c, *t): return all(x in c.get("tags", "").split() for x in t)
def C(v, t):
    """the clip of source v whose window starts closest to second t (to name a particular scene)"""
    best = min((n for n in MAN if n.startswith(v + "_") and re.match(r"V\d+[a-e]?_\d+$", n)), key=lambda n: abs(_key(n)[1] / 10 - t)); assert abs(_key(best)[1] / 10 - t) < 1.2, (v, t, best); return best
def src(n): return MAN[n]["src"]
DROP = {"V11_08625", "V11_12511"}
# windows whose source graphics (ET titles and captions) end up cut off by the crop: replaced in place by a clean window of the same length or longer
SWAP = {"V12_00197": "V11_00701", "V12_02805": "V3_03995", "V3_04452": "V1e_00107", "V3_05415": "V11_03135"}                                                       # windows where the source's own name caption (a red bar with white type) runs along the bottom edge
POOLS = {
    "tv2006":  pool(lambda n, c: tg(c, "tv2006")),                                         # 2006 interview (V1a-e): denim jacket, golden room
    "home":    pool(lambda n, c: tg(c, "home")),                                           # 2018 Reel Urban News interview (V11): pink outfit, red leather chair
    "studio":  pool(lambda n, c: tg(c, "studio") and n.startswith("V3_")),                 # 2024 ET studio (V3): pink cardigan
    "floral":  pool(lambda n, c: tg(c, "studio") and n.startswith("V12_")),                # 2024 ET interview at home (V12): floral top
    "jeff":    pool(lambda n, c: tg(c, "jeff") and not tg(c, "photo") and not tg(c, "interview")),
    "jeffp":   pool(lambda n, c: tg(c, "jeff") and (tg(c, "photo") or tg(c, "interview"))),
    "227":     pool(lambda n, c: tg(c, "227") and not tg(c, "photo")),
    "227p":    pool(lambda n, c: tg(c, "227", "photo")),
    "later":   pool(lambda n, c: tg(c, "later")),
    "walk":    pool(lambda n, c: tg(c, "walkoffame")),
    "event":   pool(lambda n, c: tg(c, "event") and not tg(c, "emmys")),
    "emmys":   pool(lambda n, c: tg(c, "emmys")),
    "pbs":     pool(lambda n, c: tg(c, "pbs"))[::2],
    "pbs2":    pool(lambda n, c: tg(c, "pbs"))[1::2],                                      # the other half of the PBS windows: only drawn explicitly (fills after a card)                                       # 2015 PBS interview (V2): dark, small, over the blurred plate (every second window)
}

# ============================================================================================================ PART A - COLD OPEN
A_SHOTS = [
    scene("what does it take", "for generations audiences", [P("L_5679", z="in", fx=.5, fy=.3), P("L_5664", z="in", fx=.5, fy=.2)]),
    scene("for generations audiences", "others remember her as mary", [V(C("V12", 1.6)), P("L_5686", z="in")]),
    scene("others remember her as mary", "but behind those beloved characters", [V(C("V10", 7.0)), P("L_5696", z="in", fx=.4, fy=.3)]),
    scene("but behind those beloved characters", "marla gibbs didn't follow", [P("L_5665", z="in", fx=.5, fy=.35), P("L_5667", z="in", fx=.5, fy=.3)]),
    scene("marla gibbs didn't follow", "her journey is filled", [P("L_5692", z="in", fx=.5, fy=.3), F("home"), F("tv2006")]),
    scene("her journey is filled", "this is iconic", [F("studio"), F("floral"), F("event")], auto=["home", "tv2006"]),
    scene("this is iconic", None, [F("emmys")]),
]
A_GAPS = []
A_OVER = [
    quote("what does it take", "to become unforgettable", "What does it take to become *unforgettable?*", dim=.55, only=(0, 4.0)),
    tag("for generations audiences", kicker="THE JEFFERSONS", title="Florence Johnston", d=5.0),
    tag("others remember her as mary", kicker="227", title="Mary Jenkins", d=5.0),
    words([("talent has no expiration", "talent has no"), ("expiration date", "expiration date.", True)], d=3.2, after="that talent has no expiration date"),
    quote("it's never too late", "everything you were meant to be", "It's never too late to become *everything you were meant to be.*", dim=.6),
    tag("this is iconic", kicker="ICONIC: HER STORY", title="Marla Gibbs", sub="It's Never Too Late", d=7.5),
]

# ============================================================================================================ PART B - CHAPTERS
B_SHOTS = [
    # ------------------------------------------------------------------ 1 A Little Girl from Chicago (title not spoken)
    ch("this is iconic her story", "A Little Girl from Chicago", "L_fr_c1", pre=.0, d=5.2, fill=["tv2006", "home"]),
    scene("a little girl from chicago", "before she became marla gibbs", [P("L_5670_1934", z="in", fx=.5, fy=.4)], off=0.0),
    names("before she became marla gibbs", "BEFORE SHE BECAME MARLA GIBBS", ["MARGARET TERESA BRADLEY"], "L_fr_c1", t_lines=["margaret"]),
    scene("born june fourteenth", "her parents were douglas bradley", [F("tv2006"), F("home"), F("tv2006")], auto=["studio", "tv2006", "home"], vkw=dict(z0=1.0, z1=1.07)),
    scene("her parents were douglas bradley", "there were difficult experiences", [F("home"), F("floral"), F("tv2006")], auto=["studio", "home", "floral"]),
    scene("there were difficult experiences", "the music of that era", [F("tv2006"), F("home")], auto=["floral", "studio", "tv2006"]),
    scene("the music of that era", "as a child she enjoyed baseball", [F("floral"), F("home")], auto=["tv2006", "studio"]),
    scene("as a child she enjoyed baseball", "a little girl who once listened", [F("home"), F("tv2006")], auto=["floral", "studio"]),
    scene("a little girl who once listened", "the woman before hollywood", [F("tv2006"), F("studio")], auto=["home", "pbs", "tv2006"]),
    # ------------------------------------------------------------------ 2 The Woman Before Hollywood
    ch("the woman before hollywood", "The Woman Before Hollywood", "L_fr_c2", pre=.4, d=4.0),
    scene("before the applause", "she married young", [P("L_5670_1958", z="in", fx=.5, fy=.4), F("home")], auto=["floral", "tv2006"]),
    scene("she married young", "there were financial responsibilities", [P("L_5673", z="in", fx=.5, fy=.4), F("studio"), F("home")], auto=["floral", "tv2006"]),
    scene("there were financial responsibilities", "it was stable employment", [F("floral"), F("tv2006")], auto=["home", "studio"]),
    scene("it was stable employment", "something creative", [F("home"), F("studio")], auto=["tv2006"]),
    scene("something creative", "discovering a dream in adulthood", [F("tv2006"), F("home")], auto=["floral", "studio"]),
    # ------------------------------------------------------------------ 3 Discovering a Dream in Adulthood
    ch("discovering a dream in adulthood", "Discovering a Dream in Adulthood", "L_fr_c3", pre=.4, d=4.3),
    scene("we often hear stories about child stars", "sometimes our dreams find us", [P("L_5662", z="in", fx=.5, fy=.35), F("tv2006")], auto=["home"]),
    scene("sometimes our dreams find us", "she trained with performing arts", [F("home"), F("studio")], auto=["floral", "tv2006"]),
    scene("she trained with performing arts", "there is a particular courage", [F("floral"), F("tv2006")], auto=["home", "studio"]),
    scene("there is a particular courage", "the woman who stole the scene", [F("studio"), F("home")], auto=["tv2006", "floral"]),
    # ------------------------------------------------------------------ 4 The Woman Who Stole the Scene
    ch("the woman who stole the scene", "The Woman Who Stole the Scene", "L_fr_c4", pre=.4, d=4.4),
    film("in nineteen seventy five", "THE JEFFERSONS", "PREMIERED", "1975", "L_5685", off=0.4),
    scene("created as a spin off", "the cast included sherman hemsley", [F("jeff"), F("jeffp")], auto=["jeff"]),
    scene("the cast included sherman hemsley", "florence was sharp", [P("L_5685_geo", z="in", fx=.5, fy=.4), P("L_5685_lou", z="in", fx=.5, fy=.4), F("jeff")], auto=["jeffp"]),
    scene("florence was sharp", "but she had something", [F("jeff"), P("L_5682", z="in", fx=.4, fy=.4), F("jeff")], auto=["jeff", "jeffp"]),
    scene("but she had something", "but there was something remarkable", [P("L_5684", z="in", fx=.5, fy=.4), P("L_5683", z="in", fx=.5, fy=.4), F("jeff")], auto=["jeffp", "jeff"]),
    scene("but there was something remarkable", "eventually as her television career", [F("floral"), F("home"), F("tv2006")], auto=["studio", "floral"]),
    scene("eventually as her television career", "more than a supporting character", [P("L_5681", z="in", fx=.5, fy=.4), F("jeff"), F("jeffp")], auto=["home"]),
    scene("more than a supporting character", "but what made florence so special", [P("L_5691", z="in", fx=.5, fy=.3), F("jeffp"), P("L_5666", z="in", fx=.5, fy=.35)], auto=["jeff"]),
    scene("but what made florence so special", "and in marla's hands", [F("jeff"), F("jeff"), F("home")], auto=["jeff", "floral"]),
    scene("and in marla's hands", "welcome to 227", [F("jeff"), F("home")], auto=["floral", "studio", "jeff"]),
    # ------------------------------------------------------------------ 5 Welcome to 227
    ch("welcome to 227", "Welcome to 227", "L_fr_c5", pre=.4, d=3.9, fill=["jeff"]),
    film("in 1985 she returned", "227", "1985", "MARY JENKINS", "L_5680", off=0.0),
    scene("this time she was at the center", "mary jenkins was outspoken", [F("227"), P("L_5671", z="in", fx=.5, fy=.35), F("227")], auto=["227p", "227"]),
    scene("mary jenkins was outspoken", "there was jack a harry", [P("L_5672", z="in", fx=.5, fy=.35), F("227"), F("227")], auto=["227", "227p"]),
    scene("there was jack a harry", "together the characters", [F("227"), P("L_5687", z="in", fx=.5, fy=.35), F("227")], auto=["227"]),
    scene("together the characters", "for many viewers", [P("L_5695", z="in", fx=.5, fy=.4), F("227")], auto=["227", "227p"]),
    scene("for many viewers", "marla helped shape", [F("home"), F("227")], auto=["studio", "227"]),
    scene("marla helped shape", "at a time when television", [P("L_5670_1987", z="in", fx=.5, fy=.4), F("home")], auto=["floral", "studio"]),
    scene("at a time when television", "there comes a moment", [F("studio"), F("227"), F("home")], auto=["floral", "tv2006"]),
    # ------------------------------------------------------------------ 6 Building Her Own Opportunities (title not spoken)
    ch("there comes a moment", "Building Her Own Opportunities", "L_fr_c6", pre=.0, d=4.6, off=0.0, fill=["pbs2", "home", "pbs2"]),
    scene("marla gibbs understood", "she also invested in theater", [F("tv2006"), F("home"), F("floral")], auto=["studio", "tv2006", "home"], off=3.4),
    scene("she also invested in theater", "she had once been that woman", [F("home"), F("tv2006")], auto=["floral", "studio"]),
    scene("she had once been that woman", "her work with performing arts", [F("floral"), F("studio")], auto=["home", "tv2006"]),
    scene("her work with performing arts", "the music behind the laufter", [F("tv2006"), F("home")], auto=["floral", "studio"]),
    # ------------------------------------------------------------------ 7 The Music Behind the Laughter
    ch("the music behind the laufter", "The Music Behind the Laughter", "L_fr_c7", pre=.4, d=4.3),
    scene("for many people marla gibbs", "she sang and helped write", [F("studio"), F("home")], auto=["floral", "tv2006"]),
    scene("she sang and helped write", "and perhaps that tells us", [F("227"), F("tv2006"), F("227")], auto=["home", "floral"]),
    scene("and perhaps that tells us", "how many women have spent", [F("home"), F("floral"), F("studio")], auto=["tv2006", "home"]),
    scene("how many women have spent", "a legacy across generations", [F("floral"), F("tv2006")], auto=["home", "studio", "floral"]),
    # ------------------------------------------------------------------ 8 A Legacy Across Generations
    ch("a legacy across generations", "A Legacy Across Generations", "L_fr_c8", pre=.4, d=4.3),
    scene("as the decades passed", "she appeared in productions", [F("later"), P("L_5694", z="in", fx=.5, fy=.4), F("later")], auto=["event"]),
    scene("she appeared in productions", "and her influence could be seen", [F("later"), F("event"), F("later")], auto=["walk", "event"]),
    scene("and her influence could be seen", "marla didn't become a household name", [P("L_5690", z="in", fx=.5, fy=.3), F("emmys"), F("walk")], auto=["event"]),
    scene("marla didn't become a household name", "some dreams take longer", [P("L_3816", z="in", fx=.5, fy=.35), F("walk"), F("studio")], auto=["event", "floral"]),
    scene("some dreams take longer", "it's never too late", [F("event"), F("home"), F("emmys")], auto=["studio", "walk"]),
    # ------------------------------------------------------------------ 9 It's Never Too Late
    ch("it's never too late", "It's Never Too Late", "L_fr_c9", pre=.4, d=3.8),
    scene("in twenty twenty six", "her memoir explores", [P("L_5693", z="in", fx=.5, fy=.4), F("floral"), F("studio")], auto=["home"]),
    scene("her memoir explores", "the laughter was real", [P("L_5688", z="in", fx=.5, fy=.35), F("floral"), P("L_5670_2025", z="in", fx=.5, fy=.4)], auto=["studio"]),
    scene("the laughter was real", "at ninety five", [F("studio"), F("home"), F("floral")], auto=["event", "walk"]),
    scene("at ninety five", "the woman we will always remember", [F("event"), F("studio"), F("walk")], auto=["floral", "emmys"]),
    # ------------------------------------------------------------------ 10 The Woman We Will Always Remember
    ch("the woman we will always remember", "The Woman We Will Always Remember", "L_fr_c10", pre=.4, d=4.6),
    scene("there is something beautiful", "we remember the conversations", [F("jeff"), F("jeffp"), F("jeff")], auto=["jeff"]),
    scene("we remember the conversations", "and for many of us those memories", [F("227"), F("227p"), F("227")], auto=["227"]),
    scene("and for many of us those memories", "marla gibbs gave us more than entertainment", [F("home"), F("studio"), F("floral")], auto=["event", "home"]),
    scene("marla gibbs gave us more than entertainment", "the little girl from chicago", [F("walk"), F("emmys"), F("event")], auto=["studio", "floral"]),
    scene("the little girl from chicago", "the mother determined", [P("L_5670_1934", z="out", fx=.5, fy=.4, reuse=True)]),
    scene("the mother determined", "the employee who held", [P("L_5670_1958", z="out", fx=.5, fy=.4, reuse=True)]),
    scene("the employee who held", "the actress who discovered", [F("home")], auto=[]),
    scene("the actress who discovered", "the woman who became a star", [P("L_5662", z="in", fx=.5, fy=.35, reuse=True)]),
    scene("the woman who became a star", "and the creative force", [F("jeff")], auto=[]),
    scene("and the creative force", "her story reminds us", [F("walk"), F("studio")], auto=["event"]),
    scene("her story reminds us", "the hope reflection", [F("tv2006"), F("floral"), F("home")], auto=["studio", "event"]),
    # ------------------------------------------------------------------ 11 The HOPE Reflection: Still Becoming
    ch("the hope reflection", "The HOPE Reflection: Still Becoming", "L_fr_c11", pre=.4, d=4.6),
    scene("at hope we celebrate women", "marla gibbs's story is especially meaningful", [F("studio"), F("floral"), F("home")], auto=["event", "tv2006"]),
    scene("marla gibbs's story is especially meaningful", "because her journey asks us", [F("home"), F("floral"), F("studio")], auto=["tv2006", "event"]),
    scene("because her journey asks us", "marla gibbs reminds us that age", [F("floral"), F("studio"), F("home")], auto=["event", "tv2006", "emmys"]),
    scene("marla gibbs reminds us that age", "we grew up with marla gibbs", [F("studio"), F("event")], auto=["home", "floral"]),
    scene("we grew up with marla gibbs", "closing iconic her story", [F("floral"), F("home"), F("studio")], auto=["tv2006", "event"]),
    # ------------------------------------------------------------------ 12 Closing
    ch("closing iconic her story", "Closing: Iconic Her Story", "L_fr_c12", pre=.4, d=4.0),
    scene("from the streets of chicago", "her life reminds us", [P("L_5679", z="in", fx=.5, fy=.3, reuse=True), F("walk")], auto=["jeff"], off=0.0),
    scene("her life reminds us", "because every woman has a story", [F("emmys"), F("event"), F("studio")], auto=["home"]),
    scene("because every woman has a story", None, [P("L_5664", z="in", fx=.5, fy=.2, reuse=True)]),
    credits(),
]
B_GAPS = [
    gap("born june fourteenth", "B_name", kicker="IN HER OWN WORDS", title="Marla Gibbs", sub="Television Academy Foundation, 2006"),
    gap("eventually as her television career", "B_ua", kicker="IN HER OWN WORDS", title="Marla Gibbs", sub="Entertainment Tonight, 2024"),
    gap("marla helped shape", "B_227", kicker="IN HER OWN WORDS", title="Marla Gibbs", sub="Reel Urban News, 2018"),
    gap("at an age when many people", "B_late", kicker="IN HER OWN WORDS", title="Marla Gibbs", sub="PBS American Masters, 2015", fill=["emmys", "event", "walk"]),
]
B_OVER = [
    # chapter 1
    tag("born june fourteenth", kicker="BORN JUNE 14, 1931", title="Chicago, Illinois", d=5.4),
    tag("her parents were douglas bradley", kicker="HER PARENTS", title="Douglas Bradley & Ophelia Kemp", d=5.0),
    quote("there were difficult experiences", "rhythms of black life", "There were difficult experiences.\nBut there were also memories of music, family gatherings, *and the rhythms of black life.*", dim=.6, lines_at=["there were difficult", "but there were also"]),
    tag("she eventually graduated", kicker="GRADUATED 1949", title="Wendell Phillips High School", sub="Chicago", d=5.0),
    quote("a little girl who once listened", "welcomed into their homes", "A little girl who once listened to stories would become *one of the voices and faces millions of families welcomed into their homes.*", dim=.62),
    # chapter 2
    stack([("work", "work"), ("motherhood", "motherhood"), ("disappointment", "disappointment", True)], a2="and the difficult process", name="s2", shot="there were financial responsibilities"),
    tag("eventually she worked for united airlines", kicker="THEN", title="United Airlines", d=4.6),
    # chapter 3
    quote("not every dream arrives", "in childhood", "Not every dream arrives in *childhood.*", dim=.6, only=(0, 5.0)),
    quote("there is a particular courage", "no longer young", "There is a particular courage required *to become a beginner when you're no longer young.*", dim=.62),
    # chapter 4
    tag("the cast included sherman hemsley", kicker="THE JEFFERSONS", title="Sherman Hemsley & Isabel Sanford", d=5.2),
    tag("and then came florence", kicker="FLORENCE JOHNSTON", title="Marla Gibbs", d=4.6),
    words([("a raised eyebrow", "a raised eyebrow"), ("a pause", "a pause"), ("a perfectly timed sentence", "a perfectly timed sentence", True)], a2="and suddenly the audience", name="w4", d=3.0),
    quote("but she had something no one", "to speak her mind", "She had something no one could take away: *her dignity, her wit, and the confidence to speak her mind.*", dim=.62),
    big("over the years her work earned", "5", "PRIMETIME EMMY NOMINATIONS", sub="Outstanding Supporting Actress in a Comedy Series, 1981-1985", a2="but what made florence", d=7.0),
    big("the series ran for eleven seasons", "11", "SEASONS", sub="1975-1985", d=6.0),
    # chapter 5
    stack([("jack a harry", "Jackée Harry\nas Sandra Clark"), ("regina king", "Regina King\nas Brenda"), ("hal williams", "Hal Williams\nas Lester Jenkins", True)], a2="together the characters", name="s5", shot="there was jack a harry"),
    quote("she advocated for a portrayal", "that choice mattered", "She advocated for a portrayal of a black family with two loving parents raising their daughter.", dim=.62),
    quote("and marla wasn't simply starring", "building her own opportunities", "She wasn't simply starring in the story.\n*She was helping determine how that story would be told.*", dim=.6, lines_at=["and marla wasn't", "she was helping"]),
    # chapter 6
    quote("at first we may simply want", "for ourselves and for others", "At first, we may simply want an opportunity, a chance, a place at the table.\nBut eventually we begin thinking about *what we can build for ourselves and for others.*", dim=.64, lines_at=["at first we may", "but eventually we begin"]),
    tag("she owned and operated", kicker="JAZZ SUPPER CLUB", title="Marla's Memory Lane", sub="Los Angeles", d=5.4),
    # chapter 7
    stack([("not only an actress", "not only\nan actress"), ("not only a comedian", "not only\na comedian"), ("not only a mother", "not only\na mother"), ("not only a business woman", "not only a\nbusinesswoman", True)], a2="she was a woman with multiple gifts", name="s7"),
    quote("she was a woman with multiple gifts", "express them", "She was a woman with multiple gifts, and she refused to believe *she had to choose just one way to express them.*", dim=.6),
    quote("marla's journey reminds us", "change", "We are allowed to be *more than one thing.*", dim=.6, only=(0, 6.0)),
    # chapter 8
    stack([("the huglies", "The Hughleys"), ("the fresh prince of bel air", "The Fresh Prince\nof Bel-Air"), ("blackish", "Black-ish"), ("this is us", "This Is Us", True)], a2="and her influence could be seen", name="s8"),
    quote("our lives do not have to follow", "time line", "Our lives do not have to follow somebody else's timeline.", dim=.6, only=(0, 6.5)),
    # chapter 9
    tag("in twenty twenty six", kicker="MEMOIR  ·  2026", title="It's Never Too Late", sub="Marla Gibbs", d=6.0),
    quote("the laughter was real", "so were the struggles", "The laughter was real. The talent was real.\n*But so were the struggles.*", dim=.6, lines_at=["the laughter was real", "but so were the struggles"]),
    big("at ninety five", "95", "AT NINETY-FIVE", sub="longevity, purpose, and reinvention", d=7.0),
    # chapter 11
    quote("because her journey asks us", "waiting for you", "What if the dream you've been carrying *is still waiting for you?*", dim=.62, only=(0, 8.0)),
    quote("what if the opportunity", "different season", "What if the opportunity you thought you missed *is simply arriving in a different season?*", dim=.62),
    quote("what if the woman", "woman you once were", "What if the woman you are becoming *has even more to offer than the woman you once were?*", dim=.62),
    # chapter 12
    quote("a woman who refused to let time decide", "never too late", "A woman who refused to let time decide what was possible.\nA woman who kept creating.\nA woman who kept becoming.\n*It's never too late.*", dim=.6, lines_at=["a woman who refused", "a woman who kept creating", "a woman who kept becoming", "and a woman whose story"]),
    tag("because every woman has a story", kicker="ICONIC: HER STORY", title="Marla Gibbs", sub="A legacy of laughter, courage, and reinvention", d=9.0),
]


# ============================================================================================================ REMOTION SCENES
# full-frame motion graphics / explainers (episode3/mograph).  a = phrase where the scene starts, b = phrase where it ends (or d seconds), cues = {name: phrase} -> seconds into the scene
def mog(id, comp, a=None, b=None, d=None, off=-0.1, boff=-0.1, cues=None, after_chap=None, **props): return dict(id=id, comp=comp, a=a, b=b, d=d, off=off, boff=boff, cues=cues or {}, after_chap=after_chap, props=props)
A_MOG = [
    mog("m_own", "OwnTimeline", a="marla gibbs didn't follow", b="her journey is filled", cues=dict(trad="traditional time line", own="she created her own", expiry="talent has no expiration", reinvent="reinvention can happen", chapters="the most beautiful chapters", written="already been written")),
]
B_MOG = [
    mog("m_chicago", "Chicago", a="born june fourteenth", b="her parents were", boff=-0.2, cues=dict(chicago="in chicago illinois", depression="the great depression", segregation="racial segregation", struggles="the everyday struggles")),
    mog("m_detroit", "Detroit", a="her education took her", b="she eventually graduated", cues=dict(chicago="schools in chicago", detroit="a period in detroit")),
    mog("m_jobs", "Jobs", a="she developed practical skills", b="but something inside her", cues=dict(clerical="clerical", admin="administrative", united="united airlines", stable="stable employment", family="provide for her family", decided="already been decided")),
    mog("m_la", "LosAngeles", a="when she relocated to los angeles", b="and slowly another version", cues=dict(la="los angeles", classes="acting classes", theater="local theater", stage="the excitement of stepping")),
    mog("m_beginner", "Beginner", a="there is a particular courage", b="marla took those chances", cues=dict(courage="there is a particular courage", young="no longer young", classroom="to walk into a classroom", audition="to audition", imagine="to imagine a different life", responsibilities="while still carrying")),
    mog("m_spinoff", "SpinOff", a="created as a spin off", b="it was a sitcom that brought", cues=dict(aitf="all in the family", george="george and louise jefferson", manhattan="manhattan apartment")),
    mog("m_jeffcast", "JeffCast", a="the cast included sherman hemsley", b="marla gibbs brought florence to life", cues=dict(sherman="sherman hemsley", isabel="isabel sandford", florence="then came florence johnston")),
    mog("m_twojobs", "TwoJobs", a="even after she began appearing", b="she understood the importance", cues=dict(tv="one moment she was on a television set", job="another moment she was back", calls="answering calls")),
    mog("m_emmys", "Emmys", a="over the years her work earned", b="but what made florence", cues=dict(five="five prime time emmy", nominations="award nominations")),
    mog("m_seasons", "Seasons", a="the series ran for eleven seasons", b="a character who would remain", cues=dict(eleven="eleven seasons", ending="ending in")),
    mog("m_227set", "Setting227", a="set in a washington", b="mary jenkins was outspoken", cues=dict(building="apartment building", lives="followed the lives", humor="humor love")),
    mog("m_cast227", "Cast227", a="there was jack a harry", b="together the characters", cues=dict(jackee="there was jack a harry", regina="there was regina king", hal="there was hal williams")),
    mog("m_build", "BuildQuote", after_chap="Building Her Own Opportunities", off=0.0, b="marla gibbs understood", cues=dict(first="at first we may simply want", chance="a chance", table="a place at the table", but_="but eventually we begin", build="what we can build", others="for ourselves and for others")),
    mog("m_lane", "MemoryLane", a="she owned and operated", b="these were not simply business ventures", cues=dict(lane="marla's memory lane", jazz="a jazz supper club", live="live music", theater="she also invested in theater", spaces="performing arts spaces")),
    mog("m_theme", "Theme227", a="she sang and helped write", b="and perhaps that tells us", cues=dict(sang="she sang", theme="theme song for", recording="recording projects", jazz="the jazz traditions")),
    mog("m_notonly", "NotOnly", a="she was never only one thing", b="how many women have spent", boff=-0.2, cues=dict(one="never only one thing", actress="not only an actress", comedian="not only a comedian", mother="not only a mother", business="not only a business woman", gifts="a woman with multiple gifts", choose="choose just one way")),
    mog("m_shows", "Shows", a="she appeared in productions such as", b="and her influence could be seen", cues=dict(hughleys="the huglies", fresh="the fresh prince", blackish="blackish", thisisus="this is us")),
    mog("m_ruler", "AgeRuler", a="marla didn't become a household name", b="we do not all arrive", cues=dict(teen="as a teenager", forties="in her forties", decades="decades later", reminder="extraordinary reminder", timeline="somebody else's time line")),
    mog("m_95", "NinetyFive", a="at ninety five", d=7.0, cues=dict(n95="at ninety five", longevity="longevity purpose")),
    mog("m_recap", "Recap", a="the little girl from chicago", b="her story reminds us", cues=dict(girl="the little girl from chicago", mother="the mother determined", employee="the employee who held", actress="the actress who discovered", star="the woman who became a star", creative="the creative force")),
    mog("m_hope", "HopeIntro", a="at hope we celebrate women", b="marla gibbs's story is especially meaningful", cues=dict(season="a single season", grow="allowed to grow", change="allowed to change", again="begin again", dream="dream new dreams")),
    mog("m_what1", "WhatIf", a="what if the dream", b="what if the opportunity", idx=1, cues=dict(dream="what if the dream", waiting="still waiting for you")),
    mog("m_what2", "WhatIf", a="what if the opportunity", b="what if the woman", idx=2, cues=dict(opportunity="what if the opportunity", season="different season")),
    mog("m_what3", "WhatIf", a="what if the woman", b="marla gibbs reminds us that age", idx=3, cues=dict(woman="what if the woman", more="even more to offer", once="you once were")),
    mog("m_close", "Closing", a="because every woman has a story", b="credits", cues=dict(story="every woman has a story", legacy="some stories become a legacy")),
]
