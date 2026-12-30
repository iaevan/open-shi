#!/usr/bin/env python3
"""Build the S4E6 Shorts as HyperFrames projects (shorts/short<N>/).

    python3 -I shorts/tools/prepare.py            # cut media (guest.mp4, host.mp4, voice.m4a, takes.json)
    PARAKEET_DIR=... python3 -I shorts/tools/verify.py    # words.json (caption timing) + the cut check
    python3 -I shorts/tools/build.py [ids...]     # write index.html, compositions/, emoji, music.m4a, sfx.m4a
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import audio  # noqa: E402
import defs  # noqa: E402
import lib  # noqa: E402
from words_align import caption_words  # noqa: E402

n = lambda t: "".join(c for c in t.lower() if c.isalnum())

# hook lines: str = plain word(s), ("hl", str) = word on a colour label, ("emoji", name) = Apple emoji
# Hook formats used (retention levers): a QUESTION or an open loop in the first line (1, 3, 4, 6), a number / "never knew" fact (1), a before/after turn (2), a
# "stop doing X" command (5, 6). Each Short swaps its headline at the turns of the story ("rehooks": ("take", i, lines) or ("at", phrase, lines)).
CFG = {
    1: dict(hook=[["SHE KEPT SAYING"], [("hl", "“ONE MORE YEAR”")], ["UNTIL THIS", ("emoji", "rotating_light")]],
            rehooks=[("take", 1, [["TWO STROKES."], [("hl", "SHE DIDN'T KNOW")], ["ABOUT THE FIRST", ("emoji", "exploding_head")]]),
                     ("take", 2, [["4 YEARS OF"], [("hl", "WARNING SIGNS")], ["SHE IGNORED THEM", ("emoji", "hospital")]])],
            heroes=["one more year,", "stress-induced strokes.", "didn't even realize", "took me out.", "walk, talk, write,", "busy being busy"],
            emoji=[("one more year", "calendar", "tl"), ("these bonuses.", "money_with_wings", "tr"), ("stress-induced strokes.", "rotating_light", "tl"), ("the first one", "exploding_head", "tr"),
                   ("literally took me out.", "dizzy_face", "tl"), ("walk, talk, write,", "muscle", "tr"), ("in the hospital", "hospital", "tl"), ("signals,", "warning", "tr"),
                   ("busy being busy", "hourglass_flowing_sand", "tl")],
            mood=dict(bpm=82, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    2: dict(hook=[["HER OWN VOICE"], [("hl", "SOUNDED LIKE")], ["A STRANGER", ("emoji", "speaking_head_in_silhouette")]],
            rehooks=[("take", 1, [["“WHO IS THAT?”"], [("hl", "SHE ASKED HERSELF")], ["AFTER THE STROKE", ("emoji", "thinking_face")]]),
                     ("take", 2, [["THE REASON HER"], [("hl", "BRAND IS ABOUT")], ["VOICE", ("emoji", "microphone")]])],
            heroes=["literally lost my voice.", "Who is that?", "sounded so much different,", "get it right.", "our words matter."],
            emoji=[("importance and the power", "mega", "tl"), ("lost my voice.", "sob", "tr"), ("words come out of my mouth", "speaking_head_in_silhouette", "tl"), ("Who is that?", "thinking_face", "tr"),
                   ("listen,", "ear", "tl"), ("get it right.", "100", "tr"), ("House of Vocal Empowerment,", "microphone", "tl"), ("responsibility", "shield", "tr"),
                   ("our words matter.", "sparkles", "tl")],
            mood=dict(bpm=84, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    3: dict(hook=[["PREPARED. TALENTED."], [("hl", "STILL FREEZE?")], ["HERE'S WHY", ("emoji", "point_down")]],
            rehooks=[("take", 1, [["REGULATE FIRST,"], [("hl", "THEN COMMUNICATE")], ["THEN LEAD", ("emoji", "rocket")]]),
                     ("take", 2, [["SPEAK WITH"], [("hl", "CALM AUTHORITY")], ["UNDER PRESSURE", ("emoji", "fire")]])],
            heroes=["very prepared", "when we need to speak up,", "regulate first,", "then you communicate.", "Calm authority,", "very, very powerful place."],
            emoji=[("very, very successful,", "star-struck", "tl"), ("very prepared", "clipboard", "tr"), ("holds us back", "lock", "tl"), ("speak up,", "mega", "tr"),
                   ("regulate", "brain", "tl"), ("communicate.", "speech_balloon", "tr"), ("Calm authority,", "relieved", "tl"), ("tension,", "zap", "tr"),
                   ("thoughtful conversation", "handshake", "tl"), ("powerful place.", "crown", "tr")],
            mood=dict(bpm=90, prog=["C", "G", "Am", "F"], style="groove")),
    4: dict(hook=[["EVERYONE SAYS"], ["THEY HAVE", ("hl", "BOUNDARIES")], ["ENFORCING THEM?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["SHE MADE IT TO"], [("hl", "EXECUTIVE")], ["AND STILL…", ("emoji", "see_no_evil")]]),
                     ("take", 2, [["WHAT YOU WILL AND"], [("hl", "WILL NOT TOLERATE")], ["AT HOME. AT WORK."]]),
                     ("take", 3, [["HER HONEST"], [("hl", "ANSWER")], ["NOT ENFORCING", ("emoji", "pleading_face")]])],
            heroes=["Are you enforcing those boundaries?", "executive ranks.", "compromise myself", "will and will not tolerate,", "tight, tight, tight", "humbling experience"],
            emoji=[("they have boundaries,", "no_entry_sign", "tl"), ("enforcing those boundaries?", "thinking_face", "tr"), ("very good money,", "money_with_wings", "tl"),
                   ("compromise myself", "warning", "tr"), ("having boundaries,", "shield", "tl"), ("tolerate,", "x", "tr"), ("at home,", "house", "tl"),
                   ("tight, tight, tight", "lock", "tr"), ("humbling experience", "pray", "tl")],
            mood=dict(bpm=88, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    5: dict(hook=[["STOP OVER-"], [("hl", "EXPLAINING")], ["YOURSELF", ("emoji", "zipper_mouth_face")]],
            rehooks=[("take", 1, [["IT STARTS WITH"], [("hl", "YOUR LIVED")], ["EXPERIENCE", ("emoji", "seedling")]]),
                     ("take", 2, [["SAY IT"], [("hl", "DIFFERENTLY,")], ["NOT AGAIN", ("emoji", "repeat")]])],
            heroes=["over explaining ourselves?", "just because it's popular.", "over-communicate.", "say it differently", "this is what it is."],
            emoji=[("justify every decision", "memo", "tl"), ("soften every boundary.", "cherry_blossom", "tr"), ("over explaining ourselves?", "zipper_mouth_face", "tl"),
                   ("because it's popular.", "sparkles", "tr"), ("lived experience", "seedling", "tl"), ("over-communicate.", "mute", "tr"),
                   ("repeat it,", "repeat", "tl"), ("say it differently", "bulb", "tr"), ("this is what it is.", "100", "tl")],
            mood=dict(bpm=92, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    6: dict(hook=[["WHAT ARE YOU"], [("hl", "PUTTING ON PAUSE?")], ["DO THIS", ("emoji", "double_vertical_bar")]],
            rehooks=[("take", 1, [["STOP PUTTING"], [("hl", "IT ON PAUSE")], ["THE ONE THING", ("emoji", "dart")]]),
                     ("take", 2, [["YOU'RE CREATING"], [("hl", "STORIES")], ["THAT HAVEN'T HAPPENED", ("emoji", "thought_balloon")]]),
                     ("take", 3, [["THE FIRST STEP"], [("hl", "IS ENOUGH")], ["START", ("emoji", "rocket")]])],
            heroes=["stop putting a pause", "get on a podcast like this,", "stories that haven't even happened yet.", "do the thing", "first step"],
            emoji=[("one thing", "dart", "tl"), ("putting a pause", "double_vertical_bar", "tr"), ("podcast", "microphone", "tl"), ("boardroom,", "briefcase", "tr"),
                   ("in our head", "brain", "tl"), ("haven't even happened yet.", "thought_balloon", "tr"), ("do the thing", "white_check_mark", "tl"),
                   ("What's the first step", "key", "tr"), ("on pause.", "rocket", "tl")],
            mood=dict(bpm=94, prog=["C", "G", "Am", "F"], style="groove")),
}


def find_phrase(words, phrase, start_after=0):
    target = [n(p) for p in phrase.split()]
    for i in range(start_after, len(words) - len(target) + 1):
        if all(n(words[i + k]["text"]) == target[k] for k in range(len(target))):
            return i, i + len(target) - 1
    return None


def build(short):
    sid = short["id"]
    base = os.path.join(ROOT, "shorts", f"short{sid}")
    assets = os.path.join(base, "assets")
    os.makedirs(os.path.join(base, "compositions"), exist_ok=True)
    cfgx = CFG[sid]
    info = json.load(open(os.path.join(base, "takes.json")))
    heard = json.load(open(os.path.join(base, "words.json")))
    words = caption_words(short, heard)
    dur = round(info["dur"] + 0.25, 3)   # the payoff is the last thing you hear: only enough tail that the last word is not clipped
    heroes, missing = [], []
    for ph in cfgx["heroes"]:
        r = find_phrase(words, ph)
        (heroes.append(r) if r else missing.append(ph))
    heroes = sorted(set(heroes))
    groups = lib.build_groups(words, heroes)
    emoji, used = [], set()
    last_t = -9
    for ph, name, slot in cfgx["emoji"]:
        r = find_phrase(words, ph)
        if not r:
            missing.append(ph)
            continue
        t = max(0.3, words[r[0]]["start"] - 0.12)
        if t - last_t < 0.9:            # never two stickers on top of each other
            continue
        emoji.append(dict(t=round(t, 3), name=name, slot=slot, hold=2.0))
        used.add(name)
        last_t = t
    hooks = [dict(t=0.0, lines=cfgx["hook"])]
    for trig, where, lines in cfgx.get("rehooks", []):
        if trig == "take":
            t = info["takes"][where]["m0"] + 0.05
        else:
            r = find_phrase(words, where)
            t = words[r[0]]["start"] - 0.1 if r else None
            if r is None:
                missing.append(where)
                continue
        hooks.append(dict(t=round(t, 3), lines=lines))
    cfg = dict(id=sid, dur=dur, color=short["color"], accent=short["accent"], hooks=hooks, words=words, groups=groups, emoji=emoji, takes=info["takes"], voice_dur=info["dur"],
               names=dict(guest=("FELICIA DAVIS", "FELICIA"), host=("CHERYL PULLINS", "CHERYL")))
    for hv in hooks:
        for h in hv["lines"]:
            for t in h:
                if isinstance(t, tuple) and t[0] == "emoji":
                    used.add(t[1])
    used |= {e["name"] for e in emoji}
    used |= {"arrow_forward", "point_down"}
    lib.write_backdrop(cfg, base)
    lib.write_hook(cfg, base)
    lib.write_captions(cfg, base)
    sfx = []
    lib.write_emoji(cfg, base, sfx)
    t_cta = lib.write_cta(cfg, base)
    lib.write_index(cfg, base)
    # project files
    for name in ("hyperframes.json", "AGENTS.md", "CLAUDE.md", "package.json"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(base, name))
    open(os.path.join(base, "meta.json"), "w").write(json.dumps({"id": f"short{sid}", "name": f"S4E6 Short {sid}: {short['slug']}"}))
    os.makedirs(os.path.join(assets, "emoji"), exist_ok=True)
    for name in used:
        shutil.copy(os.path.join(ROOT, "shorts", "emoji", name + ".png"), os.path.join(assets, "emoji", name + ".png"))
    for name in ("gsap.min.js", "logo.png"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(assets, name))
    # sound effects: a hook slam, a swipe on every cut, a tick when the speaker changes, a slam on hero lines, a bell on the last one, the end pill
    sfx += [(0.02, "boom", 0.9), (0.08, "swipe", 0.8)]
    for hv in hooks[1:]:          # a re-hook: the headline is swapped
        sfx += [(hv["t"] - 0.04, "swipe", 0.7), (hv["t"] + 0.02, "boom", 0.55)]
    prev = None
    for i, t in enumerate(info["takes"]):
        if i:
            sfx.append((t["m0"] - 0.16, "swipe" if i % 2 else "swipe_down", 0.85))
            sfx.append((t["m0"] + 0.01, "tick", 1.0))
        if prev and prev != t["who"]:
            sfx.append((t["m0"] + 0.05, "ding", 0.55))
        prev = t["who"]
        for a, b in t.get("freeze", []):    # a cut to Cheryl's live shot while Felicia's picture is a still, and back
            if a > t["m0"] + 0.05:
                sfx.append((a - 0.14, "swipe", 0.8))
            if b < t["m1"] - 0.05:
                sfx.append((b - 0.14, "swipe_down", 0.8))
            sfx += [(tc - 0.1, "swipe", 0.45) for tc, _ in lib.lib_punches(a, b)]
    hero_groups = [g for g in groups if g["hero"]]
    for k, g in enumerate(hero_groups):
        sfx.append((g["start"] - 0.02, "boom", 0.5))
        sfx.append((g["start"] + 0.02, "tick", 1.0))
    if hero_groups:
        sfx.append((hero_groups[-1]["start"] + 0.12, "glitter", 0.9))
    sfx += [(t_cta - 0.7, "rise", 0.7), (t_cta + 0.02, "ding", 0.9)]
    bars = audio.write_music(assets, dur, os.path.join(assets, "voice.m4a"), cfgx["mood"], seed=10 + sid)
    audio.write_sfx(os.path.join(assets, "sfx.m4a"), dur, sfx, seed=20 + sid)
    json.dump(dict(dur=dur, groups=len(groups), heroes=len(hero_groups), emoji=emoji, sfx=len(sfx), missing=missing), open(os.path.join(base, "build_report.json"), "w"), indent=1)
    print(f"short{sid} {short['slug']}: {dur:.1f}s, {len(groups)} caption groups ({len(hero_groups)} hero), {len(emoji)} emoji, {len(sfx)} sfx, {bars} bars; missing: {missing}")


if __name__ == "__main__":
    only = {int(x) for x in sys.argv[1:]}
    for s in defs.SHORTS:
        if not only or s["id"] in only:
            build(s)
