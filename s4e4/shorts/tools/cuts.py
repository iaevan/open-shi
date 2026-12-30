"""Cut points for the S4E4 Shorts, found on the audio (not on the ASR word times).

Parakeet's word times abut and the last word of a sentence is often stamped late (it swallows the pause after it), so a cut on
them clips a word or leaks the next speaker's first syllable. Instead: the episode's loudness envelope (100 Hz) gives every real
pause (>= 70 ms below -52 dB); a sentence starts in the pause that ends nearest its first word and ends in the first pause that
begins after its last word has started sounding. Anything that finds no pause is flagged, and every finished cut is checked by
transcribing the cut audio again and comparing it with the transcript (shorts/tools/verify.py).
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ENV = os.path.join(ROOT, ".cache", "env100.npy")
WORDS = os.path.join(ROOT, "transcripts", "episode.json")
_db = None
_pauses = None
_words = None
_sents = None


def env():
    global _db
    if _db is None:
        _db = np.load(ENV)
    return _db


def pauses(thr=-52.0, min_len=7):
    global _pauses
    if _pauses is None:
        db = env()
        runs, i, n = [], 0, len(db)
        while i < n:
            if db[i] < thr:
                j = i
                while j < n and db[j] < thr:
                    j += 1
                if j - i >= min_len:
                    runs.append((i / 100.0, j / 100.0))
                i = j
            else:
                i += 1
        _pauses = runs
    return _pauses


def words():
    global _words
    if _words is None:
        _words = json.load(open(WORDS))
    return _words


def sentences():
    """Sentences as (first_word_index, last_word_index); a sentence ends at a word ending in . ? !"""
    global _sents
    if _sents is None:
        w, out, a = words(), [], 0
        for i, x in enumerate(w):
            if x["text"].endswith((".", "?", "!")):
                out.append((a, i))
                a = i + 1
        if a < len(w):
            out.append((a, len(w) - 1))
        _sents = out
    return _sents


def text_of(a, b):
    w, s = words(), sentences()
    return " ".join(x["text"] for x in w[s[a][0]:s[b][1] + 1])


def cut_range(a, b):
    """(cut_in, cut_out, flags) for sentences a..b inclusive."""
    w, s = words(), sentences()
    first, last = w[s[a][0]], w[s[b][1]]
    P = pauses()
    flags = []
    S = first["start"]
    cand = [p for p in P if S - 0.7 <= p[1] <= S + 0.35]
    if cand:
        p = min(cand, key=lambda q: abs(q[1] - S))
        cin = max(p[1] - 0.07, p[0] + 0.02)
    else:
        cin = S - 0.06
        flags.append(f"no pause before first word ({S:.2f})")
    L, E = last["start"], last["end"]
    cand = [p for p in P if p[0] >= L + 0.15 and p[0] <= E + 0.45]
    if cand:
        p = cand[0]
        cout = p[0] + min(0.13, (p[1] - p[0]) * 0.55)
    else:
        cout = E - 0.02
        flags.append(f"no pause after last word ({L:.2f}-{E:.2f})")
    return round(float(cin), 3), round(float(cout), 3), flags
