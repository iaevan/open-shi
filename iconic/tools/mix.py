"""Mix the film's sound: the narration and CeCe's sound bites (centre), the score and its sound effects (ducked under the voice).

    python3 -I iconic/tools/mix.py     ->  $ICONIC_WORK/out/master.wav  (stereo, 44.1 kHz, before the final loudness pass)

The music's level under speech is set by measurement: in the places where the voice is speaking, the score sits ~ MUSIC_UNDER_DB below it.
"""
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "s4e4", "shorts", "tools"))
import film  # noqa: E402
import track as T  # noqa: E402

SR = 44100
MUSIC_UNDER_DB = 19.0


def rd(path, ch):
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, 2) if ch == 2 else x


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def main():
    voice = rd(os.path.join(film.OUT, "narration.wav"), 1) + rd(os.path.join(film.OUT, "bites.wav"), 1)
    score = rd(os.path.join(film.OUT, "score.wav"), 2)
    n = len(score)
    v = np.zeros(n, np.float32)
    v[:min(n, len(voice))] = voice[:n]
    # a touch of presence and air on the voice, nothing else (it was already levelled and cleaned)
    spk = T.voice_activity(os.path.join(film.OUT, "voice_all_mono.wav"), n / SR)
    t = np.arange(n) / SR
    mask = np.interp(t, np.arange(len(spk)) * 0.01, spk) > 0.6
    vr = rms_db(v[mask])
    mr = rms_db(score[mask])
    gain = 10 ** ((vr - MUSIC_UNDER_DB - mr) / 20)
    print(f"voice rms (speaking) {vr:.1f} dB, music rms there {mr:.1f} dB -> music gain {20 * np.log10(gain):+.1f} dB")
    out = score * gain + v[:, None]
    peak = np.abs(out).max()
    print("peak before limiting", round(float(peak), 3))
    out = np.tanh(out * 0.9) / 0.9 if peak > 0.9 else out
    T.write_wav(os.path.join(film.OUT, "master.wav"), out)
    print("wrote master.wav", n / SR, "s")


if __name__ == "__main__":
    main()
