"""The film's soundtrack -> <out_dir>/mix.wav (48 kHz stereo, -14 LUFS integrated, true peak <= -1.5 dBTP after the AAC encode).
  ICONIC_WORK=<work> python3 mix.py <timeline.json> <narr_dir> <out_dir>
Layers: the narration paragraphs and the series sign-off at the timeline's times; the series' official instrumental with a downbeat on every chapter card, ducked under
the voice, with two near-silences (before "Ms. Pat has given..." and before "And the room has learned to listen"); the series stings; sound effects from sfx-kit (CC0),
each placed by its own sync point and driven by the edit (glass, wood, paper and squeegee by chapter); a synthesised room tone.  The television excerpts are silent."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
import librosa
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
from e7common import STING, MUSIC, SFXKIT

tl_path, narr, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
TL = json.load(open(tl_path))
SHOTS = TL["shots"]
CH = TL["chapters"]
BEATS = TL["beats"]
CRED0, ROLL0, OUT0 = TL["cred"]
SR = 48000
TOTAL = TL["total"]
N = int(TOTAL * SR) + 2 * SR
tt = np.arange(N) / SR
rng = np.random.default_rng(7)
VOICE_DB = -20.5
VOICE_CHAIN = ("highpass=f=70,equalizer=f=210:t=q:w=1.2:g=-1.2,equalizer=f=3400:t=q:w=1.0:g=1.4,"
               "acompressor=threshold=-24dB:ratio=2:attack=15:release=250:makeup=1.5,alimiter=limit=0.92")


def load(path, chain=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()


def active_rms_db(x, floor=-46):
    m = x.mean(axis=0)
    hop = SR // 20
    fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)])
    act = fr[20 * np.log10(fr + 1e-9) > floor]
    return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60


def place(buf, x, t0):
    i = int(round(t0 * SR))
    if i < 0:
        x = x[:, -i:]
        i = 0
    j = min(buf.shape[1], i + x.shape[1])
    if j > i:
        buf[:, i:j] += x[:, :j - i]


def fade(x, fi=.012, fo=.012):
    x = x.copy()
    a, b = min(int(fi * SR), x.shape[1]), min(int(fo * SR), x.shape[1])
    if a:
        x[:, :a] *= np.linspace(0, 1, a)
    if b:
        x[:, -b:] *= np.linspace(1, 0, b)
    return x


def eqp(x, fi, fo):
    x = x.copy()
    a, b = int(fi * SR), int(fo * SR)
    if a:
        x[:, :a] *= np.sin(np.linspace(0, np.pi / 2, a))
    if b:
        x[:, -b:] *= np.cos(np.linspace(0, np.pi / 2, b))
    return x


def smooth_db(t, up, down):
    res = np.empty_like(t)
    y = t[0]
    ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t):
        y += (ku if v > y else kd) * (v - y)
        res[i] = y
    return res


def trap(a, b, tin, tout):
    """0..1 envelope: rises over tin to reach 1 at a, holds to b, falls over tout"""
    return (np.clip((tt - (a - tin)) / max(tin, 1e-3), 0, 1) * np.clip(1 - (tt - b) / max(tout, 1e-3), 0, 1)).astype(np.float32)


# ============================================================================ narration
dlg = np.zeros((2, N), np.float32)


def put_voice(path, t0):
    x = fade(load(path, chain=VOICE_CHAIN), .01, .03)
    gain = float(np.clip(VOICE_DB - active_rms_db(x), -10, 10))          # each take levelled on its own
    place(dlg, x * 10 ** (gain / 20), t0)
    return gain


gains = [put_voice(f"{narr}/b{b['i']:02d}.wav", b["t0"]) for b in BEATS]
gains.append(put_voice(f"{narr}/title.wav", TL["title_line"]["t0"]))
print(f"narration: {len(BEATS)} paragraphs and the sign-off at {TL['title_line']['t0']:.2f} s, gain {min(gains):+.1f} to {max(gains):+.1f} dB")

# a short synthetic room: more of it in the stone hall (chapters 1 and 6) than in the paper chapters
n_ir = int(.9 * SR)
ir = rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (.22 * SR))
ir = sosfilt(butter(2, 5200, "low", fs=SR, output="sos"), ir)
ir = sosfilt(butter(2, 160, "high", fs=SR, output="sos"), ir)
ir = np.concatenate([np.zeros(int(.012 * SR)), ir])
ir /= np.sqrt((ir ** 2).sum())
wet = fftconvolve(dlg.mean(0), ir)[:N].astype(np.float32)
hall = np.zeros(N, np.float32)
air = np.zeros(N, np.float32)
for c in CH:
    if c["n"] in (0, 5):
        hall = np.maximum(hall, trap(c["body0"], c["end"], .8, .8))
    else:
        air = np.maximum(air, trap(c["body0"], c["end"], .9, .9))
wet_gain = (10 ** (-23 / 20) + (10 ** (-16 / 20) - 10 ** (-23 / 20)) * hall).astype(np.float32)
dlg += np.stack([wet * wet_gain, np.roll(wet, 37) * wet_gain])

hop = SR // 20
nfr = N // hop
vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)])
vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.5 * 20)
vad = np.maximum.reduce([np.roll(vad, s) for s in range(-k, k + 1)])

# ============================================================================ music: the official instrumental
song = load(MUSIC)
song *= 10 ** ((-20.0 - active_rms_db(song, -50)) / 20)
_, bt = librosa.beat.beat_track(y=song.mean(0), sr=SR, units="time", start_bpm=86)
idx = np.arange(len(bt))
pb, b0 = np.polyfit(idx, bt, 1)
BAR = 4 * pb
SONG_LEN = song.shape[1] / SR
print(f"theme: {SONG_LEN:.1f} s, {60 / pb:.2f} bpm, grid residual {np.std(bt - b0 - pb * idx) * 1000:.0f} ms")
DOWN = b0 + BAR * np.arange(-1, int((SONG_LEN - b0) / BAR) + 1)
DOWN = DOWN[(DOWN > 0) & (DOWN < SONG_LEN - BAR)]


def down(s):
    return float(DOWN[np.argmin(np.abs(DOWN - s))])


LOOP_A, LOOP_B = down(20.0), down(168.0)
XF = int(.9 * SR)


def song_bed(start_s, length_s):
    """the song from start_s for length_s; past the loop end it jumps back at a bar line with an equal-power crossfade"""
    total = int(length_s * SR)
    bed = np.zeros((2, total), np.float32)
    pos, s, first = 0, start_s, True
    while pos < total:
        a = int(s * SR)
        b = int(LOOP_B * SR) + XF // 2
        seg = song[:, a:b].copy() if s < LOOP_B else song[:, a:].copy()
        if not first:
            seg[:, :XF] *= np.sin(np.linspace(0, np.pi / 2, XF))
        wrap = (s < LOOP_B) and (pos + seg.shape[1] - XF < total)
        if wrap:
            seg[:, -XF:] *= np.cos(np.linspace(0, np.pi / 2, XF))
        n = min(seg.shape[1], total - pos)
        bed[:, pos:pos + n] += seg[:, :n]
        if not wrap:
            break
        pos += seg.shape[1] - XF
        s = LOOP_A - XF / 2 / SR
        first = False
    return bed


cards = [c["card0"] for c in CH]
ends = cards[1:] + [CRED0]
XC = .8
music = np.zeros((2, N), np.float32)
STARTS = [3.5, 70.0, 55.0, 29.0, 40.0, None]
STARTS[5] = LOOP_B - (ends[5] - cards[5])
for n, (tc, te) in enumerate(zip(cards, ends)):
    hit = down(STARTS[n])
    pre = 0.0 if n == 0 else XC
    post = XC if n < len(cards) - 1 else .05
    place(music, eqp(song_bed(hit - pre, te - tc + pre), .15 if n == 0 else XC, post), tc - pre)
    print(f"chapter {n + 1} bed: song downbeat {hit:6.2f} s on the card at {tc:7.2f}")
fin_a = down(172.4)
fin = song[:, int(fin_a * SR):].copy()
place(music, fin, CRED0)                                                   # the song's own ending under the credits card
roll_t0 = CRED0 + fin.shape[1] / SR - 1.4
roll = song_bed(down(62.0), OUT0 - roll_t0 + .6) * 10 ** (-9 / 20)
place(music, eqp(roll, 1.4, 2.2), roll_t0)

t_arr = (np.arange(nfr) + .5) * hop / SR
target = -5.0 - 11.5 * vad                                                 # -5 dB bare, -16.5 dB under a voice
last = (t_arr > BEATS[-1]["t1"] - 12) & (t_arr < BEATS[-1]["t1"] + 1)
target[last] += 2.5 * vad[last]                                            # a touch up into the closing lines
env = np.interp(np.arange(N) / SR, t_arr, 10 ** (smooth_db(target, 1.3, .30) / 20)).astype(np.float32)
music *= env
shot = {s["id"]: s for s in SHOTS}
given = next(s for s in SHOTS if s["s"] == "six" and s["p"].get("mode") == "last")
finale = next(s for s in SHOTS if s["s"] == "finale")
for a, b, d, nm in [(given["t0"] - .9, given["t0"] + 1.0, -26.0, "before 'Ms. Pat has given'"), (finale["t0"] - 1.0, finale["t0"] + 1.6, -32.0, "before 'And the room has learned to listen'")]:
    music *= (1 - (1 - 10 ** (d / 20)) * trap(a, b, .7, 1.2)).astype(np.float32)
    print(f"near-silence {nm}: {a:.2f}-{b:.2f} s, music {d:+.0f} dB")


# ============================================================================ the series stings, as delivered
def sting(which, at):
    x = load(STING[which])
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", STING[which], "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(m[m.rindex("I:"):].split()[1])
    place(music, x * 10 ** ((-15.0 - lufs) / 20), at)


sting("intro", 0.0)
sting("outro", OUT0)


# ============================================================================ room tone
def room(kind):
    w = rng.standard_normal((2, N)).astype(np.float32)
    if kind == "hall":
        br = np.cumsum(w.astype(np.float64), axis=1)
        br -= br.mean(axis=1, keepdims=True)
        br = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), br, axis=1)
        br = sosfilt(butter(2, 420, "low", fs=SR, output="sos"), br, axis=1)
        br /= np.abs(br).max() + 1e-9
        mod = 1 + .25 * np.sin(2 * np.pi * .07 * tt)[None] + .18 * np.sin(2 * np.pi * .031 * tt + 1.3)[None]
        hiss = sosfilt(butter(2, 2200, "low", fs=SR, output="sos"), w, axis=1) * .03
        return ((br * mod * .55 + hiss) * 10 ** (-40 / 20)).astype(np.float32)
    pk = sosfilt(butter(2, 3000, "low", fs=SR, output="sos"), w, axis=1)
    pk = sosfilt(butter(1, 120, "high", fs=SR, output="sos"), pk, axis=1)
    pk /= np.abs(pk).max() + 1e-9
    return (pk * 10 ** (-47 / 20)).astype(np.float32)


hall_tone = room("hall")
rt = hall_tone * np.maximum(hall, trap(TL["slot"][0], TL["slot"][1], .8, .8) * .6)[None] + room("air") * air[None]

# ============================================================================ sound effects (sfx-kit, CC0), driven by the edit
KIT = {s["id"]: s for s in json.load(open(f"{SFXKIT}/sounds.json"))["sounds"]}
CUES = []
R = np.random.default_rng(11)


def cue(t, name, db=-24.0, rate=1.0, pan=0.0, trim=None):
    CUES.append(dict(t=float(t), name=name, db=float(db), rate=float(rate), pan=float(pan), trim=trim))


def pan_x(x):
    return float(np.clip((x - 960) / 1100, -.7, .7))


def jit():
    return .92 + .16 * R.random()


def hits(times, name, db, rate=1.0, pan=0.0):
    for i, t in enumerate(times):
        cue(t, name, db, rate * (1 + .03 * i), pan)


def carve(t0, t1):
    """the knife: three strokes across the time the block takes to cut"""
    for i, f in enumerate((.04, .38, .7)):
        cue(t0 + (t1 - t0) * f, "foley-wood-slide", -25, .78 + .09 * i, -.3 + .3 * i)


def planks(items):
    for it in items or []:
        _, at, x = it[0], it[1], it[2]
        cue(at, "foley-wood-touch", -21, jit(), pan_x(x))


TRANS = {"shard": [(0.0, "foley-glass-slide", -23, .9), (.4, "shimmer-short-sparkle", -28, 1.0)],
         "peel": [(.05, "foley-paper-slide", -22, .85)],
         "pull": [(0.0, "swish-medium", -23, .9), (.9, "foley-paper-touch", -28, 1.0)],
         "paper": [(.05, "props-page-turn", -25, 1.0)],
         "flash": [(0.0, "mechanical-shutter-light", -25, 1.0), (.02, "shimmer-short-bright", -30, 1.0)]}

# chapter cards, the series title slot, the credits
for c in CH:
    t0 = c["card0"]
    cue(t0 + .08, "foley-fabric-slide", -23, .9)
    cue(t0 + .45, "whoosh-medium-soft", -27, .95)
    cue(t0 + .92, "shimmer-medium-soft", -26)
    cue(t0 + 1.05, "mechanical-latch-light", -24)
s0 = TL["slot"][0]
cue(s0 + .05, "boom-hit-soft", -18)
cue(s0 + .3, "shimmer-long-bright", -24)
cue(TL["name_at"], "shimmer-long-bright", -27)
cue(TL["name_at"] + .1, "tone-ding-low", -30)
cue(CRED0 + .1, "whoosh-medium-soft", -25)
cue(CRED0 + .35, "shimmer-medium-soft", -28)

for s in SHOTS:
    k, p, t0 = s["s"], s.get("p") or {}, s["t0"]
    for f, nm, db, rate in TRANS.get(s.get("tr"), []):
        cue(t0 + f * .6, nm, db, rate)
    # ---- stained glass
    if k == "open":
        cue(p["on"], "boom-hit-soft", -21)
        cue(p["on"] + .15, "shimmer-long-soft", -23)
        hits([q[1] for q in p["lines"][1:]], "foley-glass-touch", -26)
    elif k in ("settle", "stone", "pullback"):
        if k == "stone":
            for i, t in enumerate(p["words"]):
                cue(t, "impact-light-firm", -25, .9 + .03 * i)
            cue(p["words"][-1] + .45, "shimmer-long-bright", -23)
        else:
            hits(p.get("cue", []), "tone-ding-low", -31)
    elif k == "macro":
        cue(p["sweep"] - .1, "shimmer-long-soft", -25)
        for tx in p.get("text", []):
            cue(tx[1], "foley-glass-touch", -24, jit(), pan_x(tx[2]))
    elif k == "lancet":
        if p.get("build"):
            cue(p["build"][0], "foley-glass-slide", -24, .75)
            cue(max(p["build"][1], p["build"][0] + .8), "tone-ding-mid", -28)
        lights = p.get("light") or []
        peak = next((t for t, v in lights[1:] if v >= 1.0), None)
        if peak:
            cue(peak, "shimmer-medium-bright", -25)
        for tx in p.get("text", []):
            cue(tx[1], "foley-glass-touch", -24, jit(), pan_x(tx[2]))
    elif k == "six":
        times = p["words"] if p["mode"] == "words" else p["cue"]
        if p["mode"] in ("words", "light"):
            for i, t in enumerate(times[:5]):
                cue(t, f"tone-step-{i + 1}", -26, 1.0, -.6 + .3 * i)
        elif p["mode"] == "last":
            cue(times[3], "boom-hit-soft", -25)
            cue(times[3] + .1, "shimmer-long-bright", -22)
        else:
            hits(times, "shimmer-short-soft", -27)
    elif k in ("pair", "trio"):
        for i, t in enumerate(p["cue"]):
            cue(t, "shimmer-short-sparkle", -26, 1.0 + .05 * i, -.5 + .5 * i)
    elif k == "sun":
        for w, t in p["words"]:
            cue(t, "shimmer-medium-soft", -25)
    elif k == "ask":
        for i, (_, t) in enumerate(p["lines"]):
            cue(t, "swish-soft", -28, .85 + .08 * i)
        cue(p["lines"][-1][1] + .25, "tone-ding-low", -27)
    elif k == "finale":
        cue(p["listen"] + .5, "shimmer-long-bright", -24)
    elif k == "framed":
        nm = {"glass": "foley-glass-touch", "paper": "foley-paper-touch", "dossier": "foley-card-touch", "silk": "swish-soft"}[p["world"]]
        for tx in p["text"]:
            big = tx[4] >= 100
            cue(tx[1], nm, -23 if big else -28, jit(), pan_x(tx[2]))
    # ---- woodcut
    elif k == "wood":
        fig = p.get("fig") or {}
        if fig.get("carve"):
            carve(*fig["carve"])
        planks(p.get("planks"))
        for tx in p.get("types", []):
            cue(tx[1], "impact-heavy-firm", -23)
        if p.get("burst"):
            cue(p["burst"], "shimmer-short-bright", -26)
    elif k == "wpair":
        cue(t0 + .1, "foley-paper-slide", -27, .9)
        planks(p["planks"])
    elif k == "wmic":
        carve(*p["carve"])
        cue(p["spread"], "whoosh-slow-soft", -22)
        cue(p["spread"] + .05, "shimmer-medium-bright", -27)
        planks([[a, b, c] for a, b, c, *_ in p["planks"]])
        cue(p["foot"][1], "foley-wood-touch", -25)
    elif k == "wclock":
        cue(p["spin"][0], "time-clock-fast", -27, 1.0, 0, max(.6, p["spin"][1] - p["spin"][0]))
        cue(p["rings"], "tone-ding-mid", -25)
        planks(p["planks"])
    elif k == "wsplit":
        cue(p["cue"][0], "foley-wood-touch", -21, .95, -.4)
        cue(p["cue"][1], "foley-wood-slide", -26, 1.2)
        cue(p["cue"][2], "impact-medium-firm", -23, .9, .4)
    elif k == "wblock":
        planks(p["planks"])
        cue(p["pull"], "foley-paper-slide", -23, .8)
    elif k == "wbubbles":
        for i, t in enumerate(p["cue"]):
            cue(t, "pop-medium-in", -24, .85 + .12 * i, -.5 + .5 * i)
    elif k == "wseason":
        carve(*p["carve"])
        planks(p["planks"])
    elif k == "wobject":
        cue(t0 + .1, "foley-card-slide" if p["obj"] == "cards" else "foley-plastic-touch", -27)
        planks(p["planks"])
    elif k == "wplanned":
        cue(p["cue"][0], "foley-wood-touch", -22, 1.0, -.4)
        cue(p["cue"][2], "foley-wood-slide", -24, .85, .3)
        cue(p["cue"][3], "impact-heavy-soft", -20)
    elif k == "wask":
        for i, w in enumerate(p["words"]):
            cue(w[1], "impact-medium-soft", -23 if i < 3 else -18, .9 + .04 * i)
    elif k == "wlist":
        for _, at, strike in p["rows"]:
            cue(at, "foley-card-touch", -24, jit())
            cue(strike, "writing-marker-draw", -26, 1.0, 0, .35)
        cue(p["last"][1], "impact-medium-firm", -21)
        cue(p["last"][2], "bass-sub-drop-short", -22)
    # ---- halftone dossier
    elif k == "dhero":
        for i, (_, t) in enumerate(p["head"]):
            cue(t, "impact-medium-firm", -23, 1.0 - .08 * i)
        cue(p["note"][1], "foley-paper-touch", -28)
    elif k == "dossier":
        cue(p["cue"][0], "foley-card-touch", -22, 1.0, .2)
        cue(p["cue"][1], "props-tape", -25, 1.0, -.1)
        cue(p["cue"][2], "foley-card-touch", -22, .9, .5)
        cue(p["cue"][3], "impact-heavy-firm", -19)
    elif k == "dclip":
        cue(t0 + .02, "mechanical-switch-light", -26)
        cue(p["head"][1], "impact-light-firm", -24)
    elif k == "dslam":
        cue(p["hit"], "impact-deep-hard", -15)
        cue(p["hit"] + .02, "boom-hit-medium", -22)
    elif k == "dloupe":
        cue(t0 + .25, "swish-soft", -27, .8)
        cue(p["hit"], "mechanical-latch-light", -21)
        cue(p["hit"], "impact-light-firm", -25)
    elif k == "dcards":
        for i, c in enumerate(p["cards"]):
            cue(c[1], "foley-card-touch", -21, .9 + .08 * i, -.5 + .5 * i)
    elif k == "dlink":
        for i, (_, t) in enumerate(p["words"]):
            cue(t, "impact-medium-soft", -23, 1.0 + .1 * i)
    elif k == "dstamp":
        cue(p["hit"] - .02, "impact-deep-hard", -13)
        cue(p["hit"] + .02, "boom-hit-strong", -22)
        cue(p["hit"] + .05, "foley-wood-touch", -24)
    elif k == "dnotes":
        for i, (_, t) in enumerate(p["notes"]):
            cue(t, "foley-paper-touch", -22, .9 + .1 * i, -.5 + .5 * i)
        cue(p["notes"][2][1] - .2, "foley-paper-slide", -27)
    elif k == "dresolve":
        for w in (p["head"], p["sub"]):
            cue(w[1] - .1, "swish-soft", -27)
    elif k == "dvoice":
        for i, (_, t) in enumerate(p["head"]):
            cue(t, "impact-medium-soft", -24, 1.0 - .06 * i)
    elif k == "dboard":
        cue(t0 + .15, "foley-paper-slide", -27, .9)
        hits(p["cue"], "foley-paper-touch", -26)
    # ---- silkscreen: one squeegee stroke for every pull of ink
    else:
        if k == "rabbit":
            pulls = list(p["t"]) + [p["year"]]
        elif k in ("stv", "sexplode", "swords", "sgrow", "sstage"):
            pulls = [w[1] for w in p["words"]]
        else:
            pulls = list(p.get("cue", []))
        cue(t0 + .1, "swish-medium", -27, .8)
        for i, t in enumerate(pulls):
            cue(t, "swish-soft", -24, .85 + .25 * R.random(), float(R.uniform(-.4, .4)))
        if k == "stv":
            cue(t0 + .05, "mechanical-switch-heavy", -23)
        if k == "swall":
            cue(t0 + .3, "whoosh-slow-soft", -26, .95)
        if k == "sexplode":
            cue(t0 + .3, "foley-card-slide", -28)

for lt in TL["lower_thirds"]:
    cue(lt["t0"] + .1, "swish-soft", -30)
cue(BEATS[-1]["t1"] - .2, "celebration-applause-small", -21)                 # the room answers the last line
cue(BEATS[-1]["t1"] + 1.6, "shimmer-long-soft", -29)

missing = sorted({c["name"] for c in CUES} - set(KIT))
assert not missing, missing
cache = {}


def clip_sfx(name, rate, trim):
    key = (name, round(rate, 3), trim)
    if key not in cache:
        s = KIT[name]
        x = load(f"{SFXKIT}/{s['file']}")
        sync = s["sync"]["at"]
        if rate != 1.0:
            n = int(x.shape[1] / rate)
            src = np.arange(n) * rate
            x = np.stack([np.interp(src, np.arange(x.shape[1]), ch) for ch in x]).astype(np.float32)
            sync /= rate
        if trim:
            x = fade(x[:, :int((sync + trim) * SR)], 0, min(.25, trim * .4))
        cache[key] = (fade(x / (np.abs(x).max() + 1e-9), .002, .006), sync)
    return cache[key]


sfx = np.zeros((2, N), np.float32)
for c in CUES:
    x, sync = clip_sfx(c["name"], c["rate"], c["trim"])
    a = (c["pan"] + 1) * np.pi / 4
    bal = np.array([[np.cos(a) * np.sqrt(2)], [np.sin(a) * np.sqrt(2)]], np.float32) if c["pan"] else 1.0
    place(sfx, x * bal * 10 ** (c["db"] / 20), c["t"] - sync)
used = sorted({c["name"] for c in CUES})
print(f"sfx: {len(CUES)} cues, {len(used)} sounds")
json.dump(dict(cues=sorted(CUES, key=lambda c: c["t"]), sounds=used), open(f"{out}/sfx_cues.json", "w"), indent=1)

# ============================================================================ master
mix = dlg + music + sfx + rt
mix = np.tanh(mix * .9) / np.tanh(.9)
mix = mix[:, :int(round(TOTAL * SR))]
raw = f"{out}/mix_raw.wav"
wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
print("measured before mastering:", {x: j[x] for x in ("input_i", "input_tp", "input_lra")})
# a light limiter keeps the true peak under -1.5 dBTP after the AAC encode, which adds up to 0.4 dB
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.74:attack=5:release=60:level=disabled")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", f"{out}/mix.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{out}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(chk[chk.rindex("Summary:"):])
# what the README lists to listen for: the loudest effects against the narration around them
gain = 10 ** ((-14 - float(j["input_i"])) / 20)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


sf, dl = sfx.mean(0) * gain, dlg.mean(0) * gain
worst = []
for c in CUES:
    i0 = int(c["t"] * SR)
    a, b = sf[i0:i0 + int(.4 * SR)], dl[max(0, i0 - int(1.5 * SR)):i0 + int(1.5 * SR)]
    if len(a) and rms_db(b) > -50:
        worst.append((round(float(20 * np.log10(np.abs(a).max() + 1e-9) - rms_db(b)), 1), round(c["t"], 1), c["name"]))
worst.sort(reverse=True)
print("loudest effects over narration (effect peak minus narration level, dB):", worst[:8])
