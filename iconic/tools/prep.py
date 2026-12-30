"""Prepare the media the plan uses: stills (sharp foreground + a pre-blurred backdrop), 1080p clips cut from the sample video, and the bite footage.

    python3 -I iconic/tools/prep.py      ->  $ICONIC_WORK/build/media/*  and  build/media.json

Only what plan.json uses is made. Re-running skips files that exist (delete one to redo it).
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402
from PIL import Image  # noqa: E402

MEDIA = os.path.join(film.BUILD, "media")
os.makedirs(MEDIA, exist_ok=True)
W, H = film.W, film.H


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd[:6]) + "\n" + r.stderr[-600:])


def blur_bg(src, dst):
    if os.path.exists(dst):
        return
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf",
         f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=34:steps=2,eq=brightness=-0.26:contrast=1.04:saturation=1.1",
         "-q:v", "3", dst])


def make_still(m):
    key = m["key"]
    fg, bg = os.path.join(MEDIA, f"fg_{key}.jpg"), os.path.join(MEDIA, f"bg_{key}.jpg")
    if "shot" in m:
        raw = os.path.join(MEDIA, f"raw_{key}.png")
        if not os.path.exists(raw):
            cw, ch, cx, cy = m["crop"]
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(m["t"]), "-i", film.SAMPLE, "-frames:v", "1", "-vf", f"crop={cw}:{ch}:{cx}:{cy}", raw])
        src = raw
    else:
        src = os.path.join(film.IMAGES, m["src"])
    w, h = Image.open(src).size
    if not os.path.exists(fg):
        # small archival photographs are enlarged with a good filter and a touch of sharpening so they hold up at 2x; large ones are capped
        if h < 900:
            f = 2.0 if h < 600 else 1.6
            vf = f"scale=iw*{f}:ih*{f}:flags=lanczos,unsharp=5:5:0.5:5:5:0.0"
        else:
            vf = "scale='min(2400,iw)':-2:flags=lanczos"
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", vf, "-q:v", "2", fg])
    blur_bg(fg, bg)
    fw, fh = Image.open(fg).size
    return key, {"fg": f"fg_{key}.jpg", "bg": f"bg_{key}.jpg", "w": w, "h": h, "fw": fw, "fh": fh}


def clip_filter(crop):
    cw, ch, cx, cy = crop
    asp = cw / ch
    base = f"crop={cw}:{ch}:{cx}:{cy}"
    if abs(asp - W / H) <= 0.12:
        return f"{base},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", False
    return base, True


def make_clip(m):
    key = m["key"]
    dst = os.path.join(MEDIA, f"{key}.mp4")
    if not os.path.exists(dst):
        cw, ch, cx, cy = m["crop"]
        f, composite = clip_filter(m["crop"])
        rate = m["rate"]
        tail = ""
        if rate != 1.0:
            tail += f",setpts=PTS/{rate},minterpolate=fps=30:mi_mode=blend"
        if m["hold"] > 0.05:
            tail += f",tpad=stop_mode=clone:stop_duration={m['hold'] + 0.2}"
        if composite:
            fc = (f"[0:v]{f},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30:steps=2,"
                  f"eq=brightness=-0.26:saturation=1.1[bg];[b]scale=-2:{H - 100}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2{tail},fps=30,format=yuv420p[o]")
            fa = ["-filter_complex", fc, "-map", "[o]"]
        else:
            fa = ["-vf", f"{f}{tail},fps=30,format=yuv420p"]
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{m['a'] + m['off']:.3f}", "-t", f"{m['src_len'] + 0.1:.3f}", "-i", film.SAMPLE, *fa, "-an",
             "-t", f"{m['out_len']:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-r", "30", "-movflags", "+faststart", dst])
    return key, {"file": f"{key}.mp4"}


def make_bite(b):
    key = "bite_" + b["id"]
    dst = os.path.join(MEDIA, f"{key}.mp4")
    if not os.path.exists(dst):
        start = b["src_a"] - 0.2
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{b['dur'] + 1.2:.3f}", "-i", film.SAMPLE, "-vf", f"scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p",
             "-an", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-r", "30", dst])
    return key, {"file": f"{key}.mp4"}


def main():
    plan = json.load(open(os.path.join(film.BUILD, "plan.json")))
    stills, clips, seen = {}, {}, set()
    jobs = []
    for c in plan["cuts"]:
        m = c["media"]
        if m["key"] in seen or m["kind"] in ("black", "wave"):
            continue
        seen.add(m["key"])
        if m["kind"] == "still":
            jobs.append(("still", m))
        elif m["kind"] == "clip":
            jobs.append(("clip", m))
    for b in plan["bites"]:
        jobs.append(("bite", b))
    out = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = []
        for kind, m in jobs:
            fn = {"still": make_still, "clip": make_clip, "bite": make_bite}[kind]
            futs.append((kind, m, ex.submit(fn, m)))
        for kind, m, f in futs:
            try:
                k, v = f.result()
                out[k] = {**v, "kind": kind}
            except Exception as e:  # noqa: BLE001
                print("FAILED", kind, m.get("key", m.get("id")), e)
    json.dump(out, open(os.path.join(film.BUILD, "media.json"), "w"), indent=1)
    print(f"{len(out)} media items ({sum(1 for v in out.values() if v['kind'] == 'still')} stills, {sum(1 for v in out.values() if v['kind'] == 'clip')} clips, "
          f"{sum(1 for v in out.values() if v['kind'] == 'bite')} bites)")


if __name__ == "__main__":
    main()
