#!/usr/bin/env python3
"""Generate the S4E1 shorts as HyperFrames projects.

    python3 -I "S4E1-main vid/tools/prepare_media.py"   # cut clips, detect speakers (once)
    python3 -I "S4E1-main vid/tools/build_s4e1.py"      # write index.html, compositions/, music + sfx
    python3 -I "S4E1-main vid/tools/build_s4e1.py 2 4"  # only some shorts

Each Short is one continuous range of the stitched episode (global seconds, `g0`..`g1`). `AUTHOR[n]`
places the callouts, stickers and confetti against word times and returns the hero caption lines.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from s4e1_lib import *  # noqa: F401,F403,E402
from s4e1_lib import (BLUE, CARD_X, CAP_TOP, CREAM, END_CARD, GOLD, MAGENTA, MINT, ORANGE, ORCHID, PEACH,  # noqa: E402
                      PLUM, ROSE, SKY, SLATE, AQUA, Beats, Sfx, build_groups, find, local_words, t_of,
                      write_backdrop, write_beats, write_captions, write_endcard, write_hook, write_index,
                      write_speaker)
from sentences import load_all  # noqa: E402
from synth_audio import voice_activity, write_music, write_sfx  # noqa: E402

# the stream's speech-to-text mishears the guest's name; fix it in captions
FIXES = {"Ninjo": "Linjo", "Linjo": "Linjo"}

SHORTS = {}
AUTHOR = {}


def short(n, **cfg):
    SHORTS[n] = cfg

    def deco(fn):
        AUTHOR[n] = fn
        return fn
    return deco


# ============================================================================================
# SHORTS (filled in below once the moments are chosen)
# ============================================================================================


def who_at(cfg, t):
    for a, b, who in cfg["speakers"]:
        if a <= t < b:
            return who
    return "guest"


def listener_slot(cfg, t):
    """Callouts sit over the card of whoever is NOT talking: 'L' = host card, 'R' = guest card."""
    return "L" if who_at(cfg, t) == "guest" else "R"


def H(words, phrase, near=0.0):
    return find(words, phrase, near)


# --------------------------------------------------------------------------------------------
# 1. Fight, flight, freeze ... or fawn (Dr. Linjo on her default trauma response)
# --------------------------------------------------------------------------------------------
@short(1, hl="#E8B8DC", g0=1742.7, g1=1813.4, accent=MAGENTA, ink=MAGENTA, tint="rgba(185, 55, 141, 0.24)", music_variant=0,
       hook=("Fight. Flight. Freeze…", "or fawn?"), fixes={"phone": "fawn", "porn": "fawn"},
       drop=[(17.7, 19.5), (70.4, 71.0)])
def author1(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    L = lambda t: listener_slot(cfg, t)
    b.sticker(0.5, 4.2, "L", "🧠", "My default trauma response is <em>fawn</em>", size=32)
    b.sticker(4.5, 11.4, "L", "🦁", "Fight · Flight · Freeze · <em>Fawn</em>", size=32, rot=1.5)
    t_run, t_fight, t_freeze, t_fawn = T("run", 19.8), T("fight", 24.9), T("freeze", 28.0), T("fawn,", 31.5)
    b.listcard(19.6, 35.4, "L", "A lion shows up…", [
        (t_run, "🏃🏾‍♀️", "Flight: run away"),
        (t_fight, "🥊", "Fight: defend yourself"),
        (t_freeze, "🧊", "Freeze: hope it leaves"),
        (t_fawn, "🐱", "Fawn: “nice kitty…”")], kind="steps")
    b.sticker(40.6, 46.0, "L", "🕊️", "Keep the peace. Keep <em>everyone</em> happy.", size=31, rot=1.5)
    b.sticker(46.2, 52.4, "L", "🔧", "“You criticize me — I work on <em>fixing myself</em>.”", size=29)
    b.sticker(57.0, 62.2, "L", "🎯", "Trying to be <em>“good enough”</em>", size=33, rot=1.5)
    heroes = [H(words, "my default was fawn.", 38.0), H(words, "nice, kitty, kitty, kitty.", 31.5),
              H(words, "not supposed to be happening.", 68.6)]
    punches = [("guest", T("default", 38.0) - 0.1, 41.4, 1.12), ("guest", T("This", 68.4), 70.5, 1.12)]
    return heroes, punches


# --------------------------------------------------------------------------------------------
# 2. "They tested everything and everything's good" (the doctor who says it's just stress)
# --------------------------------------------------------------------------------------------
@short(2, hl="#F8BFCE", g0=1081.6, g1=1148.4, accent=ROSE, ink="#C13D66", tint="rgba(222, 99, 132, 0.30)", music_variant=1,
       hook=("Tests say you're fine.", "But you don't feel fine?"))
def author2(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    b.sticker(T("test", 7.0), 12.4, "L", "✅", "“Everything’s good.”", size=34)
    t1, t2, t3, t4 = T("Nothing's", 32.1), T("just", 33.6), T("all", 34.7), T("Go", 36.0)
    b.listcard(30.0, 41.0, "L", "What patients hear:", [
        (t1, "✕", "Nothing’s really wrong"), (t2, "✕", "It’s just stress"),
        (t3, "✕", "It’s all in your head"), (t4, "✕", "Go home, sort it out")], kind="steps")
    b.sticker(42.2, 47.6, "L", "😟", "Feel like you’re fretting about <em>nothing</em>", size=29, rot=1.5)
    b.quote(52.0, 58.2, "L", "…almost regret <em>speaking up</em>.", "Dr. Linjo", size=40)
    b.sticker(59.6, 66.4, "L", "💛", "A space to figure it <em>all out</em>", size=33, rot=1.5)
    heroes = [H(words, "everything's not necessarily good,", 12.8), H(words, "It's just stress.", 33.6),
              H(words, "It is dismissive.", 38.5)]
    punches = [("guest", 12.7, 16.8, 1.12), ("guest", 33.5, 36.3, 1.12)]
    return heroes, punches


# --------------------------------------------------------------------------------------------
# 3. "We have nothing more to prove" (keep knocking; take care of us)
# --------------------------------------------------------------------------------------------
@short(3, hl="#FFCBA8", g0=2653.5, g1=2710.4, accent="#D4601E", ink="#B9500F", tint="rgba(230, 113, 51, 0.26)", music_variant=2,
       hook=("You’ve proven enough.", "Now take care of you."))
def author3(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    t_first, t_second, t_next = T("first", 12.6), T("second", 16.9), T("next", 27.4)
    b.listcard(12.0, 31.2, "L", "Keep knocking", [
        (t_first, "1", "First door didn’t open"), (t_second, "2", "Knock on the second"),
        (t_next, "∞", "…and the next, and the next")], kind="steps")
    chips = [(T("surviving,", 32.8), "", "surviving"), (T("enduring,", 35.0), "", "enduring"),
             (T("overcoming,", 36.6), "", "overcoming"), (T("strong,", 39.0), "", "being strong"),
             (T("resilient.", 40.4), "", "being resilient")]
    b.listcard(31.4, 42.4, "L", "We’ve spent too long…", chips, kind="chip", rot=1.5)
    b.sticker(44.2, 51.0, "L", "🏆", "Sticker. Poster. Shirt. Trophy. Medal.", size=29)
    t_prove = T("prove.", 52.0)
    b.confetti_pair(t_prove - 0.6, seed=23)
    b.confetti_pair(T("finally.", 56.0) - 0.8, seed=24, dur=1.2)
    heroes = [H(words, "nothing more to prove.", 51.3), H(words, "take care of us finally.", 53.5)]
    punches = [("guest", 51.2, 53.2, 1.12), ("guest", 53.4, 56.9, 1.1)]
    return heroes, punches


# --------------------------------------------------------------------------------------------
# 4. Mothers cancel their own doctor's appointments
# --------------------------------------------------------------------------------------------
@short(4, hl="#BFD4FA", g0=1152.6, g1=1227.0, accent=BLUE, ink=BLUE, tint="rgba(71, 108, 174, 0.24)", music_variant=3,
       hook=("Moms cancel their own", "doctor’s appointments."), subs=[("our socks", "ourselves")],
       drop=[(20.5, 22.0), (46.0, 46.8)])
def author4(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    b.sticker(14.9, 20.2, "L", "🙌🏾", "So many hands. Each one <em>full</em>.", size=32)
    t_sch, t_doc, t_cancel = T("school's", 31.0), T("doctor's", 36.0), T("cancel", 40.5)
    b.listcard(30.4, 46.4, "L", "The school pick-up test", [
        (t_sch, "🏫", "School finishes early"), (t_doc, "🩺", "You have a doctor’s appointment"),
        (t_cancel, "📞", "“Doc, I have to cancel.”")], kind="steps")
    b.sticker(52.9, 58.8, "L", "🙊", "Very few ask: “Could somebody <em>watch my child</em>?”", size=29)
    b.sticker(58.8, 62.6, "L", "✈️", "<em>Autopilot</em>", size=40, rot=2)
    heroes = [H(words, "never on is ourselves.", 22.5), H(words, "And I'm the doctor.", 66.4),
              H(words, "I have the data", 71.4)]
    punches = [("guest", T("ourselves.", 25.0) - 0.8, 26.2, 1.12), ("guest", T("And", 66.4) - 0.1, 69.3, 1.12)]
    return heroes, punches


# --------------------------------------------------------------------------------------------
# 5. What are you picking yourself up from? (and: treat yourself like you treat your kids)
# --------------------------------------------------------------------------------------------
@short(5, hl="#BFE6F0", g0=669.9, g1=742.5, accent="#2F8FA8", ink="#237A93", tint="rgba(89, 191, 216, 0.30)", music_variant=4,
       hook=("What are you", "picking yourself up from?"), fixes={"pamphles": "Pampers"},
       subs=[("we I", "I")], drop=[(37.5, 39.2)])
def author5(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    b.sticker(0.6, 7.9, "L", "☕", "Your “pick me up” — <em>from what</em>?", size=33)
    b.listcard(17.4, 29.2, "L", "Ask yourself:", [
        (T("Why", 17.7), "1", "Why can’t you sleep?"), (T("how", 21.3), "2", "When did it start?"),
        (T("neglecting", 24.5), "3", "How long have you ignored it?")], kind="steps")
    chips = [(T("appetite,", 29.8), "", "appetite"), (T("diet.", 31.6), "", "diet"), (T("reflux,", 34.9), "", "reflux"),
             (T("stomach", 36.0), "", "stomach problems")]
    b.listcard(29.4, 39.6, "L", "Signs we ignore", chips, kind="chip", rot=1.5)
    b.listcard(56.4, 71.2, "L", "We notice in our kids", [
        (T("sniffle.", 57.4), "🤧", "The first sniffle"), (T("eats", 60.6), "🍼", "Eating a little less"),
        (T("Pampers", 66.0), "🧷", "Fewer wet diapers")], kind="steps")
    b.confetti_pair(T("ourselves.", 71.0) - 0.9, seed=51, dur=1.1)
    heroes = [H(words, "picking yourself up from?", 5.5), H(words, "the way we are with our kids.", 53.0),
              H(words, "for ourselves.", 71.2)]
    punches = [("guest", T("picking", 5.5) - 0.2, 7.9, 1.12), ("guest", T("We", 56.6) + 6.0, T("We", 56.6) + 9.0, 1.1)]
    return heroes, punches


# --------------------------------------------------------------------------------------------
# 6. Pick the ripe fruit (healing without re-traumatizing)
# --------------------------------------------------------------------------------------------
@short(6, hl="#BFD4FA", g0=2382.95, g1=2429.4, ranges=[(2382.95, 2388.36), (2401.05, 2429.4)], accent=SLATE, ink=SLATE,
       tint="rgba(191, 212, 250, 0.60)", music_variant=0, hook=("Healing without", "reliving it."))
def author6(words, b, cfg):
    T = lambda p, n=0.0: t_of(words, p, n)
    cut_t = 5.41  # the jump cut
    b.sticker(2.9, 5.35, "L", "🌸", "Not <em>required</em>", size=36)
    b.sticker(cut_t + 0.1, cut_t + 3.8, "L", "🙅🏾‍♀️", "No need to <em>rehash</em> the story", size=32)
    b.stat(T("When", cut_t + 6.0) - 0.3, T("When", cut_t + 6.0) + 7.4, "L", "🍎", "Pick the ripe fruit", t_big=T("ripe", cut_t + 6.0))
    b.sticker(T("right", cut_t + 17.0) - 0.3, T("right", cut_t + 17.0) + 3.6, "L", "🌊", "Right at the <em>surface</em>", size=33, rot=1.5)
    heroes = [H(words, "re-traumatize yourself to heal.", 1.0), H(words, "pick the ripe fruit.", cut_t + 2.5),
              H(words, "ripe and ready to be processed", cut_t + 14.0), H(words, "interrupting your life", cut_t + 22.0)]
    punches = [("guest", cut_t - 0.05, cut_t + 3.4, 1.12), ("guest", T("interrupting", cut_t + 22.0) - 0.1, cfg["dur"] - 0.3, 1.12)]
    return heroes, punches


def make(n):
    cfg = dict(SHORTS[n])
    ranges = cfg.get("ranges") or [(cfg["g0"], cfg["g1"])]
    cfg["dur"] = round(sum(b - a for a, b in ranges), 3)
    out = os.path.join(ROOT, f"short{n}")
    os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    words = local_words(load_all(), ranges, {**FIXES, **cfg.get("fixes", {})})
    for a, b in cfg.get("drop", []):  # host interjections that would clutter the captions
        words = [w for w in words if not (a <= w["start"] < b)]
    for phrase, repl in cfg.get("subs", []):  # multi-word mishearings -> one corrected word
        i, j = find(words, phrase)
        words[i] = {"text": repl, "start": words[i]["start"], "end": words[j]["end"]}
        del words[i + 1:j + 1]
    sfx = Sfx()
    beats = Beats(cfg["dur"], sfx, cfg["accent"], cfg["ink"], cfg["tint"])
    # in all of these moments Dr. Linjo (the guest) is the one talking; the host listens
    cfg["speakers"] = cfg.get("speakers") or [(0.0, cfg["dur"], "guest")]
    heroes, punches = AUTHOR[n](words, beats, cfg)
    cfg["words"], cfg["punches"] = words, punches
    cfg["groups"] = build_groups(words, heroes)
    for g in cfg["groups"]:
        if g["hero"]:
            sfx.add(g["start"] + 0.02, "thud", 0.16)
    # closing: swell into the end card, thud on the wipe, airy shimmer on the logo
    d = cfg["dur"]
    sfx.add(d - 1.0, "swell", 0.2)
    sfx.add(d - 0.12, "thud", 0.26)
    sfx.add(d + 0.35, "shimmer", 0.2)

    write_backdrop(cfg, out)
    write_hook(cfg, out)
    write_speaker(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, beats)
    write_endcard(cfg, out)
    write_index(cfg, out)
    # static project files
    for name in ("hyperframes.json",):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    for name in ("AGENTS.md", "CLAUDE.md"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(out, name))
    pkg = open(os.path.join(ROOT, "project_template", "package.json")).read().replace("shortN", f"short{n}")
    open(os.path.join(out, "package.json"), "w").write(pkg)
    open(os.path.join(out, "meta.json"), "w").write(json.dumps({"id": f"short{n}", "name": f"S4E1 short {n}"}))
    shutil.copy(os.path.join(ROOT, "project_template", "gsap.min.js"), os.path.join(out, "assets", "gsap.min.js"))
    shutil.copy(os.path.join(ROOT, "project_template", "logo.png"), os.path.join(out, "assets", "logo.png"))
    total = d + END_CARD
    # the music ducks whenever the (cleaned) voice is speaking, so words stay clear
    activity = voice_activity(os.path.join(out, "assets", "host.mp4"), total)
    write_music(os.path.join(out, "assets", "music.m4a"), total, cfg["music_variant"], activity=activity)
    write_sfx(os.path.join(out, "assets", "sfx.m4a"), total, sfx.events)
    json.dump({"words": words, "groups": cfg["groups"], "sfx": sfx.events},
              open(os.path.join(out, "build_report.json"), "w"))
    print(f"short{n}: {total:.1f}s total, {len(cfg['groups'])} caption groups, {len(sfx.events)} sfx, "
          f"{len(cfg['speakers'])} speaker segments")


if __name__ == "__main__":
    only = {int(a) for a in sys.argv[1:]}
    for k in sorted(SHORTS):
        if not only or k in only:
            make(k)
