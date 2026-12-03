#!/usr/bin/env python3
"""Build the S4E8 Shorts as HyperFrames projects (shorts/short<N>/).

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
    1: dict(hook=[["“NO RIGHT TO BE"], [("hl", "IN THE MILITARY”")], ["HER FIRST LEADER TOLD HER", ("emoji", "pleading_face")]],
            rehooks=[("at", "Was I going to allow him", [["WHO GETS THE"], [("hl", "KEYS TO YOUR")], ["DESTINY?", ("emoji", "key")]]),
                     ("at", "I remember calling my mom", [["SHE CALLED HER MOM"], [("hl", "CRYING")], ["“HE TOLD ME THIS…”", ("emoji", "sob")]]),
                     ("take", 1, [["HER MOM ASKED:"], [("hl", "“WHAT'S YOUR NAME?”")], ["IT CHANGED EVERYTHING", ("emoji", "sparkles")]])],
            heroes=["no right to be in the military.", "the keys to my destiny", "going back to that foundation?", "What's your name?", "then act like one.", "No one gets to determine your destiny.",
                    "whom you're going to be."],
            emoji=[("no right to be in the military.", "no_entry_sign", "tl"), ("the keys to my destiny", "key", "tr"), ("going back to that faith", "pray", "tl"),
                   ("calling my mom crying,", "sob", "tr"), ("What's your name?", "thinking_face", "tl"), ("then act like one.", "crown", "tr"),
                   ("determine your destiny.", "sparkles", "tl"), ("whom you're going to be.", "raised_hands", "tr")],
            mood=dict(bpm=82, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    2: dict(hook=[["SHE TOOK COMMAND"], [("hl", "OF 500 PEOPLE")], ["AND FLOPPED IT", ("emoji", "grimacing")]],
            rehooks=[("take", 1, [["A KNOCK"], [("hl", "ON THE DOOR")], ["THE IG. THE EO. LEGAL.", ("emoji", "rotating_light")]]),
                     ("take", 2, [["“WE'RE HERE TO"], [("hl", "SAVE YOUR CAREER”")], ["HER FIRST DAY IN COMMAND", ("emoji", "warning")]]),
                     ("take", 3, [["HER HUSBAND'S"], [("hl", "ADVICE")], ["“CHECK THE MIRROR”", ("emoji", "mirror")]])],
            heroes=["I flopped it.", "the head girl in charge,", "the inspector general.", "help save your career.", "you might want to check the mirror.",
                    "Check yourself first before you're checking everybody else."],
            emoji=[("I flopped it.", "grimacing", "tl"), ("head girl in charge,", "crown", "tr"), ("do things my way.", "mega", "tl"), ("knock on my door.", "door", "tr"),
                   ("inspector general.", "mag", "tl"), ("in my arrogance,", "face_with_rolling_eyes", "tr"), ("save your career.", "warning", "tl"),
                   ("my love of my life,", "heart", "tr"), ("check the mirror.", "mirror", "tl"), ("checking everybody else.", "sparkles", "tr")],
            mood=dict(bpm=90, prog=["C", "G", "Am", "F"], style="groove")),
    3: dict(hook=[["PERFECTIONISM IS"], [("hl", "THE SILENT KILLER")], ["OF LEADERSHIP", ("emoji", "warning")]],
            rehooks=[("take", 2, [["“YOUR RACE"], [("hl", "IS YOUR RACE”")], ["RUN IT AT YOUR OWN PACE", ("emoji", "dart")]]),
                     ("take", 3, [["WOULD YOU PAY"], [("hl", "THE PRICE?")], ["FOR SOMEONE ELSE'S JOURNEY", ("emoji", "thinking_face")]]),
                     ("take", 4, [["LEARN YOUR LESSONS."], [("hl", "THEN SHARE THEM")], ["THAT'S YOUR TESTIMONY", ("emoji", "seedling")]])],
            heroes=["silent killer of leadership excellence.", "not really giving our best.", "your race is your race.", "run your own race at your own pace.", "I can't be you.",
                    "the price that it takes", "learning your own lessons.", "share them."],
            emoji=[("silent killer", "warning", "tl"), ("giving our best.", "sparkles", "tr"), ("your race is your race.", "dart", "tl"), ("at your own pace.", "hourglass_flowing_sand", "tr"),
                   ("walk through", "mountain", "tl"), ("pay the price", "money_with_wings", "tr"), ("your own journey.", "compass", "tl"), ("share them.", "handshake", "tr")],
            mood=dict(bpm=88, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    4: dict(hook=[["SOMEONE DEMEANS YOU."], [("hl", "DO YOU QUIT?")], ["HER ANSWER", ("emoji", "point_down")]],
            rehooks=[("take", 1, [["“STOP"], [("hl", "RUNNING.”")], ["SHE ONCE RAN TOO", ("emoji", "weary")]]),
                     ("take", 2, [["SHE RAN FROM"], [("hl", "HER BOSS")], ["“I SHOULD HAVE STAYED”", ("emoji", "pleading_face")]]),
                     ("take", 3, [["DON'T CARRY"], [("hl", "THEIR BAGGAGE")], ["WITH YOU", ("emoji", "briefcase")]])],
            heroes=["quit and walk away.", "stop running.", "I ran from her.", "I should have stayed.", "I took her baggage with me.", "people's baggage with you."],
            emoji=[("quit and walk away.", "door", "tl"), ("stop running.", "no_entry_sign", "tr"), ("I ran from her.", "weary", "tl"), ("I should have stayed.", "pleading_face", "tr"),
                   ("learned the lessons", "bulb", "tl"), ("baggage with me.", "briefcase", "tr"), ("baggage with you.", "sparkles", "tl")],
            mood=dict(bpm=86, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    5: dict(hook=[["FEEL LIKE YOU HAVE"], [("hl", "NOTHING TO GIVE?")], ["THIS IS FOR YOU", ("emoji", "point_down")]],
            rehooks=[("take", 1, [["GIVE FROM A"], [("hl", "PLACE OF LACK")], ["IT WON'T LAST", ("emoji", "seedling")]]),
                     ("at", "dollar store", [["AT THE DOLLAR STORE:"], [("hl", "PAY FOR THEIR ITEMS")], ["NEVER SAY A WORD", ("emoji", "zipper_mouth_face")]]),
                     ("at", "I'm giving to show myself", [["NOT FOR"], [("hl", "VALIDATION")], ["TO PROVE IT TO YOURSELF", ("emoji", "sparkles")]])],
            heroes=["navigating a difficult season", "Giving from a place of lack", "lack will not be there always,", "I pay for those items.", "not giving for validation.",
                    "my situation will eventually turn around."],
            emoji=[("barely have enough", "pleading_face", "tl"), ("place of lack", "seedling", "tr"), ("dollar store", "money_with_wings", "tl"), ("I pay for those items.", "gift", "tr"),
                   ("Never say a word", "zipper_mouth_face", "tl"), ("for validation.", "heart", "tr"), ("eventually turn around.", "sunrise", "tl")],
            mood=dict(bpm=84, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="calm")),
    6: dict(hook=[["WHO SAW SOMETHING"], [("hl", "IN YOU THAT YOU")], ["COULDN'T SEE?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["HER ENGLISH"], [("hl", "TEACHER")], ["SAW SOMETHING", ("emoji", "eyes")]]),
                     ("at", "My last grade in her class", [["HER LAST GRADE:"], [("hl", "A WHOPPING 48")], ["NOT THE BRIGHTEST CANDLE", ("emoji", "bulb")]]),
                     ("take", 2, [["THEN A FOUR-YEAR"], [("hl", "SCHOLARSHIP")], ["AND AN ENGLISH MAJOR", ("emoji", "tada")]]),
                     ("take", 3, [["THAT'S"], [("hl", "GIVING")], ["WITH SOME LEGS ON IT", ("emoji", "raised_hands")]])],
            heroes=["Who is your Doris Woods?", "a whopping 48.", "she pushed me, she challenged me.", "scholarship to Claflin University.", "Oxymoronic, I know.", "That's giving.",
                    "some legs on it."],
            emoji=[("Doris Woods?", "thinking_face", "tl"), ("English teacher.", "memo", "tr"), ("a whopping 48.", "hushed", "tl"), ("she pushed me,", "muscle", "tr"),
                   ("scholarship", "tada", "tl"), ("major in English.", "sweat_smile", "tr"), ("That's giving.", "heart", "tl"), ("legs on it.", "raised_hands", "tr")],
            mood=dict(bpm=92, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    7: dict(hook=[["“YOU ARE A"], [("hl", "UNICORN.”")], ["THEY'LL COME KNOCKING", ("emoji", "unicorn_face")]],
            rehooks=[("take", 1, [["SO SHE SAT"], [("hl", "AND WAITED")], ["THE RESULT?", ("emoji", "eyes")]]),
                     ("take", 2, [["THEN SHE BUILT"], [("hl", "HER OWN THING")], ["WITH NO ROADMAP", ("emoji", "compass")]]),
                     ("at", "I was running everybody else's race.", [["THE MISTAKE:"], [("hl", "SOMEONE ELSE'S RACE")], ["$70K LATER…", ("emoji", "money_with_wings")]])],
            heroes=["You are a unicorn.", "knock down your door.", "wait for them to come.", "There were crickets.", "didn't have a roadmap.", "everybody else's race.", "$70K"],
            emoji=[("You are a unicorn.", "unicorn_face", "tl"), ("knock down your door.", "door", "tr"), ("sit on the boards.", "briefcase", "tl"), ("wait for them to come.", "hourglass_flowing_sand", "tr"),
                   ("There were crickets.", "cricket", "tl"), ("didn't have a roadmap.", "compass", "tr"), ("hunting and pecking.", "mag", "tl"), ("everybody else's race.", "dizzy_face", "tr")],
            mood=dict(bpm=88, prog=["C", "G", "Am", "F"], style="groove")),
    8: dict(hook=[["WHAT'S IN"], [("hl", "YOUR DASH?")], ["THE LINE BETWEEN BEGINNING AND END", ("emoji", "hourglass_flowing_sand")]],
            rehooks=[("at", "Because we have a beginning of our life.", [["THE DASH IS"], [("hl", "YOUR IMPACT")], ["THE ESSENCE OF YOU", ("emoji", "sparkles")]]),
                     ("at", "Never let anyone take that from you.", [["NEVER GIVE ANYONE"], [("hl", "THE KEY")], ["TO YOUR DESTINY", ("emoji", "key")]])],
            heroes=["patience with the process", "that dash is what's really important.", "impact and essence of who you are.", "Never let anyone take that from you.",
                    "Never give anyone the key to your destiny.", "hold it tight, and never let it go."],
            emoji=[("perseverance,", "muscle", "tl"), ("giving yourself some grace.", "pray", "tr"), ("beginning of our life.", "baby", "tl"), ("The Dash,", "hourglass_flowing_sand", "tr"),
                   ("impact and essence", "sparkles", "tl"), ("demean that.", "no_entry_sign", "tr"), ("key to your destiny.", "key", "tl"), ("never let it go.", "lock", "tr")],
            mood=dict(bpm=84, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="calm")),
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
               names=dict(guest=("GEN. TWANDA YOUNG", "GEN. YOUNG"), host=("ANDREA HARRISON", "ANDREA")))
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
    open(os.path.join(base, "meta.json"), "w").write(json.dumps({"id": f"short{sid}", "name": f"S4E8 Short {sid}: {short['slug']}"}))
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
        for a, b in t.get("freeze", []):    # a cut to the other person's live shot while the guest's picture is a still, and back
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
