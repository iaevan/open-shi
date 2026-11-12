"""The Season 4 film's backing track, composed and synthesised in code (numpy).

A warm, hopeful, modern instrumental in C major / A minor at about 84 bpm: Rhodes-style electric piano, sub bass, soft pad, a
small kalimba-like motif and a light, swung drum kit. It is arranged to the film: a quiet pulse for the hook, a lift at the
cover, a reflective bed for Heal, a gentle groove for Celebrate, a build for Mentor and a resolved close. Every section is cut
to a whole number of bars at 83-84 bpm so it lands on the film's own segment lengths.

The track ducks under the voices (multiband: mostly the 250 Hz - 4 kHz range where speech lives) so the conversations stay
clear, and opens up again in the openers, the pauses and the outro.

    from track import render_track
    full = render_track(voice_timeline_wav)    ->  stereo float array, the whole film
"""
import subprocess
import sys

import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
rng0 = np.random.default_rng(2026)


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def _lp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "low")
    return lfilter(b, a, x)


def _hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high")
    return lfilter(b, a, x)


def _bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi, SR * 0.45) / (SR / 2)], "band")
    return lfilter(b, a, x)


# ------------------------------------------------------------------------------------------------------- chords
CH = {  # name: (bass midi, voicing)
    "Am9": (45, [57, 60, 64, 67, 71]), "Fmaj9": (41, [53, 57, 60, 64, 67]), "Cmaj9": (48, [55, 59, 62, 64, 67]), "G69": (43, [57, 62, 64, 67, 71]),
    "C": (48, [52, 55, 60, 64]), "G": (43, [50, 55, 59, 62]), "Am": (45, [52, 57, 60, 64]), "F": (41, [53, 57, 60, 65]),
    "Em7": (40, [55, 59, 62, 64]), "Dm7": (38, [53, 57, 60, 64]),
}
PENTA = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81]  # C D E G A, two octaves


# ------------------------------------------------------------------------------------------------------- instruments
def epiano(f, dur, vel=1.0):
    """Rhodes-ish: FM tone whose brightness fades quickly, a faint tine, a warm decay."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    idx = 1.6 * np.exp(-t * 4.5) + 0.25
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.10 * np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 38)
    env = (1 - np.exp(-t * 120)) * np.exp(-t * (1.25 + f / 900))
    r = min(int(0.09 * SR), n)
    env[-r:] *= np.linspace(1, 0, r)
    return x * env * vel


def pad(freqs, dur, level=1.0, attack=0.9, release=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.003, 0.0, 0.003):
            ff = f * (1 + det)
            x += (2 / np.pi) * (np.sin(2 * np.pi * ff * t) - np.sin(2 * np.pi * 2 * ff * t) / 2 + np.sin(2 * np.pi * 3 * ff * t) / 3)
    x = _lp(x, 1500)
    a, r = int(attack * SR), int(release * SR)
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, a) ** 1.6
    env[-r:] *= np.linspace(1, 0, r) ** 1.3
    return x * env * level / (len(freqs) * 3)


def strings(freqs, dur, level=1.0, attack=1.4, release=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.004, 0.004):
            ff = f * (1 + det)
            for h in range(1, 7):
                x += np.sin(2 * np.pi * ff * h * t + h) / h
    x = _lp(x, 2600)
    vib = 1 + 0.015 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t / 1.5, 0, 1)
    a, r = int(attack * SR), int(release * SR)
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, a) ** 1.4
    env[-r:] *= np.linspace(1, 0, r) ** 1.3
    return x * vib * env * level / (len(freqs) * 2 * 2)


def bass(f, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.32 * np.sin(2 * np.pi * 2 * f * t) + 0.14 * np.sin(2 * np.pi * 3 * f * t)
    x = np.tanh(1.4 * x) / 1.2
    env = (1 - np.exp(-t * 200)) * np.exp(-t * 0.9)
    r = min(int(0.08 * SR), n)
    env[-r:] *= np.linspace(1, 0, r)
    return _lp(x, 700) * env * vel


def kick(vel=1.0):
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (46 + 70 * np.exp(-t * 34)) * t) * np.exp(-t * 11)
    x += _lp(rng0.standard_normal(n), 900) * np.exp(-t * 120) * 0.07
    x[:int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return x * vel


def rim(vel=1.0):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 410 * t) * np.exp(-t * 55) + _bp(rng0.standard_normal(n), 1200, 3600) * np.exp(-t * 60) * 0.5
    return _lp(x, 5200) * vel * 0.7


def hat(vel=1.0, open_=False):
    n = int((0.16 if open_ else 0.06) * SR)
    t = np.arange(n) / SR
    x = _bp(rng0.standard_normal(n), 5200, 8200) * np.exp(-t * 70)
    x[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return _lp(x, 7800) * vel * 0.3


def pluck(f, vel=1.0):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.0) + 0.25 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t * 14)
    x[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return x * vel


def put(buf, snd, t, gain=1.0, pan=0.5):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    snd = snd[:len(buf) - i]
    buf[i:i + len(snd), 0] += snd * gain * (1 - pan) * 1.4
    buf[i:i + len(snd), 1] += snd * gain * pan * 1.4


# ------------------------------------------------------------------------------------------------------- sections
def render_section(name, dur, bars, prog, plan, seed):
    """plan(bar_index) -> dict of layer levels for that bar. Returns a stereo buffer (dur + 4 s tail)."""
    rng = np.random.default_rng(seed)
    beat = dur / bars / 4
    bar = beat * 4
    buf = np.zeros((int((dur + 4.0) * SR), 2))
    for b in range(bars):
        L = plan(b)
        name_c = prog[b % len(prog)] if not isinstance(prog, dict) else prog[b]
        bass_m, voicing = CH[name_c]
        t0 = b * bar
        # pad / strings: one long chord per bar (held across bars with the same chord by overlap)
        if L.get("pad", 0) > 0:
            put(buf, pad(mtof(np.array(voicing[:4]) - 12), bar * 1.25 + 1.0, L["pad"]), t0 - 0.1, 1.0, 0.5)
        if L.get("strings", 0) > 0:
            put(buf, strings(mtof(np.array(voicing[1:4])), bar * 1.3 + 1.2, L["strings"]), t0 - 0.2, 1.0, 0.5)
        # electric piano
        mode = L.get("ep", "")
        if mode == "roll":  # a slow rolled chord on the downbeat, a lighter answer on beat 3
            for k, m in enumerate(voicing):
                put(buf, epiano(mtof(m), bar * 0.95, 0.5 * L["epv"]), t0 + k * 0.022, 1.0, 0.35 + 0.06 * k)
            if L.get("answer"):
                for k, m in enumerate(voicing[1:4]):
                    put(buf, epiano(mtof(m + 12 * (k == 2)), beat * 1.6, 0.30 * L["epv"]), t0 + beat * 2.5 + k * 0.03, 1.0, 0.6 - 0.07 * k)
        elif mode == "comp":  # offbeat comping for the groove
            for step, vel in ((3, 0.8), (6, 0.55), (10, 0.7), (13, 0.5)):
                for k, m in enumerate(voicing[:4]):
                    put(buf, epiano(mtof(m), beat * 0.9, 0.34 * vel * L["epv"]), t0 + step * beat / 4 + k * 0.012, 1.0, 0.4 + 0.07 * k)
        # bass
        bm = L.get("bass", "")
        if bm == "whole":
            put(buf, bass(float(mtof(bass_m)), bar * 1.0, 0.62 * L["bv"]), t0, 1.0, 0.5)
        elif bm == "groove":
            for step, off, ln in ((0, 0, 0.9), (6, 0, 0.5), (10, 7, 0.5), (14, 0, 0.35)):
                put(buf, bass(float(mtof(bass_m + off)), beat * ln * 2, 0.6 * L["bv"]), t0 + step * beat / 4, 1.0, 0.5)
        # drums
        dm = L.get("drums", "")
        if dm == "heart":
            put(buf, kick(0.5 * L["dv"]), t0, 1.0, 0.5)
            put(buf, kick(0.32 * L["dv"]), t0 + beat * 2, 1.0, 0.5)
        elif dm == "groove":
            for step, v in ((0, 1.0), (7, 0.65), (10, 0.8)):
                put(buf, kick(v * 0.8 * L["dv"]), t0 + step * beat / 4, 1.0, 0.5)
            for step in (4, 12):
                put(buf, rim(0.55 * L["dv"]), t0 + step * beat / 4, 1.0, 0.45)
            for s8 in range(8):
                sw = 0.11 * beat if s8 % 2 else 0.0
                put(buf, hat((0.5 if s8 % 2 else 0.8) * L["dv"] * 0.5), t0 + s8 * beat / 2 + sw, 1.0, 0.55)
        # pluck motif (kalimba) on the pentatonic scale, in time with the groove
        if L.get("motif"):
            steps = rng.choice([0, 2, 3, 6, 8, 11], size=int(L["motif"]), replace=False)
            for s in sorted(steps):
                note = PENTA[int(rng.integers(3, 8))]
                put(buf, pluck(float(mtof(note)), 0.34), t0 + s * beat / 4, 1.0, 0.5 + 0.2 * rng.uniform(-1, 1))
    return buf


def plan_intro(b):  # 9 bars: the hook (quiet pulse that tightens) then the cover (the lift)
    if b < 2:
        return dict(pad=0.55, ep="roll", epv=0.7, bass="whole", bv=0.7)
    if b < 6:
        return dict(pad=0.65, ep="roll", epv=0.85, answer=1, bass="whole", bv=0.8, drums="heart", dv=0.9)
    return dict(pad=0.8, strings=0.5, ep="roll", epv=1.0, answer=1, bass="whole", bv=0.9, drums="heart", dv=1.0, motif=2)


def plan_act1(b):  # Heal: reflective, spacious
    L = dict(pad=0.6, ep="roll", epv=0.85, answer=(b % 2 == 1), bass="whole", bv=0.8)
    if b >= 8:
        L["drums"], L["dv"] = "heart", 0.55
    if b % 8 == 7 and b > 8:
        L["motif"] = 2
    if b >= 52:  # the pause card breathes
        L["pad"], L["strings"] = 0.8, 0.45
    return L


def plan_act2(b):  # Celebrate: warm groove
    L = dict(pad=0.45, ep="comp", epv=0.9, bass="groove", bv=0.85, drums="groove", dv=0.8 if b > 3 else 0.0, motif=(2 if b % 2 else 1))
    if b < 4:
        L.update(drums="", ep="roll", answer=1, bass="whole")
    if b >= 68:
        L.update(drums="", ep="roll", answer=1, bass="whole", pad=0.75, strings=0.4, motif=0)
    return L


def plan_act3(b):  # Mentor: a hopeful build, then a sustained peak for the closing line
    if b < 12:
        return dict(pad=0.55, ep="roll", epv=0.85, answer=(b % 2 == 1), bass="whole", bv=0.8, drums="heart" if b >= 6 else "", dv=0.7, motif=(1 if b % 4 == 3 else 0))
    if b < 40:
        return dict(pad=0.45, strings=0.45 if b >= 20 else 0, ep="comp", epv=0.9, bass="groove", bv=0.85, drums="groove", dv=0.75 + 0.01 * (b - 12), motif=2)
    if b < 56:
        return dict(pad=0.6, strings=0.6, ep="comp", epv=1.0, bass="groove", bv=0.95, drums="groove", dv=0.95, motif=3)
    return dict(pad=0.85, strings=0.75, ep="roll", epv=0.9, answer=1, bass="whole", bv=0.9, motif=1)


def plan_outro(b):
    return dict(pad=0.8, strings=0.5, ep="roll", epv=0.9, answer=1, bass="whole", bv=0.8, motif=(1 if b in (1, 3) else 0))


SECTIONS = [  # name, start, duration, bars, progression, plan
    ("intro", 0.0, 26.0, 9, ["Am9", "Fmaj9", "Am9", "Fmaj9", "Am9", "Fmaj9", "Cmaj9", "G69", "Cmaj9"], plan_intro),
    ("act1", 26.0, 162.9, 57, ["Am9", "Fmaj9", "Cmaj9", "G69"], plan_act1),
    ("act2", 188.9, 207.733, 73, ["C", "G", "Am", "F"], plan_act2),
    ("act3", 396.633, 174.1, 61, ["Am9", "Fmaj9", "Cmaj9", "G69"], plan_act3),
    ("outro", 570.733, 20.12, 7, ["Cmaj9", "G69", "Am9", "Fmaj9", "Fmaj9", "G69", "Cmaj9"], plan_outro),
]
TOTAL = 590.853
MASTER_DB = -8.5   # the bed's overall level: its own peak sits well below the voices


def voice_activity(path, total, hop=0.01):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    h = int(8000 * hop)
    n = len(x) // h
    env = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))
    db = 20 * np.log10(env + 1e-6)
    ref = np.percentile(db, 90)
    act = np.clip((db - (ref - 30)) / 9.0, 0, 1)
    out = np.zeros(n)
    a_att, a_rel = 1 - np.exp(-hop / 0.05), 1 - np.exp(-hop / 0.6)
    cur = 0.0
    for i in range(n):
        tgt = act[i]
        cur += (a_att if tgt > cur else a_rel) * (tgt - cur)
        out[i] = cur
    full = np.zeros(int(total / hop) + 2)
    full[:min(n, len(full))] = out[:len(full)]
    return full


def duck(stereo, act, depth=(6.0, 17.0, 10.0)):
    """Multiband ducking: low (< 250 Hz), mid (250 - 4000 Hz, the voice) and high (> 4 kHz) fall by different amounts under speech."""
    t = np.arange(len(stereo)) / SR
    a = np.interp(t, np.arange(len(act)) * 0.01, act)
    out = np.zeros_like(stereo)
    for c in range(2):
        x = stereo[:, c]
        lo = _lp(x, 250)
        hi = _hp(x, 4000)
        mid = x - lo - hi
        g = lambda d: 1.0 - (1.0 - 10 ** (-d / 20)) * a
        out[:, c] = lo * g(depth[0]) + mid * g(depth[1]) + hi * g(depth[2])
    return out


def render_track(voice_path, seed=11):
    n = int((TOTAL + 5.0) * SR)
    mix = np.zeros((n, 2))
    for k, (name, start, dur, bars, prog, plan) in enumerate(SECTIONS):
        print(f"  {name}: {bars} bars, {dur / bars / 4 * 60 / 1.0:.1f} bpm-ish", flush=True)
        sec = render_section(name, dur, bars, prog, plan, seed + k)
        i = int(start * SR)
        mix[i:i + len(sec)] += sec[:n - i]
    mix = mix[:int(TOTAL * SR)]
    # one static tone shape for the whole bed: tuck the mud and the harsh top, keep the warmth and the bass
    for c in range(2):
        x = mix[:, c]
        x = _hp(x, 38)
        x = _lp(x, 9000)
        mix[:, c] = x
    act = voice_activity(voice_path, TOTAL)
    mix = duck(mix, act)
    # soft limiter then a calibrated level: the bed alone sits ~ 8 dB below the voices, under speech ~ 17 dB below
    mix = np.tanh(mix * 1.1) / 1.1
    return mix * 10 ** (MASTER_DB / 20)


def write_wav(path, stereo):
    import wave
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[2]
    m = render_track(sys.argv[1])
    write_wav(out, m)
    print("wrote", out, len(m) / SR, "s")
