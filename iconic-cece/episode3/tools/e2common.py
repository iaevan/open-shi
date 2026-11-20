"""Shared paths, helpers and word-timing lookup for the Episode Two (Viola Davis) builder."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from common import *            # palette, fonts (PF/PFI/MS/MM/MB), draw_tracked, text_w, W/H/FPS  (Episode One's helpers)
EP = f"{WORK}/ep3"             # Episode Three (Marla Gibbs): assets + outputs live under $ICONIC_WORK/ep3
PH = f"{EP}/ph"                # photos: RGB PNGs, screenshot margins cropped
AUD_A, AUD_B = f"{EP}/audio/intro.mp3", f"{EP}/audio/full_trim.mp3"       # full_trim = the Full recording from 2:01.7 (the opening chapter that repeats the cold open is dropped; asr_full.json is shifted to match)
LEAD = dict(A=0.6, B=0.8)      # seconds of picture + music before the first spoken word
TAIL = dict(A=1.2, B=9.5)      # and after the last one (B: room for the closing credits card while the song plays out)

def pid(p):
    if p.startswith("L_"): return p                                     # curated stills from the new library (tools/lib_prep.py)
    return f"IMG_54{p}" if p[0] == "0" else f"IMG_53{p}"      # ids in story.py: 67..99 = IMG_5367..5399,  00..03 = IMG_5400..5403

def norm(w): return re.sub(r"[^a-z0-9']+", "", w.lower().replace("’", "'"))
class Words:
    """ASR words of one narration file, as FILM times: film = L + raw + the length of every interview insert (gap) that comes before the word.
    Anchors are resolved in reading order (a moving cursor) so repeated phrases stay unambiguous."""
    def __init__(self, path, L=0.0, gaps=()):
        d = json.load(open(path)); self.dur = d["duration"]; self.L = L; self.gaps = sorted(gaps, key=lambda g: g["raw"])
        self.raw = [(t, norm(x), x) for s in d["segments"] for t, x in s["words"] if norm(x)]
        self.w = [(self.tf(t), n) for t, n, _ in self.raw]; self.cur = 0
    def tf(self, t): return self.L + t + sum(g["dur"] for g in self.gaps if g["raw"] <= t)         # raw narration time -> film time
    def find(self, phrase, skip=0, peek=False):
        p = [norm(x) for x in phrase.split() if norm(x)]; n = len(p); hits = 0
        for i in range(self.cur, len(self.w) - n + 1):
            if [self.w[i + j][1] for j in range(n)] == p:
                if hits == skip:
                    if not peek: self.cur = i
                    return self.w[i][0], i
                hits += 1
        raise KeyError(f"anchor not found after word {self.cur}: {phrase!r}")
    def t(self, phrase, skip=0, peek=False): return self.find(phrase, skip, peek)[0]
    def t_after(self, phrase, t_min):
        """film time of the first occurrence of `phrase` at or after film time t_min (does not touch the cursor)"""
        p = [norm(x) for x in phrase.split() if norm(x)]; n = len(p)
        for i in range(len(self.w) - n + 1):
            if self.w[i][0] >= t_min - 0.05 and [self.w[i + j][1] for j in range(n)] == p: return self.w[i][0]
        raise KeyError(f"anchor {phrase!r} not found after {t_min:.1f} s")
    def raw_t(self, phrase, skip=0):
        """raw (narration-file) start time of a phrase, searched from the start of the file"""
        c = self.cur; self.cur = 0
        try: return self.raw[self.find(phrase, skip, peek=True)[1]][0]
        finally: self.cur = c
    def end(self, phrase, skip=0):
        """end time of the last word of `phrase` (start of the following word, or +0.35 s)"""
        t, i = self.find(phrase, skip, peek=True); n = len([x for x in phrase.split() if norm(x)]); j = i + n
        return self.w[j][0] if j < len(self.w) else self.w[-1][0] + .35
    def punct(self, i): return re.search(r"[.,?!;:]*$", self.raw[i][2]).group(0)

# order of the finished film: "intro_first" = intro sting, cold open, chapters, credits, outro sting (default);  "cold_open_first" = cold open, intro sting, chapters, credits, outro
ORDER = os.environ.get("ICONIC_ORDER", "intro_first")
def film_starts(a_dur, i_dur):
    """(film time where part A starts, where part B starts)"""
    return (i_dur, i_dur + a_dur) if ORDER == "intro_first" else (0.0, a_dur + i_dur)
