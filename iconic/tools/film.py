"""Shared setup for the ICONIC: Her Story (CeCe Winans) film: paths, palette, the voice timeline, and word anchors.

`Anchors` maps a phrase of a narration beat (as written in script.py) to a time on the film's clock. The script's words are aligned with the
words heard in the finished narration (a second transcription, out/narration_words.json) so a picture can change exactly on "Tiny Desk" or
"She stepped back" instead of at a guessed offset.
"""
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script  # noqa: E402

WORK = os.environ.get("ICONIC_WORK", "/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/iconic")
REPO = os.path.dirname(HERE)
FPS = 30
W, H = 1920, 1080

# HOPE: plum / magenta / gold on cream and a deep ink
PLUM = "#4A0F3F"
MAGENTA = "#B02A7A"
GOLD = "#E3BC70"
CREAM = "#F6F0E4"
INK = "#0E060C"

SAMPLE = os.path.join(WORK, "video", "cece.mp4")
IMAGES = os.path.join(WORK, "images")
OUT = os.path.join(WORK, "out")
BUILD = os.path.join(WORK, "build")


def timeline():
    return json.load(open(os.path.join(OUT, "timeline.json")))


def norm_tokens(text):
    text = text.lower().replace("-", " ").replace("’", "'")
    return [t for t in re.findall(r"[a-z0-9']+", text) if t]


def _key(t):
    return re.sub(r"[^a-z0-9]", "", t)


BEAT_TEXT = {i: t for _, _, items in script.CHAPTERS for i, t in items if i != "BITE"}


class Anchors:
    def __init__(self):
        self.tl = timeline()
        self.words = json.load(open(os.path.join(OUT, "narration_words.json")))
        self.beats = {e["id"]: e for e in self.tl["events"] if e["kind"] == "beat"}
        self.cache = {}

    def _beat(self, bid):
        if bid in self.cache:
            return self.cache[bid]
        ev = self.beats[bid]
        t0, t1 = ev["t0"] - 0.15, ev["t0"] + ev["dur"] + 0.15
        heard = [w for w in self.words if t0 <= w["start"] < t1]
        stoks = norm_tokens(BEAT_TEXT[bid])
        htoks = [_key(w["text"]) for w in heard]
        sm = difflib.SequenceMatcher(None, [_key(t) for t in stoks], htoks, autojunk=False)
        times = [None] * len(stoks)
        for a, b, n in sm.get_matching_blocks():
            for k in range(n):
                times[a + k] = heard[b + k]["start"]
        # fill gaps: linear between neighbours
        known = [i for i, v in enumerate(times) if v is not None]
        if not known:
            known = []
            for i in range(len(stoks)):
                times[i] = ev["t0"] + ev["dur"] * i / max(1, len(stoks))
        else:
            for i in range(len(stoks)):
                if times[i] is None:
                    lo = max([k for k in known if k < i], default=None)
                    hi = min([k for k in known if k > i], default=None)
                    if lo is None:
                        times[i] = times[hi] - 0.28 * (hi - i)
                    elif hi is None:
                        times[i] = times[lo] + 0.28 * (i - lo)
                    else:
                        times[i] = times[lo] + (times[hi] - times[lo]) * (i - lo) / (hi - lo)
        self.cache[bid] = (stoks, times)
        return self.cache[bid]

    def at(self, bid, phrase, nth=0):
        """Start time of the nth occurrence of `phrase` in beat `bid`."""
        stoks, times = self._beat(bid)
        ptoks = norm_tokens(phrase)
        hits = [i for i in range(len(stoks) - len(ptoks) + 1) if stoks[i:i + len(ptoks)] == ptoks]
        if len(hits) <= nth:
            raise KeyError(f"{bid}: phrase {phrase!r} (#{nth}) not found in {' '.join(stoks)}")
        return round(times[hits[nth]], 2)

    def end_of(self, bid, phrase, nth=0):
        stoks, times = self._beat(bid)
        ptoks = norm_tokens(phrase)
        hits = [i for i in range(len(stoks) - len(ptoks) + 1) if stoks[i:i + len(ptoks)] == ptoks]
        i = hits[nth] + len(ptoks)
        if i < len(stoks):
            return round(times[i], 2)
        ev = self.beats[bid]
        return round(ev["t0"] + ev["dur"], 2)


if __name__ == "__main__":
    a = Anchors()
    for bid in sys.argv[1:]:
        stoks, times = a._beat(bid)
        print(bid, a.beats[bid]["t0"], a.beats[bid]["dur"])
        print("  " + "  ".join(f"{t}@{x:.1f}" for t, x in zip(stoks, times)))
