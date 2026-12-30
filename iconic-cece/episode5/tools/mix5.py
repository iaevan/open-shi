"""Audio for Episode Five -> $EP/mix.wav (48 kHz stereo, -14 LUFS integrated, true peak <= -1.5 dBTP).
Layers: the host's opening and the narration (cut at the pauses where Tina Knowles's own voice comes in) with the same cleaning chain and level as the other episodes;
her own voice (audiobook sample, Oprah podcast, NPR, CBS Mornings), levelled to the narration; the series' official instrumental, ducked under every voice; the series
stings as delivered; sound effects from sfx-kit (CC0), each placed by its own sync point, plus a sewing machine from ElevenLabs (the one sound the kit has no match for).
  python3 mix5.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
import numpy as np
from scipy.io import wavfile
from e5common import EP, OPEN_MP3, NARR_MP3, STING, MUSIC, SFXKIT

TL = json.load(open(f"{EP}/timeline.json")); SR = 48000; TOTAL = TL["total"]; N = int(TOTAL * SR) + SR; B0, A0 = TL["B0"], TL["A0"]; GAPS = TL["gaps"]; VOICE_DB = -20.5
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
    if i < 0: x = x[:, -i:]; j = min(buf.shape[1], x.shape[1]); i = 0
    if j > i: buf[:, i:j] += x[:, :j - i]
def fade(x, fi=.012, fo=.012):
    x = x.copy(); a, b = min(int(fi * SR), x.shape[1]), min(int(fo * SR), x.shape[1])
    if a: x[:, :a] *= np.linspace(0, 1, a)
    if b: x[:, -b:] *= np.linspace(1, 0, b)
    return x
def smooth_db(t, up, down):
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t): y += (ku if v > y else kd) * (v - y); out[i] = y
    return out

# ---------------------------------------------------------------- voices
dlg = np.zeros((2, N), np.float32)
va = load(OPEN_MP3, chain=VOICE_CHAIN); ga = float(np.clip(VOICE_DB - active_rms_db(va), -8, 8)); va *= 10 ** (ga / 20); place(dlg, fade(va, .02, .05), A0)
A_end = A0 + va.shape[1] / SR; print(f"opening: gain {ga:+.1f} dB, {va.shape[1] / SR:.1f} s at film {A0:.1f}-{A_end:.1f}")
vb = load(NARR_MP3, chain=VOICE_CHAIN); gb = float(np.clip(VOICE_DB - active_rms_db(vb), -8, 8)); vb *= 10 ** (gb / 20); print(f"narration: gain {gb:+.1f} dB, {vb.shape[1] / SR:.1f} s")
cuts = [0.0] + [g["raw"] for g in GAPS] + [vb.shape[1] / SR]
for i in range(len(cuts) - 1):
    a, b = int(cuts[i] * SR), int(cuts[i + 1] * SR); seg = vb[:, a:b].copy(); fd = int(.015 * SR)
    if i > 0: seg[:, :fd] *= np.linspace(0, 1, fd)
    if i < len(cuts) - 2: seg[:, -fd:] *= np.linspace(1, 0, fd)
    place(dlg, seg, B0 + cuts[i] + sum(g["length"] for g in GAPS if g["raw"] <= cuts[i] + 1e-9))
for au in TL["audio"]:                                                                              # her own voice
    x = load(au["file"], ss=au["ss"], t=au["dur"], chain=INTERVIEW_CHAIN)
    g = float(np.clip(VOICE_DB - active_rms_db(x), -10, 10)); x *= 10 ** (g / 20); place(dlg, fade(x, .04, .08), au["at"])
    print(f"Tina Knowles {au['id']} ({au['src']}): gain {g:+.1f} dB, {x.shape[1] / SR:.1f} s at film {au['at']:.1f}")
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
STING_IN = TL["shots"][0]["t1"]; T_card, T_roll, T_out = TL["credits_t"], TL["roll_t"], TL["outro_t"]
music = np.zeros((2, N), np.float32)
place(music, fade(loop_song(0.0, A_end + 1.0 - STING_IN), .02, 1.0), STING_IN)                                     # under the opening
# under the chapters: one bed, edited at a bar line just before each chapter card so that a downbeat of the theme lands on the card's stitch-close hit
# (librosa beat grid of theme_instrumental: 85.99 bpm, saved as beats.npy; bar downbeats = every fourth beat, the strongest onsets)
DOWN = np.load(f"{EP}/beats.npy")[0::4]; DOWN = DOWN[(DOWN > 4.0) & (DOWN < 160.0)]; PERIOD = song.shape[1] / SR - 3.0; HIT, LEAD, XC = 1.45, 0.6, 0.8
cards = [c["t"] for c in TL["chapters"]]; ends = cards[1:] + [T_card + 1.0]; hit_pos = None
def eqp(x, fi, fo):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:, :a] *= np.sin(np.linspace(0, np.pi / 2, a))
    if b: x[:, -b:] *= np.cos(np.linspace(0, np.pi / 2, b))
    return x
for n, (tc, te) in enumerate(zip(cards, ends)):
    nat = 24.0 + LEAD + HIT if hit_pos is None else hit_pos + (tc - cards[n - 1])
    while nat > DOWN[-1] + 1.0: nat -= PERIOD                                                                       # the bed loops the song
    hit_pos = float(DOWN[np.argmin(np.abs(DOWN - nat))]); s0 = hit_pos - HIT - LEAD
    seg = loop_song(s0, te - tc + LEAD + (XC if n < len(cards) - 1 else 0.0))
    place(music, eqp(seg, 1.2 if n == 0 else XC, XC if n < len(cards) - 1 else .05), tc - LEAD)
    print(f"chapter {n + 1} bed: song {s0:6.2f} s from film {tc - LEAD:7.2f}; downbeat {hit_pos:6.2f} on the stitch hit at {tc + HIT:7.2f} (moved {hit_pos - nat:+.2f} s)")
fin = song[:, int(172.4 * SR):int(182.6 * SR)].copy(); XFE = int(1.6 * SR); fin[:, :XFE] *= np.sin(np.linspace(0, np.pi / 2, XFE)); place(music, fin, T_card)   # the song's own ending under the credits card
roll = loop_song(60.0, T_out - T_roll + 0.5); roll *= 10 ** (-9 / 20); place(music, fade(roll, 2.5, 2.2), T_roll - 0.4)                    # a quieter bed under the roll
t_arr = (np.arange(nfr) + .5) * hop / SR
target = -6.0 - 11.5 * vad                                                                                         # -6 dB bare, -17.5 dB under a voice
lift = (t_arr > TL["end_narration"] - 14) & (t_arr < TL["end_narration"] + 1); target[lift] += 3.0 * vad[lift]      # a touch up into the closing lines
env_db = smooth_db(target, 1.3, .30); env = np.interp(np.arange(N) / SR, t_arr, 10 ** (env_db / 20)).astype(np.float32); music *= env

# ---------------------------------------------------------------- the series stings, as delivered
def sting(which, at):
    x = load(STING[which]); m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", STING[which], "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(m[m.rindex("I:"):].split()[1]); x *= 10 ** ((-15.0 - lufs) / 20); place(music, x, at); print(f"{which} sting: {lufs:.1f} LUFS -> -15")
sting("intro", 0.0); sting("outro", T_out)

# ---------------------------------------------------------------- sound effects: sfx-kit (CC0), each placed so that its sync point meets the cue
KIT = {s["id"]: s for s in json.load(open(f"{SFXKIT}/sounds.json"))["sounds"]}
OWN = {"SEW": (f"{EP}/sfx_el/sew4.mp3", "highpass=f=120,lowpass=f=5200", 0.0)}                                    # ElevenLabs sound effect: a sewing machine, softened
cache = {}
def sfx_clip(name, trim):
    key = (name, trim)
    if key not in cache:
        if name in OWN: path, chain, sync = OWN[name]
        else: s = KIT[name]; path, chain, sync = f"{SFXKIT}/{s['file']}", None, s["sync"]["at"]
        x = load(path, chain=chain)
        if trim: x = fade(x[:, :int((sync + trim) * SR)], 0, min(.25, trim * .4))
        pk = np.abs(x).max() + 1e-9; cache[key] = (fade(x * (10 ** (-3 / 20) / pk), .002, .006), sync)
    return cache[key]
sfx = np.zeros((2, N), np.float32); used = set()
for e in TL["sfx"]:
    x, sync = sfx_clip(e["name"], e.get("trim")); place(sfx, x * 10 ** (e["db"] / 20), e["t"] - sync); used.add(e["name"])
print(f"sfx: {len(TL['sfx'])} cues, sounds {sorted(used)}")

mix = dlg + music + sfx; mix = np.tanh(mix * .9) / np.tanh(.9); mix = mix[:, :int(TOTAL * SR)]
raw = f"{EP}/mix_raw.wav"; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); print("measured:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra")})
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", f"{EP}/mix.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{EP}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(chk[chk.rindex("Summary:"):])
