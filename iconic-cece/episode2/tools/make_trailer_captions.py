"""Captions (SRT + WebVTT) for the 30-second Episode Two trailer: Cheryl Pullins' two lines and Viola Davis' two sentences, at the film times of trailer_spec.py.
The trailer also has the same words burned in (kinetic type), so these are for platforms that take a caption file (YouTube, Facebook, LinkedIn).
  python3 make_trailer_captions.py <out_dir>"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trailer_spec as S
V = S.VOICE
def film(name, raw): return V[name]["film"] + (raw - V[name]["a"])                      # film time of a raw time in a voice cut
CUES = [
    (film("q", 6.60), film("q", 8.75), "What does it mean to be seen?"),
    (film("not", 9.60), film("not", 12.95), "Not simply noticed, not simply recognized,"),
    (film("not", 13.70), film("not", 15.30), "but truly seen."),
    (S.IV_AT_A + .06, S.IV_AT_A + 1.15, "“…you are invisible.”"),
    (S.IV_AT_B + .20, S.IV_AT_B + 1.90, "“Nobody sees you.”"),
    (film("end", 1086.60), film("end", 1091.05), "…finally recognizing the power of the woman you have always been."),
]
def ts(t, vtt=False):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"
def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    split = lambda t: t if len(t) < 44 else (lambda w: " ".join(w[:len(w) // 2]) + "\n" + " ".join(w[len(w) // 2:]))(t.split())
    open(f"{out}/ICONIC-E02-trailer-30s.en.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{split(t)}\n\n" for i, (a, b, t) in enumerate(CUES, 1)))
    open(f"{out}/ICONIC-E02-trailer-30s.en.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{split(t)}\n\n" for a, b, t in CUES))
    for a, b, t in CUES: print(f"{a:6.2f} {b:6.2f}  {t}")
if __name__ == "__main__": main()
