"""Captions (SRT + WebVTT) for the 30-second Episode Five trailer, at the film times of trailer5_spec.py: the host's lines, the sung hook, Tina Knowles's
own words (The Oprah Podcast) and the host's question.  The host's words and Tina's are also typed on screen (the paper strip and the transcript slip);
these files are for platforms that take a caption file (YouTube, Facebook, LinkedIn).
  python3 make_trailer_captions5.py <out_dir>"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trailer5_spec as S

TAIL = .6                                                            # a caption stays this long after its last word starts (cut short by the next one)
def cues():
    out = []
    for g in S.caption_groups():
        out.append([g[0][0] - .05, g[-1][0] + TAIL, " ".join(w for _, w in g)])
    out.insert(4, [S.DROP, S.J2 - .1, "♪ Unapologetically iconic, her fire divine ♪"])              # the vocal version's chorus (trailer5_spec.MUSIC)
    tw = S.words("tina")
    out.insert(5, [tw[0][0] - .05, tw[-1][0] + TAIL, "TINA KNOWLES: “" + " ".join(w for _, w in tw) + "”"])
    out.sort(key=lambda c: c[0])
    for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .05)
    return [(round(a, 3), round(b, 3), t) for a, b, t in out]
def ts(t, vtt=False):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
BREAK_AFTER = ("iconic,", "70", "years")                             # sense breaks: after the lyric's comma, "...I am 70 / and I just learned...", "best years / have to be"
def split(t):                                                       # two lines: at a sense break if there is one, else balanced by characters
    if len(t) < 44: return t
    w = t.split(); ks = [i + 1 for i, x in enumerate(w[:-1]) if x in BREAK_AFTER]
    k = ks[0] if ks else min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return " ".join(w[:k]) + "\n" + " ".join(w[k:])
def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); C = cues()
    for a, b, t in C: assert 0 <= a < b <= S.DUR, (a, b, t)
    for (a, b, _), (c, d, _) in zip(C, C[1:]): assert b <= c, (b, c)
    open(f"{out}/ICONIC-E05-trailer-30s.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{split(t)}\n\n" for i, (a, b, t) in enumerate(C, 1)))
    open(f"{out}/ICONIC-E05-trailer-30s.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{split(t)}\n\n" for a, b, t in C))
    for a, b, t in C: print(f"{a:6.2f} {b:6.2f}  {t}")
if __name__ == "__main__": main()
