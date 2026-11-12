#!/usr/bin/env python3
"""Build the S4E5 Shorts as HyperFrames projects (shorts/short<N>/).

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
    1: dict(hook=[["DESIGN IS"], [("hl", "NOT DECOR,")], ["IT'S BIOLOGY", ("emoji", "dna")]],
            heroes=["not decor,", "it's biology.", "affecting you chemically.", "It measurably is.", "different lighting temperature,", "alert and productive and focused."],
            emoji=[("design is not decor,", "house", "tl"), ("it's biology.", "dna", "tr"), ("sensory thing", "brain", "tl"), ("chemically.", "test_tube", "tr"), ("It measurably is.", "100", "tl"),
                   ("heart rate can spike.", "heartbeat", "tr"), ("go into a room", "door", "tl"), ("Sleep.", "sleeping", "tr"), ("lighting temperature,", "bulb", "tl"),
                   ("level of sound,", "loud_sound", "tr"), ("home office,", "computer", "tl"), ("alert and productive and focused.", "zap", "tr")],
            mood=dict(bpm=82, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="calm")),
    2: dict(hook=[["WHY SOME"], [("hl", "ROOMS STRESS")], ["YOU OUT", ("emoji", "cold_sweat")]],
            heroes=["felt calm,", "shoulders dropped,", "I gotta go.", "turn off,", "it's different."],
            emoji=[("felt at ease,", "relieved", "tl"), ("tuned for you.", "musical_note", "tr"), ("another room,", "door", "tl"), ("a little stressed,", "weary", "tr"),
                   ("a little sweaty,", "cold_sweat", "tl"), ("I gotta go.", "see_no_evil", "tr"), ("someone else's house,", "house", "tl"), ("to be entertained,", "tada", "tr"),
                   ("you want to turn off,", "sleeping", "tl"), ("with yourself.", "yellow_heart", "tr")],
            mood=dict(bpm=88, prog=["C", "G", "Am", "F"], style="groove")),
    3: dict(hook=[["OVERSTIMULATED"], ["AT THE", ("hl", "TABLE?")], ["TRY THIS", ("emoji", "christmas_tree")]],
            heroes=["excuse me,", "sit your butt right down.", "honor yourself.", "transfer to other people", "and that's okay.", "step away."],
            emoji=[("overstimulated.", "dizzy_face", "tl"), ("sit your butt right down.", "face_with_rolling_eyes", "tr"), ("whole nother level.", "fire", "tl"), ("honor yourself.", "yellow_heart", "tr"),
                   ("worked up,", "weary", "tl"), ("a little tense,", "hushed", "tr"), ("in your car", "car", "tl"), ("and that's okay.", "relieved", "tr"), ("one tip,", "bulb", "tl"),
                   ("step away.", "double_vertical_bar", "tr")],
            mood=dict(bpm=90, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    4: dict(hook=[["HOLIDAY DINNER"], [("hl", "TOO LOUD?")], ["DO THIS", ("emoji", "point_down")]],
            heroes=["conversation zones.", "tablecloth", "noise dampening.", "volume of the music.", "too loud,", "twinkling lights"],
            emoji=[("conversation zones.", "speech_balloon", "tl"), ("pair of chairs", "chair", "tr"), ("control for the sound.", "mute", "tl"), ("hard surfaces.", "no_entry_sign", "tr"),
                   ("noise dampening.", "hushed", "tl"), ("music selection,", "musical_note", "tr"), ("too loud,", "loud_sound", "tl"), ("twinkling lights", "sparkles", "tr"),
                   ("a lot of movement.", "dizzy_face", "tl")],
            mood=dict(bpm=96, prog=["Am9", "Fmaj9", "Cmaj9", "G69"], style="groove")),
    5: dict(hook=[["YOU HAVE MORE"], ["THAN", ("hl", "5 SENSES")], ["NO, REALLY", ("emoji", "eyes")]],
            heroes=["five senses.", "up to 53,", "eight primary ones.", "feel balanced?", "inside and internally?", "from the inside out?"],
            emoji=[("five senses.", "raised_hand", "tl"), ("up to 53,", "exploding_head", "tr"), ("eight primary ones.", "eight", "tl"), ("vestibular,", "dizzy", "tr"), ("feel balanced?", "scales", "tl"),
                   ("orientation to objects", "compass", "tr"), ("inside and internally?", "anatomical_heart", "tl"), ("nauseous?", "nauseated_face", "tr"), ("Do you feel hot?", "hot_face", "tl"),
                   ("from the inside out?", "brain", "tr")],
            mood=dict(bpm=92, prog=["Fmaj9", "G69", "Am9", "Cmaj9"], style="groove")),
    6: dict(hook=[["AUNTIE JONI VS"], [("hl", "COUSIN LARRY?")], ["USE PLACE CARDS", ("emoji", "sweat_smile")]],
            heroes=["place cards down.", "Be the host.", "direct traffic.", "aunt and uncle's room.", "which auntie and uncle you put together,"],
            emoji=[("Auntie Joni", "see_no_evil", "tl"), ("Cousin Larry,", "grimacing", "tr"), ("place cards down.", "memo", "tl"), ("Be the host.", "crown", "tr"), ("direct traffic.", "traffic_light", "tl"),
                   ("children's table.", "baby", "tr"), ("aunt and uncle's room.", "house", "tl"), ("Like all y'all go in there.", "joy", "tr"), ("put together,", "sweat_smile", "tl"),
                   ("place cards can be helpful.", "raised_hands", "tr")],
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
    open(os.path.join(base, "meta.json"), "w").write(json.dumps({"id": f"short{sid}", "name": f"S4E5 Short {sid}: {short['slug']}"}))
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
