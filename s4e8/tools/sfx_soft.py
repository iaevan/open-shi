"""Soft, tonal sound effects for the Season 4 film, coded in numpy (no noise grains, no friction, no scratchy textures).

The set is small on purpose and sits in the key of the backing track (C major / A minor pentatonic):
  air    a page turning: one smooth breath of low-passed air
  thump  a warm low hit (sub sine with a soft felt click), for titles and hook beats
  pluck  a kalimba-like note from the pentatonic scale, for pull-quotes and cards (steps through a small motif)
  bell   a soft bell, for the cover and the pause cards
  swell  a smooth riser into a hit
    render(duration, [(time_s, kind, gain), ...])  ->  stereo float array
"""
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
MOTIF = [76, 79, 81, 79, 74, 76, 72, 79]  # E5 G5 A5 G5 D5 E5 C5 G5 (midi)


def _mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def _lp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "low")
    return lfilter(b, a, x)


def _bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi, SR * 0.45) / (SR / 2)], "band")
    return lfilter(b, a, x)


def air(rng, dur=0.7):
    """A page turning: a smooth, slightly dark breath. No crackle, no grain."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 220, 2600)
    x = _lp(x, 2400)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2.2
    env *= 0.7 + 0.3 * np.sin(2 * np.pi * 1.6 * t)  # a slow, natural unevenness
    x = x * env
    return x / (np.abs(x).max() + 1e-9) * 0.55


def thump(rng, dur=0.5):
    """A warm low hit: sub sine that settles, with a soft felt click on top."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (52 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
    mid = np.sin(2 * np.pi * 98 * t) * np.exp(-t * 16) * 0.35
    click = _lp(rng.standard_normal(n), 700) * np.exp(-t * 90) * 0.18
    x = body + mid + click
    x[:int(0.006 * SR)] *= np.linspace(0, 1, int(0.006 * SR))
    return x / (np.abs(x).max() + 1e-9) * 0.9


_pl = {"i": 0}


def pluck(rng, dur=0.9):
    """A kalimba-like note: a pure tone with a soft inharmonic partial, quick bloom, gentle decay."""
    note = MOTIF[_pl["i"] % len(MOTIF)]
    _pl["i"] += 1
    f = float(_mtof(note))
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5)
    x += 0.28 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t * 14)
    x += 0.10 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30)
    x[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return x / (np.abs(x).max() + 1e-9) * 0.7


def bell(rng, dur=2.2):
    """A soft bell on C6 with a slow, glassy decay."""
    f = float(_mtof(84))
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.6), (2.0, 0.45, 2.4), (2.76, 0.3, 3.4), (5.4, 0.12, 6.0)):
        x += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * dec)
    x[:int(0.006 * SR)] *= np.linspace(0, 1, int(0.006 * SR))
    return x / (np.abs(x).max() + 1e-9) * 0.6


def swell(rng, dur=1.4):
    """A smooth riser: dark air that opens up, ending right where a thump lands."""
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    blocks = 24
    for k in range(blocks):
        a, b = k * n // blocks, (k + 1) * n // blocks
        fc = 260 * (2600 / 260) ** (k / blocks)
        out[a:b] = _lp(x[a:b], fc)
    env = t ** 2.4
    out = out * env
    out[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    return out / (np.abs(out).max() + 1e-9) * 0.5


KINDS = {"air": air, "thump": thump, "pluck": pluck, "bell": bell, "swell": swell}


def render(duration, events, seed=5):
    _pl["i"] = 0
    rng = np.random.default_rng(seed)
    n = int((duration + 2.5) * SR)
    mix = np.zeros((n, 2))
    for k, (t, kind, gain) in enumerate(sorted(events)):
        snd = KINDS[kind](rng)
        i = int(t * SR)
        if i < 0 or i >= n:
            continue
        snd = snd[:n - i]
        pan = 0.5 + 0.12 * np.sin(k * 1.9)
        mix[i:i + len(snd), 0] += snd * gain * (1 - pan) * 1.4
        mix[i:i + len(snd), 1] += snd * gain * pan * 1.4
    mix = mix[:int(duration * SR)]
    peak = np.abs(mix).max()
    return mix * (0.9 / peak) if peak > 0.9 else mix


def write_wav(path, stereo):
    import wave
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    import sys
    ev = [(0.2, "air", 0.8), (1.2, "thump", 0.9), (2.2, "pluck", 0.8), (2.9, "pluck", 0.8), (3.6, "pluck", 0.8), (4.6, "bell", 0.8), (7.2, "swell", 0.8), (8.6, "thump", 0.9)]
    write_wav(sys.argv[1], render(10.0, ev))
    print("demo ->", sys.argv[1])
