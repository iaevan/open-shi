"""Audio for Episode Four -> $EP/mix.wav (48 kHz stereo, -14 LUFS integrated, true peak <= -1.5 dBTP).
Layers: the host's cold open (A) and the narration (B, cut at the pauses where B.'s own voice comes in) with the same cleaning chain and level as the other episodes; B.'s own voice (NPR radio
excerpts + a CBS interview excerpt), levelled to the narration; the series' official instrumental under it, ducked under every voice; the series stings as delivered; subtle REAL sound effects
downloaded from the Higgsfield / Epidemic Sound catalogue (sfx/*.mp3, none generated) at the cues in timeline.json; two very quiet real ambience beds (a fireplace under 'The Art of Gathering', a dining room under
'Creating Her Own Table').   python3 mix4.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from e4common import EP, SRC, A_MP3, B_MP3, HERE
TL = json.load(open(f"{EP}/timeline.json")); SR = 48000; TOTAL = TL["total"]; N = int(TOTAL * SR) + SR; B0, A0 = TL["B0"], TL["A0"]; GAPS = TL["gaps"]
SFXD = f"{EP}/sfx"; MUSIC = os.path.join(HERE, "..", "..", "sting", "music", "official", "theme_instrumental.mp3"); VOICE_DB = -20.5
VOICE_CHAIN = "highpass=f=75,equalizer=f=230:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.0:g=1.8,acompressor=threshold=-22dB:ratio=2.2:attack=15:release=220:makeup=2,alimiter=limit=0.92"
INTERVIEW_CHAIN = "highpass=f=90,afftdn=nf=-30,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=1.4,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=200:makeup=2,alimiter=limit=0.92"
def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()
def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20; fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)]); db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]
    return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60
def place(buf, x, t0):
    i = int(round(t0 * SR)); j = min(buf.shape[1], i + x.shape[1])
    if j > i and i >= 0: buf[:, i:j] += x[:, :j - i]
def fade(x, fi=.012, fo=.012):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:, :a] *= np.linspace(0, 1, a)
    if b: x[:, -b:] *= np.linspace(1, 0, b)
    return x
def smooth_db(t, up, down):
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t): y += (ku if v > y else kd) * (v - y); out[i] = y
    return out

# ---------------------------------------------------------------- voices
dlg = np.zeros((2, N), np.float32)
va = load(A_MP3, chain=VOICE_CHAIN); ga = float(np.clip(VOICE_DB - active_rms_db(va), -8, 8)); va *= 10 ** (ga / 20); place(dlg, fade(va, .02, .05), A0); print(f"cold open: gain {ga:+.1f} dB, {va.shape[1] / SR:.1f} s at film {A0:.1f}")
vb = load(B_MP3, chain=VOICE_CHAIN); gb = float(np.clip(VOICE_DB - active_rms_db(vb), -8, 8)); vb *= 10 ** (gb / 20); print(f"narration: gain {gb:+.1f} dB, {vb.shape[1] / SR:.1f} s")
cuts = [0.0] + [g["raw"] for g in GAPS] + [vb.shape[1] / SR]
for i in range(len(cuts) - 1):
    a, b = int(cuts[i] * SR), int(cuts[i + 1] * SR); seg = vb[:, a:b].copy(); fd = int(.015 * SR)
    if i > 0: seg[:, :fd] *= np.linspace(0, 1, fd)
    if i < len(cuts) - 2: seg[:, -fd:] *= np.linspace(1, 0, fd)
    place(dlg, seg, B0 + cuts[i] + sum(g["length"] for g in GAPS if g["raw"] <= cuts[i] + 1e-9))
for s in TL["shots"]:                                                                             # B.'s own voice
    au = s.get("audio")
    if not au: continue
    if au["src"] == "V03": x = load(f"{SRC}/audio/V03_b_smith_npr_weekend_edition_healthy_southern_2009.mp3", ss=au["ss"], t=au["dur"], chain=INTERVIEW_CHAIN)
    else: x = load(f"{EP}/clips/{s['id']}.wav", chain=INTERVIEW_CHAIN)
    g = float(np.clip(VOICE_DB - active_rms_db(x), -10, 10)); x *= 10 ** (g / 20); place(dlg, fade(x, .04, .06), au["at"]); print(f"B. Smith {s['id']}: gain {g:+.1f} dB, {x.shape[1] / SR:.1f} s at film {au['at']:.1f}")
hop = SR // 20; nfr = N // hop; vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.5 * 20); vad = np.maximum.reduce([np.roll(vad, s_) for s_ in range(-k, k + 1)])

# ---------------------------------------------------------------- music: the official instrumental
song = load(MUSIC); song *= 10 ** ((-20.0 - active_rms_db(song, -50)) / 20); XF = int(3.0 * SR)
def loop_song(start_s, length_s):
    out = np.zeros((2, int(length_s * SR) + 2 * XF), np.float32); pos = 0; s0 = int(start_s * SR); first = True
    while pos < out.shape[1]:
        seg = (song[:, s0:] if first else song).copy()
        if first: seg[:, :int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
        else: seg[:, :XF] *= np.sin(np.linspace(0, np.pi / 2, XF)); pos -= XF
        seg[:, -XF:] *= np.cos(np.linspace(0, np.pi / 2, XF)); n = min(seg.shape[1], out.shape[1] - pos); out[:, pos:pos + n] += seg[:, :n]; pos += seg.shape[1]; first = False
    return out[:, :int(length_s * SR)]
music = np.zeros((2, N), np.float32); T_card, T_out = TL["credits_t"], TL["outro_t"]; A_end = A0 + va.shape[1] / SR
place(music, fade(loop_song(0.0, A_end + 1.0 - STING_IN if False else A_end + 1.0 - 8.4), .02, 1.0), 8.4)               # under the cold open
place(music, fade(loop_song(24.0, T_card - B0 + 1.0), 1.2, .05), B0 - 0.6)                                           # under the chapters
fin = song[:, int(172.4 * SR):int(182.6 * SR)].copy(); XFE = int(1.6 * SR); fin[:, :XFE] *= np.sin(np.linspace(0, np.pi / 2, XFE)); place(music, fin, T_card)   # the song's own ending under the credits card
roll = loop_song(60.0, T_out - T_card - 9.0 + 0.5); roll *= 10 ** (-9 / 20); place(music, fade(roll, 2.5, 2.2), T_card + 8.6)                    # a quieter bed under the roll
t_arr = (np.arange(nfr) + .5) * hop / SR
target = -6.0 - 11.5 * vad                                                                                      # -6 dB bare, -17.5 dB under a voice
target[(t_arr > TL["end_narration"] - 14) & (t_arr < TL["end_narration"] + 1)] += 3.0 * vad[(t_arr > TL["end_narration"] - 14) & (t_arr < TL["end_narration"] + 1)]   # lift a touch into the closing lines
env_db = smooth_db(target, 1.3, .30); env = np.interp(np.arange(N) / SR, t_arr, 10 ** (env_db / 20)).astype(np.float32); music *= env

# ---------------------------------------------------------------- the series stings, as delivered
def sting(which, at):
    x = load(f"{EP}/sting_drive/ICONIC_HerStory_{which}_16x9.mp4"); m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f"{EP}/sting_drive/ICONIC_HerStory_{which}_16x9.mp4", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(m[m.rindex("I:"):].split()[1]); x *= 10 ** ((-15.0 - lufs) / 20); place(music, x, at); print(f"{which} sting: {lufs:.1f} LUFS -> -15")
STING_IN = 8.4
sting("intro", 0.0); sting("outro", T_out)

# ---------------------------------------------------------------- real sound effects (downloaded from the Higgsfield / Epidemic Sound catalogue), subtle
SFXCUT = {"whoosh_soft": 2.2, "whoosh_light": 1.4, "bells_festive": 3.2, "bells_tiny": 2.2, "sparkle_long": 3.4, "twinkle": 2.6, "boom": 2.4, "pageturn": 1.3, "shutter": .8, "ui_pop": .7, "clink": .55}
cache = {}
def sfx_clip(name):
    if name not in cache:
        x = load(f"{SFXD}/{name}.mp3", t=SFXCUT.get(name, 3.0)); pk = np.abs(x).max() + 1e-9; x = x * (10 ** (-3 / 20) / pk); cache[name] = fade(x, .004, min(.5, x.shape[1] / SR * .5))
    return cache[name]
sfx = np.zeros((2, N), np.float32)
for e in TL["sfx"]: place(sfx, sfx_clip(e["name"]) * 10 ** (e["db"] / 20), e["t"])
amb = np.zeros((2, N), np.float32)
for a in TL["ambience"]:                                                                                          # real room tone, very low, faded in and out
    x = load(f"{SFXD}/{a['name']}.mp3"); x *= 10 ** ((a["db"] - active_rms_db(x, -70)) / 20); L = int((a["t1"] - a["t0"]) * SR); out = np.zeros((2, L), np.float32); pos = 0; xf = int(2.0 * SR)
    while pos < L:
        seg = x.copy(); seg[:, :xf] *= np.linspace(0, 1, xf) if pos else 1; seg[:, -xf:] *= np.linspace(1, 0, xf); n = min(seg.shape[1], L - pos); out[:, pos:pos + n] += seg[:, :n]; pos += seg.shape[1] - xf
    place(amb, fade(out, 2.5, 2.5), a["t0"]); print(f"ambience {a['name']}: {a['t0']:.0f}-{a['t1']:.0f} s at {a['db']} dBFS rms")

mix = dlg + music + sfx + amb; mix = np.tanh(mix * .9) / np.tanh(.9); mix = mix[:, :int(TOTAL * SR)]
raw = f"{EP}/mix_raw.wav"; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); print("measured:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra")})
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", f"{EP}/mix.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{EP}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(chk[chk.rindex("Summary:"):])
