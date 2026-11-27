import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Audit, C, Kicker, Mask, Rule, SANS, SERIF, prog, useClock, eo, eio } from "../lib";

export type ChapterProps = { title: string; kicker?: string; bg?: string; dur?: number };

const Bracket: React.FC<{ x: number; y: number; sx: number; sy: number; at: number }> = ({ x, y, sx, sy, at }) => {
  const { t } = useClock(); const p = prog(t, at, at + 0.9); const L = 120 * p;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <path d={`M ${x} ${y + sy * L} L ${x} ${y} L ${x + sx * L} ${y}`} fill="none" stroke={C.gold} strokeWidth={2} opacity={0.55} />
    </svg>
  );
};

export const Chapter: React.FC<ChapterProps> = ({ title, kicker = "MARLA GIBBS", bg = "bg/c1.jpg", dur = 4 }) => {
  const { t } = useClock();
  const parts = title.includes(": ") && title.length > 28 ? [title.split(": ")[0] + ":", title.split(": ")[1]] : [title];
  const size = title.length < 26 ? 116 : 96;
  const zoom = 1.08 + 0.06 * (t / dur);
  const sweep = prog(t, 0.8, 1.9, eio);
  const out = 1 - prog(t, dur - 0.45, dur, eio);
  return (
    <AbsoluteFill style={{ background: C.deep, fontFamily: SANS, textWrap: "balance" } as React.CSSProperties}>
      <Img src={staticFile(bg)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", scale: String(zoom), filter: "blur(44px) brightness(.5) saturate(1.15)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(74,32,72,.35) 0%, rgba(14,6,15,.74) 100%)" }} />
      <Bracket x={70} y={70} sx={1} sy={1} at={0.1} /><Bracket x={1850} y={70} sx={-1} sy={1} at={0.2} /><Bracket x={70} y={1010} sx={1} sy={-1} at={0.3} /><Bracket x={1850} y={1010} sx={-1} sy={-1} at={0.4} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: out }}>
        <div style={{ width: 1600, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
          <Kicker at={0.25} align="center">{kicker}</Kicker>
          <Rule at={0.4} w={380} dur={1.0} />
          <div style={{ height: 14 }} />
          {parts.map((p, i) => <Mask key={i} at={0.55 + i * 0.22} size={size} align="center" dur={1.0}>{p}</Mask>)}
        </div>
        <div style={{ position: "absolute", inset: 0, background: `linear-gradient(100deg, rgba(0,0,0,0) ${sweep * 140 - 40}%, rgba(255,236,190,.16) ${sweep * 140 - 25}%, rgba(0,0,0,0) ${sweep * 140 - 10}%)`, mixBlendMode: "screen" }} />
        <div style={{ position: "absolute", bottom: 64, left: 0, right: 0, textAlign: "center", fontFamily: SANS, fontWeight: 500, fontSize: 22, letterSpacing: 12, color: "rgba(250,238,214,.62)", opacity: prog(t, 1.0, 1.8) }}>ICONIC: HER STORY</div>
      </AbsoluteFill>
      <Audit />
    </AbsoluteFill>
  );
};
