"""Captions (SRT + WebVTT) for the 30-second Episode Three trailer: Cheryl Pullins' lines and Marla Gibbs' own words, at the film times of trailer3_spec.py.
The trailer has the same words burned in (kinetic type); these are for platforms that take a caption file (YouTube, Facebook, LinkedIn).
  python3 make_trailer_captions3.py <out_dir>"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trailer3_spec as S
vf = S.vf
CUES = [
    (vf("q", 0.00), vf("q", 2.62), "What does it take to become unforgettable?"),
    (vf("tl", 50.18), vf("tl", 53.56), "Marla Gibbs didn’t follow Hollywood’s traditional timeline."),
    (vf("nx", 57.52), vf("nx", 59.66), "…talent has no expiration date…"),
    (S.IV_AT_Q, S.IV_AT_Q + S.IV_Q[1] - S.IV_Q[0], "MARLA GIBBS: “Do you think it’s too late?”"),
    (S.IV_AT_A, S.IV_AT_A + S.IV_A[1] - S.IV_A[0] + .1, "“Are you still breathing?”"),
    (S.IV_AT_B, S.IV_AT_B + S.IV_B[1] - S.IV_B[0] + .15, "“Then it’s not too late.”"),
    (vf("end", 1327.10), vf("end", 1331.02), "…a woman whose story reminds us that it’s never too late."),
]
def ts(t, vtt=False):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    def split(t):                                                   # two lines balanced by characters, not by word count
        if len(t) < 44: return t
        w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
        return " ".join(w[:k]) + "\n" + " ".join(w[k:])
    open(f"{out}/ICONIC-E03-trailer-30s.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{split(t)}\n\n" for i, (a, b, t) in enumerate(CUES, 1)))
    open(f"{out}/ICONIC-E03-trailer-30s.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{split(t)}\n\n" for a, b, t in CUES))
    for a, b, t in CUES: print(f"{a:6.2f} {b:6.2f}  {t}")
    for (a, b, _), (c, d, _) in zip(CUES, CUES[1:]): assert b <= c, (b, c)
if __name__ == "__main__": main()
