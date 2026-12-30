import React from "react";
import { AbsoluteFill } from "remotion";
import { Audit, C, Garland, SANS, Snow, prog, useClock } from "../lib";

const SERIFLESS = "Montserrat, sans-serif";
const Row: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, children, style }) => { const { t } = useClock(); const a = prog(t, at, at + 0.7); return <div style={{ opacity: a, translate: `0 ${(1 - a) * 16}px`, ...style }}>{children}</div>; };

/** the dedicated credit screen, following HOPE's layout: HOPE MEDIA GROUP PRESENTS / ICONIC: HER STORY / PHOTOGRAPHY & ARCHIVAL CREDITS / lines / note / EXECUTIVE PRODUCERS / (c) */
export const CreditsCard: React.FC<{ lines: [string, string][]; note: string; producers: string; copyright: string }> = ({ lines, note, producers, copyright }) => {
  const { t, dur } = useClock(); const out = 1 - prog(t, dur - 0.5, dur);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 80% at 50% 45%, #1d1020 0%, #0d0610 100%)", fontFamily: SERIFLESS, color: C.cream }}>
      <Snow n={44} alpha={0.7} /><Garland at={0.1} />
      <div style={{ position: "absolute", left: 240, right: 240, top: 96, bottom: 70, borderRadius: 34, background: "#111", boxShadow: "0 0 0 1px rgba(214,176,96,.25), 0 40px 120px rgba(0,0,0,.6)", opacity: out * prog(t, 0, 0.7) }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: out }}>
        <div style={{ width: 1360, display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", marginTop: 20 }}>
          <Row at={0.3} style={{ color: C.gold, fontWeight: 600, fontSize: 30, letterSpacing: 5 }}>HOPE MEDIA GROUP PRESENTS</Row>
          <Row at={0.6} style={{ fontWeight: 700, fontSize: 92, marginTop: 16, color: "#fff", letterSpacing: 1 }}>ICONIC: HER STORY</Row>
          <Row at={0.9} style={{ fontWeight: 500, fontSize: 28, letterSpacing: 3, color: "#a9a9a9", marginTop: 14 }}>PHOTOGRAPHY &amp; ARCHIVAL CREDITS</Row>
          <Row at={1.1} style={{ width: 1100, height: 2, background: "#444", margin: "30px 0 34px" }}>{null}</Row>
          {lines.map(([k, v], i) => <Row key={i} at={1.4 + i * 0.35} style={{ fontSize: 33, fontWeight: 500, color: "#f4f4f4", lineHeight: 1.45, marginBottom: 6 }}>{k}: {v}</Row>)}
          <Row at={2.7} style={{ fontSize: 25, color: "#9a9a9a", marginTop: 14, width: 1100, lineHeight: 1.4 }}>{note}</Row>
          <Row at={3.1} style={{ width: 1100, height: 2, background: "#444", margin: "30px 0 30px" }}>{null}</Row>
          <Row at={3.4} style={{ fontSize: 26, letterSpacing: 3, color: "#a9a9a9", fontWeight: 500 }}>EXECUTIVE PRODUCERS</Row>
          <Row at={3.7} style={{ fontSize: 40, fontWeight: 600, color: "#fff", marginTop: 10 }}>{producers}</Row>
          <Row at={4.0} style={{ fontSize: 25, color: C.gold, marginTop: 14 }}>{copyright}</Row>
        </div>
      </AbsoluteFill>
      <Audit />
    </AbsoluteFill>
  );
};

/** the credit roll: one line per photograph / clip actually used, grouped by section; scrolls once through the frame */
export const CreditsRoll: React.FC<{ sections: { title: string; lines: string[] }[]; head?: string }> = ({ sections, head = "PHOTOGRAPHY & ARCHIVAL CREDITS" }) => {
  const { t, dur } = useClock(); const rows = sections.reduce((n, s) => n + s.lines.length + 2, 0); const H = 160 + rows * 56; const y = 1080 - (H + 1080) * Math.min(1, t / dur);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 80% at 50% 45%, #1d1020 0%, #0d0610 100%)", fontFamily: SERIFLESS, color: C.cream }}>
      <Snow n={40} alpha={0.65} /><Garland at={0.1} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: H, translate: `0 ${y}px`, textAlign: "center" }}>
        <div style={{ color: C.gold, fontWeight: 600, fontSize: 30, letterSpacing: 6, paddingTop: 60, paddingBottom: 54 }}>{head}</div>
        {sections.map((s, i) => (
          <div key={i} style={{ marginBottom: 56 }}>
            <div style={{ color: C.gold, fontWeight: 600, fontSize: 25, letterSpacing: 6, marginBottom: 20 }}>{s.title}</div>
            {s.lines.map((l, k) => <div key={k} style={{ fontSize: 33, fontWeight: 500, lineHeight: "56px", color: "#f1ebe0" }}>{l}</div>)}
          </div>
        ))}
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #0d0610 0%, rgba(13,6,16,0) 14%, rgba(13,6,16,0) 86%, #0d0610 100%)" }} />
    </AbsoluteFill>
  );
};
