import React, { useMemo } from "react";
import { AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";

// ---------------------------------------------------------------------------------------------------- brand + fonts
export const C = { plum: "#4A2048", mauve: "#9C3D70", cream: "#FAEED6", gold: "#D6B060", ink: "#140A16", deep: "#1B0C1C" };
export const SERIF = '"Playfair Display", serif';
export const SANS = "Montserrat, sans-serif";

const fonts: [string, string, string, string?][] = [
  ["Playfair Display", "PlayfairDisplay_400Regular.ttf", "400"],
  ["Playfair Display", "PlayfairDisplay_700Bold.ttf", "700"],
  ["Playfair Display", "PlayfairDisplay_500Medium_Italic.ttf", "500", "italic"],
  ["Playfair Display", "PlayfairDisplay_700Bold_Italic.ttf", "700", "italic"],
  ["Montserrat", "Montserrat_300Light.ttf", "300"],
  ["Montserrat", "Montserrat_500Medium.ttf", "500"],
  ["Montserrat", "Montserrat_600SemiBold.ttf", "600"],
  ["Montserrat", "Montserrat_700Bold.ttf", "700"],
];
fonts.forEach(([family, file, weight, style]) => { loadFont({ family, url: staticFile(`fonts/${file}`), weight, style: (style as "italic" | undefined) ?? "normal" }).catch(() => undefined); });

// ---------------------------------------------------------------------------------------------------- timing
/** Narration cues: seconds from the start of the scene at which a phrase is spoken (set by tools/plan3.py from the ASR word times). */
export type Cues = Record<string, number>;
export type SceneProps = { cues?: Cues };
export const useClock = () => {
  const frame = useCurrentFrame(); const { fps, durationInFrames } = useVideoConfig();
  return { frame, fps, t: frame / fps, dur: durationInFrames / fps };
};
export const eo = Easing.bezier(0.16, 1, 0.3, 1);
export const eio = Easing.bezier(0.65, 0, 0.35, 1);
export const prog = (t: number, a: number, b: number, easing: (x: number) => number = eo) =>
  interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });
/** cue lookup with a fallback so every composition also previews in the Studio without props */
export const cue = (cues: Cues | undefined, name: string, fallback: number) => (cues && cues[name] !== undefined ? cues[name] : fallback);

// ---------------------------------------------------------------------------------------------------- backdrop
export const Backdrop: React.FC<{ hue?: "plum" | "ink" | "mauve" }> = ({ hue = "plum" }) => {
  const { t } = useClock();
  const dots = useMemo(() => Array.from({ length: 46 }, (_, i) => ({ x: random(`x${i}`) * 1920, y: random(`y${i}`) * 1080, s: 0.6 + random(`s${i}`) * 2.2, v: 5 + random(`v${i}`) * 16, p: random(`p${i}`) * 6.28 })), []);
  const g = hue === "ink" ? ["#2b1230", "#170a19", "#0b050c"] : hue === "mauve" ? ["#6a2a62", "#401c40", "#170a19"] : ["#552756", "#331735", "#150a17"];
  const cx = 34 + Math.sin(t * 0.25) * 6, cy = 26 + Math.cos(t * 0.2) * 5;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 75% at ${cx}% ${cy}%, ${g[0]} 0%, ${g[1]} 48%, ${g[2]} 100%)` }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {dots.map((d, i) => (
          <circle key={i} cx={(d.x + Math.sin(t * 0.3 + d.p) * 18) % 1920} cy={(((d.y - t * d.v) % 1080) + 1080) % 1080} r={d.s} fill={C.gold} opacity={0.12 + 0.2 * (0.5 + 0.5 * Math.sin(t * 1.3 + d.p))} />
        ))}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(8,3,9,.55) 100%)" }} />
    </AbsoluteFill>
  );
};

export const BrandMark: React.FC = () => {
  const { t } = useClock();
  return <Img src={staticFile("brand/ICONIC_logo_horizontal_for-dark-bg.png")} style={{ position: "absolute", right: 54, bottom: 46, width: 250, opacity: 0.78 * prog(t, 0.5, 1.2) }} />;
};

/** common frame for every scene: backdrop + brand mark + a fade-out in the last 0.3 s */
export const Stage: React.FC<{ hue?: "plum" | "ink" | "mauve"; children: React.ReactNode; mark?: boolean }> = ({ hue, children, mark = true }) => (
  <AbsoluteFill style={{ fontFamily: SANS, color: C.cream }}>
    <Backdrop hue={hue} />
    {children}
    {mark ? <BrandMark /> : null}
  </AbsoluteFill>
);

// ---------------------------------------------------------------------------------------------------- type + shapes
export const Kicker: React.FC<{ at?: number; children: React.ReactNode; style?: React.CSSProperties; align?: "left" | "center" }> = ({ at = 0, children, style, align = "left" }) => {
  const { t } = useClock();
  const a = prog(t, at, at + 0.6);
  return <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: 9, textTransform: "uppercase", color: C.gold, opacity: a, translate: `0 ${(1 - a) * 14}px`, textAlign: align, ...style }}>{children}</div>;
};

export const Rule: React.FC<{ at?: number; w?: number; style?: React.CSSProperties; dur?: number }> = ({ at = 0, w = 360, style, dur = 0.9 }) => {
  const { t } = useClock();
  return <div style={{ height: 2, width: w * prog(t, at, at + dur), background: C.gold, ...style }} />;
};

/** a line of text that rises out of a mask */
export const Mask: React.FC<{ at: number; children: React.ReactNode; size?: number; weight?: number; italic?: boolean; color?: string; align?: "left" | "center"; style?: React.CSSProperties; dur?: number; font?: string }> = ({ at, children, size = 96, weight = 700, italic, color = C.cream, align = "left", style, dur = 0.9, font = SERIF }) => {
  const { t } = useClock();
  const p = prog(t, at, at + dur);
  return (
    <div style={{ overflow: "hidden", paddingBottom: size * 0.16, marginBottom: -size * 0.12, textAlign: align, ...style }}>
      <div style={{ fontFamily: font, fontWeight: weight, fontStyle: italic ? "italic" : "normal", fontSize: size, lineHeight: 1.08, color, translate: `0 ${(1 - p) * 112}%`, opacity: Math.min(1, p * 3) }}>{children}</div>
    </div>
  );
};

/** fade + rise */
export const Rise: React.FC<{ at: number; children: React.ReactNode; dy?: number; dur?: number; style?: React.CSSProperties; out?: number }> = ({ at, children, dy = 28, dur = 0.8, style, out }) => {
  const { t } = useClock();
  const a = prog(t, at, at + dur) * (out === undefined ? 1 : 1 - prog(t, out, out + 0.5, eio));
  return <div style={{ opacity: a, translate: `0 ${(1 - prog(t, at, at + dur)) * dy}px`, ...style }}>{children}</div>;
};

/** a gold ring/disc with a letter or short label (monogram) */
export const Monogram: React.FC<{ label: string; size?: number; at: number; fill?: boolean }> = ({ label, size = 120, at, fill }) => {
  const { t } = useClock(); const p = prog(t, at, at + 0.7, Easing.out(Easing.back(1.6)));
  return (
    <div style={{ width: size, height: size, borderRadius: size, border: `3px solid ${C.gold}`, background: fill ? C.gold : "rgba(214,176,96,.10)", color: fill ? C.plum : C.gold, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SERIF, fontWeight: 700, fontSize: size * 0.46, scale: String(p), opacity: Math.min(1, p * 2) }}>{label}</div>
  );
};

/** soft glow behind a focal element */
export const Glow: React.FC<{ x: number; y: number; r: number; at?: number; color?: string }> = ({ x, y, r, at = 0, color = C.gold }) => {
  const { t } = useClock();
  return <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: r * 2, background: `radial-gradient(circle, ${color}55 0%, ${color}00 70%)`, opacity: prog(t, at, at + 1) * (0.8 + 0.2 * Math.sin(t * 2)) }} />;
};

/** audio-style equalizer bars (decorative; driven by a deterministic function of time) */
export const Equalizer: React.FC<{ x: number; y: number; w: number; h: number; bars?: number; at?: number; color?: string }> = ({ x, y, w, h, bars = 36, at = 0, color = C.gold }) => {
  const { t } = useClock(); const a = prog(t, at, at + 0.8); const bw = w / bars;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: bars }, (_, i) => {
        const v = 0.22 + 0.78 * Math.abs(Math.sin(t * (1.6 + (i % 5) * 0.37) + i * 0.7) * Math.cos(t * 0.9 + i * 0.21));
        const bh = h * v * a;
        return <rect key={i} x={x + i * bw + bw * 0.18} y={y - bh} width={bw * 0.64} height={bh} rx={bw * 0.2} fill={color} opacity={0.35 + 0.5 * v} />;
      })}
    </svg>
  );
};

export const Fit: React.FC<{ children: React.ReactNode }> = ({ children }) => <AbsoluteFill>{children}</AbsoluteFill>;
