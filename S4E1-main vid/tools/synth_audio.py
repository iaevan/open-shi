"""Synthesised sound design for the S4E1 shorts: subtle motion-graphic SFX and a simple music bed.

Everything is generated from oscillators and filtered noise, seeded, so a rebuild gives identical audio.

    from synth_audio import write_music, write_sfx
    write_music("assets/music.m4a", duration=60, variant=0)
    write_sfx("assets/sfx.m4a", duration=60, events=[(1.2, "whoosh", 0.6), (3.0, "pop", 0.8)])

SFX names: whoosh, whoosh_down, pop, tick, thud, crinkle (confetti), shimmer, swell, stamp.
"""
import subprocess
import tempfile
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter

SR = 44100


# --------------------------------------------------------------------------- dsp helpers

def _t(n):
    return np.arange(n) / SR


def _band(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi, SR / 2 * 0.95) / (SR / 2)], "band")
    return lfilter(b, a, x)


def _low(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "low")
    return lfilter(b, a, x)


def _high(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high")
    return lfilter(b, a, x)


def _fade(x, n_in, n_out):
    x = x.copy()
    if n_in:
        x[:n_in] *= np.linspace(0, 1, n_in)
    if n_out:
        x[-n_out:] *= np.linspace(1, 0, n_out)
    return x


def _sweep_noise(rng, dur, f0, f1, width=1.7, blocks=28):
    """Band-limited noise whose centre frequency glides from f0 to f1 (a whoosh)."""
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    edges = np.linspace(0, n, blocks + 1).astype(int)
    zi = None
    for i in range(blocks):
        fc = f0 * (f1 / f0) ** ((i + 0.5) / blocks)
        b, a = butter(2, [fc / width / (SR / 2), min(fc * width, SR / 2 * 0.95) / (SR / 2)], "band")
        if zi is None:
            zi = np.zeros(len(a) - 1)
        seg, zi = lfilter(b, a, x[edges[i]:edges[i + 1]], zi=zi)
        out[edges[i]:edges[i + 1]] = seg
    return out


# --------------------------------------------------------------------------- sound effects

def sfx_whoosh(rng, dur=0.5, up=True):
    f0, f1 = (350, 3800) if up else (3800, 350)
    x = _sweep_noise(rng, dur, f0, f1)
    t = np.linspace(0, 1, len(x))
    env = np.sin(np.pi * t ** 0.8) ** 2
    x = x * env
    return 0.9 * x / (np.abs(x).max() + 1e-9)


def sfx_pop(rng, dur=0.16, f_hi=620.0, f_lo=170.0):
    n = int(dur * SR)
    t = _t(n)
    freq = f_lo + (f_hi - f_lo) * np.exp(-t * 38)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(phase) * np.exp(-t * 30)
    click = _band(rng.standard_normal(n), 1500, 6000) * np.exp(-t * 220) * 0.25
    return _fade(x + click, 0, int(0.01 * SR))


def sfx_tick(rng, dur=0.05):
    n = int(dur * SR)
    t = _t(n)
    x = _band(rng.standard_normal(n), 2200, 7000) * np.exp(-t * 170)
    x += 0.5 * np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 220)
    return 0.8 * x / (np.abs(x).max() + 1e-9)


def sfx_thud(rng, dur=0.42):
    n = int(dur * SR)
    t = _t(n)
    freq = 52 + 70 * np.exp(-t * 22)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(phase) * np.exp(-t * 9)
    x += _low(rng.standard_normal(n), 900) * np.exp(-t * 90) * 0.35
    return x


def sfx_crinkle(rng, dur=1.0):
    """Confetti: a soft pop followed by a decaying scatter of tiny paper-like ticks."""
    n = int(dur * SR)
    out = np.zeros(n)
    pop = sfx_pop(rng, 0.14, 480, 140)
    out[:len(pop)] += 0.9 * pop
    for _ in range(46):
        at = int(abs(rng.exponential(0.22)) * SR) + int(0.03 * SR)
        if at >= n - 600:
            continue
        ln = int(rng.uniform(0.004, 0.02) * SR)
        burst = _high(rng.standard_normal(ln), rng.uniform(3500, 6500)) * np.exp(-_t(ln) * rng.uniform(150, 400))
        out[at:at + ln] += burst[:n - at] * rng.uniform(0.15, 0.5)
    return out


def sfx_shimmer(rng, dur=1.3):
    """Airy high-frequency swell that fades, for an end-card reveal."""
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = _band(rng.standard_normal(n), 3500, 9500)
    env = (np.sin(np.pi * np.clip(t * 1.15, 0, 1)) ** 2) * (1 - t) ** 0.6
    return 0.5 * x * env / (np.abs(x * env).max() + 1e-9)


def sfx_swell(rng, dur=1.0):
    x = _sweep_noise(rng, dur, 250, 4200, width=2.0)
    t = np.linspace(0, 1, len(x))
    env = t ** 2.2
    x = x * env
    x = _fade(x, 0, int(0.02 * SR))
    return 0.8 * x / (np.abs(x).max() + 1e-9)


def sfx_stamp(rng):
    thud = sfx_thud(rng, 0.35)
    n = len(thud)
    t = _t(n)
    snap = _band(rng.standard_normal(n), 600, 3500) * np.exp(-t * 60) * 0.45
    return thud * 0.9 + snap


SFX = {
    "whoosh": lambda r: sfx_whoosh(r, 0.5, True),
    "whoosh_short": lambda r: sfx_whoosh(r, 0.3, True),
    "whoosh_down": lambda r: sfx_whoosh(r, 0.4, False),
    "pop": lambda r: sfx_pop(r),
    "pop_high": lambda r: sfx_pop(r, 0.14, 820, 260),
    "tick": lambda r: sfx_tick(r),
    "thud": lambda r: sfx_thud(r),
    "crinkle": lambda r: sfx_crinkle(r),
    "shimmer": lambda r: sfx_shimmer(r),
    "swell": lambda r: sfx_swell(r),
    "stamp": lambda r: sfx_stamp(r),
}


def render_sfx(duration, events, seed=11):
    """events: [(time_s, name, gain)] -> stereo float array (n, 2)."""
    rng = np.random.default_rng(seed)
    n = int((duration + 1.0) * SR)
    mix = np.zeros((n, 2))
    for k, (t, name, gain) in enumerate(sorted(events)):
        snd = SFX[name](rng)
        i = int(t * SR)
        if i >= n:
            continue
        snd = snd[:n - i]
        pan = 0.5 + 0.16 * np.sin(k * 1.7)  # tiny movement so repeats are not identical
        mix[i:i + len(snd), 0] += snd * gain * (1 - pan) * 1.4
        mix[i:i + len(snd), 1] += snd * gain * pan * 1.4
    mix = mix[:int(duration * SR)]
    peak = np.abs(mix).max()
    return mix * (0.92 / peak) if peak > 0.92 else mix


# --------------------------------------------------------------------------- music

def _mtof(m):
    return 440.0 * 2 ** ((np.asarray(m) - 69) / 12)


# variant: (root midi note, bpm, chord loop as (semitone offset from root, quality))
_MAJ7 = (0, 4, 7, 11)
_MIN7 = (0, 3, 7, 10)
_MAJ6 = (0, 4, 7, 9)
_DOM7 = (0, 4, 7, 10)
VARIANTS = [
    dict(root=48, bpm=88, prog=[(0, _MAJ7), (9, _MIN7), (5, _MAJ7), (7, _MAJ6)], swing=0.10),
    dict(root=50, bpm=92, prog=[(9, _MIN7), (5, _MAJ7), (0, _MAJ7), (7, _DOM7)], swing=0.12),
    dict(root=53, bpm=96, prog=[(0, _MAJ7), (7, _MAJ6), (9, _MIN7), (5, _MAJ7)], swing=0.08),
    dict(root=55, bpm=90, prog=[(5, _MAJ7), (0, _MAJ7), (9, _MIN7), (7, _DOM7)], swing=0.10),
    dict(root=52, bpm=94, prog=[(0, _MAJ7), (5, _MAJ7), (9, _MIN7), (7, _MAJ6)], swing=0.10),
]


def _place(mix, snd, at, gain, pan=0.5):
    i = int(at * SR)
    if i >= len(mix) or i < 0:
        return
    snd = snd[:len(mix) - i]
    mix[i:i + len(snd), 0] += snd * gain * (1 - pan) * 2
    mix[i:i + len(snd), 1] += snd * gain * pan * 2


def _kick(rng):
    n = int(0.26 * SR)
    t = _t(n)
    freq = 46 + 90 * np.exp(-t * 26)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 13)


def _rim(rng):
    n = int(0.12 * SR)
    t = _t(n)
    return (_band(rng.standard_normal(n), 1400, 4200) * np.exp(-t * 38) * 0.8
            + np.sin(2 * np.pi * 188 * t) * np.exp(-t * 32) * 0.5)


def _hat(rng, open_=False):
    n = int((0.09 if open_ else 0.035) * SR)
    t = _t(n)
    return _high(rng.standard_normal(n), 7200) * np.exp(-t * (38 if open_ else 110))


def _epiano(f, dur):
    n = int(dur * SR)
    t = _t(n)
    x = np.sin(2 * np.pi * f * t)
    x += 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 7)
    x += 0.18 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 11)
    x *= np.exp(-t * 4.2) * (1 + 0.06 * np.sin(2 * np.pi * 5.2 * t))
    return _fade(x, int(0.004 * SR), int(0.05 * SR))


def _pad(freqs, dur):
    n = int(dur * SR)
    t = _t(n)
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.004, 0.0, 0.004):
            x += np.sin(2 * np.pi * f * (1 + det) * t)
        x += 0.25 * np.sin(2 * np.pi * 2 * f * t)
    x = _low(x, 1700)
    return _fade(x / (len(freqs) * 3.4), int(0.5 * SR), int(0.7 * SR))


def _bass(f, dur):
    n = int(dur * SR)
    t = _t(n)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
    return _fade(x * np.exp(-t * 2.6), int(0.006 * SR), int(0.04 * SR))


def render_music(duration, variant=0, seed=5):
    """A calm major-key groove: pad, electric-piano arpeggio, bass and a very soft beat."""
    v = VARIANTS[variant % len(VARIANTS)]
    rng = np.random.default_rng(seed + variant)
    beat = 60.0 / v["bpm"]
    bar = 4 * beat
    n = int((duration + 2.5) * SR)
    mix = np.zeros((n, 2))
    pad_bus = np.zeros((n, 2))
    nbars = int(np.ceil((duration + 1.0) / bar))
    kick, rim = _kick(rng), _rim(rng)
    for b in range(nbars):
        off, quality = v["prog"][b % len(v["prog"])]
        root = v["root"] + off
        chord = [root + q for q in quality]
        t0 = b * bar
        # pad: the chord one octave up, held for the whole bar
        _place(pad_bus, _pad(_mtof([c + 12 for c in chord]), bar + 0.4), t0, 0.12, 0.5)
        # bass: root on 1, a pickup on the "and" of 2
        _place(mix, _bass(_mtof(root - 12), beat * 1.6), t0, 0.30, 0.5)
        if b % 2 == 1:
            _place(mix, _bass(_mtof(root - 12 + 7), beat * 0.9), t0 + beat * 2.5, 0.2, 0.5)
        # electric piano: broken chord on eighth notes with a little swing
        arp = [chord[0] + 12, chord[2] + 12, chord[1] + 24, chord[2] + 12,
               chord[3] + 12, chord[1] + 24, chord[2] + 12, chord[0] + 24]
        for k, note in enumerate(arp):
            at = t0 + k * beat / 2 + (v["swing"] * beat / 2 if k % 2 else 0)
            vel = 0.13 if k % 4 == 0 else 0.085 + 0.02 * rng.random()
            _place(mix, _epiano(_mtof(note), 1.1), at, vel, 0.3 + 0.4 * (k % 2))
        # drums enter on the second bar and stay very soft
        if b >= 1:
            for beat_i in (0, 2):
                _place(mix, kick, t0 + beat_i * beat, 0.36, 0.5)
            for beat_i in (1, 3):
                _place(mix, rim, t0 + beat_i * beat, 0.10, 0.58)
            for k in range(8):
                at = t0 + k * beat / 2 + (v["swing"] * beat / 2 if k % 2 else 0)
                _place(mix, _hat(rng, open_=(k == 7)), at, 0.05 if k % 2 == 0 else 0.075, 0.62)
    # light room reverb on the pad and a touch on the rest
    ir_n = int(1.1 * SR)
    ir = rng.standard_normal((ir_n, 2)) * np.exp(-_t(ir_n) * 3.3)[:, None]
    ir = np.stack([_high(ir[:, 0], 250), _high(ir[:, 1], 250)], 1) * 0.02
    wet = np.stack([fftconvolve(pad_bus[:, c] + mix[:, c] * 0.5, ir[:, c])[:n] for c in range(2)], 1)
    out = pad_bus + mix + wet * 0.55
    out = out[:int(duration * SR)]
    fade_in, fade_out = int(1.0 * SR), int(2.4 * SR)
    out[:fade_in] *= np.linspace(0, 1, fade_in)[:, None] ** 1.5
    out[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None] ** 1.3
    return out / (np.abs(out).max() + 1e-9) * 0.7


# --------------------------------------------------------------------------- output

def _to_m4a(stereo, path):
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        with wave.open(tmp.name, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp.name, "-c:a", "aac", "-b:a", "192k", path],
                       check=True)


def write_music(path, duration, variant=0):
    _to_m4a(render_music(duration, variant), path)


def write_sfx(path, duration, events, seed=11):
    _to_m4a(render_sfx(duration, events, seed), path)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    write_music(f"{out}/music_demo.m4a", 24, 0)
    write_sfx(f"{out}/sfx_demo.m4a", 12,
              [(0.5 + i * 0.9, name, 0.8) for i, name in enumerate(SFX)])
