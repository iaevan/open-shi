"""The score for ICONIC: Her Story (CeCe Winans), composed and synthesised in code (numpy) and arranged to the film's chapters.

A warm, hopeful, gospel-rooted cinematic bed in C major / A minor at about 70 bpm: drawbar organ with a slow rotary shimmer, Rhodes-style piano
(rolled chords and flowing arpeggios), a choir-like "aah" pad, strings, a round sub bass and a very light, soft-footed kit. Every chapter is cut
to a whole number of bars so the music breathes with the film: a spare pulse under the waveform and the Tiny Desk, a swell into the title, church
warmth for Detroit, a gentle groove for BeBe & CeCe, a rising line for the solo years, an intimate bed for the woman beyond the stage, a lift for
"Believe for it", the peak for "Still singing...", an easy glow for the next generation, the emotional climb of the Hope chapter and a resolved close.

It ducks under the voice (multiband, mostly the 250 Hz - 4 kHz speech range) so the narration and CeCe's own words stay clear, and opens up in the
chapter cards, the title and the end.

    python3 -I iconic/tools/score.py      ->  $ICONIC_WORK/out/score.wav (stereo, 44.1 kHz) with the sound effects mixed in
"""
import json
import os
import sys

import numpy as np
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "s4e4", "shorts", "tools"))
import film  # noqa: E402
import sfx_pro  # noqa: E402
import track as T  # noqa: E402

SR = T.SR
CH = dict(T.CH)
CH.update({"Cadd9": (48, [55, 60, 62, 64, 67]), "Am7": (45, [55, 60, 64, 67]), "Fmaj7": (41, [57, 60, 64, 69]), "G7sus": (43, [53, 57, 60, 62])})
T.CH = CH


def _bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), hi / (SR / 2)], "band")
    return lfilter(b, a, x)


def organ(freqs, dur, level=1.0, attack=0.5, release=0.9):
    """Drawbar organ (8', 4', 2 2/3', 2', 1 3/5') with a slow rotary shimmer."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for h, a in ((1, 1.0), (2, 0.8), (3, 0.5), (4, 0.45), (6, 0.22), (8, 0.14)):
            ph = 2 * np.pi * f * h * t + 0.7 * np.sin(2 * np.pi * 0.7 * t + h)
            x += a * np.sin(ph) * (1 + 0.11 * np.sin(2 * np.pi * 6.1 * t + 0.4 * h))
    x = T._lp(x, 3600)
    a_, r_ = int(attack * SR), int(release * SR)
    env = np.ones(n)
    env[:a_] = np.linspace(0, 1, a_) ** 1.5
    env[-r_:] *= np.linspace(1, 0, r_) ** 1.2
    return x * env * level / (len(freqs) * 3.2)


def choir(freqs, dur, level=1.0, attack=1.6, release=1.6):
    """An 'aah' pad: detuned sawtooth voices through two vowel formants, with a gentle vibrato."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.3 * t) * np.clip(t / 1.8, 0, 1)
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.005, 0.0, 0.005):
            ph = np.cumsum(2 * np.pi * f * (1 + det) * vib / SR)
            for h in range(1, 14):
                x += np.sin(h * ph) / h
    y = 0.5 * _bp(x, 520, 800) + 0.35 * _bp(x, 950, 1350) + 0.18 * T._lp(x, 400)
    a_, r_ = int(attack * SR), int(release * SR)
    env = np.ones(n)
    env[:a_] = np.linspace(0, 1, a_) ** 1.5
    env[-r_:] *= np.linspace(1, 0, r_) ** 1.3
    return y * env * level / (len(freqs) * 4.0)


ARP = [0, 2, 1, 3, 2, 4, 3, 1]


def section(name, t0, dur, prog, plan, seed):
    bars = max(1, int(round(dur / 3.4)))
    bar = dur / bars
    beat = bar / 4
    rng = np.random.default_rng(seed)
    buf = np.zeros((int((dur + 5.0) * SR), 2))
    for b in range(bars):
        L = plan(b, bars)
        cname = prog[b % len(prog)]
        bass_m, voicing = CH[cname]
        s = b * bar
        if L.get("pad", 0) > 0:
            T.put(buf, T.pad(T.mtof(np.array(voicing[:4]) - 12), bar * 1.25 + 1.0, L["pad"]), s - 0.1, 1.0, 0.5)
        if L.get("organ", 0) > 0:
            T.put(buf, organ(T.mtof(np.array(voicing[:4]) - 12), bar * 1.2 + 0.9, L["organ"]), s - 0.08, 1.0, 0.5)
        if L.get("choir", 0) > 0:
            T.put(buf, choir(T.mtof(np.array(voicing[1:4])), bar * 1.4 + 1.6, L["choir"]), s - 0.3, 1.0, 0.5)
        if L.get("strings", 0) > 0:
            T.put(buf, T.strings(T.mtof(np.array(voicing[1:4])), bar * 1.3 + 1.2, L["strings"]), s - 0.2, 1.0, 0.5)
        mode = L.get("ep", "")
        if mode == "roll":
            for k, m in enumerate(voicing):
                T.put(buf, T.epiano(T.mtof(m), bar * 0.95, 0.5 * L["epv"]), s + k * 0.026, 1.0, 0.35 + 0.06 * k)
            if L.get("answer"):
                for k, m in enumerate(voicing[1:4]):
                    T.put(buf, T.epiano(T.mtof(m + 12 * (k == 2)), beat * 1.6, 0.30 * L["epv"]), s + beat * 2.5 + k * 0.03, 1.0, 0.6 - 0.07 * k)
        elif mode == "arp":
            for i in range(8):
                m = voicing[ARP[i] % len(voicing)] + (12 if i in (3, 7) else 0)
                vel = (0.75 if i % 4 == 0 else 0.5) * L["epv"]
                T.put(buf, T.epiano(T.mtof(m), beat * 1.7, 0.34 * vel), s + i * beat / 2, 1.0, 0.35 + 0.05 * (i % 5))
            if b % 2 == 0:
                T.put(buf, T.epiano(T.mtof(voicing[0] - 12), bar * 0.9, 0.34 * L["epv"]), s, 1.0, 0.45)
        elif mode == "comp":
            for step, vel in ((3, 0.8), (6, 0.55), (10, 0.7), (13, 0.5)):
                for k, m in enumerate(voicing[:4]):
                    T.put(buf, T.epiano(T.mtof(m), beat * 0.9, 0.34 * vel * L["epv"]), s + step * beat / 4 + k * 0.012, 1.0, 0.4 + 0.07 * k)
        bm = L.get("bass", "")
        if bm == "whole":
            T.put(buf, T.bass(float(T.mtof(bass_m)), bar * 1.0, 0.6 * L["bv"]), s, 1.0, 0.5)
        elif bm == "groove":
            for step, off, ln in ((0, 0, 0.9), (6, 0, 0.5), (10, 7, 0.5), (14, 0, 0.35)):
                T.put(buf, T.bass(float(T.mtof(bass_m + off)), beat * ln * 2, 0.55 * L["bv"]), s + step * beat / 4, 1.0, 0.5)
        dm = L.get("drums", "")
        if dm == "heart":
            T.put(buf, T.kick(0.5 * L["dv"]), s, 1.0, 0.5)
            T.put(buf, T.kick(0.3 * L["dv"]), s + beat * 2, 1.0, 0.5)
        elif dm == "soft":
            T.put(buf, T.kick(0.55 * L["dv"]), s, 1.0, 0.5)
            T.put(buf, T.kick(0.35 * L["dv"]), s + beat * 2.5, 1.0, 0.5)
            T.put(buf, T.rim(0.4 * L["dv"]), s + beat * 3, 1.0, 0.45)
            for s8 in range(8):
                T.put(buf, T.hat(0.35 * L["dv"]), s + s8 * beat / 2 + (0.1 * beat if s8 % 2 else 0), 1.0, 0.55)
        elif dm == "groove":
            for step, v in ((0, 1.0), (7, 0.65), (10, 0.8)):
                T.put(buf, T.kick(v * 0.8 * L["dv"]), s + step * beat / 4, 1.0, 0.5)
            for step in (4, 12):
                T.put(buf, T.rim(0.55 * L["dv"]), s + step * beat / 4, 1.0, 0.45)
            for s8 in range(8):
                sw = 0.11 * beat if s8 % 2 else 0.0
                T.put(buf, T.hat((0.5 if s8 % 2 else 0.8) * L["dv"] * 0.5), s + s8 * beat / 2 + sw, 1.0, 0.55)
        if L.get("motif"):
            steps = rng.choice([0, 2, 3, 6, 8, 11], size=int(L["motif"]), replace=False)
            for st in sorted(steps):
                note = T.PENTA[int(rng.integers(3, 8))]
                T.put(buf, T.pluck(float(T.mtof(note)), 0.3), s + st * beat / 4, 1.0, 0.5 + 0.2 * rng.uniform(-1, 1))
    return buf


# --------------------------------------------------------------------------------------------------- the arrangement, chapter by chapter
def p_open(b, n):
    f = b / n
    L = dict(pad=0.55, bass="whole", bv=0.6)
    L.update(ep="roll", epv=0.7, answer=(b % 2 == 1))
    if f > 0.26:
        L.update(ep="arp", epv=0.8, strings=0.3)
    if f > 0.52:
        L.update(drums="heart", dv=0.7, strings=0.5, organ=0.25, motif=1 if b % 3 == 0 else 0)
    if f > 0.74:
        L.update(drums="soft", dv=0.8, strings=0.7, organ=0.4, choir=0.35)
    if b >= n - 2:
        L.update(strings=0.95, choir=0.55, organ=0.5, drums="")
    return L


def p_title(b, n):
    return dict(pad=0.85, organ=0.6, strings=0.9, choir=0.6, ep="roll", epv=1.0, answer=1, bass="whole", bv=0.9)


def p_detroit(b, n):
    L = dict(pad=0.4, organ=0.45, ep="roll", epv=0.85, answer=(b % 2 == 1), bass="whole", bv=0.75)
    if b >= 4:
        L.update(drums="heart", dv=0.55)
    if b % 8 == 7:
        L["motif"] = 2
    return L


def p_bebece(b, n):
    L = dict(pad=0.35, organ=0.3, ep="comp", epv=0.9, bass="groove", bv=0.8, drums="groove", dv=0.62, motif=(2 if b % 2 else 1))
    if b < 2:
        L.update(drums="", ep="roll", answer=1, bass="whole")
    if b >= n - 2:
        L.update(drums="", ep="roll", answer=1, bass="whole", strings=0.5)
    return L


def p_solo(b, n):
    f = b / n
    L = dict(pad=0.5, ep="arp", epv=0.85, bass="whole", bv=0.75, strings=0.35 + 0.35 * f)
    if f > 0.15:
        L.update(drums="soft", dv=0.55 + 0.2 * f)
    if f > 0.38:
        L.update(organ=0.35, motif=1)
    if f > 0.85:      # the "goodness of God" bite breathes
        L.update(drums="", ep="roll", answer=1, strings=0.55, choir=0.3)
    return L


def p_beyond(b, n):
    f = b / n
    L = dict(pad=0.6, organ=0.25, ep="roll", epv=0.8, answer=(b % 2 == 1), bass="whole", bv=0.65)
    if 0.4 < f < 0.9:
        L.update(strings=0.35)
    if f >= 0.9:
        L.update(strings=0.5, choir=0.25)
    return L


def p_return(b, n):
    f = b / n
    L = dict(pad=0.45, ep="arp", epv=0.9, bass="groove", bv=0.8, strings=0.45 + 0.3 * f, drums="soft" if f < 0.3 else "groove", dv=0.6 + 0.3 * f, motif=2, organ=0.3)
    if f > 0.55:
        L.update(choir=0.45)
    return L


def p_still(b, n):
    f = b / n
    return dict(pad=0.5, organ=0.45, choir=0.6, strings=0.75, ep="comp" if f < 0.9 else "roll", epv=0.95, answer=1, bass="groove" if f < 0.9 else "whole", bv=0.9,
                drums="groove" if f < 0.9 else "", dv=0.95, motif=3 if f < 0.9 else 1)


def p_generation(b, n):
    f = b / n
    L = dict(pad=0.4, organ=0.35, ep="comp", epv=0.9, bass="groove", bv=0.82, drums="groove", dv=0.7, motif=(2 if b % 2 else 1), strings=0.3 + 0.3 * f)
    if f > 0.8:
        L.update(drums="soft", dv=0.6, ep="arp", choir=0.4)
    return L


def p_hope(b, n):
    f = b / n
    L = dict(pad=0.55, ep="roll", epv=0.85, answer=(b % 2 == 1), bass="whole", bv=0.75, strings=0.4 + 0.5 * f, organ=0.3 + 0.2 * f)
    if f > 0.35:
        L.update(ep="arp", choir=0.3 + 0.4 * f)
    if f > 0.62:
        L.update(drums="soft", dv=0.6 + 0.3 * f)
    if f > 0.88:
        L.update(strings=1.0, choir=0.8, drums="groove", dv=0.9)
    return L


def p_close(b, n):
    f = b / n
    L = dict(pad=0.7, organ=0.5, strings=0.85, choir=0.7, ep="roll", epv=0.95, answer=1, bass="whole", bv=0.85)
    if f > 0.28:
        L.update(drums="soft", dv=0.7)
    if f > 0.62:
        L.update(drums="", strings=1.0, choir=0.9, motif=1)
    if f > 0.85:
        L.update(strings=0.6, choir=0.5, ep="roll", motif=0)
    return L


MAJOR = ["C", "Am7", "Fmaj7", "G7sus"]
SAD = ["Am9", "Fmaj9", "Cmaj9", "G69"]
GOSPEL = ["Cmaj9", "Am9", "Fmaj9", "G69"]
SECTIONS = [  # name, start, end, progression, plan
    ("open", 0.0, 97.45, SAD, p_open),
    ("title", 97.45, 104.85, ["Cadd9", "Fmaj9"], p_title),
    ("detroit", 104.85, 182.4, GOSPEL, p_detroit),
    ("bebece", 182.4, 254.9, MAJOR, p_bebece),
    ("solo", 254.9, 364.9, SAD, p_solo),
    ("beyond", 364.9, 475.5, ["Fmaj9", "Em7", "Dm7", "G69"], p_beyond),
    ("return", 475.5, 562.1, GOSPEL, p_return),
    ("still", 562.1, 641.4, MAJOR, p_still),
    ("generation", 641.4, 741.7, GOSPEL, p_generation),
    ("hope", 741.7, 837.4, SAD, p_hope),
    ("close", 837.4, 888.98, ["Cmaj9", "G69", "Am9", "Fmaj9"], p_close),
]
TOTAL = 888.98
MASTER_DB = -9.0


def voice_all():
    import wave
    out = os.path.join(film.OUT, "voice_all.wav")
    def rd(p):
        w = wave.open(p)
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    v = rd(os.path.join(film.OUT, "narration.wav")) + rd(os.path.join(film.OUT, "bites.wav"))
    return v


def sfx_events(tl):
    ev = [(96.2, "rise", 0.9), (97.45, "boom", 0.9)]
    for c in tl["chapters"]:
        ev.append((c["card_t0"] + 0.05, "ding", 0.5))
    ev.append((741.9, "glitter", 0.55))
    ev.append((877.2, "ding", 0.6))
    ev.append((878.0, "glitter", 0.5))
    return ev


def render(seed=21):
    tl = film.timeline()
    n = int((TOTAL + 6.0) * SR)
    mix = np.zeros((n, 2))
    for k, (name, a, b, prog, plan) in enumerate(SECTIONS):
        print(f"  {name}: {a:.1f}-{b:.1f}s, {int(round((b - a) / 3.4))} bars", flush=True)
        sec = section(name, a, b - a, prog, plan, seed + k)
        i = int(a * SR)
        mix[i:i + len(sec)] += sec[:n - i]
    mix = mix[:int(TOTAL * SR)]
    for c in range(2):
        x = T._hp(mix[:, c], 38)
        mix[:, c] = T._lp(x, 9500)
    # the bed starts at silence and ends in a long tail
    fade_in = int(1.2 * SR)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None] ** 2
    fade_out = int(7.0 * SR)
    mix[-fade_out:] *= (np.linspace(1, 0, fade_out)[:, None]) ** 1.6
    v = voice_all()
    tmp = os.path.join(film.OUT, "voice_all_mono.wav")
    import wave
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(v, -1, 1) * 32767).astype("<i2").tobytes())
    act = T.voice_activity(tmp, TOTAL)
    mix = T.duck(mix, act, depth=(5.0, 15.0, 9.0))
    mix = np.tanh(mix * 1.1) / 1.1 * 10 ** (MASTER_DB / 20)
    fx = sfx_pro.render(TOTAL, sfx_events(tl), seed=7)
    out = mix + fx[:len(mix)] * 0.9
    return out


if __name__ == "__main__":
    out = render()
    path = os.path.join(film.OUT, "score.wav")
    T.write_wav(path, out)
    print("wrote", path, len(out) / SR, "s, peak", float(np.abs(out).max()))
