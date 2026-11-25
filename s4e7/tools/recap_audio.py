"""Sound effects (made in code, numpy) and the backing track for the recap.

Backing track (S4E6): the ElevenLabs Music instrumental in shorts/music/, laid under the conversation (see write_music). The S4E5 recap's coded bed is kept as write_music_coded.

The coded bed: made in code (numpy), same family as the Season 4 film.

Backing track: warm, hopeful instrumental in C major / A minor at 84 bpm (Rhodes-style electric piano, sub bass, soft pad,
kalimba-like motif, light swung drums), arranged to the reel: a quiet start, a gentle groove under the stories, a resolved
close under the call to action. It ducks under the voice (mostly 250 Hz - 4 kHz) and opens up again between sentences.
Sound effects: soft and tonal (page-air, felt thump, kalimba pluck, bell, smooth riser); no noise grains, no scratch.
"""
import os
import subprocess

import numpy as np

import sfx_soft
import track as T

SR = T.SR
# recap callout / graphic events (names from recap_lib) -> soft sounds: (kind, level at the reference gain 0.2)
MAP = {"whoosh": ("air", 0.60), "whoosh_short": ("air", 0.45), "thud": ("thump", 0.70), "pop": ("pluck", 0.55),
       "pop_high": ("pluck", 0.50), "crinkle": ("bell", 0.35), "shimmer": ("bell", 0.55), "swell": ("swell", 0.70)}


def write_sfx(path, dur, events):
    ev = []
    for t, name, gain in events:
        kind, lvl = MAP[name]
        ev.append((t, kind, round(min(1.0, lvl * gain / 0.2), 3)))
    wav = path.replace(".m4a", ".wav")
    sfx_soft.write_wav(wav, sfx_soft.render(dur, ev, seed=31))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "192k", path], check=True)
    os.remove(wav)


def _plan(n_bars):
    def plan(b):
        if b < 1:   # the title sting
            return dict(pad=0.55, ep="roll", epv=0.7, bass="whole", bv=0.7)
        if b >= n_bars - 3:  # call to action: resolve
            return dict(pad=0.85, strings=0.5, ep="roll", epv=0.9, answer=1, bass="whole", bv=0.8, motif=(1 if b == n_bars - 2 else 0))
        if b < 10:  # Erica's introduction and the stories: spacious
            L = dict(pad=0.6, ep="roll", epv=0.85, answer=(b % 2 == 1), bass="whole", bv=0.8)
            if b >= 3:
                L.update(drums="heart", dv=0.55)
            return L
        L = dict(pad=0.45, ep="comp", epv=0.9, bass="groove", bv=0.85, drums="groove", dv=0.72 + 0.006 * (b - 10), motif=(2 if b % 2 else 1))
        if b >= n_bars - 12:
            L["strings"] = 0.45
        return L
    return plan


def write_music_coded(assets_dir, dur, montage, sting, seed=11):
    # a mono 8 kHz track holding only the conversation, where it sits in the reel (the ducking reference)
    ref = os.path.join(assets_dir, "..", "..", ".cache", "voice_timeline.wav")
    os.makedirs(os.path.dirname(ref), exist_ok=True)
    delay = int(round(sting * 1000))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", montage, "-vn", "-ac", "1", "-ar", "8000", "-af", f"adelay={delay}", ref], check=True)
    bars = int(round(dur / (4 * 60 / 84.0)))
    prog = [["Am9", "Fmaj9", "Cmaj9", "G69"][b % 4] for b in range(bars)]
    prog[-2:] = ["G69", "Cmaj9"]
    sec = T.render_section("recap", dur, bars, prog, _plan(bars), seed)
    n = int(dur * SR)
    mix = sec[:n]
    for c in range(2):
        x = mix[:, c]
        x = T._hp(x, 38)
        x = T._lp(x, 9000)
        mix[:, c] = x
    act = T.voice_activity(ref, dur)
    mix = T.duck(mix, act)
    mix = np.tanh(mix * 1.1) / 1.1
    mix = mix * 10 ** (T.MASTER_DB / 20)
    # a short fade in and a longer fade out
    f_in, f_out = int(0.15 * SR), int(2.2 * SR)
    mix[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    mix[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
    wav = os.path.join(assets_dir, "music.wav")
    T.write_wav(wav, mix)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "192k", os.path.join(assets_dir, "music.m4a")], check=True)
    os.remove(wav)
    print(f"  music: {bars} bars at {bars and dur / bars / 4 and 60 / (dur / bars / 4):.1f} bpm")


TRACK = os.environ.get("RECAP_MUSIC", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "s4e6", "shorts", "music", "HOPE-recap-bg-elevenlabs-v2_5.mp3"))  # the ElevenLabs 2-minute bed made for the S4E6 recap, reused
UNDER_VOICE_LU = 18.0
DUCK = 0.28


def _decode(path, extra=()):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *extra, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)


def _lufs(arr):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=arr.tobytes(), capture_output=True)
    t = r.stderr.decode()
    return float(t[t.rindex("Summary"):].split("I:")[1].split("LUFS")[0])


def write_music(assets_dir, dur, montage, sting, seed=11):
    """The ElevenLabs track under the reel: 18 LU under the conversation, ducked a few dB while someone speaks (and opening up in the
    pauses and under the call to action), a touch louder while the track is still sparse, a long fade at the end."""
    import math
    n = int(dur * SR)
    voice = _decode(montage)
    voice = np.pad(voice, ((int(sting * SR), 0), (0, 0)))
    voice = np.pad(voice, ((0, max(0, n - len(voice))), (0, 0)))[:n]
    music = _decode(TRACK)
    music = np.pad(music, ((0, max(0, n - len(music))), (0, 0)))[:n]
    speech = voice[int(sting * SR):]
    gain = 10 ** ((_lufs(speech) - UNDER_VOICE_LU - _lufs(music[int(sting * SR):])) / 20)
    tt = np.arange(n) / SR
    intro = 1 + 0.55 * (1 - np.clip((tt - 9.2) / 1.2, 0, 1))
    env = np.abs(voice).max(1)
    k = int(SR * 0.02)
    env = np.convolve(env, np.ones(k) / k, "same")
    sm = np.zeros_like(env)
    a_att, a_rel = math.exp(-1 / (SR * 0.04)), math.exp(-1 / (SR * 0.45))
    acc, step = 0.0, 48
    for i in range(0, n, step):
        x = env[i]
        acc = x + (acc - x) * (a_att if x > acc else a_rel)
        sm[i:i + step] = acc
    duck = 1 - DUCK * np.clip(sm / 0.12, 0, 1)
    fade = np.clip((dur - tt) / 2.4, 0, 1) ** 1.5
    bed = music * (gain * intro * duck * fade * np.clip(tt / 0.15, 0, 1))[:, None]
    wav = os.path.join(assets_dir, "music.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=bed.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "aac", "-b:a", "192k", os.path.join(assets_dir, "music.m4a")], check=True)
    os.remove(wav)
    print(f"  music: ElevenLabs track, gain {20 * math.log10(gain):+.1f} dB")
