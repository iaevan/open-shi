import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, random, staticFile } from "remotion";
import { C, Kicker, Rise, Rule, SANS, SERIF, Stage, prog, useClock } from "../lib";

/** per-frame analysis of the REAL audio (tools/viz.py): 30 fps log-spaced spectrum bands, 60 Hz peak envelope, rms, onset times */
export type Viz = { fps: number; n: number; bands: number; spec: number[][]; env: number[]; rms: number[]; onsets: number[] };
const useViz = (file: string): Viz | null => {
  const [d, setD] = useState<Viz | null>(null); const [h] = useState(() => delayRender("viz " + file));
  useEffect(() => { fetch(staticFile(file)).then((r) => r.json()).then((j) => { setD(j); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); }); }, [file, h]);
  return d;
};

export type WaveProps = { vizFile: string; variant?: "portrait" | "title"; portrait?: string; who?: string; source?: string; words?: [number, string][]; title?: string; sub?: string; kicker?: string };

export const Waveform: React.FC<WaveProps> = ({ vizFile, variant = "portrait", portrait, who = "B. SMITH", source = "", words = [], title, sub, kicker }) => {
  const { t, frame, dur } = useClock(); const viz = useViz(vizFile);
  const f = Math.min(viz ? viz.n - 1 : 0, frame); const spec = viz ? viz.spec[f] : []; const rms = viz ? viz.rms[f] / 255 : 0; const B = viz ? viz.bands : 64;
  const env = (i: number) => (viz && i >= 0 && i < viz.env.length ? viz.env[i] / 255 : 0);
  const e0 = Math.floor(t * 60); const intro = prog(t, 0.1, 1.0);
  const sp = (b: number) => Math.pow((spec[Math.max(0, Math.min(B - 1, b))] ?? 0) / 255, 0.85);
  const parts = useMemo(() => Array.from({ length: 44 }, (_, i) => ({ a: random(`wa${i}`) * 6.283, p: random(`wp${i}`), s: 0.1 + random(`ws${i}`) * 0.22, r: 1.4 + random(`wr${i}`) * 2.4 })), []);
  const cx = 520, cy = 500, R = 190, r0 = R + 28, N = 96;

  // ---- caption phrases (kinetic words, timed from the transcript)
  const groups = useMemo(() => { const g: [number, string][][] = []; let cur: [number, string][] = []; words.forEach((w) => { cur.push(w); if (/[.?!,;:]$/.test(w[1]) && cur.length >= 3 || cur.length >= 7) { g.push(cur); cur = []; } }); if (cur.length) g.push(cur); return g; }, [words]);
  const gIdx = groups.reduce((a, g, i) => (t >= g[0][0] - 0.3 ? i : a), -1);

  return (
    <Stage hue="ink">
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 52% 60% at 27% 50%, rgba(255,190,110,.14) 0%, rgba(0,0,0,0) 70%)" }} />
      {variant === "portrait" ? (
        <>
          {/* pulse rings on the real onsets */}
          <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: intro }}>
            {(viz?.onsets ?? []).filter((o) => t - o >= 0 && t - o < 1.3).map((o, i) => { const a = t - o; return <circle key={i} cx={cx} cy={cy} r={r0 + 8 + a * 330} fill="none" stroke={C.gold} strokeWidth={2.2} opacity={0.55 * (1 - a / 1.3)} />; })}
          </svg>
          {/* glow that breathes with the level */}
          <div data-bg style={{ position: "absolute", left: cx - 330, top: cy - 330, width: 660, height: 660, borderRadius: 660, background: `radial-gradient(circle, rgba(255,198,118,${0.16 + 0.5 * rms}) 0%, rgba(255,198,118,0) 66%)`, scale: String(0.9 + 0.3 * rms) }} />
          {/* the radial spectrum: one bar per frequency band, mirrored left/right, bass at the bottom */}
          <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: intro, filter: "drop-shadow(0 0 9px rgba(255,200,120,.55))" }}>
            <defs><linearGradient id="bar" x1="0" y1="1" x2="0" y2="0"><stop offset="0%" stopColor={C.gold} /><stop offset="100%" stopColor="#fff1d2" /></linearGradient></defs>
            {Array.from({ length: N }, (_, i) => {
              const u = i / N, m = u < 0.5 ? u * 2 : (1 - u) * 2, a = Math.PI / 2 + u * Math.PI * 2; const v = sp(Math.floor(m * (B - 1))); const L = 7 + 156 * v;
              return <line key={i} x1={cx + Math.cos(a) * r0} y1={cy + Math.sin(a) * r0} x2={cx + Math.cos(a) * (r0 + L)} y2={cy + Math.sin(a) * (r0 + L)} stroke={v > 0.55 ? "#fff1d2" : C.gold} strokeWidth={6} strokeLinecap="round" opacity={0.55 + 0.45 * v} />;
            })}
            {parts.map((p, i) => { const q = (t * p.s + p.p) % 1; const a = p.a, r = r0 + 30 + q * 280; return <circle key={i} cx={cx + Math.cos(a) * r} cy={cy + Math.sin(a) * r} r={p.r} fill="#fff4dc" opacity={(1 - q) * Math.min(1, rms * 2.2) * 0.9} />; })}
          </svg>
          <div data-g="photo" style={{ position: "absolute", left: cx - R, top: cy - R, width: R * 2, height: R * 2, borderRadius: R * 2, overflow: "hidden", border: `4px solid ${C.gold}`, boxShadow: "0 0 60px rgba(0,0,0,.6)", scale: String(0.985 + 0.03 * rms), opacity: intro }}>
            {portrait ? <Img src={staticFile(portrait)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 22%" }} /> : null}
          </div>
          {/* who / source + kinetic words */}
          <div style={{ position: "absolute", left: 1010, top: 150, width: 790 }}>
            <Kicker at={0.3}>{who}</Kicker><Rule at={0.45} w={300} style={{ marginTop: 14 }} />
            {source ? <Rise at={0.6} style={{ fontFamily: SANS, fontWeight: 500, fontSize: 25, letterSpacing: 3, color: "rgba(250,238,214,.78)", marginTop: 16, textTransform: "uppercase" }}>{source}</Rise> : null}
          </div>
          <div style={{ position: "absolute", left: 1010, top: 330, width: 790, height: 400 }}>
            {groups.map((g, gi) => {
              const t0 = g[0][0] - 0.3, t1 = (groups[gi + 1]?.[0][0] ?? 1e9) - 0.05; if (t < t0 || t > t1 + 0.4) return null; const vis = prog(t, t0, t0 + 0.3) * (1 - prog(t, t1, t1 + 0.35));
              return (
                <div key={gi} style={{ position: "absolute", left: 0, top: 0, width: 790, opacity: vis, fontFamily: SERIF, fontStyle: "italic", fontWeight: 500, fontSize: 62, lineHeight: 1.26, color: C.cream, textWrap: "balance" } as React.CSSProperties}>
                  {g.map(([wt, w], wi) => { const a = prog(t, wt - 0.04, wt + 0.22); const nxt = g[wi + 1]?.[0] ?? 1e9; const on = t >= wt && t < nxt; return <span key={wi} style={{ display: "inline-block", marginRight: "0.3em", opacity: 0.14 + 0.86 * a, translate: `0 ${(1 - a) * 12}px`, color: on ? C.ember : C.cream, textShadow: on ? "0 0 22px rgba(255,210,122,.6)" : "none" }}>{w}</span>; })}
                </div>
              );
            })}
          </div>
        </>
      ) : (
        <>
          <div style={{ position: "absolute", left: 140, top: 190 }}>
            <Kicker at={0.3}>{kicker ?? "EPISODE FOUR"}</Kicker><Rule at={0.45} w={300} style={{ marginTop: 14 }} />
            <Rise at={0.6} style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 168, color: C.cream, lineHeight: 1.05, marginTop: 20 }}>{title}</Rise>
            {sub ? <Rise at={1.3} style={{ fontFamily: SERIF, fontStyle: "italic", fontWeight: 500, fontSize: 70, color: C.gold, marginTop: 6 }}>{sub}</Rise> : null}
          </div>
          <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: intro, filter: "drop-shadow(0 0 9px rgba(255,200,120,.5))" }}>
            {Array.from({ length: 112 }, (_, i) => {
              const u = i / 111; const m = Math.abs(u - 0.5) * 2; const v = sp(Math.floor(m * (B - 1))); const x = 140 + u * 1640; const L = 6 + 250 * v;
              return <g key={i}><line x1={x} y1={900} x2={x} y2={900 - L} stroke={v > 0.55 ? "#fff1d2" : C.gold} strokeWidth={7} strokeLinecap="round" opacity={0.5 + 0.5 * v} /><line x1={x} y1={912} x2={x} y2={912 + L * 0.28} stroke={C.gold} strokeWidth={7} strokeLinecap="round" opacity={0.2 * (0.4 + v)} /></g>;
            })}
          </svg>
        </>
      )}
      {/* the real waveform of what is being said, scrolling under a fixed playhead (played = gold, still to come = cream) */}
      <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: intro, filter: "drop-shadow(0 0 7px rgba(255,200,120,.4))", WebkitMaskImage: "linear-gradient(90deg, transparent 0%, #000 12%, #000 88%, transparent 100%)", display: variant === "portrait" ? "block" : "none" }}>
        {Array.from({ length: 205 }, (_, k) => {
          const j = k - 102; const e = Math.pow(env(e0 + j), 0.9); const h = 3 + 56 * e * (j === 0 ? 1 + 0.5 * rms : 1); const x = 960 + j * 8;
          return <line key={k} x1={x} y1={880 - h} x2={x} y2={880 + h} stroke={j <= 0 ? C.gold : "rgba(250,238,214,.42)"} strokeWidth={5} strokeLinecap="round" opacity={j <= 0 ? 0.95 : 0.9} />;
        })}
        <line x1={960} y1={800} x2={960} y2={960} stroke={C.ember} strokeWidth={2} opacity={0.9} /><circle cx={960} cy={800} r={5} fill={C.ember} /><circle cx={960} cy={960} r={5} fill={C.ember} />
      </svg>
    </Stage>
  );
};
