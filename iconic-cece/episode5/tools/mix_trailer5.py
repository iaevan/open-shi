"""Sound of the 30-second Episode Five trailer -> $EP/trailer/trailer_mix.wav (48 kHz stereo, exactly 30.000 s, -14 LUFS integrated, true peak <= -1.5 dBTP).
  python3 mix_trailer5.py
Music: the official theme, joined only at bar lines (trailer5_spec.MUSIC; the two versions are different arrangements and are never layered): the instrumental
to its own stop bar, the vocal version's first chorus on the downbeat after it ("Unapologetically iconic, her fire divine"), then its last break, return and
final hit.  Voices: the host (the episode's cleaning chain and level), Tina Knowles from The Oprah Podcast (levelled to the host); the music ducked under them.
Sound effects: sfx-kit (CC0), each placed by its own sync point, and the episode's ElevenLabs sewing machine under the end card's stitch."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
import numpy as np
from scipy.io import wavfile
from e5common import EP, SFXKIT
import trailer5_spec as S

SR = 48000; N = int(round(S.DUR * SR)); OUT = f"{EP}/trailer"
VOICE_DB = -20.5; DUCK_DB = 11.0; MUSIC_DB = -19.0
VOICE_CHAIN = "highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92"
INTERVIEW_CHAIN = "highpass=f=90,afftdn=nf=-30,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=1.4,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=200:makeup=2,alimiter=limit=0.92"

def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.4f}"] if ss is not None else []) + (["-t", f"{t:.4f}"] if t is not None else []) + ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()
def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20; fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)]); db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]
    return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60
def place(buf, x, t0):
    i = int(round(t0 * SR))
    if i < 0: x = x[:, -i:]; i = 0
    j = min(buf.shape[1], i + x.shape[1])
    if j > i: buf[:, i:j] += x[:, :j - i]
def fade(x, fi=.012, fo=.012, eq=False):
    x = x.copy(); a, b = min(int(fi * SR), x.shape[1]), min(int(fo * SR), x.shape[1])
    if a: x[:, :a] *= np.sin(np.linspace(0, np.pi / 2, a)) if eq else np.linspace(0, 1, a)
    if b: x[:, -b:] *= np.cos(np.linspace(0, np.pi / 2, b)) if eq else np.linspace(1, 0, b)
    return x
def smooth_db(t, up, down):
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t): y += (ku if v > y else kd) * (v - y); out[i] = y
    return out

# ------------------------------------------------------------------ voices
dlg = np.zeros((2, N + SR), np.float32); host_gain = None
for name, v in S.VOICE.items():
    chain = INTERVIEW_CHAIN if v.get("lvl") else VOICE_CHAIN
    seg = load(v["file"], ss=v["a"], t=v["b"] - v["a"], chain=chain)
    if v.get("lvl"): g = float(np.clip(VOICE_DB - active_rms_db(seg), -10, 10))
    else:
        if host_gain is None: full = load(v["file"], chain=chain); host_gain = float(np.clip(VOICE_DB - active_rms_db(full), -8, 8)); del full      # the episode's level for the host
        g = host_gain
    seg = fade(seg * 10 ** (g / 20), .015, .12); place(dlg, seg, v["film"]); print(f"voice {name}: film {v['film']:.2f}-{v['film'] + seg.shape[1] / SR:.2f} s, gain {g:+.1f} dB")
dlg = dlg[:, :N]

# ------------------------------------------------------------------ music: joined at bar lines, never layered
src = {"inst": load(S.INST), "voc": load(S.VOC)}
g_v = MUSIC_DB - active_rms_db(src["voc"][:, int(57.96 * SR):int(63.53 * SR)])                     # the chorus sets the level
g_i = MUSIC_DB - 2.0 - active_rms_db(src["inst"][:, int(45.97 * SR):int(56.6 * SR)])               # the verse sits 2 dB under it, so the drop lifts
gain = {"voc": g_v, "inst": g_i}; music = np.zeros((2, N + SR), np.float32); PRE = .03
for k, (t0, t1, f, off) in enumerate(S.MUSIC):
    a = t0 + off - (PRE if k else 0.0); b = t1 + off + (PRE if k + 1 < len(S.MUSIC) else 0.0)
    x = src[f][:, max(0, int(a * SR)):int(b * SR)] * 10 ** (gain[f] / 20)
    x = fade(x, .45 if k == 0 else PRE, PRE if k + 1 < len(S.MUSIC) else .25, eq=True); place(music, x, t0 - (PRE if k else 0.0))
    print(f"music {k}: {f} {a:.3f}-{b:.3f} s at film {t0:.3f}-{t1:.3f} (gain {gain[f]:+.1f} dB)")
music = music[:, :N]
hop = SR // 20; nfr = N // hop; vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.3 * 20); vad = np.maximum.reduce([np.roll(vad, s_) for s_ in range(-k, k + 1)])
env_db = smooth_db(-DUCK_DB * vad, up=.5, down=.12); ta = (np.arange(nfr) + .5) * hop / SR
for a_, b_ in ((S.DROP - .02, S.J2 - .05), (S.HIT - .02, S.DUR)): env_db[(ta >= a_) & (ta <= b_)] = 0.0             # the drop and the final hit land at full level
env = np.interp(np.arange(N) / SR, (np.arange(nfr) + .5) * hop / SR, 10 ** (env_db / 20)).astype(np.float32); music *= env

# ------------------------------------------------------------------ sound effects
KIT = {s["id"]: s for s in json.load(open(f"{SFXKIT}/sounds.json"))["sounds"]}
OWN = {"SEW": (f"{EP}/sfx_el/sew4.mp3", "highpass=f=120,lowpass=f=5200", 0.0)}
cache = {}
def sfx_clip(name, trim):
    key = (name, trim)
    if key not in cache:
        if name in OWN: path, chain, sync = OWN[name]
        else: s = KIT[name]; path, chain, sync = f"{SFXKIT}/{s['file']}", None, s["sync"]["at"]
        x = load(path, chain=chain)
        if trim: x = fade(x[:, :int((sync + trim) * SR)], 0, min(.25, trim * .4))
        pk = np.abs(x).max() + 1e-9; cache[key] = (fade(x * (10 ** (-3 / 20) / pk), .002, .006), sync)
    return cache[key]
sfx = np.zeros((2, N + 3 * SR), np.float32)
for t, name, db, trim in S.SFX:
    x, sync = sfx_clip(name, trim); place(sfx, x * 10 ** (db / 20), t - sync)
sfx = sfx[:, :N]; print(f"sfx: {len(S.SFX)} cues")

# ------------------------------------------------------------------ master
mix = dlg + music + sfx; mix = np.tanh(mix * .9) / np.tanh(.9)
raw = f"{OUT}/trailer_mix_raw.wav"; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); print("measured:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra")})
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af + ",apad", "-t", f"{S.DUR:.3f}", "-ar", str(SR), "-c:a", "pcm_s16le", f"{OUT}/trailer_mix.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{OUT}/trailer_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(chk[chk.rindex("Summary:"):])
