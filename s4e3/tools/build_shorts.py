#!/usr/bin/env python3
"""Generate the S4E3 Shorts as HyperFrames projects (s4e3/short1 .. short6).

    python3 -I tools/prepare_shorts.py      # cut main.mp4 / pip.mp4 per Short (needs ffmpeg + the stitched episode)
    python3 -I tools/build_shorts.py        # write index.html, compositions/, music + sound effects
    python3 -I tools/build_shorts.py 2 4    # only some Shorts
    python3 -I tools/build_shorts.py --dump # print each Short's caption words on its own clock (for authoring)

shorts_defs.py says which stretches of the episode each Short uses. `AUTHOR[n]` places that Short's callouts, stickers
and confetti against word times and returns the hero caption phrases; the camera punches come back with them.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from recap_lib import (BLUE, CREAM, GOLD, MAGENTA, ORANGE, PEACH, PLUM, ROSE, SLATE, AQUA, Beats, Sfx,  # noqa: E402,F401
                       build_groups, find, t_of, write_backdrop, write_beats, write_captions)
from sentences import load_all  # noqa: E402
from shorts_defs import FIXES, SHORTS, snapped  # noqa: E402
from shorts_lib import END_S, write_endcard, write_hook, write_index  # noqa: E402

AUTHOR = {}


def author(n):
    def deco(fn):
        AUTHOR[n] = fn
        return fn
    return deco


FILLERS = {"um", "uh", "er", "hmm"}


def local_words(allw, ranges, fixes, drop=()):
    """Transcript words inside the ranges, on the Short's own clock (ranges joined end to end)."""
    out, off = [], 0.0
    for si, (a, b, _) in enumerate(ranges):
        first = True
        for w in allw:
            if w["start"] >= a - 0.001 and w["start"] < b - 0.1:
                if any(lo <= w["start"] < hi for lo, hi in drop):
                    continue
                text = w["text"]
                base = text.rstrip(".,?!")
                if base.lower() in FILLERS:
                    continue
                if base in fixes:
                    text = fixes[base] + text[len(base):]
                if first and text[0].islower():  # a range that starts mid-sentence still starts a caption line
                    text = text[0].upper() + text[1:]
                first = False
                out.append({"text": text, "start": round(w["start"] - a + off, 3),
                            "end": round(min(w["end"], b) - a + off, 3), "seg": si})
        off += b - a
    return out


def subs(words, pairs):
    """Multi-word mishearings -> one corrected token: [("phrase as heard", "replacement"), ...]."""
    for phrase, repl in pairs:
        i, j = find(words, phrase)
        words[i] = {**words[i], "text": repl, "end": words[j]["end"]}
        del words[i + 1:j + 1]
    return words


def prepare(n):
    cfg = dict(SHORTS[n])
    ranges = snapped()[n]
    cfg["ranges"] = ranges
    cfg["dur"] = round(sum(b - a for a, b, _ in ranges), 3)
    cuts, t = [], 0.0
    for a, b, _ in ranges[:-1]:
        t += b - a
        cuts.append(round(t, 3))
    cfg["cuts"] = cuts
    words = local_words(load_all(), ranges, {**FIXES, **cfg.get("fixes", {})}, cfg.get("drop", []))
    words = subs(words, cfg.get("subs", []))
    return cfg, words


def dump(n):
    cfg, words = prepare(n)
    print(f"=== short{n} {cfg['slug']}  dur {cfg['dur']}  cuts {cfg['cuts']}")
    cur = []
    for w in words:
        cur.append(w)
        if w["text"][-1] in ".?!" or w["text"] == words[-1]["text"] and w is words[-1]:
            print(f"{cur[0]['start']:6.2f}-{cur[-1]['end']:6.2f}  " + " ".join(f"{x['text']}" for x in cur))
            cur = []
    if cur:
        print(f"{cur[0]['start']:6.2f}-{cur[-1]['end']:6.2f}  " + " ".join(x["text"] for x in cur))


# ============================================================================================
# the Shorts (callouts are authored below, once the captions are proofread)
# ============================================================================================


def punch(cfg, t, dur=2.2, scale=1.1):
    """A camera push-in from just before t, kept inside the range it starts in (a cut resets the frame)."""
    nxt = min([c for c in cfg["cuts"] if c > t] + [cfg["dur"]])
    t_in = t - 0.05
    return (round(t_in, 3), round(min(t_in + dur, nxt - 0.05), 3), scale)


# ---------------------------------------------------------------------------------------------
# 1. "She sat in Wolf Blitzer's seat" (Shawn's White House intern story)
# ---------------------------------------------------------------------------------------------
@author(1)
def author1(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    P, C, I = PLUM, cfg["color"], cfg["ink"]
    b.sticker(0.3, 4.4, "🏛️", "White House intern at a <em>press conference</em>", P, w=940, size=33)
    t_an = T("anonymity", 9.3)
    b.sticker(t_an - 0.5, t_an + 3.1, "🙈", "<em>Anonymity</em> is out the window", P, w=900, size=34, rot=1.5)
    t_ny = T("Yorker", 17.0)
    b.sticker(t_ny - 1.0, t_ny + 3.0, "🗽", "New Yorker. <em>Bronx girl.</em>", P, w=860, size=36)
    t_nm = T("name", 21.0)
    b.sticker(t_nm - 0.6, t_nm + 4.0, "💺", "“Is your <em>name</em> on this seat?”", P, w=900, size=36, rot=1.5)
    t_wb = T("Wolf", 31.0)
    b.sticker(t_wb - 0.2, t_wb + 4.6, "📺", "Wolf Blitzer · <em>CNN</em>", P, w=780, size=40)
    b.confetti(T("Blitzer.", 33.0) + 0.1, 540, 1040, n=34, spread=380, seed=3, dur=1.5, gain=0.2)
    t_cv = T("carve", 38.0)
    b.sticker(t_cv - 1.9, t_cv + 2.6, "🪑", "White House correspondents get their <em>name carved</em> in the seat", P, w=960, size=32, rot=1.5)
    t_rl = T("rolled", 45.0)
    b.sticker(t_rl - 0.4, t_rl + 3.8, "🙄", "Rolled her eyes and <em>walked away</em>", P, w=900, size=34)
    t_bc, t_an2 = T("broadcaster.", 58.0), T("anchor.", 59.0)
    b.chips(T("want", 56.0) - 0.4, T("going", 60.5) - 0.1, "Her dream, out loud:", [(t_bc, "Broadcaster"), (t_an2, "Anchor")], C, I)
    b.confetti(T("make", 61.0) - 0.1, 540, 1040, n=40, spread=420, seed=4, dur=1.6, gain=0.22)
    heroes = [find(words, "It was Wolf Blitzer.", 32.0), find(words, "You're going to make it.", 60.0)]
    return heroes, [punch(cfg, T("Wolf", 31.0)), punch(cfg, T("going", 60.0), 2.4)]


# ---------------------------------------------------------------------------------------------
# 2. "Tired of figuring it out alone?" (Andrea's question to Shawn, and Shawn's answer)
# ---------------------------------------------------------------------------------------------
@author(2)
def author2(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    P, C, I = PLUM, cfg["color"], cfg["ink"]
    t1, t2, t3 = T("talented.", 0.5), T("capable.", 2.3), T("dreams.", 3.9)
    b.chips(t1 - 0.3, 5.55, "She is…", [(t1, "Talented"), (t2, "Capable"), (t3, "Full of dreams")], C, I)
    b.sticker(5.75, 10.1, "🧩", "Figuring it all out <em>by herself</em>", P, w=900, size=36)
    t_m, t_o, t_l = T("mistakes.", 11.0), T("overlooked,", 14.0), T("late", 17.5)
    b.chips(t_m - 0.7, 20.9, "She’s tired of…", [(t_m, "Making mistakes"), (t_o, "Feeling overlooked"), (t_l, "Wondering: is it too late?")], C, I)
    t_c, t_w, t_u = T("cry,", 31.0), T("wipe", 37.5), T("up.", 39.5)
    b.chips(t_c - 1.1, 40.3, "Shawn’s first steps:", [(t_c, "1 · Cry. Let it out."), (t_w, "2 · Wipe your tears"), (t_u, "3 · Get back up")], C, I)
    b.sticker(40.7, 45.0, "🪞", "Look in the mirror. <em>Say it out loud.</em>", P, w=920, size=34, rot=1.5)
    t_a, t_b, t_d = T("love", 45.0), T("worthy.", 46.0), T("better", 48.5)
    b.chips(t_a - 0.5, 50.9, "Every single day:", [(t_a, "I love myself"), (t_b, "I am worthy"), (t_d, "I deserve better")], C, I)
    t_dd = T("differently.", 58.0)
    b.quote(t_dd - 4.5, cfg["dur"] - 0.1, "There’s another opportunity to <em>do it differently.</em>", "Shawn Cunningham", C, I, size=46)
    b.confetti(t_dd - 0.3, 540, 1040, n=40, spread=420, seed=6, dur=1.6, gain=0.22)
    heroes = [find(words, "What would you say to that woman?", 20.0), find(words, "don't stay stuck.", 52.0)]
    return heroes, [punch(cfg, T("What", 19.0), 2.2), punch(cfg, T("stay", 51.5), 1.8)]


# ---------------------------------------------------------------------------------------------
# 3. "Stop comparing your life to their feed" (Shawn on social media and self-worth)
# ---------------------------------------------------------------------------------------------
@author(3)
def author3(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    P, C, I = PLUM, cfg["color"], cfg["ink"]
    b.sticker(0.6, 5.4, "📱", "Don’t look to social media to <em>find yourself</em>", P, w=940, size=34)
    t_p = T("portion", 9.0)
    b.sticker(t_p - 2.8, t_p + 1.6, "🔎", "You’re seeing just a <em>portion</em> of someone’s life", P, w=960, size=33, rot=1.5)
    t_g = T("grace", 17.0)
    b.sticker(t_g - 1.6, t_g + 3.0, "🤍", "Give yourself some <em>grace</em>", P, w=840, size=38)
    t_cp = T("compare", 24.0)
    b.sticker(t_cp - 0.6, t_cp + 4.0, "🚫", "Don’t compare your life to <em>a feed</em>", P, w=900, size=36, rot=1.5)
    t_pt = T("pat", 29.0)
    b.sticker(t_pt - 0.6, t_pt + 5.0, "👏🏾", "Pat yourself on the back: <em>you’re here</em>", P, w=940, size=34)
    t_f, t_s, t_e, t_l = T("fabulous.", 41.0), T("substance.", 42.5), T("economically.", 45.0), T("than.", 47.5)
    b.chips(t_f - 0.5, 49.9, "The lie:", [(t_f, "“Not fabulous”"), (t_s, "“Nothing of substance”"), (t_e, "“Poor in many areas”"), (t_l, "“Less than”")], C, I)
    t_w = T("worth,", 52.5)
    b.quote(t_w + 2.2, cfg["dur"] - 0.1, "You are amazing and worthy to be here: <em>already divinely made.</em>", "Shawn Cunningham", C, I, size=44)
    b.confetti(T("made.", 58.5) - 0.9, 540, 1040, n=42, spread=420, seed=7, dur=1.6, gain=0.22)
    heroes = [find(words, "No one's living every fabulous life all the time.", 12.0),
              find(words, "No, no, no, no, no.", 48.5), find(words, "You have worth, you have value.", 52.5)]
    return heroes, [punch(cfg, T("No", 12.0)), punch(cfg, T("You", 52.0), 2.4)]


# ---------------------------------------------------------------------------------------------
# 4. "Want a mentor? Drive the bus." (Andrea's mentor story)
# ---------------------------------------------------------------------------------------------
@author(4)
def author4(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    P, C, I = PLUM, cfg["color"], cfg["ink"]
    b.sticker(0.4, 5.6, "💼", "Moved from New York City, joined <em>JP Morgan Chase</em>", P, w=980, size=32)
    b.sticker(8.8, 13.6, "🎤", "A roundtable. A speaker who <em>stood out.</em>", P, w=940, size=34, rot=1.5)
    t_t, t_d, t_h = T("tall,", 15.0), T("dark,", 16.0), T("handsome.", 17.0)
    b.chips(t_t - 0.5, 19.2, "First impression:", [(t_t, "Tall"), (t_d, "Dark"), (t_h, "Handsome")], C, I)
    t_f = T("five", 24.0)
    b.sticker(t_f - 2.6, t_f + 3.8, "💍", "Her fiancé waited: “give me <em>five minutes</em>”", P, w=960, size=33)
    t_k = T("Kente", 42.0)
    b.sticker(t_k - 4.4, t_k + 1.2, "💳", "His business card case? <em>Kente cloth.</em>", P, w=940, size=34, rot=1.5)
    t_m = T("mentor", 44.5)
    b.sticker(t_m - 0.8, t_m + 5.2, "🙋🏾‍♀️", "“Would you <em>mentor me?</em>” “Let’s talk.”", P, w=940, size=34)
    t_bus = T("bus.", 59.0)
    b.quote(t_bus - 6.3, t_bus + 0.4, "I can mentor you, but you’ve got to <em>drive the bus.</em>", "A mentor to Andrea", C, I, size=48)
    t_g = T("godfather?", 62.5)
    b.sticker(t_g - 3.0, t_g + 1.2, "🎀", "Now her daughter’s <em>godfather</em>", P, w=860, size=38)
    b.confetti(t_g, 540, 1040, n=34, spread=380, seed=8, dur=1.5, gain=0.2)
    t_bl = T("believed", 67.0)
    b.quote(t_bl - 0.6, cfg["dur"] - 0.1, "He believed in me <em>before I believed in myself.</em>", "Andrea Harrison", C, I, size=46)
    heroes = [find(words, "drive the bus.", 59.0), find(words, "I need to know him.", 21.0)]
    return heroes, [punch(cfg, T("drive", 58.0), 2.4), punch(cfg, T("need", 21.0), 1.8)]


# ---------------------------------------------------------------------------------------------
# 5. "Can success keep you from growing?" (staying teachable: the 20-year-old weatherman)
# ---------------------------------------------------------------------------------------------
@author(5)
def author5(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    P, C, I = PLUM, cfg["color"], cfg["ink"]
    b.sticker(0.6, 6.4, "🤔", "Can success become the thing that <em>keeps us from growing?</em>", P, w=980, size=32)
    t_a = T("answers.", 12.5)
    b.sticker(t_a - 5.2, t_a + 0.8, "🙋🏾‍♀️", "We start to believe we should have <em>all the answers</em>", P, w=980, size=32, rot=1.5)
    t_h = T("humility.", 18.0)
    b.sticker(t_h - 3.6, t_h + 0.8, "🌱", "The answer is <em>humility</em>", P, w=820, size=40)
    t_w = T("weatherman.", 24.0)
    b.sticker(t_w - 1.8, t_w + 2.6, "🌦️", "Her morning-show weatherman: <em>first job ever</em>", P, w=980, size=32, rot=1.5)
    b.stat(T("humbled", 29.0) - 0.4, T("age,", 33.0) + 0.4, "🙋🏾‍♀️", "40+", "learning from a 20-year-old", C, I)
    t_sm, t_li, t_ig, t_yt, t_sh = T("social", 38.0), T("LinkedIn", 42.0), T("Instagram", 43.0), T("YouTube", 44.5), T("show.", 50.0)
    b.chips(t_sm - 0.7, 53.5, "He taught her:", [(t_sm, "Social media"), (t_li, "LinkedIn"), (t_ig, "Instagram"), (t_yt, "YouTube"), (t_sh, "Her own show")], C, I)
    t_sk = T("skill", 55.0)
    b.sticker(t_sk - 1.8, t_sk + 0.6, "🧰", "A whole <em>new skill set</em>", P, w=800, size=40, rot=1.5)
    t_hy, t_dk, t_te = T("humble", 58.0), T("know", 60.0), T("teach", 62.5)
    b.chips(t_hy - 0.5, cfg["dur"] - 0.1, "To keep growing:", [(t_hy, "Humble yourself"), (t_dk, "Say “I don’t know”"), (t_te, "Ask: teach me")], C, I)
    b.confetti(cfg["dur"] - 2.2, 540, 1040, n=34, spread=380, seed=9, dur=1.5, gain=0.2)
    heroes = [find(words, "it's about humility.", 17.0), find(words, "I want to learn this.", 61.5)]
    return heroes, [punch(cfg, T("humility.", 17.0) - 0.6, 2.4), punch(cfg, T("want", 61.0), 1.8)]


# ---------------------------------------------------------------------------------------------
# 6. "Afraid of success? You're not alone." (Shawn on mindset and speaking up for yourself)
# ---------------------------------------------------------------------------------------------
@author(6)
def author6(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    P, C, I = PLUM, cfg["color"], cfg["ink"]
    b.sticker(2.0, 7.8, "😨", "Many people fear <em>success</em> as much as failure", P, w=940, size=34)
    t_h1, t_h2 = T("handle", 9.0), T("Why", 15.0)
    b.chips(t_h1 - 0.8, 21.6, "The questions:", [(t_h1, "Can I handle it?"), (t_h2, "Why me?")], C, I)
    t_mk = T("mistakes", 26.0)
    b.sticker(t_mk - 2.4, T("too.", 29.0) + 0.3, "💪🏾", "Mistakes are okay. <em>Be proud</em> when you succeed.", P, w=960, size=33, rot=1.5)
    t_ad, t_no, t_ye, t_ti = T("advocating", 30.0), T("no", 34.0), T("yes", 36.5), T("time", 37.5)
    b.chips(t_ad - 0.4, 38.4, "Own your success:", [(t_ad, "Advocate for yourself"), (t_no, "Know when to say no"), (t_ti, "Make time for you")], C, I)
    t_mo = T("money.", 42.0)
    b.sticker(t_mo - 3.8, t_mo + 1.0, "💰", "Speak up for yourself, especially about <em>money</em>", P, w=980, size=32)
    t_wo = T("worth", 47.5)
    b.quote(t_wo - 1.6, cfg["dur"] - 0.1, "I am <em>worth this.</em> I’m not going to settle.", "Shawn Cunningham", C, I, size=50)
    b.confetti(t_wo + 0.2, 540, 1040, n=36, spread=400, seed=10, dur=1.5, gain=0.2)
    heroes = [find(words, "Why me?", 16.0), find(words, "I am worth this,", 47.5)]
    return heroes, [punch(cfg, T("Why", 15.0), 1.8), punch(cfg, T("worth", 47.5) - 0.3, 2.4)]



def make(n):
    from synth_audio import voice_activity, write_music, write_sfx
    cfg, words = prepare(n)
    out = os.path.join(ROOT, f"short{n}")
    os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    d = cfg["dur"]
    total = d + END_S
    sfx = Sfx()
    beats = Beats(d, sfx)
    heroes, punches = AUTHOR[n](words, beats, cfg) if n in AUTHOR else ([], [])
    groups = build_groups(words, sorted(set(heroes)))
    for g in groups:
        if g["hero"]:
            sfx.add(g["start"] + 0.02, "thud", 0.14)
    # closing: swell into the end card, thud on the wipe, airy shimmer on the logo, pop on the button
    sfx.add(d - 1.0, "swell", 0.2)
    sfx.add(d - 0.12, "thud", 0.26)
    sfx.add(d + 0.35, "shimmer", 0.2)
    sfx.add(d + 0.95, "pop_high", 0.2)
    cfg.update(words=words, groups=groups, punches=punches, total=total,
               chapters=[dict(color=cfg["color"], t0=0.0, t1=d, num="01", title=cfg["slug"])])

    write_backdrop(cfg, out)
    write_hook(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, beats)
    write_endcard(cfg, out)
    write_index(cfg, out)
    for name in ("hyperframes.json", "AGENTS.md", "CLAUDE.md"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    pkg = open(os.path.join(ROOT, "project_template", "package.json")).read().replace('"recap"', f'"short{n}"')
    open(os.path.join(out, "package.json"), "w").write(pkg)
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": f"short{n}", "name": f"S4E3 short {n}"}))
    for name in ("gsap.min.js", "logo.png"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, "assets", name))
    # the music ducks whenever the (cleaned) voice is speaking, so words stay clear
    act = voice_activity(os.path.join(out, "assets", "main.mp4"), total)
    write_music(os.path.join(out, "assets", "music.m4a"), total, cfg["music_variant"], activity=act)
    write_sfx(os.path.join(out, "assets", "sfx.m4a"), total, sfx.events)
    json.dump({"dur": d, "total": total, "ranges": ranges_json(cfg), "words": words, "groups": groups, "sfx": sfx.events},
              open(os.path.join(out, "build_report.json"), "w"))
    print(f"short{n}: {total:.1f}s total ({d:.1f}s + {END_S}s end card), {len(groups)} caption groups, "
          f"{len(sfx.events)} sfx, {len(cfg['cuts'])} cuts")


def ranges_json(cfg):
    return [[a, b, who] for a, b, who in cfg["ranges"]]


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--dump":
        for k in sorted(SHORTS) if len(args) == 1 else [int(a) for a in args[1:]]:
            dump(k)
        sys.exit()
    only = {int(a) for a in args}
    for k in sorted(SHORTS):
        if not only or k in only:
            make(k)
