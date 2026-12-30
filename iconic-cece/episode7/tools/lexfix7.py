"""Kokoro v1.0 (sherpa-onnx) skips any word its lexicon lacks, and the lexicon has no inflected forms ("requires", "lived", "questions").
This writes an extra lexicon for the Episode Seven script: each missing word is built from its stem's phonemes plus the regular -s / -ed / -ies / possessive ending, and a few names by hand.
  python3 -I lexfix7.py <narration_script.txt> <lexicon-us-en.txt> <out_extra_lexicon.txt>"""
import re, sys
src, lex, out = sys.argv[1:4]
L = {}
for ln in open(lex, encoding="utf-8"):
    p = ln.rstrip("\n").split(" ")
    if len(p) > 1 and p[0] not in L: L[p[0]] = p[1:]
HAND = {"patricia": "p ə t ɹ ˈ ɪ ʃ ə", "miz": "m ˈ ɪ z", "williams": "w ˈ ɪ l j ə m z", "lived": "l ˈ ɪ v d", "lives": "l ˈ ɪ v z"}
SIB = {"s", "z", "ʃ", "ʒ", "ʧ", "ʤ"}; VOICELESS = {"p", "t", "k", "f", "θ"}
def last(ph): return next((x for x in reversed(ph) if x not in ("ˈ", "ˌ")), "")
def s_form(ph):
    l = last(ph); return ph + (["ɪ", "z"] if l in SIB else ["s"] if l in VOICELESS else ["z"])
def d_form(ph):
    l = last(ph); return ph + (["ɪ", "d"] if l in ("t", "d") else ["t"] if l in VOICELESS or l in ("s", "ʃ", "ʧ") else ["d"])
def derive(w):
    if w in HAND: return HAND[w].split()
    if w.endswith("'s") and w[:-2] in L: return s_form(L[w[:-2]])
    if w.endswith("ies") and w[:-3] + "y" in L:
        ph = L[w[:-3] + "y"]; return ph + ["z"]                          # ...ɾ i  ->  ...ɾ i z
    if w.endswith("es") and w[:-2] in L: return s_form(L[w[:-2]])
    if w.endswith("s") and w[:-1] in L: return s_form(L[w[:-1]])
    if w.endswith("ed") and w[:-1] in L: return d_form(L[w[:-1]])        # lived -> live + d
    if w.endswith("ed") and w[:-2] in L: return d_form(L[w[:-2]])
    return None
words = sorted(set(re.findall(r"[a-z']+", open(src, encoding="utf-8").read().lower().replace("’", "'"))))
words += ["miz", "pat's", "patricia"]
extra = {}; miss = []
for w in sorted(set(words)):
    w = w.strip("'")
    if not w or w in L: continue
    ph = derive(w)
    if ph: extra[w] = ph
    else: miss.append(w)
with open(out, "w", encoding="utf-8") as f:
    for w, ph in extra.items(): f.write(f"{w} {' '.join(ph)}\n")
print("added", len(extra), "still missing", miss)
