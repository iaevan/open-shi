"""Cut the recap's montage clip from the stitched episode.

    python3 -I tools/prepare_recap.py

Each segment is (global_start, global_end, framing). Framing picks which part of the 1280x720 stream to show:
  solo   the whole frame (host alone at the start / end of the stream)
  host   the host's tile in the side-by-side layout
  guest  the guest's tile
Every segment is scaled to 1280x720, joined with hard cuts (40 ms audio fades hide the seams), the voice gets a
light tone/level clean-up, and each segment is gain-matched so the host and guest sit at the same level.
Writes recap/assets/montage.mp4 and recap/segments.json (montage-time offsets).
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

CROP = {"solo": None, "host": (26, 191, 600, 338), "guest": (653, 191, 600, 338)}  # tiles of the 1280x720 stream
TARGET_LUFS = -19.0

# voice chain v4 (same as the Season 4 film): high-pass, gentle noise reduction + a soft expander for the room tone, the Shorts' tone
# shaping, a gentle compressor and a ceiling. Measured to keep the original signal-to-noise ratio while the speech sits ~1 dB louder.
VOICE_CHAIN = ("highpass=f=85,afftdn=nr=16:nf=-44:tn=1,"
               "agate=threshold=0.008:ratio=2:range=0.5:attack=15:release=260:knee=4,"
               "equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=0.9:g=2.5,equalizer=f=7800:t=q:w=1.0:g=1.0,"
               "acompressor=threshold=0.09:ratio=1.9:attack=10:release=180:makeup=1.4,alimiter=limit=0.89")


def episode_path():
    return os.path.join(ROOT, ".cache", "episode.mp4")


def loudness(ep, g0, g1):
    """Integrated loudness (LUFS) of a segment's audio."""
    r = subprocess.run(["ffmpeg", "-nostats", "-ss", f"{g0:.3f}", "-t", f"{g1 - g0:.3f}", "-i", ep, "-vn",
                        "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", r.stderr)
    return float(m[-1]) if m else TARGET_LUFS


def build(segments, out_dir):
    ep = episode_path()
    os.makedirs(os.path.join(out_dir, "assets"), exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for g0, g1, _ in segments:
        cmd += ["-ss", f"{g0:.3f}", "-t", f"{g1 - g0:.3f}", "-i", ep]
    parts, pins, offs, t = [], "", [], 0.0
    for i, (g0, g1, frame) in enumerate(segments):
        d = g1 - g0
        crop = CROP[frame]
        vf = f"fps=30,"
        if crop:
            x, y, w, h = crop
            vf += f"crop={w}:{h}:{x}:{y},scale=1280:720:flags=lanczos,unsharp=5:5:0.6,"
        vf += "setsar=1,format=yuv420p"
        gain = max(-8.0, min(18.0, TARGET_LUFS - loudness(ep, g0, g1)))
        parts.append(f"[{i}:v]{vf}[v{i}]")
        parts.append(f"[{i}:a]volume={gain:.2f}dB,afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
        pins += f"[v{i}][a{i}]"
        offs.append((round(t, 3), round(t + d, 3), round(gain, 1)))
        t += d
    graph = ";".join(parts) + f";{pins}concat=n={len(segments)}:v=1:a=1[vc][ac];[ac]{VOICE_CHAIN},aformat=channel_layouts=stereo[ao]"
    out = os.path.join(out_dir, "assets", "montage.mp4")
    cmd += ["-filter_complex", graph, "-map", "[vc]", "-map", "[ao]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
            "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return offs


# the host's face for the circle that rides on the speaker frame: a square of her tile, above the Zoom name label (tile 600x338, Cheryl's face near x 330)
FACE = (185, 0, 290, 290)


def build_face(segments, out_dir, host_tile=(26, 191)):
    """recap/assets/andrea.mp4: the host's face, frame-for-frame on the montage's timeline. Segments where she is the speaker (the montage
    already shows her) and the stream's host-alone stretches (no tile) are black; the recap only shows the circle while the guest is on the big frame."""
    ep = episode_path()
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for g0, g1, _ in segments:
        cmd += ["-ss", f"{g0:.3f}", "-t", f"{g1 - g0:.3f}", "-i", ep]
    parts, pins = [], ""
    fx, fy, fw, fh = FACE
    for i, (g0, g1, frame) in enumerate(segments):
        vf = f"fps=30,crop={fw}:{fh}:{host_tile[0] + fx}:{host_tile[1] + fy},scale=320:320:flags=lanczos,unsharp=3:3:0.5,setsar=1,format=yuv420p"
        if frame != "guest":
            vf += ",drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill"
        parts.append(f"[{i}:v]{vf}[v{i}]")
        pins += f"[v{i}]"
    graph = ";".join(parts) + f";{pins}concat=n={len(segments)}:v=1:a=0[vc]"
    out = os.path.join(out_dir, "assets", "andrea.mp4")
    cmd += ["-filter_complex", graph, "-map", "[vc]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    from segdefs import snapped  # [(g0, g1, framing, chapter_index)]
    # every segment is a whole number of frames long: the concat filter pads a segment's audio to its last frame, so a fractional length
    # would push every later segment late (up to ~0.17 s by the end) and the chapter / callout times, taken from the segment lengths, with it
    segs = [(a, a + round((b - a) * 30) / 30, f) for a, b, f, _ in snapped()]
    build_face(segs, os.path.join(ROOT, "recap"))
    offs = build(segs, os.path.join(ROOT, "recap"))
    json.dump(offs, open(os.path.join(ROOT, "recap", "segments.json"), "w"))
    print("montage", round(offs[-1][1], 2), "s;", "gains", [o[2] for o in offs])
