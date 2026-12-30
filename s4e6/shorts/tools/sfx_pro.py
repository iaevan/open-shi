"""Sound effects for the S4E4 Shorts, synthesised in numpy: clean, round and tonal, each with a short room tail.

What was wrong with the earlier set (S4E3 Shorts, recap): thin noise whooshes and one-note pops with no body or tail, so they read as
"UI beeps". These are built like designed sounds instead:
  swipe   pink noise through a gently resonant band-pass that sweeps up and closes again, panned across the image, with a soft tail
  pop     a rounded bubble pop: a pitch-dropping sine with a second partial and a felt click, then a small room
  bloop   the sticker sound: a rising sine "blip" with a quick overtone, pitched into the key of the bed (pentatonic, steps up a motif)
  ding    a glassy bell: inharmonic partials with a long, quiet tail, for the good-news moments
  boom    the hook slam: a sub with a pitch drop, a low-mid body, a soft transient and a short dark tail (no hiss)
  tick    a wooden tap, for the highlighted word on hero captions
  glitter four tiny bell notes up the pentatonic scale (positive punch-lines)
  rise    a smooth filtered riser that ends where a boom lands
Every sound goes through the same synthetic room (an exponentially decaying, low-passed noise impulse response) at its own wet level
so the whole set sits in one space; the final mix is soft-clipped, never hard-limited.

    render(duration, [(time_s, kind, gain), ...], seed)  ->  stereo float array (44.1 kHz)
"""
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter

SR = 44100
MOTIF = [76, 79, 81, 83, 79, 84, 81, 88]  # E5 G5 A5 B5 G5 C6 A5 E6


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def _bq(x, kind, fc, order=2):
    b, a = butter(order, np.asarray(fc) / (SR / 2), kind)
    return lfilter(b, a, x)


def pink(rng, n):
    w = rng.standard_normal(n)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    return lfilter(b, a, w) * 6.0


def _ir(rt60, seed, lp=5500, pre=0.012):
    rng = np.random.default_rng(seed)
    n = int(rt60 * SR)
    t = np.arange(n) / SR
    out = []
    for c in range(2):
        x = rng.standard_normal(n) * np.exp(-6.9 * t / rt60)
        x = _bq(x, "low", lp)
        x[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
        out.append(np.concatenate([np.zeros(int(pre * SR) + c * 31), x]))
    L = max(len(out[0]), len(out[1]))
    ir = np.zeros((L, 2))
    for c in range(2):
        ir[:len(out[c]), c] = out[c]
    return ir / np.sqrt((ir ** 2).sum())


_IRS = {}


def room(x, wet, rt60=0.7, seed=3):
    """x mono -> stereo with the shared room at `wet` (0..1) mixed in."""
    key = (rt60, seed)
    if key not in _IRS:
        _IRS[key] = _ir(rt60, seed)
    ir = _IRS[key]
    tail = np.stack([fftconvolve(x, ir[:, c]) for c in range(2)], 1)
    dry = np.zeros_like(tail)
    dry[:len(x), 0] = x
    dry[:len(x), 1] = x
    return dry * (1 - 0.35 * wet) + tail * wet * 2.2


def _norm(x, peak):
    return x / (np.abs(x).max() + 1e-9) * peak


def _fade(x, a=0.002, r=0.004):
    na, nr = int(a * SR), int(r * SR)
    x = x.copy()
    x[:na] *= np.linspace(0, 1, na)
    x[-nr:] *= np.linspace(1, 0, nr)
    return x


# ------------------------------------------------------------------------------------------------------------------- sounds
def swipe_clean(rng, dur=0.42, up=True):
    """Smooth sweep: one noise buffer, a band-pass whose centre moves continuously (state-variable filter, per-sample)."""
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = pink(rng, n)
    f0, f1 = (330, 2800) if up else (2800, 330)
    fc = f0 * (f1 / f0) ** (t ** 1.2)
    q = 1.6
    out = np.zeros(n)
    low = band = 0.0
    for i in range(n):
        f = 2 * np.sin(np.pi * fc[i] / SR)
        low += f * band
        high = x[i] - low - band / q
        band += f * high
        out[i] = band
    env = np.sin(np.pi * np.clip(t, 0, 1) ** 0.75) ** 2
    out = _bq(out * env, "low", 7000)
    out = _fade(out, 0.012, 0.04)
    return _norm(out, 0.8)


def pop(rng, dur=0.22, note=None):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 190 + 520 * np.exp(-t * 55)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 34)
    x += 0.3 * np.sin(2 * ph) * np.exp(-t * 60)
    click = _bq(rng.standard_normal(n), "band", [1500, 4200]) * np.exp(-t * 400) * 0.35
    out = _fade(x + click, 0.0008, 0.01)
    return _norm(out, 0.85)


def bloop(rng, dur=0.5, note=76):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = mtof(note)
    f = f0 * (0.78 + 0.22 * (1 - np.exp(-t * 55)))   # rises into the note
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * (1 - np.exp(-t * 400)) * np.exp(-t * 9)
    x += 0.22 * np.sin(2.005 * ph) * np.exp(-t * 20)
    x += 0.08 * np.sin(3.01 * ph) * np.exp(-t * 34)
    return _norm(_fade(x, 0.001, 0.04), 0.8)


def ding(rng, dur=1.6, note=88):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = mtof(note)
    x = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 2.6), (2.0, 0.42, 3.6), (2.76, 0.3, 4.6), (5.4, 0.14, 8.0), (8.9, 0.05, 14.0)):
        x += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * dec)
    x *= (1 - np.exp(-t * 900))
    return _norm(_fade(x, 0.0005, 0.08), 0.7)


def boom(rng, dur=1.1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 46 + 70 * np.exp(-t * 26)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2)
    body = np.sin(2 * np.pi * 118 * t) * np.exp(-t * 11) * 0.45
    body += np.sin(2 * np.pi * 176 * t) * np.exp(-t * 16) * 0.18
    thump = _bq(rng.standard_normal(n), "low", 900) * np.exp(-t * 70) * 0.5
    x = (sub + body + thump) * (1 - np.exp(-t * 700))
    x = np.tanh(x * 1.5) / 1.3
    return _norm(_fade(x, 0.0005, 0.12), 0.92)


def tick(rng, dur=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 120) + 0.5 * np.sin(2 * np.pi * 3700 * t) * np.exp(-t * 200)
    x += _bq(rng.standard_normal(n), "band", [900, 3000]) * np.exp(-t * 380) * 0.4
    return _norm(_fade(x, 0.0004, 0.01), 0.7)


def glitter(rng, dur=1.1):
    n = int(dur * SR)
    out = np.zeros(n)
    for k, note in enumerate([88, 91, 93, 96]):
        s = ding(rng, 0.7, note)[:int(0.7 * SR)] * (0.7 - 0.1 * k)
        i = int((0.075 * k) * SR)
        out[i:i + len(s)] += s[:n - i]
    return _norm(out, 0.6)


def rise(rng, dur=1.2):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = pink(rng, n) * 0.6
    fc = 220 * (4200 / 220) ** t
    out = np.zeros(n)
    low = band = 0.0
    q = 1.3
    for i in range(n):
        f = 2 * np.sin(np.pi * fc[i] / SR)
        low += f * band
        high = x[i] - low - band / q
        band += f * high
        out[i] = band
    tone = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (t * 2.2)) / SR) * 0.25
    out = (out + tone) * t ** 2.2
    out[-int(0.025 * SR):] *= np.linspace(1, 0, int(0.025 * SR))
    return _norm(_bq(out, "low", 8000), 0.7)


# kind -> (function, wet, rt60, level)
KINDS = {
    "swipe": (swipe_clean, 0.22, 0.45, 0.55), "swipe_down": (lambda r: swipe_clean(r, 0.42, False), 0.22, 0.45, 0.5),
    "pop": (pop, 0.18, 0.35, 0.6), "bloop": (bloop, 0.2, 0.5, 0.45), "ding": (ding, 0.3, 1.1, 0.4), "boom": (boom, 0.16, 0.9, 0.75),
    "tick": (tick, 0.1, 0.25, 0.35), "glitter": (glitter, 0.3, 0.9, 0.38), "rise": (rise, 0.2, 0.7, 0.45),
}


def render(duration, events, seed=5):
    rng = np.random.default_rng(seed)
    n = int((duration + 3.0) * SR)
    mix = np.zeros((n, 2))
    motif = 0
    for k, (t, kind, gain) in enumerate(sorted(events)):
        fn, wet, rt60, lvl = KINDS[kind]
        i = int(t * SR)
        if i < 0 or i >= n:
            continue
        if kind == "bloop":
            snd = fn(rng, note=MOTIF[motif % len(MOTIF)])
            motif += 1
        else:
            snd = fn(rng)
        st = room(snd, wet, rt60)
        pan = 0.5 + 0.18 * np.sin(k * 2.1) if kind not in ("boom", "swipe", "swipe_down", "rise") else 0.5
        if kind in ("swipe", "swipe_down"):  # the swipe crosses the image
            m = len(st)
            ramp = np.linspace(0.15, 0.85, m) if kind == "swipe" else np.linspace(0.85, 0.15, m)
            st = st * np.stack([1 - ramp, ramp], 1) * 1.4
        else:
            st = st * np.array([1 - pan, pan]) * 1.4
        st = st[:n - i]
        mix[i:i + len(st)] += st * gain * lvl
    mix = mix[:int(duration * SR)]
    return np.tanh(mix * 1.15) / 1.15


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
    ev = [(0.2, "boom", 1.0), (0.3, "swipe", 1.0), (1.4, "pop", 1.0), (1.9, "bloop", 1.0), (2.3, "bloop", 1.0), (2.7, "bloop", 1.0),
          (3.4, "tick", 1.0), (3.8, "ding", 1.0), (5.0, "glitter", 1.0), (6.5, "rise", 1.0), (7.7, "boom", 1.0)]
    out = render(9.5, ev)
    write_wav(sys.argv[1], out)
    print("peak", np.abs(out).max())
