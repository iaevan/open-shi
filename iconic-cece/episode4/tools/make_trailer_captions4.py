"""Captions (SRT + WebVTT) for the 30-second Episode Four trailer: the host's lines, B. Smith's own words (NPR, 2009) and the narration, at the film times of trailer4_spec.py.
The trailer has the same words burned in (kinetic type); these are for platforms that take a caption file (YouTube, Facebook, LinkedIn).
  python3 make_trailer_captions4.py <out_dir>"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trailer4_spec as S
vf = S.vf
CUES = [
    (vf("q", 0.00), vf("q", 2.85), "There’s something special about the holiday season."),
    (vf("t", 3.00), vf("t", 5.62), "It’s a time when we gather around the table,"),
    (vf("r", 5.62), vf("r", 7.50), "reconnect with the people we love,"),
    (vf("map", 364.88), vf("map", 368.30), "B. SMITH: “…a map, and then you take that map and you go where you want to go with it.”"),
    (vf("end", 520.70), vf("end", 525.45), "…a sense of occasion, and a place in the story of how we live."),
]
def ts(t, vtt=False):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
def split(t):                                                       # two lines balanced by characters, not by word count
    if len(t) < 44: return t
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return " ".join(w[:k]) + "\n" + " ".join(w[k:])
def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    open(f"{out}/ICONIC-E04-trailer-30s.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{split(t)}\n\n" for i, (a, b, t) in enumerate(CUES, 1)))
    open(f"{out}/ICONIC-E04-trailer-30s.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{split(t)}\n\n" for a, b, t in CUES))
    for a, b, t in CUES: print(f"{a:6.2f} {b:6.2f}  {t}")
    for (a, b, _), (c, d, _) in zip(CUES, CUES[1:]): assert b <= c, (b, c)
if __name__ == "__main__": main()
