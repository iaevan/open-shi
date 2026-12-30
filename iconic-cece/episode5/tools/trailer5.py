"""trailer5.py: the picture of the 30-second Episode Five trailer, drawn by the episode's own engine (render5: the light table, the loupe, the labels,
the double exposures, the finishing) from trailer5_spec.py, plus three things of its own: the host's words typed on a paper strip as she says them (so
the trailer works muted), motion blur on the fast rewind along the tape, and the end card (the brand's end-card lockup under the episode, a sewn rule).
  python3 trailer5.py --fmt 16x9|9x16|1x1 --out silent.mp4 [--seg i/n]       render (video only; the sound is mix_trailer5.py)
  python3 trailer5.py --fmt 9x16 --stills 1,9.5,15 --outdir d                  dump frames at those film seconds (QA)"""
import os, sys, argparse, json, math, subprocess, time
ap = argparse.ArgumentParser(); ap.add_argument("--fmt", default="16x9"); ap.add_argument("--out"); ap.add_argument("--seg", default="0/1"); ap.add_argument("--stills"); ap.add_argument("--outdir"); ap.add_argument("--crf", default="15")
A = ap.parse_args()
SIZE = {"16x9": "1920x1080", "9x16": "1080x1920", "1x1": "1080x1080"}[A.fmt]
os.environ["E5_SIZE"] = SIZE                                                   # before anything imports e5common
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image
from e5common import EP, KIT, FPS, W, H, INK, GOLD, GOLD_DK, CREAM, bgr
import trailer5_spec as S, story5

F = S.FMT[A.fmt]; ZK = F["zk"]

# ---------------------------------------------------------------------------------------------------------------- the plan, in render5's format
def zoom(tgt, k):
    if tgt[0] == "tape": return ("tape", tgt[1], tgt[2] * k, tgt[3])
    if tgt[0] == "o": return ("o", tgt[1], tgt[2], tgt[3], tgt[4] * k)
    if tgt[0] == "pivot": return ("pivot", tgt[1], tgt[2] * k)
    return ("xy", tgt[1], tgt[2], tgt[3] * k)
def resolve(tgt):                                                               # ("pivot", "cap", z): zoom about the caption strip's lower edge
    return ("pivot", H * F["cap_y"] - H / 2, tgt[2]) if tgt[0] == "pivot" and tgt[1] == "cap" else tgt
def build_plan():
    shots = []; mblur = []
    for s in S.SHOTS:
        alt = s.get("alt", {}).get(A.fmt, {})
        if s["k"] == "T":
            cam = [(t, resolve(tg), d) for t, tg, d in (alt.get("cam") or [(t, zoom(tg, ZK), d) for t, tg, d in s["cam"]])]
            sh = dict(k="T", t0=s["t0"], t1=s["t1"], cam=cam, loupe=s.get("loupe", []), tags=alt.get("tags", s.get("tags", [])), light=s.get("light"), slide=[], cut=s.get("cut", False))
            mblur += s.get("mblur", [])
        elif s["k"] == "D":
            h = s["h"] * (W / 1920 if W < H else 1.0)
            L = dict(shape=s["shape"], clip=s["clip"], t_in=s["t0"], t_out=s["t1"], keys=[(s["t0"], W / 2, H / 2, h), (s["t1"] + 1.2, W / 2, H / 2, h * 1.05)], develop=s["develop"],
                     fill=s["fill"], lamps=[], fade=.9, fade_in=False, fade_out=False)
            lab = (s["label"], 64, H - 68, "l") if W > H else (s["label"], W / 2, H - 150, "c")
            sh = dict(k="D", t0=s["t0"], t1=s["t1"], layers=[L], labels=[lab])
        else: sh = dict(k=s["k"], t0=s["t0"], t1=s["t1"])
        if "xin" in s: sh["xin"] = s["xin"]
        shots.append(sh)
    cues = {k: -100.0 for k in story5.CUES}; cues.update(S.CUE_NOW)
    sl = dict(S.SLIP); sl.update(S.SLIP_ALT.get(A.fmt, {})); sl["words"] = S.SLIP_WORDS(); sl["t_in"] = sl["slide_in"][0]
    return dict(fps=FPS, total=S.DUR, shots=shots, cues=cues, slips=[sl], cbs=[[-10.0, -9.5, "cbs_ch1"]], lower_thirds=[], mblur=mblur)
TLP = f"{EP}/trailer/tl_{A.fmt}{os.environ.get('E5_QA', '')}.json"          # E5_QA: a separate plan file for experiments; os.makedirs(os.path.dirname(TLP), exist_ok=True)
tmp = f"{TLP}.{os.getpid()}"; json.dump(build_plan(), open(tmp, "w"), indent=1, ensure_ascii=False); os.replace(tmp, TLP)     # atomic: parallel parts read it
os.environ["E5_TL"] = TLP
import render5 as R, lt
from world5 import MUTED
R.TAG_STY.update(head=("Montserrat_700Bold", F["tag"][0], INK, .06), sub=("Montserrat_500Medium", F["tag"][1], MUTED, 0.0))       # labels sized for a trailer
from lt import font, sstep, sm5, eout, ramp

# ---------------------------------------------------------------------------------------------------------------- the host's words on a paper strip
CAP_F = "PlayfairDisplay_400Regular_Italic"; CS = F["cap_size"]
def layout(group):
    """words -> lines (balanced), each word's x; the strip's size"""
    f = font(CAP_F, CS); sp = f.getlength(" "); ws = [w for _, w in group]; maxw = W * F["cap_w"] - 60
    lines = [ws] if f.getlength(" ".join(ws)) <= maxw else None
    if lines is None:
        best = None
        for i in range(1, len(ws)):
            m = max(f.getlength(" ".join(ws[:i])), f.getlength(" ".join(ws[i:])))
            if m <= maxw and (best is None or m < best[0]): best = (m, [ws[:i], ws[i:]])
        lines = best[1]
    out = []; k = 0; lw = []
    for li, ln in enumerate(lines):
        x = 0.0; widths = []
        for w in ln: out.append((group[k][0], li, x, w)); x += f.getlength(w) + sp; k += 1
        lw.append(x - sp)
    return out, lw
GROUPS = []
gs = S.caption_groups()
for i, g in enumerate(gs):
    lay, lw = layout(g); t_on = g[0][0] - .22; last = g[-1][0]
    nxt = gs[i + 1][0][0] - .3 if i + 1 < len(gs) else 99
    t_off = min(nxt, last + 1.1)
    if last < S.DROP < t_off + 1.0: t_off = S.DROP                                 # the strip goes with the cut to the drop
    if i == len(gs) - 1: t_off = S.HIT
    GROUPS.append(dict(lay=lay, lw=lw, on=t_on, off=t_off))
LH = CS * 1.36
def draw_caption(fr, t):
    for g in GROUPS:
        if not (g["on"] <= t < g["off"]): continue
        n = len(g["lw"]); bw = max(g["lw"]) + 56; bh = n * LH + 26; x0 = W / 2 - bw / 2; y1 = H * F["cap_y"]; y0 = y1 - bh
        a_in = eout((t - g["on"]) / .3); a_out = 1 - ramp(t, g["off"] - .18, g["off"]) if g["off"] not in (S.DROP, S.HIT) else 1.0; a = a_in * a_out
        if a <= .01: continue
        # soft shadow, the paper, a gold edge (the episode's catalogue label)
        sh = np.zeros((int(bh + 60), int(bw + 60)), np.float32); cv2.rectangle(sh, (30, 34), (int(30 + bw * a_in), int(bh + 34)), .30, -1); sh = cv2.GaussianBlur(sh, (0, 0), 9) * a_out
        lt._blend_mul(fr, sh, int(x0 - 30), int(y0 - 30))
        lt.rect(fr, x0, y0, x0 + bw * a_in, y1, (250, 247, 240), .94 * a_out); lt.rect(fr, x0, y0, x0 + 4, y1, GOLD, a_out)
        for wt, li, x, w in g["lay"]:
            aw = ramp(t, wt - .06, wt + .10) * a_out
            if aw <= .01: continue
            lx = W / 2 - g["lw"][li] / 2 + x; ly = y0 + 13 + li * LH + (LH - CS * 1.32) / 2
            lt.put_text(fr, w, CAP_F, CS, lx, ly + (1 - aw) * 4, INK, aw)

# ---------------------------------------------------------------------------------------------------------------- the end card
EK = {"16x9": 1.2, "9x16": 1.2, "1x1": .98}[A.fmt]
_E = {}
def end_assets():
    if _E: return _E
    im = cv2.imread(f"{KIT}/video/background_plum_1920x1080.jpg").astype(np.float32) / 255; h0, w0 = im.shape[:2]; s = max(W / w0, H / h0) * 1.04
    im = cv2.resize(im, (int(w0 * s + .5), int(h0 * s + .5)), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA); y = (im.shape[0] - H) // 2; x = (im.shape[1] - W) // 2; _E["bg"] = im[y:y + H, x:x + W].copy()
    lk = np.asarray(Image.open(f"{KIT}/logos-png/ICONIC_logo_tagline_presented-by_for-dark-bg.png").convert("RGBA")).astype(np.float32) / 255
    lw = int(round({"16x9": 620, "9x16": 720, "1x1": 540}[A.fmt])); lk = cv2.resize(lk, (lw, int(round(lk.shape[0] * lw / lk.shape[1]))), interpolation=cv2.INTER_AREA)
    _E["logo"] = (lk[..., [2, 1, 0]], lk[..., 3])
    tsize = int(round(64 * EK)); lines = R.balance(S.CARD["title"].split(), "PlayfairDisplay_500Medium_Italic", tsize, W * .84)
    while max(font("PlayfairDisplay_500Medium_Italic", tsize).getlength(l) for l in lines) > W * .86: tsize -= 2
    ks = int(round(30 * EK))
    while R.txt_rgba(S.CARD["kicker"], "Montserrat_600SemiBold", ks, GOLD, .42)[3] > W * .86: ks -= 1      # the tracked kicker fits a narrow frame
    _E["title"] = (lines, tsize); _E["ks"] = ks; return _E
def render_E(sh, t):
    E = end_assets(); u = t - sh["t0"]; d = sh["t1"] - sh["t0"]
    f = R.push(E["bg"], 1.0 + .02 * u / d)
    lines, ts = E["title"]; ks = E["ks"]; lh = ts * 1.22; lgc, lga = E["logo"]; lgh, lgw = lga.shape
    blockH = ks + 26 * EK + len(lines) * lh + 46 * EK + 6 + 50 * EK + lgh; top = H / 2 - blockH / 2
    yk = top + ks; yt0 = yk + 26 * EK + ts * .98; yr = yk + 26 * EK + len(lines) * lh + 30 * EK; yl = yr + 50 * EK
    ak = ramp(u, .08, .6); R.draw_txt(f, S.CARD["kicker"], "Montserrat_600SemiBold", ks, W / 2, yk, GOLD, ak, .42, dy=(1 - ak) * 12)
    for i, ln in enumerate(lines):
        p = eout((u - .12 - .14 * i) / .8); yb = yt0 + i * lh
        if p > 0: R.draw_txt(f, ln, "PlayfairDisplay_500Medium_Italic", ts, W / 2, yb, CREAM, min(1, p * 1.4), dy=(1 - p) * ts * .6, clip=(yb - ts * 1.05, yb + ts * .32, ts * .26))
    rw = 200 * EK; R.stitch_rule(f, W / 2 - rw, W / 2 + rw, yr, (u - .06) / .9, ramp(u, 1.0, 1.35))
    al = ramp(u, .45, 1.15); x0 = int(round(W / 2 - lgw / 2)); y0 = int(round(yl + (1 - al) * 14))
    if al > 0: lt._blend_rgba(f, lgc, lga * al, x0, y0)
    if 1.1 < u < 2.6:
        lum = cv2.cvtColor(R.to8(f), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; R.sweep(f, t, sh["t0"] + 1.1, sh["t0"] + 2.6, mask=np.clip((lum - .5) / .2, 0, 1), k=.45)
    return f
R.EXTRA["E"] = render_E

# ---------------------------------------------------------------------------------------------------------------- the engine
eng = R.Engine(); eng.table = R.Table()
for s in S.SHOTS:
    for name, cx, cy, rx, ry, t_on in s.get("rings", []): eng.table.by[name].ring(cx, cy, rx, ry, t_on)
MB = json.load(open(TLP))["mblur"]
def frame(t, n):
    if any(a <= t <= b for a, b in MB):                                       # a 180-degree shutter: five sub-frames
        acc = None
        for k in range(5):
            g = eng.frame(t + (k - 2) / 5 * .5 / FPS, n).astype(np.float32); acc = g if acc is None else acc + g
        fr = acc / 5
    else: fr = eng.frame(t, n).astype(np.float32)
    fr /= 255
    if not os.environ.get("E5_NOCAP"): draw_caption(fr, t)                      # E5_NOCAP=1: QA of what lies under the strip
    if t > S.DUR - .5: fr *= 1 - ramp(t, S.DUR - .5, S.DUR) * 0                     # (the engine already fades the last half second)
    return np.clip(fr * 255 + .5, 0, 255).astype(np.uint8)

def main():
    if A.stills:
        os.makedirs(A.outdir, exist_ok=True)
        for ts in A.stills.split(","):
            t = float(ts); t1 = time.time(); fr = frame(t, int(round(t * FPS))); cv2.imwrite(f"{A.outdir}/{A.fmt}_{t:05.2f}.png", fr); print(f"{t:6.2f}  {time.time() - t1:.2f} s", flush=True)
        return
    N = int(round(S.DUR * FPS)); i, n = map(int, A.seg.split("/")); n0, n1 = N * i // n, N * (i + 1) // n
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", A.crf,
                            "-pix_fmt", "yuv420p", "-g", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", A.out], stdin=subprocess.PIPE)
    t0 = time.time()
    for k in range(n0, n1):
        enc.stdin.write(frame(k / FPS, k).tobytes())
        if (k - n0) % 90 == 0: print(f"{A.fmt} seg {i}/{n}: {k - n0}/{n1 - n0}  {(k - n0 + 1) / (time.time() - t0):.2f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__": main()
