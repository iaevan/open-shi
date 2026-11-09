"""Original sound design for the ICONIC: HER STORY stings, synthesised in numpy (no samples, no third-party music).
usage: python3 make_audio.py <intro|outro> <out.wav>      Events are timed to the animation in sting_template.html."""
import subprocess, sys
import numpy as np
from scipy.signal import fftconvolve
import scipy.io.wavfile as wav
SR = 48000; kind, out = sys.argv[1], sys.argv[2]; MUSIC = sys.argv[3] if len(sys.argv) > 3 else None   # optional: a real music track to conform instead of the built-in synth
DUR = {"intro": 8.4, "outro": 15.0}[kind]; N = int(DUR * SR); rng = np.random.default_rng(21)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)                   # MIDI -> Hz
NOTE = dict(D2=38, A2=45, B2=47, D3=50, E3=52, F3s=54, G3=55, A3=57, B3=59, D4=62, E4=64, F4s=66, G4=67, A4=69, B4=71, D5=74, E5=76, F5s=78, G5=79, A5=81, B5=83, D6=86, E6=88, F6s=90, A6=93, B6=95, D7=98)
def add(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); 
    if i >= N or i < 0: return
    n = min(len(sig), N - i); l = gain * np.cos((pan + 1) * np.pi / 4); r = gain * np.sin((pan + 1) * np.pi / 4)
    buf[i:i + n, 0] += sig[:n] * l; buf[i:i + n, 1] += sig[:n] * r
def bell(f, T=3.0, vel=1.0):                                      # glockenspiel / celesta-like additive bell
    t = np.arange(int(T * SR)) / SR; s = np.zeros_like(t)
    for r, a, tau in [(1, 1.0, 1.5), (2.0, .30, .8), (2.76, .22, .45), (4.07, .10, .25), (5.40, .07, .16)]:
        s += a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6.28)) * np.exp(-t / (tau * T / 3))
    s *= np.minimum(1, t / 0.004) * np.exp(-t / (T * .55)); return s * vel * .35
def pad(notes, T, att=2.0, rel=1.5, vel=1.0):                     # warm detuned additive pad
    t = np.arange(int(T * SR)) / SR; s = np.zeros_like(t)
    for n in notes:
        f = hz(n)
        for det in (-4, 0, 4):
            ff = f * 2 ** (det / 1200)
            for h, a in [(1, 1.0), (2, .45), (3, .22), (4, .10), (5, .05)]: s += a * np.sin(2 * np.pi * ff * h * t + rng.uniform(0, 6.28)) / h ** .2
    s *= (1 + .12 * np.sin(2 * np.pi * .23 * t)); env = np.minimum(1, t / att) ** 1.5 * np.minimum(1, (T - t) / rel) ** 1.5
    return s * env * vel * .035 / max(1, len(notes) / 3)
def boom(T=2.6, f0=78, f1=38):                                    # sub impact with a soft thump
    t = np.arange(int(T * SR)) / SR; ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .12)) / SR
    th = rng.normal(0, 1, len(t)) * np.exp(-t / .03); th = np.convolve(th, np.ones(40) / 40, "same")
    return (np.sin(ph) * np.exp(-t / .9) * .9 + th * .35) * np.minimum(1, t / .002)
def band_sweep(T, fc, bw, level=1.0):                             # smooth swept-noise (risers / whooshes) via overlap-add
    n = int(T * SR); hop, fr = 512, 2048; w = np.hanning(fr); y = np.zeros(n + fr); f = np.fft.rfftfreq(fr, 1 / SR)
    for k in range(0, n, hop):
        q = k / n; c = fc(q); b = bw(q); mag = np.exp(-0.5 * ((np.log(f + 1) - np.log(c)) / b) ** 2)
        spec = mag * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f))); y[k:k + fr] += np.fft.irfft(spec, fr) * w
    y = y[:n]; return y / (np.abs(y).max() + 1e-9) * level
def reverb(x, t60=2.4, pre=.02):
    L = int(t60 * 1.1 * SR); t = np.arange(L) / SR; env = np.exp(-6.9 * t / t60); outs = []
    for ch in range(2):
        ir = rng.normal(0, 1, L) * env; ir = np.convolve(ir, np.ones(6) / 6, "same"); ir[: int(pre * SR)] = 0; outs.append(fftconvolve(x[:, ch], ir)[:N])
    return np.stack(outs, 1) / 18.0
def chord_bells(names, t0, vel, T=4.0, spread=.035, pan=0.0):
    for i, nm in enumerate(names): add(wet, bell(hz(NOTE[nm]), T, vel), t0 + i * spread, 1.0, pan + rng.uniform(-.25, .25)); add(dry, bell(hz(NOTE[nm]), T, vel * .5), t0 + i * spread, 1.0, pan)

def load_music(path, start=0.0, dur=None, tempo=None, gain_db=0.0):     # decode with ffmpeg (optionally time-stretch, pitch preserved)
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(start)] + (["-t", str(dur)] if dur else []) + ["-i", path] + (["-af", f"atempo={tempo}"] if tempo else []) + ["-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64) * 10 ** (gain_db / 20)
def xfade(a, b, ms=6):                                                  # equal-power join of two clips
    n = int(ms / 1000 * SR); t = np.linspace(0, np.pi / 2, n)[:, None]; return np.concatenate([a[:-n], a[-n:] * np.cos(t) + b[:n] * np.sin(t), b[n:]])

if MUSIC and kind == "intro":
    HIT, LAND = 2.03, 3.29            # the track's big hit is at 2.04 s; the build before it is stretched so the hit lands on the title (3.3 s)
    pre = load_music(MUSIC, 0, HIT, tempo=HIT / LAND, gain_db=14)[: int(LAND * SR)]                      # quiet build, lifted so it is audible under the letter reveal
    pre *= np.minimum(1, np.arange(len(pre)) / (0.6 * SR))[:, None]
    m = xfade(pre, load_music(MUSIC, HIT, DUR - LAND + .2)); m = m[:N]; dry[: len(m)] += m
    add(dry, band_sweep(3.0, lambda q: 300 * 2 ** (4 * q ** 1.4), lambda q: 1.4, .5) * np.linspace(0, 1, int(3.0 * SR)) ** 2 * .22, 0.3, 0.35)     # faint riser (unpitched)
    add(dry, boom(2.6, 62, 49), 3.3, .30)                                                                   # sub hit under the orchestral hit (G1)
    add(dry, band_sweep(1.1, lambda q: 9000 * 2 ** (-3.3 * q), lambda q: .9, .22) * np.hanning(int(1.1 * SR)) * .5, 3.3, 0.0)   # glint whoosh
    fo = np.ones(N); i0 = int(7.7 * SR); fo[i0:] = np.linspace(1, 0, N - i0) ** 1.5
elif MUSIC and kind == "outro":
    m = load_music(MUSIC, 0.5, DUR)[:N]; m[: int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]; dry[: len(m)] += m   # drop the track's 0.5 s of lead-in silence
    fo = np.ones(N); i0 = int(13.4 * SR); fo[i0:] = np.linspace(1, 0, N - i0) ** 1.4
elif kind == "intro":
    add(wet, pad([NOTE[x] for x in ("D3", "A3", "D4", "F4s")], 7.6, 2.6, 1.6, 1.0), 0.0, 1.0, 0)
    add(dry, band_sweep(3.0, lambda q: 300 * 2 ** (4 * q ** 1.4), lambda q: 1.4, .5) * np.linspace(0, 1, int(3.0 * SR)) ** 2, 0.3, 0.35)              # riser to the impact
    for i, nm in enumerate(("D5", "E5", "F5s", "A5", "B5", "D6")):                                                                                      # ICONIC letters
        chord_bells([nm], 1.0 + .2 * i + .10, .55 + .06 * i, 2.6, 0, pan=-.4 + .16 * i)
    for j, nm in enumerate(("A5", "B5", "D6", "E6", "F6s", "A6", "B6", "D7")):                                                                          # HER STORY letters (sparkle)
        chord_bells([nm], 2.35 + .075 * j + .08, .22, 1.6, 0, pan=-.6 + .17 * j)
    add(dry, boom(), 3.3, .8); add(dry, np.sin(2 * np.pi * hz(NOTE["D2"]) * np.arange(int(3.5 * SR)) / SR) * np.exp(-np.arange(int(3.5 * SR)) / SR / 1.4) * .22, 3.3, 1.0)   # impact
    chord_bells(["D4", "A4", "D5", "F5s", "A5", "D6", "E6"], 3.3, .8, 5.0, .03)
    add(dry, band_sweep(1.1, lambda q: 9000 * 2 ** (-3.3 * q), lambda q: .9, .22) * np.hanning(int(1.1 * SR)), 3.3, 0.0)                                  # glint whoosh
    chord_bells(["A5", "D6"], 4.45, .5, 3.5, .06); chord_bells(["F5s", "A5", "F6s"], 5.5, .4, 3.2, .06)
    fo = np.ones(N); i0 = int(7.7 * SR); fo[i0:] = np.linspace(1, 0, N - i0) ** 1.5
else:
    add(wet, pad([NOTE[x] for x in ("D3", "A3", "D4", "E4", "F4s")], 4.2, 2.4, 1.2, 1.0), 0.0, 1.0)                                                     # D(add9)
    add(wet, pad([NOTE[x] for x in ("B2", "F3s", "A3", "D4")], 4.2, 1.2, 1.2, 1.0), 3.7, 1.0)                                                           # Bm7
    add(wet, pad([NOTE[x] for x in ("G3", "D4", "B4", "A4")], 4.2, 1.2, 1.2, 1.0), 7.4, 1.0)                                                            # G(add9)
    add(wet, pad([NOTE[x] for x in ("D3", "A3", "D4", "F4s", "A4")], 6.0, 1.2, 1.8, 1.1), 9.0, 1.0)                                                      # back home on D
    add(dry, band_sweep(1.6, lambda q: 5000 * 2 ** (-3 * q), lambda q: 1.0, .18) * np.hanning(int(1.6 * SR)), 0.4, 0.0)                                  # opening whoosh
    add(dry, boom(2.2, 70, 44), 1.4, .35)                                                                                                                  # soft ring pulse
    arp = {0: ("D5", "A5", "F5s", "E6"), 1: ("B4", "D5", "F5s", "A5"), 2: ("G4", "B4", "D5", "A5"), 3: ("D5", "F5s", "A5", "D6")}; k = 0
    for beat in np.arange(1.7, 12.4, .46):                                                                                                               # gentle arpeggio under the headline
        seg = min(3, int((beat - .0) // 3.7)); nm = arp[seg][k % 4]; k += 1
        chord_bells([nm], beat, .20 + .05 * ((k % 4) == 0), 2.4, 0, pan=-.5 + .25 * (k % 5))
    for tt, nms in [(1.5, ("D5", "A5")), (3.2, ("F5s", "D6")), (3.5, ("A5", "E6")), (4.8, ("D6", "F6s", "A6"))]: chord_bells(list(nms), tt, .42, 3.0, .07)    # reveal chimes
    chord_bells(["D4", "A4", "D5", "F5s", "A5", "D6"], 12.45, .75, 5.0, .05); add(dry, boom(2.5, 62, 36), 12.45, .45)                                   # final resolve
    fo = np.ones(N); i0 = int(13.4 * SR); fo[i0:] = np.linspace(1, 0, N - i0) ** 1.4
mix = dry + wet * 0.0 + reverb(wet, 2.6) * 1.0 + wet * .35
mix *= fo[:, None]; peak = np.abs(mix).max(); mix = mix / peak * .85
wav.write(out, SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16)); print(kind, "peak-normalised", round(peak, 3))
