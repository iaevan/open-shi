"""Cut one Short's media from the episode: both Zoom tiles (host, guest) and the voice, on one shared timeline.

    python3 -I shorts/tools/prepare.py [ids...]      ->  shorts/short<N>/assets/{guest.mp4, host.mp4, voice.m4a}, takes.json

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
# crop inside the tile (x, y, w, h), 600x230 = the 886x340 box at 1.48x: the whole head with room above the hair and below the chin, above the Zoom name label (starts at y~291)
CROP = {"host": (0, 58, 600, 230), "guest": (0, 14, 600, 230)}
TARGET_LUFS = -19.0
VOICE_CHAIN = ("highpass=f=85,afftdn=nr=16:nf=-44:tn=1,"
               "agate=threshold=0.008:ratio=2:range=0.5:attack=15:release=260:knee=4,"
               "equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=0.9:g=2.5,equalizer=f=7800:t=q:w=1.0:g=1.0,"
               "acompressor=threshold=0.09:ratio=1.9:attack=10:release=180:makeup=1.4,alimiter=limit=0.89")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p"]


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
            cin, cout = overrides[(a, b)]
        takes.append(dict(a=a, b=b, who=who, g0=cin, g1=cout, flags=flags))
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for t in takes:
        cmd += ["-ss", f"{t['g0']:.3f}", "-t", f"{t['g1'] - t['g0']:.3f}", "-i", EP]
    vparts, aparts, pins_g, pins_h, pins_a, t_acc = [], [], "", "", "", 0.0
    for i, t in enumerate(takes):
        d = t["g1"] - t["g0"]
        for name in ("guest", "host"):
            tx, ty = TILE[name]
            cx, cy, cw, ch = CROP[name]
            vparts.append(f"[{i}:v]fps=30,crop={cw}:{ch}:{tx + cx}:{ty + cy},scale=886:340:flags=lanczos,unsharp=5:5:0.8,setsar=1,format=yuv420p[{name[0]}{i}]")
        gain = max(-8.0, min(12.0, TARGET_LUFS - loudness(t["g0"], t["g1"])))
        aparts.append(f"[{i}:a]volume={gain:.2f}dB,afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
        pins_g += f"[g{i}]"
        pins_h += f"[h{i}]"
        pins_a += f"[a{i}]"
        t.update(m0=round(t_acc, 3), m1=round(t_acc + d, 3), gain=round(gain, 1))
        t_acc += d
    n = len(takes)
    graph = ";".join(vparts + aparts) + (f";{pins_g}concat=n={n}:v=1:a=0[vg];{pins_h}concat=n={n}:v=1:a=0[vh];"
                                          f"{pins_a}concat=n={n}:v=0:a=1[ac];[ac]{VOICE_CHAIN},aformat=channel_layouts=stereo[ao]")
    subprocess.run(cmd + ["-filter_complex", graph, "-map", "[vg]", *ENC, "-an", os.path.join(out, "guest.mp4"),
                          "-map", "[vh]", *ENC, "-an", os.path.join(out, "host.mp4"),
                          "-map", "[ao]", "-c:a", "aac", "-b:a", "192k", os.path.join(out, "voice.m4a")], check=True)
    json.dump(dict(id=sid, dur=round(t_acc, 3), takes=takes), open(os.path.join(ROOT, "shorts", f"short{sid}", "takes.json"), "w"), indent=1)
    return t_acc


if __name__ == "__main__":
    only = {int(x) for x in sys.argv[1:]}
    for s in defs.SHORTS:
        if only and s["id"] not in only:
            continue
        d = prepare(s, defs.OVERRIDES)
        print(f"short{s['id']} {s['slug']}: {d:.1f} s")
