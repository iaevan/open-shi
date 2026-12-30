#!/usr/bin/env python3
"""Build the S4E7 Shorts as HyperFrames projects (shorts/short<N>/).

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
    1: dict(hook=[["AN OBGYN"], [("hl", "MISSED HER OWN")], ["PERIMENOPAUSE", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["“PUSH"], [("hl", "THROUGH IT”")], ["BRAIN FOG AT WORK", ("emoji", "brain")]]),
                     ("take", 2, [["YOUR BODY"], [("hl", "ISN'T FAILING")], ["YOU", ("emoji", "heart")]]),
                     ("take", 3, [["NO DOOM"], [("hl", "AND GLOOM")], ["LISTEN. GET CURIOUS", ("emoji", "seedling")]])],
            heroes=["without really knowing,", "denial and shame.", "muscle through,", "brain fog.", "isn't failing you.", "biological process.", "doom and gloom."],
            emoji=[("without really knowing,", "thinking_face", "tl"), ("denial and shame.", "pleading_face", "tr"), ("muscle through,", "muscle", "tl"), ("brain fog.", "brain", "tr"),
                   ("there are solutions.", "bulb", "tl"), ("isn't failing you.", "heart", "tr"), ("biological process.", "dna", "tl"), ("doom and gloom.", "sunrise", "tr"),
                   ("get curious,", "ear", "tl"), ("works for us.", "sparkles", "tr")],
            mood=dict(bpm=82, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    2: dict(hook=[["DOES MENOPAUSE"], [("hl", "LOOK DIFFERENT")], ["FOR BLACK WOMEN?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["“100% YES”"], [("hl", "SHE SAYS")], ["THE DATA SHOWS IT", ("emoji", "mag")]]),
                     ("take", 2, [["ON AVERAGE:"], [("hl", "1.2 YEARS EARLIER")], ["10 YEARS OF SYMPTOMS", ("emoji", "hourglass_flowing_sand")]]),
                     ("take", 3, [["WHEN WE DO BETTER"], [("hl", "FOR BLACK WOMEN")], ["EVERYBODY DOES", ("emoji", "raised_hands")]])],
            heroes=["100% yes.", "1.2 years earlier.", "more severe symptoms,", "10 years,", "need to be acknowledged", "everybody's going to do better."],
            emoji=[("100% yes.", "100", "tl"), ("from data that we have.", "test_tube", "tr"), ("1.2 years earlier.", "hourglass_flowing_sand", "tl"), ("more severe symptoms,", "hot_face", "tr"),
                   ("10 years,", "calendar", "tl"), ("6.5", "scales", "tr"), ("need to be acknowledged", "eyes", "tl"), ("everybody's going to do better.", "sparkles", "tr")],
            mood=dict(bpm=84, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    3: dict(hook=[["HYSTERECTOMY."], [("hl", "NO MENOPAUSE?")], ["NOT SO FAST", ("emoji", "thinking_face")]],
            rehooks=[("take", 2, [["OVARIES LEFT IN?"], [("hl", "MENOPAUSE COMES")], ["~2 YEARS EARLIER", ("emoji", "hourglass_flowing_sand")]]),
                     ("take", 3, [["UTERUS AND OVARIES"], [("hl", "OUT AT ONCE?")], ["“OVER THE CLIFF”", ("emoji", "warning")]])],
            heroes=["No, that's not the case.", "take your ovaries out", "two years earlier", "surgical menopause.", "over the cliff", "the next day you don't."],
            emoji=[("not the case.", "no_entry_sign", "tl"), ("take your ovaries out", "hospital", "tr"), ("Studies have shown", "test_tube", "tl"), ("two years earlier", "hourglass_flowing_sand", "tr"),
                   ("surgical menopause.", "stethoscope", "tl"), ("over the cliff", "warning", "tr"), ("the next day you don't.", "hushed", "tl")],
            mood=dict(bpm=90, prog=["C", "G", "Am", "F"], style="groove")),
    4: dict(hook=[["WHY IS WEIGHT"], [("hl", "LANDING ON")], ["YOUR BELLY?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["ESTROGEN HELPS"], [("hl", "DISTRIBUTE FAT")], ["THEN IT SHIFTS", ("emoji", "dna")]]),
                     ("take", 2, [["POOR SLEEP"], [("hl", "MAKES IT HARDER")], ["TO LOSE WEIGHT", ("emoji", "sleeping")]]),
                     ("take", 3, [["IT'S NOT THAT"], [("hl", "YOU'RE BROKEN")], ["YOUR BODY IS CHANGING", ("emoji", "heart")]])],
            heroes=["gaining weight", "distribution of fat.", "redistribution of fat", "disturbances in our sleep.", "difficult to lose weight.", "you're broken,"],
            emoji=[("gaining weight", "thinking_face", "tl"), ("distribution of fat.", "dna", "tr"), ("redistribution of fat", "warning", "tl"), ("disturbances in our sleep.", "sleeping", "tr"),
                   ("lose weight.", "scales", "tl"), ("you're broken,", "pleading_face", "tr"), ("going through a change", "seedling", "tl")],
            mood=dict(bpm=88, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    5: dict(hook=[["30 SYMPTOMS."], [("hl", "IS IT")], ["MENOPAUSE?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["30 THINGS"], [("hl", "ON ONE LIST")], ["AND THERE'S MORE", ("emoji", "eyes")]]),
                     ("take", 2, [["TO DATE: 100+"], [("hl", "SYMPTOMS")], ["ESTROGEN RECEPTORS", ("emoji", "dna")]])],
            heroes=["frozen shoulder,", "night sweats,", "30 things", "70 other ones.", "changes in estrogen.", "estrogen receptors all throughout our body."],
            emoji=[("frozen shoulder,", "weary", "tl"), ("night sweats,", "cold_sweat", "tr"), ("mood swings,", "dizzy_face", "tl"), ("hair loss,", "face_with_spiral_eyes", "tr"),
                   ("heart palpitations.", "heartbeat", "tl"), ("30 things", "memo", "tr"), ("70 other ones.", "eyes", "tl"), ("changes in estrogen.", "test_tube", "tr"),
                   ("estrogen receptors", "dna", "tl")],
            mood=dict(bpm=92, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    6: dict(hook=[["DOCTOR DISMISSING"], [("hl", "YOUR SYMPTOMS?")], ["TRY THIS", ("emoji", "point_down")]],
            rehooks=[("take", 1, [["SAY HOW IT AFFECTS"], [("hl", "YOUR LIFE")], ["NOT JUST THE SYMPTOM", ("emoji", "clipboard")]]),
                     ("take", 2, [["GO IN"], [("hl", "PREPARED")], ["BRING THE DETAILS", ("emoji", "memo")]]),
                     ("take", 3, [["TRACK YOUR"], [("hl", "PERIODS")], ["IN NUMBERS", ("emoji", "calendar")]]),
                     ("take", 4, [["STILL GETTING"], [("hl", "PUSHBACK?")], ["FIND SOMEONE ELSE", ("emoji", "door")]])],
            heroes=["mention the impact", "as prepared as you can.", "this number of days", "heard, listened to, and understood.", "time to find somebody else."],
            emoji=[("dismisses my symptoms?", "face_with_rolling_eyes", "tl"), ("the impact", "mag", "tr"), ("as prepared as you can.", "clipboard", "tl"), ("has shortened.", "calendar", "tr"),
                   ("this number of days", "memo", "tl"), ("heard, listened to,", "ear", "tr"), ("somebody else.", "door", "tl")],
            mood=dict(bpm=94, prog=["C", "G", "Am", "F"], style="groove")),
    7: dict(hook=[["AM I"], [("hl", "GOING CRAZY?")], ["OR IS IT MENOPAUSE?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["MANY WOMEN"], [("hl", "FIND EACH OTHER")], ["IN COMMUNITIES", ("emoji", "raised_hands")]]),
                     ("take", 2, [["A SAFE PLACE"], [("hl", "TO SHARE")], ["WHAT'S GOING ON", ("emoji", "shield")]]),
                     ("take", 3, [["SAY IT"], [("hl", "OUT LOUD")], ["GIVES OTHERS POWER", ("emoji", "mega")]])],
            heroes=["going crazy?", "related to menopause?", "communities of women,", "feel safe", "saying these things out loud", "you can't get help if you don't name it."],
            emoji=[("going crazy?", "dizzy_face", "tl"), ("related to menopause?", "thinking_face", "tr"), ("Facebook groups,", "computer", "tl"), ("feel safe", "shield", "tr"),
                   ("out loud", "mega", "tl"), ("get help", "key", "tr"), ("name it.", "sparkles", "tl")],
            mood=dict(bpm=86, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    8: dict(hook=[["IS MENOPAUSE"], [("hl", "ROBBING YOU?")], ["OR INTRODUCING YOU?", ("emoji", "thinking_face")]],
            rehooks=[("take", 1, [["“IT'S A"], [("hl", "BEAUTIFUL JOURNEY”")], ["CHOOSE TO LEARN", ("emoji", "cherry_blossom")]]),
                     ("take", 2, [["IT CAN BE"], [("hl", "THE BEST TIME")], ["OF YOUR LIFE", ("emoji", "sparkles")]])],
            heroes=["beautiful journey.", "mind shift", "learn what I like,", "a lot of fun", "the best time of your life."],
            emoji=[("robbing her", "thinking_face", "tl"), ("beautiful journey.", "cherry_blossom", "tr"), ("mind shift", "brain", "tl"), ("what I like,", "heart", "tr"),
                   ("set boundaries.", "shield", "tl"), ("a lot of fun", "joy", "tr"), ("the best time of your life.", "sparkles", "tl")],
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
               names=dict(guest=("DR. KUDZAI DOMBO", "DR. KUDZAI"), host=("ANDREA HARRISON", "ANDREA")))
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
    open(os.path.join(base, "meta.json"), "w").write(json.dumps({"id": f"short{sid}", "name": f"S4E7 Short {sid}: {short['slug']}"}))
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
