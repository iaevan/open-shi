"""Cut each Short's clip from the stitched episode and prepare its project assets.

    python3 -I tools/prepare_media.py            # all shorts
    python3 -I tools/prepare_media.py 2 4        # only these

Needs ffmpeg. The six chunks in chunks/ are concatenated (stream copy) into one continuous episode first.
For each short this writes shortN/assets/{host.mp4, guest.mp4} (portrait crops of the two tiles, 2x
lanczos upscale with a light unsharp, a keyframe every second).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

# crop boxes in the 1280x720 two-up layout: x, y, w, h (portrait 0.757, matches the 488x645 cards)
CROP = {"host": (230, 224, 230, 304), "guest": (840, 224, 230, 304)}
UP = 2  # pre-upscale factor

# Voice cleanup for Dr. Linjo's and Cheryl's mics. Measured first: both rooms are dry (sound falls 20 dB within
# ~50 ms of a word ending) and there is no delayed copy of the voice, so this is tone and level work, not
# dereverberation: cut the low-mid mud, bring out the consonants, even out the levels, catch peaks.
# (A noise gate was tried and dropped: it clipped quiet words.)
VOICE_CHAIN = ("highpass=f=90,"
               "equalizer=f=260:t=q:w=1.0:g=-2.5,"
               "equalizer=f=3000:t=q:w=0.9:g=2.5,"
               "equalizer=f=7500:t=q:w=1.0:g=1.0,"
               "acompressor=threshold=0.06:ratio=2.4:attack=8:release=140:makeup=2.0,"
               "alimiter=limit=0.89")


def sh(*cmd):
    subprocess.run(cmd, check=True)


def episode_path():
    out = os.path.join(ROOT, ".cache", "episode.mp4")
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        lst = os.path.join(ROOT, ".cache", "chunks.txt")
        with open(lst, "w") as f:
            for i in range(6):
                f.write(f"file '{os.path.join(ROOT, 'chunks', f'chunk{i}.mp4')}'\n")
        sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    return out


def cut(ep, ranges, who, out):
    """Cut the clip: one continuous range, or several joined with a short audio crossfade (a jump cut)."""
    x, y, w, h = CROP[who]
    post = f"crop={w}:{h}:{x}:{y},scale={w * UP}:{h * UP}:flags=lanczos,unsharp=5:5:0.7"
    g0, g1 = ranges[0][0], ranges[-1][1]
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p"]
    enc += ["-c:a", "aac", "-b:a", "192k"] if who == "host" else ["-an"]
    head = ["ffmpeg", "-v", "error", "-y", "-ss", f"{g0:.3f}", "-t", f"{g1 - g0:.3f}", "-i", ep]
    if len(ranges) == 1:
        af = ["-af", VOICE_CHAIN] if who == "host" else []
        sh(*head, "-vf", post, *af, *enc, "-movflags", "+faststart", out)
        return
    parts, pins = [], ""
    for i, (a, b) in enumerate(ranges):
        a, b = a - g0, b - g0
        parts.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{i}]")
        pins += f"[v{i}]"
        if who == "host":
            parts.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:st=0:d=0.04,afade=t=out:st={b - a - 0.04:.3f}:d=0.04[a{i}]")
            pins += f"[a{i}]"
    n = len(ranges)
    tail = f"{pins}concat=n={n}:v=1:a={1 if who == 'host' else 0}[vc]" + ("[ac]" if who == "host" else "")
    graph = ";".join(parts) + ";" + tail + f";[vc]{post}[vo]"
    if who == "host":
        graph += f";[ac]{VOICE_CHAIN}[ao]"
    maps = ["-map", "[vo]"] + (["-map", "[ao]"] if who == "host" else [])
    sh(*head, "-filter_complex", graph, *maps, *enc, "-movflags", "+faststart", out)


def main():
    from build_s4e1 import SHORTS  # configs: global start/end per short
    only = {int(a) for a in sys.argv[1:]}
    ep = episode_path()
    for n, cfg in SHORTS.items():
        if only and n not in only:
            continue
        out = os.path.join(ROOT, f"short{n}", "assets")
        os.makedirs(out, exist_ok=True)
        ranges = cfg.get("ranges") or [(cfg["g0"], cfg["g1"])]
        cut(ep, ranges, "host", os.path.join(out, "host.mp4"))
        cut(ep, ranges, "guest", os.path.join(out, "guest.mp4"))
        print(f"short{n}: {sum(b - a for a, b in ranges):.1f}s")


if __name__ == "__main__":
    main()
