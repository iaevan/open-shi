"""Audio for Episode Two (v2): Cheryl's narration (split at the interview inserts) + Viola's own words in those inserts + the series' official instrumental under it (ducked) + quiet synthesized sound design.
usage: python3 mix3.py A|B      ->  $EP/mix_A.wav / mix_B.wav   (48 kHz stereo, -14 LUFS integrated)
Part A (cold open) ends on the words 'And this is the story of Viola Davis' and is followed by the intro sting (its own audio),
Part B (chapters) is followed by the outro sting."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from e2common import *

part = sys.argv[1]; SR = 48000
TL = json.load(open(f"{EP}/timeline_{part}.json")); DUR = TL["duration"]; N = int(DUR * SR) + SR; L = TL["lead"]; GAPS = TL.get("gaps", [])
def TF(t): return L + t + sum(g["dur"] for g in GAPS if g["raw"] <= t)                  # raw narration time -> film time
NARR = AUD_A if part == "A" else AUD_B
MUSIC = os.path.join(HERE, "..", "..", "sting", "music", "official", "theme_instrumental.mp3")
VOICE_DB = -20.5
TRIM = 121.7; CLOSE0 = 1453.8 - TRIM; VO_END = 1505.6 - TRIM          # Full recording trimmed at 121.7 s; the closing chapter starts at 1453.8 s of the original
VOICE_CHAIN = ("highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,"
               "acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92")

def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()
def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20; fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)])
    db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]; return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60
def place(buf, x, t0):
    i = int(round(t0 * SR)); j = min(buf.shape[1], i + x.shape[1])
    if j > i: buf[:, i:j] += x[:, :j - i]

# ---------------------------------------------------------------- narration
voice = load(NARR, chain=VOICE_CHAIN); g = np.clip(VOICE_DB - active_rms_db(voice), -8, 8); voice = voice * 10 ** (g / 20); print(f"narration gain {g:+.1f} dB, {voice.shape[1] / SR:.1f} s")
dialogue = np.zeros((2, N), np.float32)
cuts = [0.0] + [g["raw"] for g in GAPS] + [voice.shape[1] / SR]                                       # narration is cut inside the pauses where an interview insert goes
for i in range(len(cuts) - 1):
    a, b = int(cuts[i] * SR), int(cuts[i + 1] * SR); seg = voice[:, a:b].copy(); fd = int(.012 * SR)
    if i > 0: seg[:, :fd] *= np.linspace(0, 1, fd)
    if i < len(cuts) - 2: seg[:, -fd:] *= np.linspace(1, 0, fd)
    place(dialogue, seg, TF(cuts[i]))
INTERVIEW_CHAIN = ("highpass=f=90,afftdn=nf=-30,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=1.4,"
                   "acompressor=threshold=-24dB:ratio=2.5:attack=10:release=200:makeup=2,alimiter=limit=0.92")
for g in GAPS:                                                                                         # Viola's own words: same loudness as the narration, a little denoised
    iv = load(f"{EP}/clips/{g['clip']}.wav", chain=INTERVIEW_CHAIN); gi = np.clip(VOICE_DB - active_rms_db(iv), -10, 10); iv = iv * 10 ** (gi / 20); fd = int(.04 * SR)
    iv[:, :fd] *= np.linspace(0, 1, fd); iv[:, -fd:] *= np.linspace(1, 0, fd); place(dialogue, iv, g["t0"] + 0.5); print(f"interview {g['clip']}: gain {gi:+.1f} dB, {iv.shape[1] / SR:.1f} s at film {g['t0'] + .5:.1f} s")
# only treat real speech as 'speaking' (short pauses between sentences should not pump the music)
hop = SR // 20; nfr = N // hop; vm = np.array([np.sqrt(np.mean(dialogue[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.5 * 20); vad = np.maximum.reduce([np.roll(vad, s_) for s_ in range(-k, k + 1)])                              # bridge gaps < 0.5 s

# ---------------------------------------------------------------- the official instrumental, looped with crossfades
song = load(MUSIC); song *= 10 ** ((-20.0 - active_rms_db(song, -50)) / 20); XF = int(3.0 * SR)
def loop_song(start_s, length_s):
    out = np.zeros((2, int(length_s * SR) + 2 * XF), np.float32); pos = 0; s0 = int(start_s * SR)
    first = True
    while pos < out.shape[1]:
        seg = song[:, s0:] if first else song
        seg = seg.copy()
        if first: seg[:, :int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
        else:
            seg[:, :XF] *= np.sin(np.linspace(0, np.pi / 2, XF)) ** 1 ; pos -= XF
        tail = seg[:, -XF:].copy(); seg[:, -XF:] *= np.cos(np.linspace(0, np.pi / 2, XF)); n = min(seg.shape[1], out.shape[1] - pos)
        out[:, pos:pos + n] += seg[:, :n]; pos += seg.shape[1]; first = False
    return out[:, :int(length_s * SR)]
music = np.zeros((2, N), np.float32)
if part == "A":
    m = loop_song(0.0, DUR); place(music, m, 0)
else:
    end_len = 10.2                                    # the song's own ending (breakdown -> return -> final hit -> ring-out) lands on the end of the episode
    body = loop_song(24.0, DUR - end_len + 2.0); place(music, body[:, :int((DUR - end_len + 2.0) * SR)], 0)
    fin = song[:, int(172.4 * SR):int(182.6 * SR)].copy(); XFE = int(2.0 * SR); fin[:, :XFE] *= np.sin(np.linspace(0, np.pi / 2, XFE)); body_tail = int((DUR - end_len) * SR)
    music[:, body_tail:body_tail + XFE] *= np.cos(np.linspace(0, np.pi / 2, XFE))[None, :]; place(music, fin, DUR - end_len)
fade_out = 1.0 if part == "A" else 0.0
if fade_out: music[:, int((DUR - fade_out) * SR):int(DUR * SR)] *= np.linspace(1, 0, int(DUR * SR) - int((DUR - fade_out) * SR))
# ducking: -6 dB when nobody speaks, -17.5 dB under the narration (a touch higher for the emotional closing lines)
target_db = -6.0 - 11.5 * vad
if part == "B":                                      # lift the music into the closing chapter's lines, then let the finale ring
    t_arr = (np.arange(nfr) + .5) * hop / SR; target_db += 3.5 * np.clip((t_arr - TF(CLOSE0)) / 8.0, 0, 1) * vad + 9.5 * np.clip((t_arr - TF(VO_END)) / 1.0, 0, 1) * (1 - vad)
def smooth_db(t, up=1.3, down=.30):
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t): y += (ku if v > y else kd) * (v - y); out[i] = y
    return out
env_db = smooth_db(target_db); env = np.interp(np.arange(N) / SR, (np.arange(nfr) + .5) * hop / SR, 10 ** (env_db / 20)).astype(np.float32); music *= env

# ---------------------------------------------------------------- sound design (quiet, synthesized)
rng = np.random.default_rng(11)
def band_noise(dur, lo, hi):
    return signal.sosfilt(signal.butter(3, [lo, hi], btype="band", fs=SR, output="sos"), rng.normal(0, 1, int(dur * SR)))
def hit(dur=3.2, f=52, peak=-24):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * f * t * (1 + .5 * np.exp(-t * 6))) * np.exp(-t * 2.2) + .25 * band_noise(dur, 2500, 9000) * np.exp(-t * 3.0)
    x[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR)); x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x]).astype(np.float32)
def whoosh(dur=1.0, peak=-27):
    n = int(dur * SR); t = np.linspace(0, 1, n); x = band_noise(dur, 700, 5200) * np.sin(np.pi * t) ** 2; x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x[::-1]]).astype(np.float32)
def chime(f=1318, dur=1.6, peak=-30):
    t = np.arange(int(dur * SR)) / SR; x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in [(1, 1, 3.0), (2.76, .3, 6), (5.4, .12, 10)]); x[:int(.003 * SR)] *= np.linspace(0, 1, int(.003 * SR)); x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9); return np.vstack([x, x]).astype(np.float32)
sfx = np.zeros((2, N), np.float32); log = []
def at(x, t, label): place(sfx, x, t); log.append((label, round(t, 1)))
for s in TL["shots"]:
    if s["k"] == "chap": at(whoosh(.9, -28), s["t0"], "chapter whoosh"); at(hit(2.4, 58, -27), s["t0"] + .15, "chapter hit")
    elif s["k"] == "film": at(whoosh(.8, -30), s["t0"] + .1, "film whoosh")
    elif s["k"] == "int": at(whoosh(.9, -31), s["t0"] + .05, "interview whoosh")
    elif s["k"] == "mog": at(whoosh(.8, -32), s["t0"] + .05, "mograph whoosh")
    elif s["k"] == "egot":
        for i, tt in enumerate(s["times"]): at(chime([1175, 1319, 1568, 1760][i], 1.8, -29), tt, "egot chime")
    elif s["k"] == "title0": at(hit(3.0, 50, -24), s["t0"] + .2, "title hit")
for o in TL["overlays"]:
    if o["k"] == "big": at(hit(2.4, 55, -26), o["t0"] + .3, "big hit")
print("sfx:", len(log))

mix = dialogue + music + sfx; mix = np.tanh(mix * .9) / np.tanh(.9); mix = mix[:, :int(DUR * SR)]
raw = f"{EP}/mix_{part}_raw.wav"; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); print("measured:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra")})
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
if part == "B": af += f",volume='1-0.3*min(1,max(0,(t-{DUR - 11.2:.2f})))':eval=frame"      # the song's closing hit lands near 0 dBTP after AAC encoding: ease the last ~11 s down 3 dB
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", f"{EP}/mix_{part}.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{EP}/mix_{part}.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(chk[chk.rindex("Summary:"):])
