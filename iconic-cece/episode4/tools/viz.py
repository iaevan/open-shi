"""Per-frame analysis of REAL audio for the Remotion waveform scenes (episode4/mograph/src/scenes/wave.tsx).  Nothing is synthesised: every number comes from the samples.
  python3 viz.py <audio> <out.json> [--ss S] [--dur D] [--af FFMPEG_FILTER]
out.json: {fps:30, n:frames, bands:64, spec:[n x 64 ints 0-255], env:[60 per second, ints], rms:[n ints], onsets:[seconds]}
spec = Hann-windowed 2048-point FFT at every video frame, 64 log-spaced bands 70 Hz - 9 kHz, in dB above a floor, attack/release smoothed; env = peak |x| of every 1/60 s;
rms = 50 ms level; onsets = peaks of low/mid spectral flux (what the pulse rings fire on)."""
import json, subprocess, sys
import numpy as np
SR = 48000; FPS = 30; B = 64
def main():
    a = sys.argv; src, out = a[1], a[2]; ss = float(a[a.index("--ss") + 1]) if "--ss" in a else None; du = float(a[a.index("--dur") + 1]) if "--dur" in a else None
    af = a[a.index("--af") + 1] if "--af" in a else "highpass=f=70"; lead = float(a[a.index("--lead") + 1]) if "--lead" in a else 0.0; total = float(a[a.index("--total") + 1]) if "--total" in a else None
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(du)] if du else []) + ["-i", src, "-vn", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64); x = np.concatenate([np.zeros(int(lead * SR)), x]); x = np.pad(x, (0, max(0, int((total or 0) * SR) - len(x)))); n = int(len(x) / SR * FPS)
    # --- spectrum per frame
    W = 2048; win = np.hanning(W); xp = np.pad(x, (W, W)); freqs = np.fft.rfftfreq(W, 1 / SR); edges = np.geomspace(70, 9000, B + 1); idx = [(np.searchsorted(freqs, edges[i]), max(np.searchsorted(freqs, edges[i + 1]), np.searchsorted(freqs, edges[i]) + 1)) for i in range(B)]
    S = np.zeros((n, B))
    for f in range(n):
        c = int(f / FPS * SR) + W; seg = xp[c - W // 2:c + W // 2] * win; m = np.abs(np.fft.rfft(seg)) / W
        S[f] = [np.sqrt(np.mean(m[lo:hi] ** 2)) for lo, hi in idx]
    D = 20 * np.log10(S + 1e-9); ref = np.percentile(D, 99.2); V = np.clip((D - (ref - 58)) / 58, 0, 1)                     # 58 dB window below the loud peaks
    tilt = np.linspace(0.0, 0.16, B)[None, :]; V = np.clip(V + tilt * (V > 0.05), 0, 1)                                      # speech has less energy up high: lift it a little so the whole ring moves
    V = (V + np.roll(V, 1, 1) * .5 + np.roll(V, -1, 1) * .5) / 2                                                                # a touch of smoothing across neighbouring bands
    sm = np.zeros_like(V); y = np.zeros(B)
    for f in range(n): up = V[f] > y; y = y + np.where(up, .62, .2) * (V[f] - y); sm[f] = y                                  # fast attack, slower release: reads as "alive", not jittery
    # --- 60 Hz peak envelope
    hop = SR // 60; m = len(x) // hop; env = np.abs(x[:m * hop]).reshape(m, hop).max(1); env = env / max(np.percentile(env, 99.5), 1e-6); env = np.clip(env, 0, 1) ** 0.8
    env = np.convolve(env, [.25, .5, .25], "same")
    # --- rms per frame
    h = SR // FPS; r = np.array([np.sqrt(np.mean(x[max(0, int(f / FPS * SR) - 1200):int(f / FPS * SR) + 1200] ** 2)) for f in range(n)]); r = np.clip(r / max(np.percentile(r, 98), 1e-6), 0, 1)
    ry = np.zeros(n); yv = 0.0
    for f in range(n): yv = yv + (.7 if r[f] > yv else .25) * (r[f] - yv); ry[f] = yv
    # --- onsets: positive flux of the 100 Hz - 3 kHz bands
    flux = np.maximum(0, np.diff(V[:, :48], axis=0, prepend=V[:1, :48])).sum(1); thr = np.percentile(flux, 88); ons = []; last = -9
    for f in range(1, n - 1):
        if flux[f] > thr and flux[f] >= flux[f - 1] and flux[f] >= flux[f + 1] and f / FPS - last > .4 and ry[f] > .25: ons.append(round(f / FPS, 3)); last = f / FPS
    q = lambda arr: [int(round(v * 255)) for v in arr]
    json.dump(dict(fps=FPS, n=n, bands=B, spec=[q(row) for row in sm], env=q(env), rms=q(ry), onsets=ons), open(out, "w"), separators=(",", ":"))
    print(f"{out}: {n} frames, {len(ons)} onsets, rms mean {ry.mean():.2f}")
main()
