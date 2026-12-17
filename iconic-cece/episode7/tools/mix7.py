"""Audio for Episode Seven -> $EP/mix.wav (48 kHz stereo, -14 LUFS integrated, true peak <= -1.5 dBTP after the AAC encode).
Layers: the narration paragraphs (a free offline stand-in voice until the real take arrives) placed at the times in plan7 with one cleaning chain and a short synthetic room;
the series' official instrumental, edited at bar lines (librosa beat grid) so a downbeat lands on every chapter card, ducked under the voice, with three planned near-silences
(the WORK stamp, the empty chair, the last line); the series stings as delivered; the real audio of one television excerpt, low; sound effects from sfx-kit (CC0), each placed by
its own sync point and anchored to a word or a drawn event; a synthesised room tone (stone hall for the glass, quiet air for the paper chapters).
The slot reserved for Cheryl Pullins's own opening line is left without a voice.
  python3 -I mix7.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess, math
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
import plan7 as P
from e7common import EP, STING, MUSIC, SFXKIT

SR = 48000; TOTAL = P.TOTAL; N = int(TOTAL * SR) + 2 * SR; BS, BE, A, CH = P.BS, P.BE, P.A, P.CH
VOICE_DB = -20.5; rng = np.random.default_rng(7)
VOICE_CHAIN = "highpass=f=70,equalizer=f=210:t=q:w=1.2:g=-1.2,equalizer=f=3400:t=q:w=1.0:g=1.4,acompressor=threshold=-24dB:ratio=2:attack=15:release=250:makeup=1.5,alimiter=limit=0.92"
CLIP_CHAIN = "highpass=f=90,lowpass=f=7500,afftdn=nf=-32,acompressor=threshold=-26dB:ratio=2.2:attack=10:release=200:makeup=2,alimiter=limit=0.92"

def load(path, ss=None, t=None, chain=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", path] + (["-af", chain] if chain else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.copy()
def active_rms_db(x, floor=-46):
    m = x.mean(axis=0); hop = SR // 20; fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2) + 1e-12) for i in range(0, len(m) - hop, hop)]); db = 20 * np.log10(fr + 1e-9); act = fr[db > floor]
    return 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9) if len(act) else -60
def place(buf, x, t0):
    i = int(round(t0 * SR))
    if i < 0: x = x[:, -i:]; i = 0
    j = min(buf.shape[1], i + x.shape[1])
    if j > i: buf[:, i:j] += x[:, :j - i]
def fade(x, fi=.012, fo=.012):
    x = x.copy(); a, b = min(int(fi * SR), x.shape[1]), min(int(fo * SR), x.shape[1])
    if a: x[:, :a] *= np.linspace(0, 1, a)
    if b: x[:, -b:] *= np.linspace(1, 0, b)
    return x
def eqp(x, fi, fo):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:, :a] *= np.sin(np.linspace(0, np.pi / 2, a))
    if b: x[:, -b:] *= np.cos(np.linspace(0, np.pi / 2, b))
    return x
def smooth_db(t, up, down):
    out = np.empty_like(t); y = t[0]; ku, kd = 1 - np.exp(-1 / (20 * up)), 1 - np.exp(-1 / (20 * down))
    for i, v in enumerate(t): y += (ku if v > y else kd) * (v - y); out[i] = y
    return out
def trap(t, a, b, tin, tout):
    """0..1 envelope: rises over tin to reach 1 at a, holds to b, falls over tout"""
    return np.clip((t - (a - tin)) / max(tin, 1e-3), 0, 1) * np.clip(1 - (t - b) / max(tout, 1e-3), 0, 1)

# ================================================================================================ narration
BEATS = json.load(open(f"{EP}/narr/beats.json"))["beats"]
dlg = np.zeros((2, N), np.float32)
for b in BEATS: place(dlg, fade(load(f"{EP}/narr/b{b['i']:02d}.wav", chain=VOICE_CHAIN), .01, .03), BS[b["i"]])
g = float(np.clip(VOICE_DB - active_rms_db(dlg), -12, 12)); dlg *= 10 ** (g / 20); print(f"narration: {len(BEATS)} paragraphs, gain {g:+.1f} dB")
# a short synthetic room: more of it in the stone hall (glass) than in the paper chapters
n_ir = int(.9 * SR); ir = rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / (.22 * SR)); ir = sosfilt(butter(2, 5200, "low", fs=SR, output="sos"), ir); ir = sosfilt(butter(2, 160, "high", fs=SR, output="sos"), ir)
ir = np.concatenate([np.zeros(int(.012 * SR)), ir]); ir /= np.sqrt((ir ** 2).sum())
wet = fftconvolve(dlg.mean(0), ir)[:N].astype(np.float32)
SHOTS = {s["id"]: s for s in P.build()["shots"]}
hall = np.zeros(N, np.float32); tt = np.arange(N) / SR
for sid in ("gl1", "inc", "gl2", "gl6"): s = SHOTS[sid]; hall = np.maximum(hall, trap(tt, s["t0"], s["t1"], .8, .8).astype(np.float32))
wet_gain = (10 ** (-23 / 20) + (10 ** (-16 / 20) - 10 ** (-23 / 20)) * hall).astype(np.float32); dlg += np.stack([wet * wet_gain, np.roll(wet, 37) * wet_gain])
hop = SR // 20; nfr = N // hop; vm = np.array([np.sqrt(np.mean(dlg[:, i * hop:(i + 1) * hop].mean(0) ** 2)) for i in range(nfr)]); vad = (20 * np.log10(vm + 1e-9) > -48).astype(np.float32)
k = int(.5 * 20); vad = np.maximum.reduce([np.roll(vad, s_) for s_ in range(-k, k + 1)])

# ================================================================================================ music: the official instrumental
song = load(MUSIC); song *= 10 ** ((-20.0 - active_rms_db(song, -50)) / 20)
bt = np.load(f"{EP}/beats.npy"); idx = np.arange(len(bt)); pb, b0 = np.polyfit(idx, bt, 1)
fit = b0 + pb * idx; print(f"theme grid: {60 / pb:.2f} bpm, beat-tracker residual {np.std(bt - fit) * 1000:.0f} ms (grid used, not the tracker's jitter)")
BAR = 4 * pb; SONG_LEN = song.shape[1] / SR
DOWN = b0 + BAR * np.arange(-1, int((SONG_LEN - b0) / BAR) + 1); DOWN = DOWN[(DOWN > 0) & (DOWN < SONG_LEN - BAR)]
LOOP_A = float(DOWN[np.argmin(np.abs(DOWN - 20.0))]); LOOP_B = float(DOWN[np.argmin(np.abs(DOWN - 168.0))]); XF = int(.9 * SR)
def song_bed(start_s, length_s):
    """the song from start_s for length_s; where it would run past the loop end it jumps back at a bar line with an equal-power crossfade"""
    total = int(length_s * SR); out = np.zeros((2, total), np.float32); pos = 0; s = start_s; first = True
    while pos < total:
        a = int(s * SR); b = int(LOOP_B * SR) + XF // 2; seg = song[:, a:b].copy() if s < LOOP_B else song[:, a:].copy()
        if not first: seg[:, :XF] *= np.sin(np.linspace(0, np.pi / 2, XF))
        wrap = (s < LOOP_B) and (pos + seg.shape[1] - XF < total)
        if wrap: seg[:, -XF:] *= np.cos(np.linspace(0, np.pi / 2, XF))
        n = min(seg.shape[1], total - pos); out[:, pos:pos + n] += seg[:, :n]
        if not wrap: break
        pos += seg.shape[1] - XF; s = LOOP_A - XF / 2 / SR; first = False
    return out

STING_IN = P.STING_IN; cards = [c["card0"] for c in CH]; ends = cards[1:] + [P.CRED0]; XC = .8
music = np.zeros((2, N), np.float32); bed_log = []
# where in the song each chapter's bed starts: chosen so that nothing loops inside a chapter, the song's quiet middle sits under the reflective chapters and its fullest
# section (ending at the last downbeat before the song's own ending) carries the close of the film
STARTS = {0: 3.5, 1: 76.0, 2: 60.0, 3: 29.0, 4: 40.0, 5: LOOP_B - (ends[-1] - cards[-1])}
for n, (tc, te) in enumerate(zip(cards, ends)):
    hit_pos = float(DOWN[np.argmin(np.abs(DOWN - STARTS[n]))]); nat = STARTS[n]; pre = 0.0 if n == 0 else XC; post = XC if n < len(cards) - 1 else .05
    assert hit_pos + (te - tc) < LOOP_B + 1.0, (n, hit_pos, te - tc)
    seg = song_bed(hit_pos - pre, te - tc + pre)
    place(music, eqp(seg, .15 if n == 0 else XC, post), tc - pre); bed_log.append((n + 1, tc, hit_pos, hit_pos - nat))
    print(f"chapter {n + 1} bed: song downbeat {hit_pos:6.2f} s on the card at film {tc:7.2f}, plays to song {hit_pos + te - tc:6.1f} s")
fin_a = float(DOWN[np.argmin(np.abs(DOWN - 172.4))]); fin = song[:, int(fin_a * SR):].copy(); place(music, fin, P.CRED0)               # the song's own ending under the credits card
fin_len = fin.shape[1] / SR; roll0 = float(DOWN[np.argmin(np.abs(DOWN - 62.0))]); roll_t0 = P.CRED0 + fin_len - 1.4
roll = song_bed(roll0, P.OUT0 - roll_t0 + .6); roll *= 10 ** (-9 / 20); place(music, eqp(roll, 1.4, 2.2), roll_t0)
print(f"credits: the song's ending from {fin_a:.2f} s ({fin_len:.1f} s) under the card, a quieter bed from {roll_t0:.1f} s under the roll")
t_arr = (np.arange(nfr) + .5) * hop / SR
target = -5.0 - 11.5 * vad                                                                                          # -5 dB bare, -16.5 dB under a voice
lift = (t_arr > CH[5]["narr1"] - 12) & (t_arr < CH[5]["narr1"] + 1); target[lift] += 2.5 * vad[lift]                  # a touch up into the closing lines
env_db = smooth_db(target, 1.3, .30); env = np.interp(np.arange(N) / SR, t_arr, 10 ** (env_db / 20)).astype(np.float32); music *= env
# the planned near-silences (music nearly out, room tone and one sound left)
hit_work = A(25, "work"); pause = A(42, "pause")
HOLES = [(hit_work - .15, hit_work + 1.6, -30.0, .45, 1.8, "the WORK stamp"), (pause - .5, pause + 1.9, -24.0, .6, 1.6, "the empty chair"), (BS[56] - .25, P.CRED0 - .02, -32.0, .7, .05, "the last line")]
for a, b, d, ti, to, nm in HOLES:
    music *= (1 - (1 - 10 ** (d / 20)) * trap(tt, a, b, ti, to)).astype(np.float32); print(f"near-silence: {nm} {a:.2f}-{b:.2f} s, music {d:+.0f} dB")

# ================================================================================================ the series stings, as delivered
def sting(which, at):
    x = load(STING[which]); m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", STING[which], "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(m[m.rindex("I:"):].split()[1]); x *= 10 ** ((-15.0 - lufs) / 20); place(music, x, at); print(f"{which} sting: {lufs:.1f} LUFS -> -15")
sting("intro", 0.0); sting("outro", P.OUT0)

# ================================================================================================ room tone: stone hall under the glass, quiet air under the paper
def room(kind, n):
    w = rng.standard_normal((2, n)).astype(np.float32)
    if kind == "hall":
        br = np.cumsum(w.astype(np.float64), axis=1); br -= br.mean(axis=1, keepdims=True)
        br = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), br, axis=1); br = sosfilt(butter(2, 420, "low", fs=SR, output="sos"), br, axis=1); br /= np.abs(br).max() + 1e-9
        tn = np.arange(n) / SR; mod = 1 + .25 * np.sin(2 * np.pi * .07 * tn)[None] + .18 * np.sin(2 * np.pi * .031 * tn + 1.3)[None]
        air = sosfilt(butter(2, 2200, "low", fs=SR, output="sos"), w, axis=1) * .03
        return (br * mod * .55 + air) * 10 ** (-40 / 20)
    pk = sosfilt(butter(2, 3000, "low", fs=SR, output="sos"), w, axis=1); pk = sosfilt(butter(1, 120, "high", fs=SR, output="sos"), pk, axis=1); pk /= np.abs(pk).max() + 1e-9
    return pk * 10 ** (-47 / 20)
rt = np.zeros((2, N), np.float32); hall_env = hall.copy(); air_env = np.zeros(N, np.float32)
for sid, s in SHOTS.items():
    if s["k"] in ("wood", "half", "silk", "collage"): air_env = np.maximum(air_env, trap(tt, s["t0"], s["t1"], .9, .9).astype(np.float32))
rt = room("hall", N) * hall_env[None] + room("air", N) * air_env[None]
# the room tone also covers the slot and the credits' first seconds a little, so that nothing is ever dead air
rt += room("hall", N) * (trap(tt, P.SLOT0, P.SLOT1, .8, .8)[None] * .6).astype(np.float32)

# ================================================================================================ the television excerpt's own audio (Smoke clip), low
CUES = []
def cue(t, name, db=-26.0, rate=1.0, pan=0.0, trim=None):
    CUES.append(dict(t=float(t), name=name, db=db, rate=rate, pan=pan, trim=trim))
sk4 = SHOTS["sk4"]["p"]
clip_audio = load(sk4["clip"], ss=sk4["clip_src"], t=sk4["clip_t1"] - sk4["clip_t0"], chain=CLIP_CHAIN)
cg = (VOICE_DB - 11.0) - active_rms_db(clip_audio); clip_audio *= 10 ** (cg / 20); place(dlg, fade(clip_audio, .25, .5), sk4["clip_t0"]); print(f"television excerpt audio: {clip_audio.shape[1] / SR:.1f} s at film {sk4['clip_t0']:.1f}, 11 dB under the narration")
music *= (1 - (1 - 10 ** (-4 / 20)) * trap(tt, sk4["clip_t0"], sk4["clip_t1"], .3, .5)).astype(np.float32)

# ================================================================================================ sound effects (sfx-kit, CC0)
KIT = {s["id"]: s for s in json.load(open(f"{SFXKIT}/sounds.json"))["sounds"]}
def chapter_cards():
    for c in CH:
        t0 = c["card0"]; cue(t0 + .08, "foley-fabric-slide", -27, .9); cue(t0 + .45, "whoosh-medium-soft", -31, .95); cue(t0 + .92, "shimmer-medium-soft", -29); cue(t0 + 1.05, "mechanical-latch-light", -27)
def title_slot():
    s0 = P.SLOT0; cue(s0 + .05, "boom-hit-soft", -14); cue(s0 + .3, "shimmer-long-bright", -23); cue(s0 + .3, "whoosh-slow-soft", -27); cue(s0 + 1.0, "tone-ding-low", -25); cue(s0 + 1.12, "shimmer-short-soft", -28)
def ch1_glass():
    a_l = A(0, "laugh"); cue(a_l + .1, "shimmer-medium-soft", -27); cue(a_l + .2, "tone-ding-low", -31)
    cue(BS[1] + 1.7, "shimmer-medium-soft", -29, pan=-.55); cue(BS[1] + 1.8, "shimmer-medium-soft", -29, 1.05, .55)
    r = A(1, "recognizes") + .3; cue(r, "shimmer-short-sparkle", -29, pan=-.8); cue(r + .08, "shimmer-short-sparkle", -29, 1.06, .8)
    cue(BS[2] + .05, "boom-hit-soft", -21); cue(BS[2] + .12, "shimmer-long-bright", -28); cue(BS[2] + .9, "tone-ding-mid", -29)
    words = [A(3, "stand-up"), A(3, "books"), A(3, "television"), A(3, "conversations")]
    cue(words[0] - 1.1, "whoosh-slow-soft", -29)
    for i, w in enumerate(words):
        cue(w, "shimmer-short-sparkle", -26, pan=-.7 + .47 * i); cue(w + .02, "pop-medium-in", -30, 1.0 - .04 * i, -.7 + .47 * i)
        if i: cue((words[i - 1] + w) / 2, "whoosh-medium-soft", -31, pan=-.3 + .2 * i)
    t0, t1 = BS[4] + .4, BE[4] - 1.8
    for i in range(12): cue(t0 + i * (t1 - t0) / 12 + .1, "mechanical-ratchet-light", -32, 1.0 + .015 * i, pan=-.5 + i * .09)
    cue(t1 + .5, "shimmer-long-soft", -26)
    ch = A(5, "changes"); jo = A(5, "joy"); cue(ch + .1, "bass-sub-drop-short", -27); cue(ch + .9, "foley-glass-slide", -33, .8); cue(jo - .2, "shimmer-long-soft", -25, 1.0); cue(jo + .6, "tone-ding-mid", -30)
    inc_end = BS[7] + 2.4; cue(BS[6] - .02, "impact-deep-firm", -19); cue(BS[6] + .02, "boom-hit-medium", -25)
    for i, dt in enumerate((.35, 1.05, 1.7)): cue(BS[6] + dt, "foley-wood-slide", -31, .78 + .08 * i)
    g = A(6, "laughter"); cue(g - .12, "riser-1s-soft", -28); cue(g + .05, "shimmer-long-bright", -22); cue(g + .08, "tone-ding-high", -28)
    cue(inc_end - .5, "whoosh-slow-soft", -27); cue(inc_end + .15, "shimmer-long-soft", -27)
def ch2_wood():
    tf = A(8, "Ms."); cue(tf + .02, "whoosh-medium-soft", -28); cue(tf + .95, "impact-heavy-firm", -22); cue(tf + .95, "foley-wood-touch", -28)
    cue(A(8, "Patricia") + .12, "foley-paper-touch", -28)
    for sid in ("wd2", "wd3", "wd4", "wd5", "wd6", "wd7"):
        s = SHOTS[sid]; p = s["p"]; r0 = p.get("rev", s["t0"] + .05); rd = p.get("rev_dur", 1.4)
        for i, dt in enumerate((.1, .1 + rd * .33, .1 + rd * .66)): cue(r0 + dt, "foley-wood-slide", -31, .8 + .07 * i, pan=-.3 + .3 * i)
        cue(r0 + rd, "impact-heavy-soft", -23); cue(r0 + rd + .05, "foley-paper-touch", -29)
    cue(A(9, "Atlanta") + .1, "foley-paper-touch", -28)
    pe = A(16, "public"); cue(pe + .1, "foley-paper-slide", -27, .75); cue(pe + .7, "props-tape", -29, .8); cue(pe + 2.2, "shimmer-medium-soft", -28)
def ch3_half():
    s = SHOTS["ht1"]; cue(s["t0"] + .3, "impact-medium-firm", -21); cue(s["t0"] + .31, "foley-card-touch", -27)
    for w in ("rhythm", "emphasis", "moment"): h = A(17, w); cue(h, "impact-heavy-hard", -19); cue(h + .01, "foley-card-touch", -27)
    cue(BS[18] + .2, "transform-grow", -31, .9)
    rec = A(19, "recognize") + .1; cue(rec - .05, "riser-4s-soft", -31); cue(rec, "boom-hit-medium", -21); cue(rec + .08, "shimmer-long-bright", -25)
    bt0 = CH[2]["card0"]; t = bt0
    while t < BS[21]: t += BAR
    while t < BS[23] - .2: cue(t, "bass-808-short", -30); t += BAR
    cue(BS[23] + .05, "foley-paper-slide", -31, .9)
    cue(hit_work - .02, "impact-deep-hard", -13); cue(hit_work + .02, "boom-hit-strong", -21); cue(hit_work + .05, "foley-wood-touch", -26)
def layers_at(prog_keys, L, tmax):
    out = []; ts = np.linspace(prog_keys[0][0], tmax, 4000); ps = np.interp(ts, [k[0] for k in prog_keys], [k[1] for k in prog_keys])
    for k in range(1, L + 1):
        j = np.argmax(ps >= k - .001) if (ps >= k - .001).any() else None
        if j is not None and ps[j] >= k - .001: out.append(ts[j])
    return out
def ch4_silk():
    import shots7 as S7
    Ps = S7.posters()
    for sid, nm, tmax in (("sk1", "rabbit", None), ("sk2", "show", None), ("sk4", "settles", None)):
        s = SHOTS[sid]; p = s["p"]; L = len(Ps[nm].layers); ts = layers_at(p["prog"], L, p["prog"][-1][0])
        for i, t in enumerate(ts): cue(t + .06, "swish-soft", -33, .85 + .3 * rng.random(), pan=float(rng.uniform(-.3, .3))); cue(t + .17, "impact-light-soft", -37, .9 + .2 * rng.random())
        cue(p["settle"], "shimmer-short-soft", -29)
    ar = A(26, "Rabbit,"); cue(ar - .4, "whoosh-slow-soft", -29)
    sh = SHOTS["sk2"]["p"]; cue(sh["art"], "foley-card-touch", -22); cue(sh["art"] + .02, "impact-light-firm", -26); cue(sh["art"] + .1, "shimmer-medium-soft", -29)
    s3 = SHOTS["sk3"]["p"]; L3 = len(Ps["show"].layers)
    for k in range(L3): cue(s3["t_open"] + k * .09 + .1, "foley-card-touch", -34, .8 + .4 * rng.random(), pan=float(rng.uniform(-.7, .7)))
    cue(s3["t_close"] + .55, "whoosh-medium-soft", -26); cue(s3["t_close"] + 1.5, "impact-medium-firm", -21); cue(s3["t_close"] + 1.55, "foley-paper-touch", -27)
    st = SHOTS["sk4"]["p"]; push = st["scale"][1][0]
    cue((push + st["clip_t0"]) / 2, "whoosh-slow-medium", -26, .95); cue(st["clip_t0"] - .02, "mechanical-switch-heavy", -24); cue(st["clip_t0"] + .02, "shimmer-short-soft", -33)
    cue(st["clip_t1"] - .05, "mechanical-switch-light", -30); cue(st["clip_t1"] + .1, "whoosh-medium-soft", -30, .9)
    fm, cn = A(34, "forms"), A(34, "continued")
    for t in (fm, cn): cue(t, "mechanical-switch-heavy", -29); cue(t + .04, "shimmer-medium-bright", -29); cue(t + .06, "swish-medium", -31)
    cue(SHOTS["sk5"]["t0"] + .3, "whoosh-slow-soft", -29, .95)
def ch5_collage():
    for sid in ("cl1", "cl2", "cl3", "cl4", "cl5", "cl6", "cl7", "cl8"):
        for it in SHOTS[sid]["p"]["items"]:
            ty = it["k"]; t0 = it["t0"]
            if ty == "paper":
                d = it.get("from", (0, -900)); pan = float(np.clip(-d[0] / 1000, -.8, .8)); cue(t0 + .04, "foley-paper-slide", -29, .8 + .25 * rng.random(), pan); cue(t0 + .32, "foley-paper-touch", -32, .9 + .2 * rng.random(), pan)
            elif ty == "sprite":
                ent = it.get("enter", "pop"); pan = float(np.clip((it["x"] - 960) / 1100, -.8, .8)); nm = it["name"]
                if ent == "pop": cue(t0 + .1, "pop-medium-in" if nm not in ("clock", "lamp", "calendar") else "pop-large-in", -29, .9 + .25 * rng.random(), pan)
                elif ent == "drop": cue(t0 + .3, "impact-light-hard" if nm != "kettle" else "impact-medium-hard", -27, .9 + .2 * rng.random(), pan); cue(t0 + .02, "swish-soft", -36, .9, pan)
                else: cue(t0 + .08, "foley-card-slide" if nm != "chair" else "foley-wood-slide", -28, .9, pan); cue(t0 + .36, "impact-light-firm", -33, 1.0, pan)
                mv = it.get("move")
                if mv: cue(mv[0], "foley-wood-slide", -27, .8, pan)
            elif ty == "ransom":
                for i in range(len(it["text"])): cue(t0 + i * it.get("step", .14) + .05, "foley-card-touch", -27, .85 + .35 * rng.random(), pan=-.3 + .15 * i)
            elif ty == "slip":
                text = it["text"]; n_ = len(text.replace(" ", ""))
                for i in range(n_): cue(t0 + (i + .5) / n_ * (it["t_end"] - t0), "keyboard-letter-soft" if i % 5 else "keyboard-letter-medium", -34, .95 + .12 * rng.random(), pan=0.0)
                cue(it["t_end"] + .05, "keyboard-return-medium", -29)
            elif ty == "clip":
                cue(t0 + .05, "foley-paper-slide", -28, .8); cue(it["r0"], "shimmer-long-soft", -29); cue(it["r1"], "foley-paper-touch", -30)
            elif ty == "text": cue(t0 + .02, "writing-marker-write", -33, .95)
    cue(BS[36] + .02, "whoosh-medium-soft", -32); cue(A(36, "story"), "impact-medium-firm", -24, pan=0)         # the two bubbles meet
    cue(A(41, "enjoyment") - .05, "writing-pencil-write", -34)
def ch6_glass():
    c = CH[5]; am = A(45, "American")
    cue(c["card1"] + .1, "shimmer-long-soft", -28); cue(am - .2, "foley-glass-slide", -26, .72); cue(am + 3.9, "foley-glass-touch", -27); cue(am + 4.0, "tone-ding-mid", -32)
    cue(BS[45] + 1.0, "whoosh-slow-soft", -31)
    cue(BS[47] + .15, "boom-hit-soft", -19); cue(BS[47] + .25, "shimmer-long-soft", -25); cue(BS[47] - .6, "whoosh-slow-soft", -30)
    for i in range(14): cue(BS[49] + 6.6 * (i + rng.random()) / 14, "foley-fabric-touch", -35, .9 + .2 * rng.random(), float(rng.uniform(-.8, .8)))
    cue(BS[49] - .1, "whoosh-slow-soft", -31, .9)
    e = BS[53] - .5; cue(e, "shimmer-medium-bright", -24); cue(e + .05, "tone-ding-high", -30); cue(BS[53] - .35, "whoosh-medium-soft", -29)
    cue(BS[55] - .6, "whoosh-slow-soft", -31); cue(BE[56] - 1.2, "celebration-applause-small", -18); cue(BE[56] + 1.6, "shimmer-long-soft", -29)
def credits():
    cue(P.CRED0 + .1, "whoosh-medium-soft", -27); cue(P.CRED0 + .35, "shimmer-medium-soft", -30)
for f in (chapter_cards, title_slot, ch1_glass, ch2_wood, ch3_half, ch4_silk, ch5_collage, ch6_glass, credits): f()

missing = sorted({c["name"] for c in CUES} - set(KIT)); assert not missing, missing
cache = {}
def clip_sfx(name, rate, trim):
    key = (name, round(rate, 3), trim)
    if key not in cache:
        s = KIT[name]; x = load(f"{SFXKIT}/{s['file']}"); sync = s["sync"]["at"]
        if rate != 1.0: n = int(x.shape[1] / rate); src = np.arange(n) * rate; x = np.stack([np.interp(src, np.arange(x.shape[1]), ch) for ch in x]).astype(np.float32); sync /= rate
        if trim: x = fade(x[:, :int((sync + trim) * SR)], 0, min(.25, trim * .4))
        pk = np.abs(x).max() + 1e-9; cache[key] = (fade(x / pk, .002, .006), sync)
    return cache[key]
sfx = np.zeros((2, N), np.float32)
for c in CUES:
    x, sync = clip_sfx(c["name"], c["rate"], c["trim"]); p = (c["pan"] + 1) * np.pi / 4; bal = np.array([[np.cos(p) * np.sqrt(2)], [np.sin(p) * np.sqrt(2)]], np.float32) if c["pan"] else 1.0
    place(sfx, x * bal * 10 ** (c["db"] / 20), c["t"] - sync)
used = sorted({c["name"] for c in CUES}); print(f"sfx: {len(CUES)} cues, {len(used)} sounds"); json.dump(dict(cues=sorted(CUES, key=lambda c: c["t"]), sounds=used), open(f"{EP}/sfx_cues.json", "w"), indent=1)

# ================================================================================================ master
os.makedirs(f"{EP}/stems", exist_ok=True)
for nm, st in (("voice", dlg), ("music", music), ("sfx", sfx), ("room", rt)): wavfile.write(f"{EP}/stems/{nm}.wav", SR, (np.clip(st[:, :int(TOTAL * SR)].T, -1, 1) * 32767).astype(np.int16))
mix = dlg + music + sfx + rt; mix = np.tanh(mix * .9) / np.tanh(.9); mix = mix[:, :int(TOTAL * SR)]
raw = f"{EP}/mix_raw.wav"; wavfile.write(raw, SR, (np.clip(mix.T, -1, 1) * 32767).astype(np.int16))
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); print("measured:", {k_: j[k_] for k_ in ("input_i", "input_tp", "input_lra")})
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.79:attack=5:release=60:level=disabled"        # a light limiter keeps the true peak under -1.5 dBTP after the AAC encode, which adds up to 0.4 dB
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", f"{EP}/mix.wav"], check=True)
chk = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{EP}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(chk[chk.rindex("Summary:"):])
# a report for the README: the loudest sound effects against the narration around them (peak of the effect vs the narration's RMS over +-1.5 s)
gain = 10 ** ((-14 - float(j["input_i"])) / 20)
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
sf = sfx[:, :int(TOTAL * SR)].mean(0) * gain; dl = dlg[:, :int(TOTAL * SR)].mean(0) * gain; worst = []
for c in CUES:
    i0 = int(c["t"] * SR); seg_s = sf[i0:i0 + int(.4 * SR)]; seg_d = dl[max(0, i0 - int(1.5 * SR)):i0 + int(1.5 * SR)]
    if len(seg_s) and rms_db(seg_d) > -50: worst.append((20 * np.log10(np.abs(seg_s).max() + 1e-9) - rms_db(seg_d), c["t"], c["name"]))
worst.sort(reverse=True); print("effect peak vs the narration's level around it (dB; hits that are meant to be heard have no voice or a held one):", [(round(float(a), 1), round(b, 1), n) for a, b, n in worst[:10]])
