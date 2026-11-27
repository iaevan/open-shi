"""Audio mix for ICONIC: HER STORY.

narration beats (voice chain + level match) + CeCe soundbites (cut from the sample on silences)
+ three score cues crossfaded (cue A returns for the closing credits) ducked under speech
+ subtle synthesized sound design. Output: WORK/mix.wav (48 kHz stereo, -14 LUFS integrated).
"""
import json, os, subprocess, sys
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

SR = 48000
TL = json.load(open(f"{WORK}/timeline.json"))
DUR = TL["duration"]; N = int(DUR * SR) + SR
VOICE_DB = -20.5            # target active-speech RMS of narration and soundbites
VOICE_CHAIN = ("highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,"
               "acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92")
SB_CHAIN = ("highpass=f=90,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=1.5,"
            "acompressor=threshold=-24dB:ratio=2.0:attack=12:release=200:makeup=2,alimiter=limit=0.92")

def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None: cmd += ["-ss", f"{ss:.3f}"]
    if t is not None: cmd += ["-t", f"{t:.3f}"]
    cmd += ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).T.copy()

def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20
    fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)])
    db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]
    return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60

def fade(x, fi=.03, fo=.05):
    n = x.shape[1]; a, b = int(fi * SR), int(fo * SR)
    x = x.copy(); x[:, :a] *= np.linspace(0, 1, a); x[:, -b:] *= np.linspace(1, 0, b); return x

def place(buf, x, t0):
    i = int(round(t0 * SR)); j = min(buf.shape[1], i + x.shape[1])
    if j > i: buf[:, i:j] += x[:, :j - i]

def quietest(x, near, win=0.12):
    """sample index of the lowest-energy 10 ms frame within +-win of `near` seconds."""
    m = np.abs(x.mean(axis=0)); lo, hi = max(0, int((near - win) * SR)), min(len(m), int((near + win) * SR))
    hop = SR // 100; best, bi = 9, lo
    for i in range(lo, hi - hop, hop // 2):
        e = np.sqrt(np.mean(m[i:i + hop] ** 2))
        if e < best: best, bi = e, i
    return bi

# ---------------------------------------------------------------- dialogue
dialogue = np.zeros((2, N), np.float32); speech_mask = np.zeros(N, np.float32); info = {}
for seg in TL["segments"]:
    x = load(f"{BEATS_DIR}/{seg['id']}.mp3", chain=VOICE_CHAIN)
    g = np.clip(VOICE_DB - active_rms_db(x), -7, 7); x = fade(x * 10 ** (g / 20), .02, .06)
    place(dialogue, x, seg["t0"]); i = int(seg["t0"] * SR); speech_mask[i:i + x.shape[1]] = 1; info[seg["id"]] = round(float(g), 1)
sb_mask = np.zeros(N, np.float32)
for sb in TL["soundbites"]:
    a, b = sb["src"]; x = load(SAMPLE, ss=a - .4, t=(b - a) + .8, chain=SB_CHAIN)       # 0.4 s handles to snap onto silences
    i0 = quietest(x, .4, .12); i1 = quietest(x, .4 + (b - a), .12)
    x = x[:, i0:i1]; g = np.clip(VOICE_DB - active_rms_db(x), -8, 8); x = fade(x * 10 ** (g / 20), .03, .06)
    place(dialogue, x, sb["t0"]); i = int(sb["t0"] * SR); speech_mask[i:i + x.shape[1]] = 1; sb_mask[i:i + x.shape[1]] = 1
    info[sb["id"]] = dict(gain=round(float(g), 1), seconds=round(x.shape[1] / SR, 2))
print("voice gains (dB):", info)

# ---------------------------------------------------------------- music
def cue(name, gain_target=-20.0):
    x = load(f"{WORK}/music/{name}.mp3"); g = gain_target - active_rms_db(x, -50); return x * 10 ** (g / 20)
A, B, C = cue("A"), cue("B"), cue("C")
music = np.zeros((2, N), np.float32)
def put_cue(x, t0, fin, fout):
    x = x.copy(); a, b = int(fin * SR), int(fout * SR)
    if a: x[:, :a] *= np.linspace(0, 1, a) ** 1.5
    if b: x[:, -b:] *= np.linspace(1, 0, b) ** 1.5
    place(music, x, t0)
cards = {c["key"]: c for c in TL["cards"]}
t_B = 262.0; t_C = 434.0; t_A2 = TL["duration"] - 54.0
put_cue(A, 0, 3.0, 8.0); put_cue(B, t_B, 8.0, 8.0); put_cue(C, t_C, 8.0, 12.0)
put_cue(A[:, :int(60 * SR)], t_A2, 9.0, 4.0)
print(f"music: A 0-{len(A[0])/SR:.0f}  B {t_B:.0f}-{t_B+len(B[0])/SR:.0f}  C {t_C:.0f}-{t_C+len(C[0])/SR:.0f}  A-reprise {t_A2:.0f}-{DUR:.0f}")

# duck: loud-ish when nobody talks, well under speech; deeper under CeCe's own words
hop = SR // 20; nfr = N // hop
vad = np.array([speech_mask[i * hop:(i + 1) * hop].mean() > .3 for i in range(nfr)], np.float32)
sbv = np.array([sb_mask[i * hop:(i + 1) * hop].mean() > .3 for i in range(nfr)], np.float32)
target_db = -6.0 - 11.5 * vad - 4.0 * sbv                      # -6 dB free, -17.5 under narration, -21.5 under soundbites
def smooth_db(t, up=1.3, down=.30):                              # fast attack (down) / slow release (up), one-pole on a 20 Hz grid
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t):
        y += (ku if v > y else kd) * (v - y); out[i] = y
    return out
env_db = smooth_db(target_db); env = np.interp(np.arange(N) / SR, (np.arange(nfr) + .5) * hop / SR, 10 ** (env_db / 20)).astype(np.float32)
music *= env

# ---------------------------------------------------------------- sound design (quiet, synthesized)
rng = np.random.default_rng(11)
def band_noise(dur, lo, hi):
    n = int(dur * SR); x = rng.normal(0, 1, n)
    sos = signal.butter(3, [lo, hi], btype="band", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def riser(dur, peak=-24):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    x = band_noise(dur, 500, 7000) * t ** 2.2 + .35 * band_noise(dur, 120, 600) * t ** 1.5
    x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9) * 2.2; return np.vstack([x, x * .97]).astype(np.float32)
def hit(dur=3.2, f=52, peak=-17):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t * (1 + .5 * np.exp(-t * 6))) * np.exp(-t * 2.2) + .25 * band_noise(dur, 2500, 9000) * np.exp(-t * 3.0)
    x[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR)); x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x]).astype(np.float32)
def whoosh(dur=1.0, peak=-24):
    n = int(dur * SR); t = np.linspace(0, 1, n); x = band_noise(dur, 700, 5200) * np.sin(np.pi * t) ** 2
    x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x[::-1]]).astype(np.float32)
sfx = np.zeros((2, N), np.float32); log = []
def at(x, t, label): place(sfx, x, t); log.append((label, round(t, 1)))
tc = cards["title"]["t0"]; at(riser(1.6), tc + .0, "title riser"); at(hit(4.0, 49, -15), tc + 1.5, "title hit")
for k in ("c1", "c2", "c3", "c4"):
    t0 = cards[k]["t0"]; at(riser(1.0, -27), t0 + .0, f"{k} riser"); at(hit(2.6, 58, -20), t0 + 1.0, f"{k} hit")
t0 = cards["hope"]["t0"]; at(riser(.9, -27), t0, "hope riser"); at(hit(2.6, 58, -20), t0 + .9, "hope hit")
rv = next(s for s in TL["shots"] if s["kind"] == "reveal"); at(whoosh(1.1, -23), rv["cues"]["slide"] - .1, "cover whoosh")
te = cards["endtitle"]["t0"]; at(hit(4.2, 46, -17), te + .35, "end hit")
print("sfx:", log)

# ---------------------------------------------------------------- sum, polish, loudness
mix = dialogue * 1.0 + music + sfx
mix = np.tanh(mix * .9) / np.tanh(.9)                          # transparent safety soft-clip
mix = mix[:, :int(DUR * SR)]
from scipy.io import wavfile
raw = f"{WORK}/mix_raw.wav"
wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
# two-pass loudness normalisation: -14 LUFS integrated, -1.5 dBTP
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); print("measured:", {k: j[k] for k in ("input_i", "input_tp", "input_lra", "input_thresh")})
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", f"{WORK}/mix.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{WORK}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
tail = chk[chk.rindex("Summary:"):]; print(tail)
