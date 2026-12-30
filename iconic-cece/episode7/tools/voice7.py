"""Cheryl's recorded opening voiceover -> narration beats 0-7 and the title-slot line.
The supplied file ("Opening Voiceover", 66.8 s, one take) is cut at the silences between its paragraphs (Parakeet gives the paragraph starts; the cut is the quietest 40 ms just before each start),
each beat is trimmed to its speech with a short pad, and written as narr/bNN.wav.  Beats 8 and later stay the stand-in voice until recordings arrive; any beat can be replaced the same way.
  python3 -I voice7.py <opening_voiceover.mp3> <narr_dir>"""
import json, subprocess, sys, wave
import numpy as np
src, nd = sys.argv[1:3]; SR = 44100
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
T = len(x) / SR
# paragraph starts, from Parakeet on this very file (token times), in the order of beats 0..7 and then the title line
STARTS = [0.00, 3.68, 13.92, 17.04, 30.96, 38.08, 51.28, 53.04, 59.52]
hop = int(.01 * SR); rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)]); db = 20 * np.log10(rms + 1e-9)
floor = np.percentile(db, 8); thr = max(floor + 14, -50); print(f"noise floor {floor:.1f} dB, speech threshold {thr:.1f} dB")
def quietest(a, b):
    """centre (s) of the quietest 40 ms between a and b"""
    i0, i1 = int(max(0, a) * 100), int(min(T, b) * 100) - 4; best = min(range(i0, i1), key=lambda i: db[i:i + 4].mean()); return (best + 2) / 100
cuts = [0.0] + [quietest(s - .9, s - .02) for s in STARTS[1:]] + [T]
def tight(a, b, pad=.14):
    i0, i1 = int(a * 100), int(b * 100); sp = [i for i in range(i0, min(i1, len(db))) if db[i] > thr]
    return max(a, sp[0] / 100 - pad), min(b, sp[-1] / 100 + .06 + pad)
def write(path, a, b):
    seg = x[int(a * SR):int(b * SR)].copy(); n = int(.006 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    return len(seg) / SR
J = json.load(open(f"{nd}/beats.json")); out = []
for i in range(9):
    a, b = tight(cuts[i], cuts[i + 1]); d = write(f"{nd}/b{i:02d}.wav" if i < 8 else f"{nd}/title.wav", a, b); out.append((a, b, d)); print(i if i < 8 else "title", f"{a:6.2f}-{b:6.2f}  {d:5.2f} s")
for i in range(8): J["beats"][i].update(file=f"b{i:02d}.wav", dur=round(out[i][2], 3), voice="cheryl-opening")
J["title_line"] = dict(file="title.wav", dur=round(out[8][2], 3), text="I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat.")
J["voice"] = "Beats 0-7 and the title line: the supplied opening voiceover (Cheryl's Voice, ElevenLabs). Beats 8 and later: Kokoro-82M stand-in (Apache-2.0) until recordings arrive."
json.dump(J, open(f"{nd}/beats.json", "w"), indent=1); print("written")
