import React from "react";
import { AbsoluteFill, Img, interpolate, random, staticFile } from "remotion";
import { Audit, C, Cues, Garland, Kicker, Mask, Rise, Rule, SANS, SERIF, Snow, Stage, cue, eio, eo, fitSize, prog, useClock } from "../lib";

const TXT = { fontFamily: SERIF, fontWeight: 700, color: C.cream, lineHeight: 1.12 } as const;

// ---------------------------------------------------------------------------------------------------- chapter card (holiday)
const Bracket: React.FC<{ x: number; y: number; sx: number; sy: number; at: number }> = ({ x, y, sx, sy, at }) => {
  const { t } = useClock(); const p = prog(t, at, at + 0.9); const L = 120 * p;
  return <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}><path d={`M ${x} ${y + sy * L} L ${x} ${y} L ${x + sx * L} ${y}`} fill="none" stroke={C.gold} strokeWidth={2} opacity={0.55} /></svg>;
};
export const Chapter: React.FC<{ title: string; kicker?: string; bg?: string; dur?: number }> = ({ title, kicker = "B. SMITH", bg = "bg/c1.jpg", dur = 4 }) => {
  const { t } = useClock();
  const size = title.length < 22 ? 124 : title.length < 28 ? 108 : 92; const zoom = 1.08 + 0.06 * (t / dur); const sweep = prog(t, 0.8, 1.9, eio); const out = 1 - prog(t, dur - 0.45, dur, eio);
  return (
    <AbsoluteFill style={{ background: C.deep, fontFamily: SANS, textWrap: "balance" } as React.CSSProperties}>
      <Img src={staticFile(bg)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", scale: String(zoom), filter: "blur(44px) brightness(.5) saturate(1.2)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 60% at 50% 50%, rgba(74,32,72,.38) 0%, rgba(14,6,15,.78) 100%)" }} />
      <Snow n={80} /><Garland at={0.1} />
      <Bracket x={70} y={96} sx={1} sy={1} at={0.1} /><Bracket x={1850} y={96} sx={-1} sy={1} at={0.2} /><Bracket x={70} y={1010} sx={1} sy={-1} at={0.3} /><Bracket x={1850} y={1010} sx={-1} sy={-1} at={0.4} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: out }}>
        <div style={{ width: 1620, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
          <Kicker at={0.25} align="center">{kicker}</Kicker><Rule at={0.4} w={380} dur={1.0} /><div style={{ height: 14 }} />
          <Mask at={0.55} size={size} align="center" dur={1.0} fit={1560}>{title}</Mask>
        </div>
        <div style={{ position: "absolute", inset: 0, background: `linear-gradient(100deg, rgba(0,0,0,0) ${sweep * 140 - 40}%, rgba(255,236,190,.16) ${sweep * 140 - 25}%, rgba(0,0,0,0) ${sweep * 140 - 10}%)`, mixBlendMode: "screen" }} />
        <div style={{ position: "absolute", bottom: 64, left: 0, right: 0, textAlign: "center", fontFamily: SANS, fontWeight: 500, fontSize: 22, letterSpacing: 12, color: "rgba(250,238,214,.62)", opacity: prog(t, 1.0, 1.8) }}>ICONIC: HER STORY</div>
      </AbsoluteFill>
      <Audit />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------------------------------- ornaments
/** a six-arm snow crystal drawn on (stroke-dash) */
export const Crystal: React.FC<{ cx: number; cy: number; r: number; at?: number; op?: number; spin?: number }> = ({ cx, cy, r, at = 0, op = 0.4, spin = 5 }) => {
  const { t } = useClock(); const p = prog(t, at, at + 1.6, eio);
  return (
    <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: op }}>
      <g transform={`translate(${cx} ${cy}) rotate(${t * spin})`} fill="none" stroke={C.gold} strokeWidth={2.2} strokeLinecap="round">
        {Array.from({ length: 6 }, (_, i) => (
          <g key={i} transform={`rotate(${i * 60})`}>
            <path d={`M 0 0 L 0 ${-r}`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
            {[0.36, 0.58, 0.8].map((u, k) => <path key={k} d={`M 0 ${-r * u} L ${r * 0.2 * (1.2 - u)} ${-r * (u + 0.13)} M 0 ${-r * u} L ${-r * 0.2 * (1.2 - u)} ${-r * (u + 0.13)}`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(t, at + 0.5 + k * 0.25, at + 1.6 + k * 0.25)} />)}
          </g>
        ))}
      </g>
    </svg>
  );
};
/** a hanging bauble on a thin line */
const Bauble: React.FC<{ x: number; len: number; r: number; color: string; at: number; lit: number }> = ({ x, len, r, color, at, lit }) => {
  const { t } = useClock(); const p = prog(t, at, at + 1.0, eo); const sw = Math.sin(t * 1.1 + x) * 1.6 * p; const y = len * p;
  return (
    <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <g transform={`rotate(${sw} ${x} 0)`}>
        <line x1={x} y1={0} x2={x} y2={y} stroke="rgba(214,176,96,.55)" strokeWidth={1.6} />
        <circle cx={x} cy={y + r + 8} r={r * (1.7 + 0.5 * lit)} fill={color} opacity={0.08 + 0.2 * lit} />
        <rect x={x - 11} y={y} width={22} height={14} rx={3} fill={C.gold} />
        <circle cx={x} cy={y + r + 12} r={r} fill={color} opacity={0.55 + 0.45 * lit} />
        <ellipse cx={x - r * 0.35} cy={y + r * 0.72 + 8} rx={r * 0.22} ry={r * 0.36} fill="#fff" opacity={0.28 + 0.2 * lit} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------------- word stack (cue-driven): roles, doorways, the whole woman ...
export type WordsProps = { kicker?: string; heading?: string; items: { text: string; sub?: string }[]; cues?: Cues; hue?: "plum" | "ink" | "mauve"; lead?: string; gold?: string };
export const Words: React.FC<WordsProps> = ({ kicker = "B. SMITH", heading, items, cues, hue = "plum", lead, gold }) => {
  const { t } = useClock(); const n = items.length; const at = items.map((_, i) => cue(cues, `w${i}`, 0.9 + i * 1.3));
  const size = n <= 4 ? 112 : n <= 5 ? 96 : 84; const gap = n <= 4 ? 40 : 30; const fitW = 1000;
  const cur = at.reduce((a, v, i) => (t >= v - 0.05 ? i : a), -1); const fsAll = Math.min(...items.map((it) => fitSize(it.text.toUpperCase(), fitW, size, SERIF, 700)));
  return (
    <Stage hue={hue}>
      <Crystal cx={1500} cy={540} r={330} at={0.4} op={0.34} />
      <div style={{ position: "absolute", left: 140, top: 128 }}><Kicker at={0.2}>{kicker}</Kicker><Rule at={0.35} w={300} style={{ marginTop: 16 }} />{heading ? <Rise at={0.5} style={{ ...TXT, fontSize: 40, fontWeight: 500, fontStyle: "italic", color: C.gold, marginTop: 22 }}>{heading}</Rise> : null}</div>
      <div style={{ position: "absolute", left: 140, top: 300, width: 1180, display: "flex", flexDirection: "column", gap }}>
        {lead ? <Rise at={0.7} style={{ ...TXT, fontSize: 46, fontWeight: 500, color: "rgba(250,238,214,.8)" }}>{lead}</Rise> : null}
        {items.map((it, i) => {
          const a = prog(t, at[i], at[i] + 0.7), dim = i < cur ? 0.46 : 1; const fs = fsAll;
          return (
            <div key={i} style={{ opacity: a * dim, translate: `${(1 - a) * -46}px 0`, display: "flex", alignItems: "baseline", gap: 28 }}>
              <div style={{ width: 22, height: 22, borderRadius: 22, background: i === cur ? C.gold : "rgba(214,176,96,.55)", transform: "translateY(-12px)", boxShadow: i === cur ? "0 0 26px rgba(255,210,122,.8)" : "none", flex: "none" }} />
              <div style={{ whiteSpace: "nowrap" }}>
                <span style={{ ...TXT, fontSize: fs, letterSpacing: 4, color: i === cur ? C.cream : C.cream }}>{it.text.toUpperCase()}</span>
                {it.sub ? <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 28, letterSpacing: 3, color: C.gold, marginTop: 4 }}>{it.sub}</div> : null}
              </div>
            </div>
          );
        })}
      </div>
      {gold ? <Rise at={cue(cues, "gold", at[n - 1] + 1.2)} style={{ position: "absolute", left: 140, bottom: 120, ...TXT, fontSize: 50, fontStyle: "italic", fontWeight: 500, color: C.gold }}>{gold}</Rise> : null}
    </Stage>
  );
};

// ---------------------------------------------------------------------------------------------------- three questions, three baubles
export const Questions: React.FC<{ kicker?: string; qs: string[]; cues?: Cues }> = ({ kicker = "THE ART OF GATHERING", qs, cues }) => {
  const { t } = useClock(); const at = qs.map((_, i) => cue(cues, `q${i}`, 1.2 + i * 2.2)); const colors = [C.ruby, C.gold, C.pine];
  return (
    <Stage hue="mauve">
      <Kicker at={0.3} align="center" style={{ position: "absolute", left: 0, right: 0, top: 120 }}>{kicker}</Kicker>
      {qs.map((q, i) => <Bauble key={i} x={150 + i * 70} len={190 + i * 150} r={26} color={colors[i]} at={0.3 + i * 0.25} lit={prog(t, at[i] - 0.15, at[i] + 0.5)} />)}
      <div style={{ position: "absolute", left: 420, right: 160, top: 250, display: "flex", flexDirection: "column", gap: 74 }}>
        {qs.map((q, i) => {
          const a = prog(t, at[i], at[i] + 0.8); const dim = t > (at[i + 1] ?? 1e9) ? 0.5 : 1;
          return <div key={i} style={{ ...TXT, fontSize: i === 2 ? 64 : 76, fontStyle: "italic", fontWeight: 500, color: i === 1 ? C.gold : C.cream, opacity: a * dim, translate: `0 ${(1 - a) * 34}px` }}>{q}</div>;
        })}
      </div>
    </Stage>
  );
};

// ---------------------------------------------------------------------------------------------------- big year card (cover / collection)
export type YearProps = { kicker: string; big: string; line: string; chips?: string[]; image?: string; imageAlt?: string; cues?: Cues };
export const BigYear: React.FC<YearProps> = ({ kicker, big, line, chips = [], image, cues }) => {
  const { t, dur } = useClock(); const aBig = cue(cues, "big", 0.5), aLine = cue(cues, "line", 1.6); const w = image ? 1000 : 1500;
  return (
    <Stage hue="ink">
      <div style={{ position: "absolute", left: 140, top: 160, width: w }}>
        <Kicker at={0.2}>{kicker}</Kicker><Rule at={0.3} w={300} style={{ marginTop: 16 }} />
        <Mask at={aBig} size={image ? 300 : 340} style={{ marginTop: 18, color: C.gold }} color={C.gold} fit={w}>{big}</Mask>
        <Rise at={aLine} style={{ ...TXT, fontSize: 60, fontWeight: 500, fontStyle: "italic", marginTop: 6, width: w }}>{line}</Rise>
        <div style={{ display: "flex", gap: 22, flexWrap: "wrap", marginTop: 46, width: w }}>
          {chips.map((c, i) => { const a = prog(t, cue(cues, `c${i}`, 3 + i * 1.1), cue(cues, `c${i}`, 3 + i * 1.1) + 0.6); return <div key={i} style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 4, textTransform: "uppercase", color: C.cream, padding: "14px 26px", border: `2px solid ${C.gold}`, borderRadius: 60, opacity: a, translate: `0 ${(1 - a) * 18}px`, background: "rgba(214,176,96,.1)" }}>{c}</div>; })}
        </div>
      </div>
      {image ? (
        <div data-g="photo" style={{ position: "absolute", right: 150, top: 150, width: 560, height: 780, border: `3px solid ${C.cream}`, boxShadow: "0 30px 80px rgba(0,0,0,.6)", overflow: "hidden", opacity: prog(t, 0.4, 1.3), rotate: `${(1 - prog(t, 0.4, 1.3)) * 4 + 1.2}deg`, translate: `${(1 - prog(t, 0.4, 1.3)) * 90}px 0` }}>
          <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%", scale: String(1 + 0.06 * (t / dur)) }} />
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------------------------------------------------------------------------------------------- the three books as title cards (typographic: the covers were not all available)
export const Books: React.FC<{ titles: string[]; cues?: Cues }> = ({ titles, cues }) => {
  const { t } = useClock(); const cols = [C.ruby, C.gold, C.pine];
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 120 }}>B. SMITH · AUTHOR</Kicker><Rule at={0.35} w={300} style={{ position: "absolute", left: 140, top: 172 }} />
      <div style={{ position: "absolute", left: 140, right: 140, top: 260, display: "flex", gap: 56, justifyContent: "center" }}>
        {titles.map((ti, i) => {
          const at = cue(cues, `b${i}`, 1 + i * 1.6); const a = prog(t, at, at + 0.9);
          return (
            <div key={i} style={{ width: 480, height: 640, background: "linear-gradient(160deg,#fbf1dc,#ecdcb9)", border: `3px solid ${cols[i]}`, boxShadow: "0 30px 70px rgba(0,0,0,.55)", position: "relative", opacity: a, translate: `0 ${(1 - a) * 90}px`, rotate: `${(i - 1) * 1.6}deg`, overflow: "hidden" }}>
              <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 30, background: cols[i] }} />
              <div style={{ position: "absolute", left: 66, right: 36, top: 70, bottom: 130, display: "flex", flexDirection: "column", justifyContent: "center", gap: 18 }}>
                <div style={{ width: 70, height: 3, background: cols[i] === C.gold ? "#9b7a2f" : cols[i] }} />
                <div style={{ ...TXT, color: "#3a1a38", fontSize: ti.length > 30 ? 52 : 60, lineHeight: 1.12 }}>{ti}</div>
              </div>
              <div style={{ position: "absolute", left: 66, bottom: 52, fontFamily: SANS, fontWeight: 600, fontSize: 24, letterSpacing: 5, color: "#6b3d68" }}>B. SMITH</div>
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------------------------------------------------------------------------------------------- closing lines
export const Closing: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const lines = [["a welcoming smile", cue(cues, "smile", 2.0)], ["a sense of occasion", cue(cues, "occasion", 4.2)], ["a place in the story of how we live", cue(cues, "place", 6.4)]] as [string, number][];
  return (
    <Stage hue="plum" mark={false}>
      <Crystal cx={960} cy={540} r={470} at={0.2} op={0.16} spin={3} />
      <Rise at={0.3} style={{ position: "absolute", left: 0, right: 0, top: 200, textAlign: "center", ...TXT, fontSize: 56, fontStyle: "italic", fontWeight: 500, color: "rgba(250,238,214,.86)" }}>And when we return to the table, we can remember her there, with</Rise>
      <div style={{ position: "absolute", left: 0, right: 0, top: 380, display: "flex", flexDirection: "column", alignItems: "center", gap: 34 }}>
        {lines.map(([l, a], i) => <Mask key={i} at={a} size={i === 2 ? 84 : 100} align="center" color={C.gold} dur={0.9} fit={1560}>{l}</Mask>)}
      </div>
    </Stage>
  );
};
