"""Backing track and sound effects for one Short.

The bed is the same instrument family as the film and the recap (Rhodes-style piano, sub bass, pad, kalimba motif, light swung drums,
see track.py) but each Short gets its own tempo, chords and groove so a feed of them does not sound like one loop. It is mixed under
the voice with the multiband ducking from track.py (mostly 250 Hz - 4 kHz) and ends with a fade. The effects are sfx_pro.py.
"""
import os
import subprocess

import numpy as np

import sfx_pro
import track as T

SR = T.SR


def _plan(n_bars, style):
    def plan(b):
        if b >= n_bars - 2:      # resolve under the last line / end pill
            return dict(pad=0.85, strings=0.5, ep="roll", epv=0.9, answer=1, bass="whole", bv=0.8, motif=(1 if b == n_bars - 2 else 0))
        if b == 0:
            return dict(pad=0.55, ep="roll", epv=0.8, bass="whole", bv=0.75, drums="heart", dv=0.9)
        if style == "calm":
            L = dict(pad=0.6, ep="roll", epv=0.85, answer=(b % 2 == 1), bass="whole", bv=0.8, drums="heart", dv=0.6)
            if b % 4 == 3:
                L["motif"] = 2
            return L
        return dict(pad=0.45, ep="comp", epv=0.9, bass="groove", bv=0.85, drums="groove", dv=0.7 + 0.01 * b, motif=(2 if b % 2 else 1))
    return plan


def write_music(assets_dir, dur, voice_path, mood, seed=11):
    bpm, prog_names, style = mood["bpm"], mood["prog"], mood.get("style", "groove")
    ref = os.path.join(assets_dir, "..", "voice_ref.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice_path, "-vn", "-ac", "1", "-ar", "8000", ref], check=True)
    bars = max(6, int(round(dur / (4 * 60 / float(bpm)))))
    prog = [prog_names[b % len(prog_names)] for b in range(bars)]
    prog[-2:] = ["G69" if "9" in prog_names[0] else "G", "Cmaj9" if "9" in prog_names[0] else "C"]
    sec = T.render_section("short", dur, bars, prog, _plan(bars, style), seed)
    mix = sec[:int(dur * SR)]
    for c in range(2):
        x = mix[:, c]
        x = T._hp(x, 38)
        x = T._lp(x, 9000)
        mix[:, c] = x
    act = T.voice_activity(ref, dur)
    mix = T.duck(mix, act)
    mix = np.tanh(mix * 1.1) / 1.1
    mix = mix * 10 ** (T.MASTER_DB / 20)
    f_in, f_out = int(0.12 * SR), int(1.6 * SR)
    mix[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    mix[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
    wav = os.path.join(assets_dir, "music.wav")
    T.write_wav(wav, mix)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "192k", os.path.join(assets_dir, "music.m4a")], check=True)
    os.remove(wav)
    os.remove(ref)
    return bars


def write_sfx(path, dur, events, seed=5):
    wav = path.replace(".m4a", ".wav")
    sfx_pro.write_wav(wav, sfx_pro.render(dur, events, seed))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "192k", path], check=True)
    os.remove(wav)
