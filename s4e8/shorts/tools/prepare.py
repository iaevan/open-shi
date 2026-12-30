"""Cut one Short's media from the episode: both Zoom tiles (host, guest) and the voice, on one shared timeline.

    python3 -I shorts/tools/prepare.py [ids...]      ->  shorts/short<N>/assets/{guest_big, host_big, guest_sq, host_sq}.mp4, voice.m4a, takes.json

Both tiles are cut identically (the stream is one file); the voice (the stream's mixed audio) gets the Season 4 voice chain and each
take is gain-matched to -19 LUFS so host and guest sit at the same level. The tile crop drops the Zoom name label at the bottom of
the tile (the Short draws its own name chips) and is scaled 1.667x to 1000x420.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import cuts  # noqa: E402
import defs  # noqa: E402

EP = os.path.join(ROOT, ".cache", "episode.mp4")
TILE = {"host": (26, 191), "guest": (653, 191)}     # top-left of each Zoom tile in the 1280x720 stream (tiles are 600x338)
# inside a tile: the big card is the whole tile above the Zoom name label (label starts at y~290): 600x290 -> 886x430; the bubble is a head-and-shoulders square -> 360x360
BIG = (0, 0, 600, 290)
SQ = {"host": (188, 0, 284, 284), "guest": (188, 0, 284, 284)}   # whole head (hair to chin) centred in the circle, above the Zoom name label
TARGET_LUFS = -19.0
VOICE_CHAIN = ("highpass=f=85,afftdn=nr=16:nf=-44:tn=1,"
               "agate=threshold=0.008:ratio=2:range=0.5:attack=15:release=260:knee=4,"
               "equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=0.9:g=2.5,equalizer=f=7800:t=q:w=1.0:g=1.0,"
               "acompressor=threshold=0.09:ratio=1.9:attack=10:release=180:makeup=1.4,alimiter=limit=0.89")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p"]


FREEZE_DG = os.path.join(ROOT, ".cache", "freeze_episode_dg.npy")   # per-frame motion of the guest tile, from tools/freeze_scan.py


def freeze_windows(g0, g1, m0, thr=0.05, min_len=1.0, bridge=0.35):
    """Stretches (in the Short's own time) where the guest's picture is a still while the take runs: the stream only refreshes it every ~2 s.
    Update frames between frozen runs are bridged; windows under min_len are ignored; a live sliver at a take's edge is absorbed."""
    if not os.path.exists(FREEZE_DG):
        print("  (no freeze scan: run python3 -I s4e6/tools/freeze_scan.py first; assuming the guest is live)")
        return []
    import numpy as np
    dg = np.load(FREEZE_DG)
    a0, a1 = int(round(g0 * 30)), min(len(dg), int(round(g1 * 30)))
    z = dg[a0:a1] < thr
    runs, i = [], 0
    while i < len(z):
        if z[i]:
            j = i
            while j < len(z) and z[j]:
                j += 1
            runs.append([i / 30.0, j / 30.0])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= bridge:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    d = g1 - g0
    out = []
    for a, b in merged:
        if b - a < min_len:
            continue
        a = 0.0 if a < 0.25 else a
        b = d if d - b < 0.4 else b
        out.append([round(m0 + a, 3), round(m0 + b, 3)])
    return out


def loudness(g0, g1):
    r = subprocess.run(["ffmpeg", "-nostats", "-ss", f"{g0:.3f}", "-t", f"{g1 - g0:.3f}", "-i", EP, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", r.stderr)
    return float(m[-1]) if m else TARGET_LUFS


def prepare(short, overrides=None):
    sid = short["id"]
    out = os.path.join(ROOT, "shorts", f"short{sid}", "assets")
    os.makedirs(out, exist_ok=True)
    takes = []
    for a, b, who in short["takes"]:
        cin, cout, flags = cuts.cut_range(a, b)
        if overrides and (a, b) in overrides:
            oin, oout = overrides[(a, b)]
            cin, cout = (oin if oin is not None else cin), (oout if oout is not None else cout)
        takes.append(dict(a=a, b=b, who=who, g0=cin, g1=cout, flags=flags))
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for t in takes:
        cmd += ["-ss", f"{t['g0']:.3f}", "-t", f"{t['g1'] - t['g0']:.3f}", "-i", EP]
    vparts, aparts, pins, t_acc = [], [], {"gB": "", "hB": "", "gS": "", "hS": ""}, 0.0
    pins_a = ""
    for i, t in enumerate(takes):
        d = t["g1"] - t["g0"]
        for name in ("guest", "host"):
            tx, ty = TILE[name]
            n = name[0]
            vparts.append(f"[{i}:v]fps=30,crop=600:338:{tx}:{ty},split=2[{n}t{i}][{n}u{i}]")
            bx, by, bw, bh = BIG
            vparts.append(f"[{n}t{i}]crop={bw}:{bh}:{bx}:{by},scale=886:430:flags=lanczos,unsharp=5:5:0.8,setsar=1,format=yuv420p[{n}B{i}]")
            sx, sy, sw, sh = SQ[name]
            vparts.append(f"[{n}u{i}]crop={sw}:{sh}:{sx}:{sy},scale=360:360:flags=lanczos,unsharp=3:3:0.6,setsar=1,format=yuv420p[{n}S{i}]")
            pins[n + "B"] += f"[{n}B{i}]"
            pins[n + "S"] += f"[{n}S{i}]"
        gain = max(-8.0, min(18.0, TARGET_LUFS - loudness(t["g0"], t["g1"])))
        aparts.append(f"[{i}:a]volume={gain:.2f}dB,afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
        pins_a += f"[a{i}]"
        t.update(m0=round(t_acc, 3), m1=round(t_acc + d, 3), gain=round(gain, 1))
        t["freeze"] = freeze_windows(t["g0"], t["g1"], t["m0"])
        t_acc += d
    n = len(takes)
    graph = ";".join(vparts + aparts) + ";" + ";".join(f"{pins[k]}concat=n={n}:v=1:a=0[o{k}]" for k in pins) + \
        f";{pins_a}concat=n={n}:v=0:a=1[ac];[ac]{VOICE_CHAIN},aformat=channel_layouts=stereo[ao]"
    maps = []
    for k, fn in (("gB", "guest_big"), ("hB", "host_big"), ("gS", "guest_sq"), ("hS", "host_sq")):
        maps += ["-map", f"[o{k}]", *ENC, "-an", os.path.join(out, fn + ".mp4")]
    subprocess.run(cmd + ["-filter_complex", graph, *maps, "-map", "[ao]", "-c:a", "aac", "-b:a", "192k", os.path.join(out, "voice.m4a")], check=True)
    json.dump(dict(id=sid, dur=round(t_acc, 3), takes=takes), open(os.path.join(ROOT, "shorts", f"short{sid}", "takes.json"), "w"), indent=1)
    return t_acc


if __name__ == "__main__":
    only = {int(x) for x in sys.argv[1:]}
    for s in defs.SHORTS:
        if only and s["id"] not in only:
            continue
        d = prepare(s, defs.OVERRIDES)
        print(f"short{s['id']} {s['slug']}: {d:.1f} s")
