"""Apple emoji for the Shorts: the Apple artwork from the `emoji-datasource-apple` npm package (64 px), upscaled 2x (Lanczos) to
128 px so stickers up to ~140 px stay clean on the 1080 px canvas. The package is not in git; install it once:

    npm i emoji-datasource-apple@15       # in any scratch folder, then set EMOJI_PKG to its node_modules/emoji-datasource-apple

    python3 -I shorts/tools/emoji.py      ->  shorts/emoji/<name>.png for every name in NAMES

Skin-tone variants are chosen where a person or hand is shown (medium-dark, 1F3FE, to match the audience).
"""
import json
import os
import sys

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "emoji"))
PKG = os.environ.get("EMOJI_PKG", "/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/s4e4/emoji/node_modules/emoji-datasource-apple")
TONE = "1F3FE"

NAMES = ["sleeping", "crescent_moon", "alarm_clock", "brain", "iphone", "thought_balloon", "sparkles", "zzz", "bed",
         "test_tube", "stethoscope", "white_check_mark", "x", "thinking_face", "pray", "mag", "clipboard",
         "clock3", "coffee", "doughnut", "memo", "bulb", "face_with_spiral_eyes", "cookie", "dizzy_face",
         "droplet", "sunrise", "sunny", "potable_water", "raised_hands", "cup_with_straw", "glass_of_milk",
         "sweat_smile", "melting_face", "face_exhaling", "palm_tree", "seedling", "cherry_blossom", "wave",
         "fire", "low_battery", "no_entry_sign", "crown", "muscle", "warning", "stop_sign", "battery", "see_no_evil",
         "yellow_heart", "100", "point_down", "arrow_forward", "heart", "relieved", "weary", "hushed", "star-struck", "zap", "hourglass_flowing_sand",
         # S4E5
         "dna", "house", "door", "loud_sound", "mute", "computer", "grimacing", "cold_sweat", "face_with_rolling_eyes", "car", "double_vertical_bar", "musical_note",
         "christmas_tree", "chair", "eyes", "raised_hand", "exploding_head", "eight", "dizzy", "scales", "compass", "anatomical_heart", "nauseated_face",
         "hot_face", "joy", "baby", "traffic_light", "speech_balloon", "heartbeat", "tada", "knife_fork_plate",
         # S4E6
         "rotating_light", "hospital", "speaking_head_in_silhouette", "zipper_mouth_face", "repeat", "microphone", "mega", "dart", "key", "ambulance", "rocket", "calendar",
         "shield", "pleading_face", "sob", "lock", "unlock", "handshake", "mountain", "ladder", "briefcase", "ear", "money_with_wings",
         # S4E8
         "gift", "military_medal", "star", "latin_cross", "flag-us", "gem", "mirror", "unicorn_face", "cricket", "ear", "bouquet"]


def build(names=NAMES):
    os.makedirs(OUT, exist_ok=True)
    data = json.load(open(os.path.join(PKG, "emoji.json")))
    by = {}
    for e in data:
        for n in e["short_names"]:
            by[n] = e
    missing = []
    for n in names:
        e = by.get(n)
        if not e:
            missing.append(n)
            continue
        uni = e["unified"]
        sv = e.get("skin_variations") or {}
        if TONE in sv:
            uni = sv[TONE]["unified"]
        src = os.path.join(PKG, "img", "apple", "64", uni.lower() + ".png")
        if not os.path.exists(src):
            missing.append(n + " (no image)")
            continue
        im = Image.open(src).convert("RGBA").resize((128, 128), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
        im.save(os.path.join(OUT, n + ".png"))
    return missing


if __name__ == "__main__":
    miss = build()
    print("built", len(NAMES) - len(miss), "emoji;", "missing:", miss)
