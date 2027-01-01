#!/usr/bin/env python3
"""Sound of the 30-second Episode Seven trailer -> 48 kHz stereo, exactly 30.000 s, -14 LUFS integrated, true peak <= -1.5 dBTP.
  python3 mix_trailer.py <narr_dir> <sfx-kit_dir> <out.wav>
Music: the official theme, joined only at bar lines (trailer_spec.MUSIC; the two versions are different arrangements and are never layered): the
instrumental to its own stop bar, the vocal version's chorus on the downbeat after it, then its last break, return and final hit.
Voice: five lines cut from the supplied narration recordings (Cheryl Pullins's voice), the music ducked under them.  Sound effects: sfx-kit (CC0),
each placed by its own sync point."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
import trailer_spec as S

NARR, KITDIR, OUT = sys.argv[1:4]
THEME = Path(__file__).resolve().parents[2] / "sting/music/official"
SR = 48000; N = int(round(S.DUR * SR))
VOICE_DB = -20.5; DUCK_DB = 11.0; MUSIC_DB = -19.0
VOICE_CHAIN = ("highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,"
               "acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92")


def load(path, chain=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()


def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20
    fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)]); act = fr[20 * np.log10(fr + 1e-9) > floor]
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


# ------------------------------------------------------------------ voice: every line brought to the same level, so none drops under the music
dlg = np.zeros((2, N + SR), np.float32); takes = {}
for name, f, a, b, t, text, _ in S.LINES:
    if f not in takes: takes[f] = load(f"{NARR}/{f}.wav", chain=VOICE_CHAIN)
    seg = takes[f][:, int(a * SR):int(b * SR)]; g = float(np.clip(VOICE_DB - active_rms_db(seg), -8, 8))
    seg = fade(seg * 10 ** (g / 20), .012, .08); place(dlg, seg, t)
    print(f"voice {name}: {t:.2f}-{t + seg.shape[1] / SR:.2f} s, gain {g:+.1f} dB")
dlg = dlg[:, :N]

# ------------------------------------------------------------------ music: joined at bar lines, never layered
src = {"inst": load(THEME / "theme_instrumental.mp3"), "voc": load(THEME / "theme_vocal.m4a")}
g_v = MUSIC_DB - active_rms_db(src["voc"][:, int(57.96 * SR):int(63.53 * SR)])                     # the chorus sets the level
g_i = MUSIC_DB - 2.0 - active_rms_db(src["inst"][:, int(45.97 * SR):int(56.6 * SR)])               # the verse sits 2 dB under it, so the drop lifts
gain = {"voc": g_v, "inst": g_i}; music = np.zeros((2, N + SR), np.float32); PRE = .03
for k, (t0, t1, f, off) in enumerate(S.MUSIC):
    a = t0 + off - (PRE if k else 0.0); b = t1 + off + (PRE if k + 1 < len(S.MUSIC) else 0.0)
    x = src[f][:, max(0, int(a * SR)):int(b * SR)] * 10 ** (gain[f] / 20)
    x = fade(x, .25 if k == 0 else PRE, PRE if k + 1 < len(S.MUSIC) else .25, eq=True); place(music, x, t0 - (PRE if k else 0.0))
    print(f"music {k}: {f} {a:.3f}-{b:.3f} s at {t0:.3f}-{t1:.3f} (gain {gain[f]:+.1f} dB)")
music = music[:, :N]
hop = SR // 20; nfr = N // hop
vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.3 * 20); vad = np.maximum.reduce([np.roll(vad, s) for s in range(-k, k + 1)])
env_db = smooth_db(-DUCK_DB * vad, up=.5, down=.12); ta = (np.arange(nfr) + .5) * hop / SR
for a, b in ((S.DROP - .02, S.J2 - .05), (S.HIT - .02, S.DUR)): env_db[(ta >= a) & (ta <= b)] = 0.0             # the drop and the final hit land at full level
env = np.interp(np.arange(N) / SR, ta, 10 ** (env_db / 20)).astype(np.float32); music *= env

# ------------------------------------------------------------------ sound effects
KIT = {s["id"]: s for s in json.load(open(f"{KITDIR}/sounds.json"))["sounds"]}
cache = {}


def sfx_clip(name, rate):
    if (name, rate) not in cache:
        s = KIT[name]
        x = load(f"{KITDIR}/{s['file']}", chain=None if rate == 1 else f"aresample={SR},asetrate={int(SR * rate)},aresample={SR}")
        pk = np.abs(x).max() + 1e-9; cache[name, rate] = (fade(x * (10 ** (-3 / 20) / pk), .002, .006), s["sync"]["at"] / rate)
    return cache[name, rate]


sfx = np.zeros((2, N + 3 * SR), np.float32)
for t, name, db, rate in S.SFX:
    x, sync = sfx_clip(name, rate); place(sfx, x * 10 ** (db / 20), t - sync)
sfx = sfx[:, :N]; print(f"sfx: {len(S.SFX)} cues")

# ------------------------------------------------------------------ master
mix = dlg + music + sfx; mix = np.tanh(mix * .9) / np.tanh(.9)
raw = OUT + ".raw.wav"; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
# one fixed gain and a limiter: nothing rides the level, so the silent bar before the drop stays silent and the drop still lifts
def loudness(path):
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = m[m.rindex("Summary:"):]
    return float(m.split("I:")[1].split()[0]), float(m.split("Peak:")[1].split()[0])


g = -14.0 - loudness(raw)[0]
for _ in range(4):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.78:attack=3:release=60:level=disabled,aresample={SR},apad",
                    "-t", f"{S.DUR:.3f}", "-c:a", "pcm_s16le", OUT], check=True)
    i, tp = loudness(OUT); print(f"gain {g:+.2f} dB -> {i:.1f} LUFS, true peak {tp:.1f} dBTP")
    if abs(i + 14.0) < .05: break
    g += -14.0 - i
Path(raw).unlink()
