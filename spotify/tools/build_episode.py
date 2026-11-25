"""Cut a recorded episode for Spotify: trim, drop retakes, tighten pauses, add intro/outro, master, tag.

    python3 -I spotify/tools/build_episode.py s4e1 [--body-only | --encode-only]

Needs ffmpeg and numpy. Reads spotify/episodes/<slug>.py (the edit plan) and writes, under spotify/<SLUG>/:
    <name>.mp3          the finished episode (INTRO + body + OUTRO, -16 LUFS, tagged, cover embedded)
    edit_list.json      every kept range of the source, so any output time maps back to the recording
    build_report.txt    what was cut, how much, and the loudness / peak of the result

Stages are cached in spotify/.cache/ (git-ignored).
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
CACHE = os.path.join(SP, ".cache")
SR = 44100
HOP = SR // 100  # 10 ms analysis frames

# Voice clean-up, the same measured, light chain used for the S4E1 Shorts ("S4E1-main vid/tools/prepare_media.py").
VOICE_CHAIN = ("highpass=f=80,"
               "equalizer=f=260:t=q:w=1.0:g=-2.5,"
               "equalizer=f=3000:t=q:w=0.9:g=2.0,"
               "equalizer=f=7500:t=q:w=1.0:g=1.0,"
               "acompressor=threshold=0.06:ratio=2.4:attack=8:release=140:makeup=2.0,"
               "alimiter=limit=0.89:level=disabled")

TARGET_LUFS = -16.0
CEILING_DB = -2.8        # limiter ceiling (sample peak); true peak after MP3 lands about 1.5 dB above it
MAX_TP = -1.0           # Spotify asks for true peak at or below -1 dBTP
MP3_LOSS_DB = 0.4       # LAME at 128 kbps measures ~0.4 LU quieter than the WAV it came from
BITRATE = "128k"
# the intro's voice ends at 37.5 s and leaves a quiet music bed; the host starts over its last part
INTRO_HOST_IN = 39.0
INTRO_BED_FADE = 3.0
# the outro opens with 5.5 s of quiet bed before its voice; skip the first 3 s and slide it under the sign-off
OUTRO_SKIP = 3.0
OUTRO_FADE_IN = 1.0
OUTRO_OVERLAP = 1.0


def sh(*cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def load_plan(slug):
    spec = importlib.util.spec_from_file_location(slug, os.path.join(SP, "episodes", f"{slug}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.EPISODE


def decode(path, ac=1):
    raw = sh("ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", str(ac), "-ar", str(SR), "-f", "f32le", "-",
             capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    return a.reshape(-1, ac) if ac > 1 else a


def source_audio(plan):
    """The chunks joined into one mono float32 array (cached as .npy)."""
    os.makedirs(CACHE, exist_ok=True)
    npy = os.path.join(CACHE, f"{plan['slug'].lower()}_mono.npy")
    if os.path.exists(npy):
        return np.load(npy)
    lst = os.path.join(CACHE, f"{plan['slug'].lower()}_chunks.txt")
    with open(lst, "w") as f:
        for c in plan["chunks"]:
            f.write(f"file '{c}'\n")
    raw = sh("ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vn", "-ac", "1", "-ar", str(SR),
             "-f", "f32le", "-", capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    np.save(npy, a)
    return a


def frame_db(a):
    """10 ms frame level in dBFS, power-averaged over 50 ms so a decaying word tail can't flicker across a threshold."""
    n = len(a) // HOP
    x = a[:n * HOP].reshape(n, HOP)
    p = (x.astype(np.float64) ** 2).mean(1)
    return 10 * np.log10(np.convolve(p, np.ones(5) / 5, mode="same") + 1e-12)


def quiet_runs(db, lo, hi, thr, merge_gap=3, merge_level=-26.0):
    """Runs of frames in [lo, hi) below thr; two runs split by a blip of <= merge_gap frames stay one pause."""
    q = db[lo:hi] < thr
    runs, s = [], None
    for i, v in enumerate(q):
        if v and s is None:
            s = i
        elif not v and s is not None:
            runs.append([lo + s, lo + i])
            s = None
    if s is not None:
        runs.append([lo + s, hi])
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= merge_gap and db[merged[-1][1]:r[0]].max() < merge_level:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def snap(a, t, span=0.04):
    """Time (s) of the quietest 5 ms inside t +/- span: the safest place for a splice."""
    w = SR // 200
    i0, i1 = int((t - span) * SR), int((t + span) * SR)
    best, bt = 1e9, t
    for i in range(i0, i1, SR // 1000):
        e = float((a[i:i + w] ** 2).mean())
        if e < best:
            best, bt = e, i / SR
    return bt + w / 2 / SR


def skip_tick(a, cb, limit, db=-32.0):
    """If a mouth click or key tap (a 3 ms burst above `db` dBFS, with or without a short decaying tail) sits right at
    the start of what we keep, move the cut past it and its tail, so a pause cut doesn't leave it next to the speech.
    `db` is -32 unless the episode plan sets pauses["tick_db"].
    The cut moves to the first spot where 50 ms of near-silence (below -42 dBFS) follows; nothing moves if that would
    leave less than 0.15 s before the next speech."""
    w = int(0.003 * SR)
    i0, i1 = int((cb - 0.01) * SR), int(min(cb + 0.45, limit) * SR)
    seg = a[i0:i1]
    n = len(seg) // w
    if n < 24:
        return cb
    r = 10 * np.log10((seg[:n * w].astype(np.float64).reshape(n, w) ** 2).mean(1) + 1e-12)
    loud = np.where(r[:17] > db)[0]          # a burst within the first ~50 ms of the kept piece
    if len(loud) == 0:
        return cb
    for k in range(int(loud[0]) + 1, n - 17):
        if r[k:k + 17].max() < -42:
            moved = (i0 + k * w) / SR
            return moved if moved < limit else cb
        if r[k] > -22 and k > 17:              # speech has started: the burst was part of it
            return cb
    return cb


def tighten(a, db, lo, hi, p, breath):
    """Cut list that shortens the long pauses between lo and hi (seconds). Returns [(a, b)] spans to drop."""
    drops = []
    for r0, r1 in quiet_runs(db, int(lo * 100), int(hi * 100), p["thr"]):
        # runs touching the edge of a piece were already cut by hand; leave them
        if r0 <= int(lo * 100) + 2 or r1 >= int(hi * 100) - 2:
            continue
        length = (r1 - r0) / 100
        t0 = r0 / 100
        in_breath = breath and breath["start"] <= t0 <= breath["end"]
        if in_breath:
            if length <= breath["cap"] + 0.4:
                continue
            target = breath["cap"]
        else:
            if length < p["min_len"]:
                continue
            target = min(p["max"], p["base"] + p["slope"] * (length - p["min_len"]))
        head = p["head"] if not in_breath else 0.5 * target
        tail = target - head
        ca = snap(a, t0 + head)
        cb = snap(a, r1 / 100 - tail)
        cb = skip_tick(a, cb, r1 / 100 - 0.15, p.get("tick_db", -32.0))
        if cb - ca > 0.15:
            drops.append((ca, cb, length, in_breath))
    return drops


def fade(x, n, kind):
    n = min(n, len(x))
    ramp = np.sin(np.linspace(0, np.pi / 2, n)) if kind == "in" else np.cos(np.linspace(0, np.pi / 2, n))
    y = x.copy()
    if kind == "in":
        y[:n] *= ramp
    else:
        y[len(y) - n:] *= ramp
    return y


def assemble(a, plan):
    """Apply the start/end trim, hand cuts and pause tightening; return (audio, edit list, report lines)."""
    p, breath = plan["pauses"], plan.get("keep_breath")
    db = frame_db(a)
    # 1. pieces between hand cuts (source ranges), joins described by (xf, pad)
    cuts = [dict(c, a=snap(a, c["a"], 0.008), b=snap(a, c["b"], 0.008)) for c in plan["cuts"]]
    bounds = [plan["start"]] + [x for c in cuts for x in (c["a"], c["b"])] + [plan["end"]]
    pieces = [(bounds[i], bounds[i + 1]) for i in range(0, len(bounds), 2)]
    joins = [(c["xf"], c.get("pad", 0.0)) for c in cuts]
    # 2. tighten pauses inside each piece -> finer pieces; joins from tightening use p["xf"]
    spans, span_joins, report = [], [], []
    saved = 0.0
    for pi, (lo, hi) in enumerate(pieces):
        cur = lo
        for ca, cb, length, in_breath in tighten(a, db, lo, hi, p, breath):
            spans.append((cur, ca))
            span_joins.append((p["xf"], 0.0))
            report.append(f"  pause {length:5.2f}s at {ca:8.1f}s -> {length - (cb - ca):4.2f}s"
                          + ("  (guided breath, kept)" if in_breath else ""))
            saved += cb - ca
            cur = cb
        spans.append((cur, hi))
        if pi < len(joins):
            span_joins.append(joins[pi])
    # 3. overlap-add into a preallocated buffer
    segs = [a[int(round(s * SR)):int(round(e * SR))].astype(np.float32) for s, e in spans]
    cap = sum(len(x) for x in segs) + int(sum(j[1] for j in span_joins) * SR) + SR
    full = np.zeros(cap, np.float32)
    edl = []
    first = fade(segs[0], int(plan["start_fade"] * SR), "in")
    full[:len(first)] = first
    pos = len(first)
    edl.append((spans[0][0], spans[0][1], 0.0))
    for i in range(1, len(segs)):
        seg = segs[i]
        xf, pad = span_joins[i - 1]
        n = int(xf * SR)
        if pad > 0:
            full[pos - n:pos] *= np.cos(np.linspace(0, np.pi / 2, n)).astype(np.float32)
            pos += int(pad * SR)
            seg = fade(seg, n, "in")
            edl.append((spans[i][0], spans[i][1], pos / SR))
            full[pos:pos + len(seg)] = seg
            pos += len(seg)
        else:
            full[pos - n:pos] = (full[pos - n:pos] * np.cos(np.linspace(0, np.pi / 2, n)).astype(np.float32)
                                 + seg[:n] * np.sin(np.linspace(0, np.pi / 2, n)).astype(np.float32))
            edl.append((spans[i][0], spans[i][1], (pos - n) / SR))
            full[pos:pos + len(seg) - n] = seg[n:]
            pos += len(seg) - n
    full = fade(full[:pos], int(plan["end_fade"] * SR), "out")
    src = plan["end"] - plan["start"]
    report.insert(0, f"  source kept {plan['start']:.1f}s..{plan['end']:.1f}s ({src:.1f}s); "
                     f"hand cuts removed {sum(c['b'] - c['a'] - c.get('pad', 0) for c in cuts):.1f}s; "
                     f"pause tightening removed {saved:.1f}s; body is {len(full) / SR:.1f}s")
    return full, edl, report, cuts


def write_wav(path, x):
    pcm = x if x.ndim == 2 else np.stack([x, x], 1)
    sh("ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", path,
       input=pcm.astype(np.float32).tobytes())


def loudness(path_or_none, data=None):
    """Integrated LUFS and true peak via ffmpeg ebur128."""
    if data is not None:
        pcm = data if data.ndim == 2 else np.stack([data, data], 1)
        p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                            "-af", "ebur128=peak=true", "-f", "null", "-"], input=pcm.astype(np.float32).tobytes(),
                           capture_output=True)
    else:
        p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path_or_none, "-af", "ebur128=peak=true",
                            "-f", "null", "-"], capture_output=True)
    txt = p.stderr.decode()
    summ = txt[txt.rindex("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
    return i, lra, tp


def voice_process(body):
    pcm = np.stack([body, body], 1)
    raw = sh("ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", VOICE_CHAIN,
             "-f", "f32le", "-", input=pcm.astype(np.float32).tobytes(), capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def db_gain(x, db):
    return x * np.float32(10 ** (db / 20))


def mix(parts):
    """parts: [(stereo array, start_seconds)] -> summed stereo array."""
    end = max(int(round(t * SR)) + len(x) for x, t in parts)
    out = np.zeros((end, 2), np.float32)
    for x, t in parts:
        i = int(round(t * SR))
        out[i:i + len(x)] += x
    return out


def build(slug, body_only=False):
    plan = load_plan(slug)
    name = plan.get("filename") or f"HOPE-Chat-Live_{plan['slug']}.mp3"
    outdir = os.path.join(SP, plan["slug"])
    os.makedirs(outdir, exist_ok=True)
    a = source_audio(plan)
    body, edl, report, cuts = assemble(a, plan)
    print("\n".join(report))

    body_st = voice_process(body)
    i_body, _, _ = loudness(None, body_st)
    body_st = db_gain(body_st, TARGET_LUFS - i_body)
    write_wav(os.path.join(CACHE, f"{plan['slug'].lower()}_body.wav"), body_st)
    json.dump({"slug": plan["slug"], "body_offset_in_final": None,
               "kept": [{"src_start": round(s, 3), "src_end": round(e, 3), "body_start": round(o, 3)}
                        for s, e, o in edl],
               "cuts": [{"a": round(c["a"], 3), "b": round(c["b"], 3), "note": c["note"]} for c in cuts]},
              open(os.path.join(CACHE, f"{plan['slug'].lower()}_edl.json"), "w"), indent=1)
    if body_only:
        return

    intro = decode(os.path.join(SP, "assets", "INTRO_hopepodcast.mp3"), 2)
    outro = decode(os.path.join(SP, "assets", "OUTRO_hopepodcast.mp3"), 2)
    for nm, x in (("intro", intro), ("outro", outro)):
        i, _, _ = loudness(None, x)
        if nm == "intro":
            intro = db_gain(intro, TARGET_LUFS - i)
        else:
            outro = db_gain(outro, TARGET_LUFS - i)
    # intro: keep up to INTRO_HOST_IN, the bed fades out under the host's first words
    n_in = int(INTRO_HOST_IN * SR)
    intro = intro[:n_in + int(INTRO_BED_FADE * SR)].copy()
    tail = intro[n_in:]
    tail *= np.cos(np.linspace(0, np.pi / 2, len(tail)))[:, None].astype(np.float32)
    intro[n_in:] = tail
    # outro: skip the first OUTRO_SKIP s of bed, fade in, slide it under the sign-off
    outro = outro[int(OUTRO_SKIP * SR):].copy()
    nfi = int(OUTRO_FADE_IN * SR)
    outro[:nfi] *= np.sin(np.linspace(0, np.pi / 2, nfi))[:, None].astype(np.float32)
    outro = fade_st(outro, int(1.0 * SR))
    body_start = INTRO_HOST_IN
    outro_start = body_start + len(body_st) / SR - OUTRO_OVERLAP
    final = mix([(intro, 0.0), (body_st, body_start), (outro, outro_start)])
    final = fade_st(final, int(0.05 * SR))

    np.save(os.path.join(CACHE, f"{plan['slug'].lower()}_premaster.npy"), final)
    json.dump({"report": report, "body_start": body_start, "outro_start": outro_start},
              open(os.path.join(CACHE, f"{plan['slug'].lower()}_meta.json"), "w"))
    master_and_encode(final, plan, name, outdir, body_start, outro_start, report)


def encode_only(slug):
    """Re-master and re-encode from the cached pre-master mix (new tags or cover, same audio)."""
    plan = load_plan(slug)
    name = plan.get("filename") or f"HOPE-Chat-Live_{plan['slug']}.mp3"
    outdir = os.path.join(SP, plan["slug"])
    final = np.load(os.path.join(CACHE, f"{plan['slug'].lower()}_premaster.npy"))
    meta = json.load(open(os.path.join(CACHE, f"{plan['slug'].lower()}_meta.json")))
    master_and_encode(final, plan, name, outdir, meta["body_start"], meta["outro_start"], meta["report"])


def encode(wav, mp3, cover, tags):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", wav]
    if os.path.exists(cover):
        cmd += ["-i", cover, "-map", "0:a", "-map", "1:v", "-c:v", "copy", "-disposition:v", "attached_pic",
                "-metadata:s:v", "title=Cover", "-metadata:s:v", "comment=Cover (front)"]
    cmd += ["-c:a", "libmp3lame", "-b:a", BITRATE, "-ar", str(SR), "-joint_stereo", "1", "-id3v2_version", "3",
            "-write_id3v1", "1"]
    for k, v in tags.items():
        cmd += ["-metadata", f"{k}={v}"]
    sh(*cmd, mp3)


def master_and_encode(final, plan, name, outdir, body_start, outro_start, report):
    """Gain, limiter, MP3. Loudness is judged on the MP3 itself and the gain trimmed until it lands on target."""
    mp3 = os.path.join(outdir, name)
    cover = os.path.join(outdir, plan.get("cover", f"{plan['slug']}_cover_3000.jpg"))
    i_pre, _, _ = loudness(None, final)
    gain = TARGET_LUFS - i_pre + MP3_LOSS_DB
    ceiling = CEILING_DB
    for attempt in range(4):
        limited = limit(db_gain(final, gain), ceiling)
        wav = os.path.join(CACHE, f"{plan['slug'].lower()}_final.wav")
        write_wav(wav, limited)
        encode(wav, mp3, cover, plan.get("tags", {}))
        i_mp3, lra_mp3, tp_mp3 = loudness(mp3)
        print(f"  master pass {attempt + 1}: {i_mp3:.2f} LUFS, true peak {tp_mp3:.2f} dBFS "
              f"(gain {gain:+.2f} dB, ceiling {ceiling:.2f} dBFS)")
        loud_ok, tp_ok = abs(i_mp3 - TARGET_LUFS) <= 0.15, tp_mp3 <= MAX_TP
        if loud_ok and tp_ok:
            break
        if not tp_ok:
            ceiling -= (tp_mp3 - MAX_TP) + 0.15
        gain += TARGET_LUFS - i_mp3
    dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3,
                   capture_output=True).stdout)
    edl_path = os.path.join(CACHE, f"{plan['slug'].lower()}_edl.json")
    d = json.load(open(edl_path))
    d["body_offset_in_final"] = body_start
    d["outro_start_in_final"] = round(outro_start, 3)
    d["final_duration"] = round(dur, 3)
    json.dump(d, open(os.path.join(outdir, "edit_list.json"), "w"), indent=1)
    lines = report + [
        f"  intro {INTRO_HOST_IN:.1f}s in, host starts at {body_start:.1f}s, outro starts at {outro_start:.1f}s",
        f"  final {dur:.1f}s ({int(dur // 60)}:{dur % 60:04.1f}), {os.path.getsize(mp3) / 1e6:.1f} MB",
        f"  loudness {i_mp3:.1f} LUFS, LRA {lra_mp3:.1f} LU, true peak {tp_mp3:.2f} dBFS (mp3)",
    ]
    open(os.path.join(outdir, "build_report.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[-4:]))


def fade_st(x, n):
    y = x.copy()
    y[len(y) - n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None].astype(np.float32)
    return y


def limit(x, ceiling_db):
    """Look-ahead peak limiter (numpy). Gain is worked out per millisecond: it starts coming down 5 ms before a peak
    over the ceiling, reaches the needed value on the peak and recovers over ~50 ms. Never raises the level."""
    c = 10 ** (ceiling_db / 20)
    B = SR // 1000
    nb = len(x) // B
    peak = np.abs(x[:nb * B]).max(1).reshape(nb, B).max(1)
    need = np.minimum(1.0, c / np.maximum(peak, 1e-9)).astype(np.float64)
    L = 5
    pad = np.concatenate([need, np.ones(L)])
    gmin = np.lib.stride_tricks.sliding_window_view(pad, L + 1).min(1)          # min over this and the next 5 ms
    sm = np.convolve(np.concatenate([np.ones(L), gmin]), np.ones(L + 1) / (L + 1))[L:L + nb]  # ramp down ahead of the peak
    rel = 1 - np.exp(-1 / 50.0)
    g = np.empty(nb)
    prev = 1.0
    for k in range(nb):
        prev = min(sm[k], prev + (1 - prev) * rel)
        g[k] = prev
    gs = np.repeat(g, B)
    gs = np.concatenate([gs, np.full(len(x) - len(gs), g[-1])]).astype(np.float32)
    return x * gs[:, None]


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--encode-only" in sys.argv:
        encode_only(args[0])
    else:
        build(args[0], "--body-only" in sys.argv)
