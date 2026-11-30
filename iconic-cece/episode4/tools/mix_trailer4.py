"""Sound of the 30-second Episode Four trailer -> $EP/trailer/trailer_mix.wav (48 kHz stereo, 30.000 s, -14 LUFS integrated).  python3 mix_trailer4.py
Music: the official theme.  Instrumental (file 1.81-10.61 s) for the first 8.8 s, then the vocal version from its final chorus (file 161.11 s) to the end, joined on a bar line (trailer4_spec.py), never layered.
Voices: the host's cold open and the narration (same cleaning chain and level as the film), B. Smith's own words from the 2009 NPR conversation; the music ducked under every voice.
Sound effects: five REAL catalogue sounds downloaded from the Higgsfield / Epidemic Sound library for this video ($EP/trailer_sfx), none generated."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
import numpy as np
from e4common import EP, SRC, A_MP3, B_MP3, HERE
import trailer4_spec as S
SR = 48000; N = int(S.DUR * SR); SFXD = f"{EP}/trailer_sfx"; OUT = f"{EP}/trailer"
M = os.path.join(HERE, "..", "..", "sting", "music", "official"); INST, VOCAL = f"{M}/theme_instrumental.mp3", f"{M}/theme_vocal.m4a"
FILES = {"A": A_MP3, "B": B_MP3, "N": f"{SRC}/audio/V03_b_smith_npr_weekend_edition_healthy_southern_2009.mp3"}
VOICE_DB = -20.5; DUCK_DB = 12.0
VOICE_CHAIN = "highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92"
INTERVIEW_CHAIN = "highpass=f=90,afftdn=nf=-30,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=1.4,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=200:makeup=2,alimiter=limit=0.92"
def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()
def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20; fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)]); db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]
    return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60
def place(buf, x, t0):
    i = int(round(t0 * SR)); j = min(buf.shape[1], i + x.shape[1])
    if j > i and i >= 0: buf[:, i:j] += x[:, :j - i]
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
    path = FILES[v["file"]]; chain = INTERVIEW_CHAIN if v["file"] == "N" else VOICE_CHAIN
    seg = load(path, ss=v["a"], t=v["b"] - v["a"], chain=chain)
    if v["file"] != "N":
        if v["file"] not in levels: full = load(path, chain=chain); levels[v["file"]] = float(np.clip(VOICE_DB - active_rms_db(full), -8, 8)); del full
        g = levels[v["file"]]
    else: g = float(np.clip(VOICE_DB - active_rms_db(seg), -10, 10))
    seg = fades(seg * 10 ** (g / 20), .012, .08); place(dlg, seg, v["film"]); print(f"voice {name}: film {v['film']:.2f}-{v['film'] + seg.shape[1] / SR:.2f} s, gain {g:+.1f} dB")
dlg = dlg[:, :N]
# ------------------------------------------------------------------ music: instrumental -> (bar line) -> vocal version
inst = load(INST, ss=S.INST[0], t=S.INST[1] - S.INST[0]); voc = load(VOCAL, ss=S.VOC0, t=S.DUR - (S.J - .07) + .3)
g_inst = float(np.clip(active_rms_db(voc[:, int(.1 * SR):int(9.5 * SR)]) - active_rms_db(inst[:, int(3.9 * SR):]), -6, 6)); print(f"instrumental gain {g_inst:+.1f} dB")
music = np.zeros((2, N + SR), np.float32); place(music, fades(inst * 10 ** (g_inst / 20), .02, .05), 0.0); place(music, fades(voc, .07, .05), S.J - .07); music = music[:, :N]
hop = SR // 20; nfr = N // hop; vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.35 * 20); vad = np.maximum.reduce([np.roll(vad, s_) for s_ in range(-k, k + 1)])
env_db = smooth_db(-DUCK_DB * vad, up=.45, down=.12); env = np.interp(np.arange(N) / SR, (np.arange(nfr) + .5) * hop / SR, 10 ** (env_db / 20)).astype(np.float32); music = music * env
# ------------------------------------------------------------------ real sound effects
sfx = np.zeros((2, N + 3 * SR), np.float32); cache = {}
for e in S.SFX:
    x = load(f"{SFXD}/{e['name']}.mp3")
    if e.get("tail"): x = x[:, -int(e["dur"] * SR):]; x = fades(x, .02, .03); at = e["t"] - e["dur"]
    else: x = x[:, :int(e["dur"] * SR)]; x = fades(x, .004, min(.6, e["dur"] * .45)); at = e["t"]
    x = x * (10 ** (-3 / 20) / (np.abs(x).max() + 1e-9)) * 10 ** (e["db"] / 20); place(sfx, x, at); print(f"sfx {e['name']} at {at:.2f} s {e['db']} dB")
sfx = sfx[:, :N]
mix = dlg + music + sfx; mix[:, -int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
os.makedirs(OUT, exist_ok=True); raw = f"{OUT}/trailer_mix_raw.wav"; from scipy.io import wavfile; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1]); print("pass 1:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra")})
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
      f"alimiter=limit=0.78:level=disabled:attack=3:release=40,apad=whole_dur={S.DUR},atrim=0:{S.DUR}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", f"{OUT}/trailer_mix.wav"], check=True); print("wrote", f"{OUT}/trailer_mix.wav")
