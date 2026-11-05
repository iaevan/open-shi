"""Timeline planner for ICONIC: HER STORY · Episode One · CeCe Winans.

Reads: narration timings (qa.json from qa_narration.py), the sample-footage scene list.
Writes: timeline.json (shots, overlays, audio events) used by render.py / mix.py / make_srt.py,
        storyboard.md (human-readable shot list).

Shot DSL (see SHOTS below):
  C(scene, ...)   a clip cut from the sample footage (scene index from scenes.json)
  I(name, ...)    a still from the supplied images folder
  S(name, ...)    a still cut from the sample frames (album covers, Mom & Pop ...)
Each shot starts either where the previous ends or at a spoken phrase ("at"), so cuts land on words.
"""
import json, os, re, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from script_data import BEATS, text as written, tts as spoken

QA = json.load(open(f"{WORK}/narr/qa.json"))
SCENES = json.load(open(f"{WORK}/work/scenes.json"))
SAMPLE_WORDS = json.load(open(f"{WORK}/work/tr/sample_video.json"))
BEAT = {b[0]: b for b in BEATS}

# ---------------------------------------------------------------- helpers
def norm(s): return re.findall(r"[a-z0-9']+", s.lower().replace("-", " ").replace("’", "'"))

def anchor(bid, phrase):
    """seconds into beat `bid` where `phrase` first starts (ASR word timings)."""
    ws = QA[bid]["words"]; toks = [norm(w["text"]) for w in ws]
    flat = [(i, t) for i, tl in enumerate(toks) for t in tl]
    p = norm(phrase)
    for k in range(len(flat) - len(p) + 1):
        if all(flat[k + j][1] == p[j] for j in range(len(p))):
            return ws[flat[k][0]]["start"]
    print(f"  !! anchor '{phrase}' not found in {bid}; using proportional fallback", file=sys.stderr)
    return None

def C(scene, **o): return dict(kind="clip", ref=scene, **o)
def I(name, **o): return dict(kind="img", ref=name, **o)
def S(name, **o): return dict(kind="still", ref=name, **o)
def tag(kicker=None, title=None, sub=None, at=None, dur=4.2): return dict(kind="tag", kicker=kicker, title=title, sub=sub, at=at, dur=dur)

# ---------------------------------------------------------------- the visual plan
# per beat: list of shots. `at` = phrase that starts the shot; `tags` = lower-third style labels.
SHOTS = {
 # ---- cold open
 "b01": [C(3, speed=0.55, zoom="in"), C(30, at="a church pew", zoom="in"), C(5, at="a long drive home"),
         C(7, at="a season", speed=0.7), C(57, at="steady to hold", zoom="in")],
 "b02": [C(22, zoom="in", tags=[tag("GOSPEL ARTIST · 18 GRAMMY AWARDS", "CeCe Winans", at="cece winans", dur=3.4)])],
 "b03": [C(10, zoom="in", tags=[tag("NPR TINY DESK", "June 13, 2025", at="in june", dur=4.5)]),
         C(11, at="no arena"), C(127, at="just")],
 "b04": [C(64, zoom="out")],
 "b05": [C(96, zoom="in"), C(20, at="it is the story"), I("f51d30aa.jpg", at="this is cece", mode="fill", zoom="in")],
 # ---- chapter one
 "b06": [I("IMG_3810.JPG", zoom="in", tags=[tag("DETROIT, MICHIGAN", None, at="there was detroit", dur=4.0)])],
 "b07": [I("IMG_3811.JPG", mode="fit", zoom="in", tags=[tag("BORN OCTOBER 8, 1964", "Priscilla Marie Winans", at="her name", dur=4.8)]),
         S("mompop", at="known to a generation", zoom="in", tags=[tag("DAVID & DELORES WINANS", "“Pop” and “Mom” Winans", at="known to a generation", dur=4.2)])],
 "b08": [C(135), C(137, at="church was where"), C(107, at="singing was how")],
 "b09": [I("IMG_3796.JPG", zoom="in"), C(55, at="a little girl")],
 "b10": [S("brothers_bw", zoom="in"), I("IMG_3806.JPG", at="and her brother", zoom="in"),
         S("bebece_modern", at="in that house", mode="fill", zoom="in"), S("family_award_full", at="it was something", zoom="in")],
 "b11": [I("IMG_3810.JPG", zoom="out"), C(99, at="the stages got bigger"), C(36, at="the audiences got bigger"),
         C(134, at="but the foundation")],
 # ---- chapter two
 "b12": [C(43, tags=[tag("THE PTL CLUB · CHARLOTTE, NORTH CAROLINA", "1981", at="in", dur=4.8)]), C(41, at="to sing on")],
 "b13": [C(45), C(47, at="the response was"), I("IMG_3797.JPG", at="two voices")],
 "b14": [I("IMG_3805.JPG", zoom="in", tags=[tag("1984", "Lord Lift Us Up", at="came their first", dur=3.6)]),
         I("IMG_3812.JPG", at="then", mode="fill", zoom="in", tags=[tag("1987", "BeBe & CeCe Winans · “I.O.U. Me”", at="then", dur=4.2)]),
         C(44, at="heaven followed", tags=[tag("1988", "Heaven", at="heaven followed", dur=3.0)]),
         C(29, at="different lifestyles", tags=[tag("1991 · GRAMMY WINNER", "Different Lifestyles", at="different lifestyles", dur=4.6)])],
 "b15": [C(33), C(34, at="they were among"), C(40, at="and r and b")],
 "b16": [I("IMG_3797.JPG", zoom="out", tags=[tag("1995", "A new chapter", at="in", dur=3.6)]), I("IMG_3804.JPG", at="and cece stepped", mode="fill", zoom="in")],
 "b17": [S("aihp", zoom="in", tags=[tag("1995 · GRAMMY WINNER", "Alone in His Presence", at="her solo debut", dur=4.8)]),
         C(50, at="after years"), C(56, at="it won a grammy")],
 "b18": [I("IMG_3798.JPG", zoom="in", tags=[tag("WITH WHITNEY HOUSTON", "“Count On Me”", at="soon after", dur=4.8)])],
 "b19": [S("alabaster", zoom="in", tags=[tag("1999 · PURESPRINGS GOSPEL", "Alabaster Box", at="in", dur=4.4)])],
 "b20": [C(61), C(60, at="she stayed grounded"), C(65, at="sometimes becoming is simply")],
 # ---- chapter three
 "b21": [C(100, zoom="in")],
 "b22": [I("IMG_3803.JPG", mode="fit", zoom="in", tags=[tag("1984", "Married Alvin Love II", at="she married", dur=4.0)]),
         C(70, at="together they raised"), C(73, at="and in recent years")],
 "b23": [C(85), I("IMG_3807.webp", at="she and alvin", mode="fill", zoom="in",
                  tags=[tag("2012", "Founding pastors · Nashville Life Church", at="she and alvin", dur=4.6)]),
         C(81, at="cece has spoken"), C(76, at="to pour herself"), C(82, at="today their son")],
 "b24": [C(117), C(86, at="but sometimes what's next")],
 "b25": [C(69), C(94, at="but there are seasons"), C(87, at="sometimes becoming means")],
 # ---- chapter four
 "b26": [I("IMG_3801.JPG", mode="fill", zoom="in", bignum=dict(at="turned forty", big="40", small="CeCe turned forty in 2004", dur=4.6)),
         C(129, at="what came next")],
 "b27": [C(112, tags=[tag("2009", "Still · Two Grammys", at="in", dur=4.4)]),
         C(133, at="she sat beside", tags=[tag("2012–2014", "Sunday Best · Judge", at="she sat beside", dur=4.2)]),
         C(139, at="helping a new")],
 "b28": [C(89, tags=[tag("2017", "Let Them Fall in Love · Two Grammys", at="let them fall", dur=4.4)]),
         S("believe", at="and in", zoom="in", tags=[tag("2021", "Believe for It · Three Grammys", at="and in", dur=4.4)]),
         dict(kind="montage", at="keep hoping", refs=[121, 122, 123, 124, 125, 126])],
 "b29": [C(146, tags=[tag("LIVE RECORDING", "Goodness of God", at="her live recording", dur=4.4)]), C(148, at="this was not nostalgia")],
 "b30": [C(136, tags=[tag("2024", "More Than This · No. 1, Top Gospel Albums", at="in", dur=4.8)]),
         C(131, at="it went to number"), C(101, at="and at the grammys"), C(102, at="along with"), C(143, at="that's my king")],
 "b31": [C(19), C(108, at="for come jesus come"),
         C(96, at="more grammys", zoom="in", bignum=dict(at="more grammys", big="18", small="GRAMMY AWARDS", sub="More than any other woman in gospel music history", dur=5.2))],
 "b32": [C(107), C(99, at="perhaps"), S("ama", at="cece has lived", zoom="in"), C(152, at="through all of it")],
 "b33": [I("IMG_3796.JPG", at="a daughter", zoom="in"), I("IMG_3797.JPG", at="a sister"), I("IMG_3804.JPG", at="a solo artist", mode="fill"),
         I("IMG_3803.JPG", at="a wife", mode="fit"), C(73, at="a grandmother"), C(82, at="a pastor"), C(117, at="a mentor"),
         C(11, at="and a woman still"), C(127, at="the world may know"), I("f51d30aa.jpg", at="we wanted to meet", mode="fill", zoom="in")],
 # ---- HOPE connection
 "b35": [I("bc78ffd0.jpg", mode="cover_archive", zoom="in", tags=[tag("HOPE · 2006", None, at="in", dur=4.0)],
           quotes=[dict(at="faith love and virtue", text="faith, love, and virtue for the modern Christian woman", dur=4.6),
                   dict(at="signs of hope", text="Signs of Hope", dur=2.2, big=True)])],
 "b36": [dict(kind="reveal")],
 "b37": [I("IMG_3427.JPG", mode="cover_archive", zoom="in"), I("IMG_3800.JPG", at="the legendary voice", mode="fit", zoom="in", cx=0.30,
           tags=[tag("FALL 2026 · 20TH ANNIVERSARY ISSUE", "HOPE", at="the legendary voice", dur=5.0)])],
 # ---- closing
 "b38": [C(148), C(36, at="we often talk"), C(57, at="cece's life", zoom="in"), C(146, at="legacy is something")],
 "b39": [I("IMG_3796.JPG", zoom="in"), I("IMG_3810.JPG", at="could not have known"), C(96, at="every stage"), C(86, at="every recording"),
         C(126, at="every person"), C(127, at="but all these years"), I("IMG_3800.JPG", at="still becoming", mode="fit", zoom="in")],
 "b40": [I("IMG_3801.JPG", mode="fill", zoom="in", quote_big="A woman’s age doesn’t make her story less relevant.\nIt makes her story richer.")],
}

# silence after each beat (picture continues through it)
GAP = {"b01": .7, "b02": .6, "b04": .6, "b05": .9, "b09": .35, "b11": 1.0, "b19": .35, "b20": 1.0, "b22": .35,
       "b25": 1.0, "b31": .35, "b33": 1.1, "b34": .9, "b37": .8, "b38": .6, "b39": .8, "b40": .7, "b41": .9}
DEFAULT_GAP = 0.5

# ---- interview soundbites cut from the sample (sample-timeline seconds) --------------------------
SOUNDBITES = {
  "sb1": dict(src=(82.75, 88.9), scene=25, after="b09",
              text="My mom is still with me, and I’m so grateful for them. I’m so grateful for the way they raised us in the church."),
  "sb2": dict(src=(297.35, 313.4), scene=59, after="b19",
              text="You know, when you experience the presence of God, you can receive whatever you need. If you need hope tonight, just embrace His presence, embrace His love."),
  "sb3": dict(src=(399.4, 413.25), scene=71, after="b22",
              text="I think it’s an automatic thing that kind of happens, you know, when you understand that your first call is to be a mom and to be a wife, and everything else is after that, you know. And so that’s what they knew me. It was just mom."),
  "sb4": dict(src=(372.0, 384.0), scene=66, after="b31",
              text="No one can deny the goodness of God. You know, even non-believers have to say, you know what? There’s no way I would still be here if it wasn’t for Him."),
}
CARD_AFTER = {"b05": "title", "b11": "c2", "b20": "c3", "b25": "c4", "b33": "hope"}   # card inserted after these beats
CARD_BEFORE = {"b06": "c1"}
CARDS = {
  "title": dict(dur=6.5), "c1": dict(dur=4.6, k="CHAPTER ONE", t="Before the World Knew Her", bg="IMG_3810.JPG"),
  "c2": dict(dur=4.6, k="CHAPTER TWO", t="Finding Her Voice", bg="IMG_3812.JPG"),
  "c3": dict(dur=4.6, k="CHAPTER THREE", t="The Woman Behind the Music", bg="IMG_3807.webp"),
  "c4": dict(dur=4.6, k="CHAPTER FOUR", t="Life After Forty", bg="IMG_3801.JPG"),
  "hope": dict(dur=0.8 + QA["b34"]["dur"] + 0.9, k="THE HOPE CONNECTION", t="2006  —  2026", bg="IMG_3427.JPG"),
  "endtitle": dict(dur=7.0), "credits": dict(dur=7.5),
}

def build():
    t = 1.6                                   # lead-in (music + fade from black)
    segs, shots, overlays, sbs, cards = [], [], [], [], []
    def add_card(key):
        nonlocal t
        c = CARDS[key]; cards.append(dict(key=key, t0=t, t1=t + c["dur"], **{k: v for k, v in c.items() if k != "dur"}))
        shots.append(dict(kind="card", ref=key, t0=t, t1=t + c["dur"], cut=False)); t += c["dur"]
    for bid, ch, _ in BEATS:
        if bid in CARD_BEFORE: add_card(CARD_BEFORE[bid])
        d = QA[bid]["dur"]; g = GAP.get(bid, DEFAULT_GAP)
        if bid == "b34":                       # spoken over the HOPE card
            card = cards[-1]; segs.append(dict(id=bid, t0=card["t0"] + 0.8, dur=d)); continue
        seg0 = t; segs.append(dict(id=bid, t0=t, dur=d))
        # --- resolve shot start times
        plan = SHOTS.get(bid)
        if plan is None: plan = []
        end = t + d + g
        starts = []
        for k, sh in enumerate(plan):
            if k == 0: starts.append(seg0); continue
            a = anchor(bid, sh["at"]) if sh.get("at") else None
            if a is None: a = d * k / len(plan)
            starts.append(seg0 + a)
        for k, sh in enumerate(plan):
            s0 = starts[k]; s1 = starts[k + 1] if k + 1 < len(plan) else end
            if sh["kind"] == "reveal" or True:
                shots.append(dict(sh, t0=s0, t1=s1, beat=bid))
            # overlays attached to this shot
            for tg in sh.get("tags", []):
                a = anchor(bid, tg["at"]) if tg.get("at") else None
                ta = seg0 + a if a is not None else s0
                overlays.append(dict(kind="tag", t0=ta, t1=min(ta + tg["dur"], s1 + 0.2), kicker=tg["kicker"], title=tg["title"], sub=tg.get("sub")))
            bn = sh.get("bignum")
            if bn:
                a = anchor(bid, bn["at"]); ta = seg0 + (a if a is not None else 0)
                overlays.append(dict(kind="bignum", t0=ta, t1=ta + bn["dur"], big=bn["big"], small=bn["small"], sub=bn.get("sub")))
            for q in sh.get("quotes", []):
                a = anchor(bid, q["at"]); ta = seg0 + (a if a is not None else 0)
                overlays.append(dict(kind="quote", t0=ta, t1=ta + q["dur"], text=q["text"], big=q.get("big", False)))
            if sh.get("quote_big"):
                overlays.append(dict(kind="quote_big", t0=s0 + 0.4, t1=end - 0.1, text=sh["quote_big"]))
        for sh_ in shots:
            if sh_.get("kind") == "reveal" and sh_.get("beat") == bid and "cues" not in sh_:
                sh_["cues"] = dict(slide=seg0 + anchor(bid, "and the woman"), text=seg0 + anchor(bid, "two journeys"),
                                   labels=seg0 + anchor(bid, "and the woman") + 1.6)
        if bid == "b37":                       # the 2026 cover line, set large beside the cover
            ws3 = [anchor(bid, k) for k in ("faith", "wellness", "legacy", "the legendary voice")]
            overlays.append(dict(kind="words_stack", t0=seg0 + ws3[0] - 0.1, t1=seg0 + anchor(bid, "the legendary voice") + 0.3,
                                 words=[dict(text=w_, t=seg0 + a_) for w_, a_ in zip(("FAITH.", "WELLNESS.", "LEGACY."), ws3[:3])],
                                 sub=None))
            overlays.append(dict(kind="coverline", t0=seg0 + ws3[3] - 0.1, t1=t + d + g - 0.05 if False else seg0 + d + g, text="The legendary voice on faith, family, wellness & the beauty of becoming."))
        if bid == "b11":                       # FAITH · FAMILY · CHURCH · SERVICE
            words = []
            for wd in ["faith", "family", "church", "service"]:
                a = anchor(bid, wd + "." if False else wd)
                # use the LAST occurrence region: the closing list sits at the end of the beat
            ws = QA[bid]["words"]; idx = [i for i, w in enumerate(ws) if norm(w["text"]) and norm(w["text"])[0] in ("faith", "family", "church", "service")]
            last = idx[-4:]
            overlays.append(dict(kind="words", t0=seg0 + ws[last[0]]["start"] - 0.1, t1=end - 0.05,
                                 words=[dict(text=ws[i]["text"].strip(".,").upper(), t=seg0 + ws[i]["start"]) for i in last]))
        if bid == "b41":                       # HER LIFE / HER IMPACT / HER STORY triplet card
            ws = QA[bid]["words"]
            lines = []
            for key in ("life", "impact", "story"):
                i = next(i for i, w in enumerate(ws) if norm(w["text"]) and norm(w["text"])[0] == key)
                lines.append(dict(text="HER " + key.upper() + ".", t=seg0 + ws[i - 1]["start"]))
            shots.append(dict(kind="card", ref="triplet", t0=seg0, t1=end, cut=False, lines=lines, beat=bid))
        t = end
        # --- soundbite after this beat
        for sk, sb in SOUNDBITES.items():
            if sb["after"] == bid:
                dur = sb["src"][1] - sb["src"][0]
                sbs.append(dict(id=sk, t0=t, dur=dur, src=sb["src"], text=sb["text"], scene=sb["scene"]))
                shots.append(dict(kind="clip", ref=sb["scene"], t0=t, t1=t + dur, beat=sk, sb=dict(src=sb["src"]), cut=True, native_audio=True))
                # caption chunks from the sample's own word timings
                ws = [w for w in SAMPLE_WORDS if sb["src"][0] - 0.2 <= w["start"] <= sb["src"][1]]
                chunks, cur, c0 = [], [], None
                for w in ws:
                    if c0 is None: c0 = w["start"]
                    cur.append(w["text"]); n = len(" ".join(cur))
                    if (w["text"].endswith((".", "?", "!")) and len(cur) > 3) or (w["text"].endswith(",") and n > 48) or n > 100:
                        chunks.append((c0, w["end"], " ".join(cur))); cur, c0 = [], None
                if cur: chunks.append((c0, sb["src"][1], " ".join(cur)))
                texts, prev = [], "."
                for a, b, x in chunks:
                    x = fix_quote(x)
                    if prev.endswith((".", "?", "!")) and x: x = x[0].upper() + x[1:]
                    texts.append(x); prev = x
                overlays.append(dict(kind="sbquote", t0=t, t1=t + dur,
                                     chunks=[dict(t0=t + max(0, a - sb["src"][0]), t1=t + min(dur, b - sb["src"][0] + 0.15), text=tx)
                                             for (a, b, _), tx in zip(chunks, texts)]))
                t += dur + 0.5
        if bid in CARD_AFTER: add_card(CARD_AFTER[bid])
    # closing titles
    add_card("endtitle"); add_card("credits"); end_t = t + 1.6
    return dict(fps=FPS, duration=end_t, segments=segs, shots=shots, overlays=overlays, soundbites=sbs, cards=cards)

def fix_quote(s):
    s = re.sub(r"\bhis\b(?= (presence|love))", "His", s)
    s = s.replace("for him.", "for Him.").replace("it wasn't for him", "it wasn’t for Him").replace("Winnins", "Winans")
    s = s.replace("I'm", "I’m").replace("it's", "it’s").replace("that's", "that’s").replace("There's", "There’s").replace("wasn't", "wasn’t")
    return s

def storyboard(tl):
    out = ["# Storyboard (generated by plan.py)\n", f"Runtime **{tl['duration']/60:.2f} min** ({tl['duration']:.0f} s)\n",
           "| time | shot | source | note |", "|---|---|---|---|"]
    for s in sorted(tl["shots"], key=lambda s: s["t0"]):
        m, sec = divmod(s["t0"], 60)
        out.append(f"| {int(m)}:{sec:04.1f} | {s['t1']-s['t0']:.1f}s | {s['kind']} `{s['ref'] if 'ref' in s else s.get('refs')}` | {s.get('beat','')} |")
    return "\n".join(out)

if __name__ == "__main__":
    tl = build()
    json.dump(tl, open(f"{WORK}/timeline.json", "w"), indent=1)
    open(f"{REPO}/script/storyboard.md", "w").write(storyboard(tl))
    print(f"timeline: {tl['duration']:.1f}s = {tl['duration']/60:.2f} min; {len(tl['shots'])} shots, {len(tl['overlays'])} overlays, {len(tl['soundbites'])} soundbites")
    for c in tl["cards"]: print(f"  card {c['key']:8s} {c['t0']:7.1f} - {c['t1']:7.1f}")
