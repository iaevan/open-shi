#!/usr/bin/env python3
"""Build the S4E4 Shorts as HyperFrames projects (shorts/short<N>/).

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
CFG = {
    1: dict(hook=[["WHY YOU WAKE"], ["UP AT", ("hl", "1-4 AM")], ["EVERY NIGHT", ("emoji", "sleeping")]],
            heroes=["one and four", "calm morning,", "start at night.", "phone right by our head.", "Doesn't quite work that way."],
            emoji=[("one and four", "alarm_clock", "tr"), ("Maybe they have", "thought_balloon", "tl"), ("Replaying", "thought_balloon", "tr"), ("calm morning,", "sunrise", "tl"),
                   ("start at night.", "crescent_moon", "tr"), ("phone", "iphone", "tl"), ("brain on high alert.", "brain", "tr"), ("scrolling in the dark", "see_no_evil", "tl"),
                   ("restorative sleep.", "zzz", "tr")],
            mood=dict(bpm=80, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    2: dict(hook=[["LABS ARE", ("hl", "NORMAL")], ["BUT YOU STILL"], ["FEEL OFF?", ("emoji", "test_tube")]],
            heroes=["dismissed", "doesn't mean it's normal.", "doesn't mean you are fine.", "Holy Spirit wisdom", "what is my body actually saying?"],
            emoji=[("something's not right", "thinking_face", "tl"), ("dismissed", "weary", "tr"), ("labs are normal,", "test_tube", "tl"), ("doesn't mean it's normal.", "x", "tr"),
                   ("labs look fine", "mag", "tl"), ("doesn't mean you are fine.", "white_check_mark", "tr"), ("Holy Spirit wisdom", "pray", "tl"), ("honor that.", "sparkles", "tr"),
                   ("my body", "hushed", "tl")],
            mood=dict(bpm=90, prog=["C", "G", "Am", "F"], style="groove")),
    3: dict(hook=[["YOUR"], [("hl", "3 PM CRASH")], ["IS NOT RANDOM", ("emoji", "clock3")]],
            heroes=["3 p.m.?", "cravings", "skipped breakfast", "10 p.m.", "there's patterns."],
            emoji=[("digestion?", "doughnut", "tl"), ("sleep?", "sleeping", "tr"), ("brain fog", "brain", "tl"), ("3 p.m.?", "clock3", "tr"), ("cravings", "cookie", "tl"),
                   ("coffee sugar break", "coffee", "tr"), ("skipped breakfast", "weary", "tl"), ("phone call", "iphone", "tr"), ("didn't sleep.", "dizzy_face", "tl"),
                   ("patterns.", "bulb", "tr")],
            mood=dict(bpm=96, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="groove")),
    4: dict(hook=[["DO THIS"], [("hl", "BEFORE")], ["YOUR COFFEE", ("emoji", "coffee")]],
            heroes=["water before coffee,", "dehydrated from sleeping all night.", "but hydrate.", "when you wake up."],
            emoji=[("water before coffee,", "droplet", "tl"), ("water before coffee,", "coffee", "tr"), ("Water, water, water,", "potable_water", "tl"), ("sleeping all night.", "sleeping", "tr"),
                   ("Solomon", "crown", "tl"), ("hydrate.", "sparkles", "tr"), ("first thing in the morning", "sunrise", "tl"), ("That's really good.", "raised_hands", "tr")],
            mood=dict(bpm=98, prog=["C", "G", "Am", "F"], style="groove")),
    5: dict(hook=[["“HOW ARE YOU?”", ("emoji", "sweat_smile")], [("hl", "“MAINTAINING.”")]],
            heroes=["I'm maintaining.", "I'm surviving.", "badge of honor.", "functioning and flourishing."],
            emoji=[("maintaining.", "sweat_smile", "tr"), ("exhausted.", "weary", "tl"), ("I'm surviving.", "melting_face", "tr"), ("everybody laughs.", "see_no_evil", "tl"),
                   ("badge of honor.", "crown", "tr"), ("going through the motions,", "battery", "tl"), ("flourishing.", "seedling", "tr")],
            mood=dict(bpm=92, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    6: dict(hook=[["PUSHING"], ["THROUGH IS"], [("hl", "NOT LEADERSHIP")]],
            heroes=["not leadership.", "not sustainable.", "depletion", "precursor to burnout."],
            emoji=[("hard way.", "weary", "tl"), ("leadership.", "crown", "tr"), ("sustainable.", "warning", "tl"), ("depletion", "low_battery", "tr"), ("badge of honor", "muscle", "tl"),
                   ("burnout.", "fire", "tr")],
            mood=dict(bpm=84, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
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
    dur = round(info["dur"] + 0.45, 3)   # a beat of tail so the last word is not clipped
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
    cfg = dict(id=sid, dur=dur, color=short["color"], accent=short["accent"], hook=cfgx["hook"], words=words, groups=groups, emoji=emoji, takes=info["takes"], voice_dur=info["dur"])
    for h in cfgx["hook"]:
        for t in h:
            if isinstance(t, tuple) and t[0] == "emoji":
                used.add(t[1])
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
    open(os.path.join(base, "meta.json"), "w").write(json.dumps({"id": f"short{sid}", "name": f"S4E4 Short {sid}: {short['slug']}"}))
    os.makedirs(os.path.join(assets, "emoji"), exist_ok=True)
    for name in used:
        shutil.copy(os.path.join(ROOT, "shorts", "emoji", name + ".png"), os.path.join(assets, "emoji", name + ".png"))
    for name in ("gsap.min.js", "logo.png"):
        shutil.copy(os.path.join(ROOT, "project_template", name), os.path.join(assets, name))
    # sound effects: a hook slam, a swipe on every cut, a tick when the speaker changes, a slam on hero lines, a bell on the last one, the end pill
    sfx += [(0.02, "boom", 0.9), (0.08, "swipe", 0.8)]
    prev = None
    for i, t in enumerate(info["takes"]):
        if i:
            sfx.append((t["m0"] - 0.16, "swipe" if i % 2 else "swipe_down", 0.85))
            sfx.append((t["m0"] + 0.01, "tick", 1.0))
        if prev and prev != t["who"]:
            sfx.append((t["m0"] + 0.05, "ding", 0.55))
        prev = t["who"]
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
