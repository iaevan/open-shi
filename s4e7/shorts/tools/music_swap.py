#!/usr/bin/env python3
"""Swap the background bed of the rendered Shorts for the ElevenLabs track, without re-rendering the picture.

    python3 -I shorts/tools/music_swap.py [ids...]      # writes shortN/assets/music.m4a (the stem finish_mix.sh mixes), default 1-8
    shorts/finish_mix.sh N slug [sfx]                    # then re-mix + normalise to -14 LUFS (see also remix_all.sh)

The track (shorts/music/*.mp3, ElevenLabs Music v2.5, 45 s instrumental) is cut to each Short's length (slowed by up to ~3 %
if the Short is longer than the track), set 18 LU under the voice, ducked a few dB while someone speaks, a touch louder
while the track is still sparse (first ~9 s), and faded out over the last 1.6 s.
"""
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(HERE)
TRACK = os.environ.get("REEL_MUSIC", os.path.join(SHORTS, "music", "HOPE-reel-bg-elevenlabs-v2_5.mp3"))
SR = 48000
UNDER_VOICE_LU = 18.0
DUCK = 0.28


def decode(path, extra=()):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *extra, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)


def lufs_of(arr):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=arr.tobytes(), capture_output=True)
    tail = r.stderr.decode()
    tail = tail[tail.rindex("Summary"):]
    return float(tail.split("I:")[1].split("LUFS")[0])


def build(voice_path, dur, out_path):
    n = int(dur * SR)
    voice = decode(voice_path)
    voice = np.pad(voice, ((0, max(0, n - len(voice))), (0, 0)))[:n]
    tlen = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", TRACK]).decode())
    tempo = min(1.0, (tlen - 0.1) / dur)                       # slow the track slightly if the Short outlasts it
    music = decode(TRACK, ("-af", f"atempo={tempo:.4f}") if tempo < 0.9999 else ())
    music = np.pad(music, ((0, max(0, n - len(music))), (0, 0)))[:n]
    gain = 10 ** ((lufs_of(voice) - UNDER_VOICE_LU - lufs_of(music)) / 20)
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
    fade = np.clip((dur - tt) / 1.6, 0, 1) ** 1.5
    fade_in = np.clip(tt / 0.15, 0, 1)
    bed = music * (gain * intro * duck * fade * fade_in)[:, None]
    wav = out_path.replace(".m4a", ".wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=bed.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "aac", "-b:a", "192k", out_path], check=True)
    os.remove(wav)
    return tempo, 20 * math.log10(gain)


def main(ids):
    for i in ids:
        d = os.path.join(SHORTS, f"short{i}", "assets")
        raw = os.path.join(SHORTS, "renders", "raw", f"short{i}.mp4")
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw]).decode())
        keep = os.path.join(d, "music_coded.m4a")
        if not os.path.exists(keep):                              # keep the old stem once, in case you want it back
            os.replace(os.path.join(d, "music.m4a"), keep)
        tempo, g = build(os.path.join(d, "voice.m4a"), dur, os.path.join(d, "music.m4a"))
        print(f"short{i}: {dur:.2f}s  track tempo x{tempo:.3f}  gain {g:+.1f} dB")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or [1, 2, 3, 4, 5, 6, 7, 8])
