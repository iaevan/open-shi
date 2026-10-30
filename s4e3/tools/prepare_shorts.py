"""Cut the media for the S4E3 Shorts from the stitched episode.

    python3 -I tools/prepare_shorts.py          # all six
    python3 -I tools/prepare_shorts.py 2 4      # only some

For each Short (ranges and speakers live in shorts_defs.py) this writes, into shortN/assets/:
  main.mp4   the speaker's tile scaled to 1280x720 (the big frame), with the cleaned-up voice; ranges are joined with
             hard cuts (30 ms audio fades hide the seams) and gain-matched to the same level
  pip.mp4    the other person's face, square, silent (the reaction bubble); it cuts with the main frame
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from prepare_recap import TARGET_LUFS, VOICE_CHAIN, episode_path, loudness  # noqa: E402
from shorts_defs import FACE, SHORTS, TILE, snapped  # noqa: E402

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p"]


def other(who):
    return "guest" if who == "host" else "host"


def cut(n, ranges):
    ep = episode_path()
    out = os.path.join(ROOT, f"short{n}", "assets")
    os.makedirs(out, exist_ok=True)
    head = ["ffmpeg", "-v", "error", "-y"]
    for a, b, _ in ranges:
        head += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", ep]
    mv, pv, aud, pins_m, pins_p, pins_a, t = [], [], [], "", "", "", 0.0
    gains = []
    for i, (a, b, who) in enumerate(ranges):
        d = b - a
        x, y, w, h = TILE[who]
        fx, fy, fw, fh = FACE[other(who)]
        mv.append(f"[{i}:v]fps=30,crop={w}:{h}:{x}:{y},scale=1280:720:flags=lanczos,unsharp=5:5:0.6,setsar=1,format=yuv420p[m{i}]")
        pv.append(f"[{i}:v]fps=30,crop={fw}:{fh}:{fx}:{fy},scale=480:480:flags=lanczos,setsar=1,format=yuv420p[p{i}]")
        g = max(-8.0, min(12.0, TARGET_LUFS - loudness(ep, a, b)))
        gains.append(round(g, 1))
        aud.append(f"[{i}:a]volume={g:.2f}dB,afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
        pins_m += f"[m{i}][a{i}]"
        pins_p += f"[p{i}]"
        t += d
    n_r = len(ranges)
    g_main = ";".join(mv + aud) + f";{pins_m}concat=n={n_r}:v=1:a=1[vc][ac];[ac]{VOICE_CHAIN}[ao]"
    subprocess.run(head + ["-filter_complex", g_main, "-map", "[vc]", "-map", "[ao]", *ENC, "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", os.path.join(out, "main.mp4")], check=True)
    g_pip = ";".join(pv) + f";{pins_p}concat=n={n_r}:v={1}:a=0[vp]"
    subprocess.run(head + ["-filter_complex", g_pip, "-map", "[vp]", *ENC[:4], "-crf", "20", *ENC[6:], "-an",
                           "-movflags", "+faststart", os.path.join(out, "pip.mp4")], check=True)
    return t, gains


if __name__ == "__main__":
    only = {int(a) for a in sys.argv[1:]}
    allr = snapped()
    for n in sorted(SHORTS):
        if only and n not in only:
            continue
        total, gains = cut(n, allr[n])
        print(f"short{n}: {total:.2f}s, {len(allr[n])} ranges, gains {gains}")
