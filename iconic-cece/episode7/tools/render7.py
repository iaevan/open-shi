"""Episode Seven renderer: reads timeline.json and draws every frame.  Print shots are built lazily (shots7.py); brand cards come from cards7.py.
  python3 render7.py --seg 0/4 --out part0.mp4        one quarter of the film (run four at once, OMP_NUM_THREADS=1)
  python3 render7.py --stills 20,40 --outdir qa/f       PNG stills with timings
  python3 render7.py --range 1000:1060 --out test.mp4   a frame range"""
import argparse, bisect, json, os, subprocess, sys, time
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e7common import EP, W, H, FPS
from e7lib import ramp, sstep
import cards7 as cd
from shots7 import BUILD
from v2shots import BUILD2
BUILD.update(BUILD2)
import treat7 as T

TL = json.load(open(f"{EP}/timeline.json")); SHOTS = TL["shots"]; TOTAL = TL["total"]; LTS = TL["lower_thirds"]
def to8(f): return np.clip(f * 255 + .5, 0, 255).astype(np.uint8)
_g = np.random.default_rng(11); GRAIN = []
for _ in range(6):
    n = cv2.GaussianBlur(_g.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * 3.2; GRAIN.append((np.clip(n, 0, None).astype(np.uint8)[..., None].repeat(3, 2), np.clip(-n, 0, None).astype(np.uint8)[..., None].repeat(3, 2)))
XF = .6                                                    # crossfade between a card and a picture; picture to picture is a hard cut (a new impression)

class Engine:
    def __init__(self): self.t0s = [s["t0"] for s in SHOTS]; self.built = {}; self.stings = {}
    def idx(self, t): return max(0, bisect.bisect_right(self.t0s, t + 1e-6) - 1)
    def shot_frame(self, i, t):
        s = SHOTS[i]; k = s["k"]
        if k == "sting":
            if i not in self.stings: self.stings[i] = cd.Sting(s["which"])
            return self.stings[i].render(t - s["t0"])
        if k in ("C", "X", "credits_card", "credits_roll"):
            fn = {"C": cd.render_C, "X": cd.render_X, "credits_card": cd.render_card, "credits_roll": cd.render_roll}[k]; return to8(fn(s, t))
        return to8(self.shot_float(i, t))
    def shot_float(self, i, t):
        s = SHOTS[i]
        if i not in self.built:
            if len(self.built) > 4: self.built.pop(next(iter(self.built)))
            self.built[i] = BUILD[s["k"]](s)
        return self.built[i](t)
    def frame(self, t, n):
        k = self.idx(t); s = SHOTS[k]; f = self.shot_frame(k, t)
        if k > 0:
            p = SHOTS[k - 1]; pk, ck = p["k"], s["k"]; cardish = {"C", "X", "credits_card", "credits_roll"}
            xf = 0.0 if "sting" in (pk, ck) else (XF if (pk in cardish) != (ck in cardish) else 0.0)
            if ck == "credits_roll": xf = 0.0
            if xf and t < s["t0"] + xf:
                a = sstep((t - s["t0"]) / xf); g = self.shot_frame(k - 1, t); f = cv2.addWeighted(g, 1 - a, f, a, 0)
            tr = s.get("tr")
            if tr and pk not in cardish and pk != "sting" and ck not in cardish and t < s["t0"] + tr["dur"]:
                A_ = np.clip(self.shot_float(k - 1, t), 0, 1).astype(np.float32); B_ = np.clip(self.shot_float(k, t), 0, 1).astype(np.float32)
                f = to8(T.wipe(A_, B_, (t - s["t0"]) / tr["dur"], tr["kind"], seed=k))
        if s["k"] != "sting" and s["k"] not in ("credits_card", "credits_roll"):
            gp, gn = GRAIN[n % 6]; f = cv2.subtract(cv2.add(f, gp), gn)
        f = cd.draw_lts(f, t, LTS)
        g = min(ramp(t, 0, .04), 1 - ramp(t, TOTAL - .5, TOTAL))
        if g < .999: f = (f.astype(np.float32) * g).astype(np.uint8)
        return f

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seg"); ap.add_argument("--range"); ap.add_argument("--out"); ap.add_argument("--stills"); ap.add_argument("--outdir"); ap.add_argument("--crf", default="15"); a = ap.parse_args(); eng = Engine()
    if a.stills:
        os.makedirs(a.outdir, exist_ok=True)
        for ts in a.stills.split(","):
            t = float(ts); t1 = time.time(); fr = eng.frame(t, int(round(t * FPS))); cv2.imwrite(f"{a.outdir}/f_{t:07.2f}.png", fr); print(f"{t:8.2f}  {SHOTS[eng.idx(t)]['id']:10s} {time.time() - t1:.2f} s", flush=True)
        return
    N = int(round(TOTAL * FPS))
    if a.range: n0, n1 = map(int, a.range.split(":")); i, n = 0, 1
    else: i, n = map(int, a.seg.split("/")); n0, n1 = N * i // n, N * (i + 1) // n
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-maxrate", "30M", "-bufsize", "60M",
                            "-pix_fmt", "yuv420p", "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
    t0 = time.time()
    for fr in range(n0, n1):
        enc.stdin.write(eng.frame(fr / FPS, fr).tobytes())
        if (fr - n0) % 300 == 0: print(f"seg {i}/{n}: frame {fr - n0}/{n1 - n0}  {(fr - n0 + 1) / (time.time() - t0):.2f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__": main()
