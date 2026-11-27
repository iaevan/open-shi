"""Intro / outro audio cut from the series' official theme ("She Is Unapologetically Iconic").
usage: python3 make_audio_official.py <intro|outro> <out.wav>

 intro  = the sung hook, three repeats of "Un-a-pol-o-get-i-cal-ly  I-CON-IC" from the vocal version (final chorus), cut in the gap before the first "un".
          The animation is timed to the syllables (see ICO_T / HER_T / PULSES in sting_template.html).
 outro  = the instrumental version from the last chorus groove, through the breakdown and the return, to the final hit and ring-out - no voice
          competing with the end-screen elements.
Cut points were found with ASR token timings + onset detection (see music/README.md)."""
import subprocess, sys
import numpy as np, scipy.io.wavfile as wav
SR = 48000; kind, out = sys.argv[1], sys.argv[2]; M = __file__.rsplit("/", 1)[0] + "/music/official/"
CUT = {"intro": (M + "theme_vocal.m4a", 163.75, 8.4, 0.06, 0.65),          # file, start (s), length (s), fade-in (s), fade-out (s)
       "outro": (M + "theme_instrumental.mp3", 169.85, 12.8, 0.012, 0.9)}
src, t0, dur, fin, fout = CUT[kind]
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64); N = int(dur * SR); a = np.vstack([a, np.zeros((max(0, N - len(a)), 2))])[:N]
a[: int(fin * SR)] *= np.linspace(0, 1, int(fin * SR))[:, None] ** 1.5
fo = np.ones(N); i0 = N - int(fout * SR); fo[i0:] = np.linspace(1, 0, N - i0) ** 1.6; a *= fo[:, None]
a = a / max(1e-9, np.abs(a).max()) * .85
wav.write(out, SR, (np.clip(a, -1, 1) * 32767).astype(np.int16)); print(kind, f"{src.rsplit('/', 1)[1]} {t0}s +{dur}s")
