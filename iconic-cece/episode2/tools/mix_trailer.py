"""Sound of the 30-second Episode Two trailer -> $EP/trailer_mix.wav (48 kHz stereo, 30.000 s, -14 LUFS integrated, true peak <= -1.5 dBTP).
  python3 mix_trailer.py [out.wav]
Music: the official theme.  Instrumental version (file 1.81-10.61 s) for the first 8.8 s, then the vocal version from its final chorus (file 161.11 s) to the end: the
two are joined on a bar line (see trailer_spec.py) and never layered.  Voice: Cheryl Pullins (the two episode recordings, same cleaning chain and level as the film),
Viola Davis (IV1: "you are invisible." / "Nobody sees you."), the music ducked under every voice.  A few quiet synthesised sounds glue the cuts (riser into the drop, impacts)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from e2common import EP, HERE
import trailer_spec as S

SR = 48000; N = int(S.DUR * SR)
M = os.path.join(HERE, "..", "..", "sting", "music", "official"); INST, VOCAL = f"{M}/theme_instrumental.mp3", f"{M}/theme_vocal.m4a"
VOICE_DB = -20.5; DUCK_DB = 12.0
VOICE_CHAIN = ("highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92")
INTERVIEW_CHAIN = ("highpass=f=90,afftdn=nf=-30,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=1.4,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=200:makeup=2,alimiter=limit=0.92")

def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()
def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20; fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)])
    db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]; return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60
def place(buf, x, t0):
    i = int(round(t0 * SR)); j = min(buf.shape[1], i + x.shape[1])
    if j > i: buf[:, i:j] += x[:, :j - i]
def fades(x, fi=.012, fo=.012):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:, :a] *= np.linspace(0, 1, a)
    if b: x[:, -b:] *= np.linspace(1, 0, b)
    return x
def smooth_db(t, up, down):
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t): y += (ku if v > y else kd) * (v - y); out[i] = y
    return out

# ------------------------------------------------------------------ voices
dlg = np.zeros((2, N + SR), np.float32); levels = {}
for name, v in S.VOICE.items():
    path = f"{EP}/audio/{v['file']}"
    if v["file"] not in levels:                                                                # same cleaning chain and loudness as the film: levelled over the whole recording
        full = load(path, chain=VOICE_CHAIN); levels[v["file"]] = float(np.clip(VOICE_DB - active_rms_db(full), -8, 8)); del full
    seg = load(path, ss=v["a"], t=v["b"] - v["a"], chain=VOICE_CHAIN) * 10 ** (levels[v["file"]] / 20)
    seg = fades(seg, .012, .25 if name == "not" else .06); place(dlg, seg, v["film"]); print(f"voice {name}: film {v['film']:.2f}-{v['film'] + seg.shape[1] / SR:.2f} s, gain {levels[v['file']]:+.1f} dB")
iv = load(f"{EP}/clips/IV1.wav", chain=INTERVIEW_CHAIN); gi = float(np.clip(VOICE_DB - active_rms_db(iv), -10, 10)); iv = iv * 10 ** (gi / 20); print(f"Viola IV1 gain {gi:+.1f} dB, {iv.shape[1] / SR:.2f} s")
for (a, b), at in ((S.IV_A, S.IV_AT_A), (S.IV_B, S.IV_AT_B)):
    seg = fades(iv[:, int(a * SR):int(b * SR)], .03, .06); place(dlg, seg, at); print(f"Viola {a}-{b}: film {at:.2f}-{at + seg.shape[1] / SR:.2f} s")
dlg = dlg[:, :N]

# ------------------------------------------------------------------ music: instrumental -> (bar line) -> vocal version
inst = load(INST, ss=S.INST[0], t=S.INST[1] - S.INST[0]); voc = load(VOCAL, ss=S.VOC0, t=S.DUR - (S.J - .07) + .3)
g_inst = float(np.clip(active_rms_db(voc[:, int((S.J - S.J + .1) * SR):int(9.5 * SR)]) - active_rms_db(inst[:, int(3.9 * SR):]), -6, 6))     # match groove level of the two versions
print(f"instrumental gain {g_inst:+.1f} dB to match the vocal version")
music = np.zeros((2, N + SR), np.float32); place(music, fades(inst * 10 ** (g_inst / 20), .02, .05), 0.0); place(music, fades(voc, .07, .05), S.J - .07); music = music[:, :N]

# ducking under every voice (attack 0.12 s, release 0.45 s); the instants of the drop, the return and the hit stay un-ducked
hop = SR // 20; nfr = N // hop; vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.35 * 20); vad = np.maximum.reduce([np.roll(vad, s_) for s_ in range(-k, k + 1)])
tgt = -DUCK_DB * vad
env_db = smooth_db(tgt, up=.45, down=.12); env = np.interp(np.arange(N) / SR, (np.arange(nfr) + .5) * hop / SR, 10 ** (env_db / 20)).astype(np.float32); music = music * env

# ------------------------------------------------------------------ quiet synthesised glue
rng = np.random.default_rng(5)
def band_noise(dur, lo, hi): return signal.sosfilt(signal.butter(3, [lo, hi], btype="band", fs=SR, output="sos"), rng.normal(0, 1, int(dur * SR)))
def hit(dur=3.0, f=52, peak=-22):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * f * t * (1 + .5 * np.exp(-t * 6))) * np.exp(-t * 2.2) + .25 * band_noise(dur, 2500, 9000) * np.exp(-t * 3.0)
    x[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR)); x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x]).astype(np.float32)
def riser(dur=1.7, peak=-24):                      # rising noise sweep: band-pass centre 400 Hz -> 7 kHz, level swelling
    n = int(dur * SR); t = np.linspace(0, 1, n); nz = rng.normal(0, 1, n); out = np.zeros(n); blk = 2048
    for i in range(0, n, blk):
        fc = 400 * (7000 / 400) ** t[min(i, n - 1)]; sos = signal.butter(2, [fc * .7, min(fc * 1.4, 20000)], btype="band", fs=SR, output="sos"); out[i:i + blk] = signal.sosfilt(sos, nz[i:i + blk])
    out *= t ** 2.2; out[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR)); out *= 10 ** (peak / 20) / (np.abs(out).max() + 1e-9); return np.vstack([out, out[::-1]]).astype(np.float32)
def suck(dur=.7, peak=-28):                        # reverse-style swell into the breakdown
    n = int(dur * SR); t = np.linspace(0, 1, n); x = band_noise(dur, 900, 6000) * t ** 3; x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x[::-1]]).astype(np.float32)
def chime(f=1318, dur=1.8, peak=-31):
    t = np.arange(int(dur * SR)) / SR; x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in [(1, 1, 3.0), (2.76, .3, 6), (5.4, .12, 10)]); x[:int(.003 * SR)] *= np.linspace(0, 1, int(.003 * SR)); x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x]).astype(np.float32)
sfx = np.zeros((2, N + 3 * SR), np.float32)
place(sfx, riser(1.7, -25), S.J - 1.7); place(sfx, hit(2.4, 50, -23), S.J)
place(sfx, suck(.7, -29), S.BREAK0 - .65)
place(sfx, hit(1.6, 46, -26), S.RETURN)
place(sfx, hit(2.8, 48, -22), S.HIT + .06); place(sfx, chime(1318, 1.8, -31), S.HIT + .30)
sfx = sfx[:, :N]

mix = dlg + music + sfx
mix[:, -int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))                                        # last quarter second to silence
raw = os.path.join(EP, "trailer_mix_raw.wav"); wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
stems = dict(dlg=dlg, music=music, sfx=sfx)
np.savez_compressed(os.path.join(EP, "trailer_stems.npz"), **{k_: v.astype(np.float16) for k_, v in stems.items()})

# ------------------------------------------------------------------ two-pass loudness normalisation: -14 LUFS, true peak -1.5 dBTP
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(EP, "trailer_mix.wav")
p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1]); print("pass 1:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra", "input_thresh")})
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
      f"alimiter=limit=0.84:level=disabled,apad=whole_dur={S.DUR},atrim=0:{S.DUR}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out], check=True); print("wrote", out)
