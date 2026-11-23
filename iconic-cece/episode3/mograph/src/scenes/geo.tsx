import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { evolvePath, getLength } from "@remotion/paths";
import { geoAlbersUsa, geoPath } from "d3-geo";
import { feature } from "topojson-client";
// eslint-disable-next-line @typescript-eslint/no-explicit-any
import us from "us-atlas/states-10m.json";
import { C, Cues, Kicker, Mask, Rise, Rule, SERIF, SANS, Stage, cue, eio, eo, prog, useClock } from "../lib";

// ---------------------------------------------------------------------------------------------------- map base (real US state outlines: us-atlas / Census, public domain)
const proj = geoAlbersUsa().scale(2100).translate([960, 540]);
const gpath = geoPath(proj);
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const STATES = ((feature(us as any, (us as any).objects.states) as any).features as any[]).map((f) => ({ id: String(f.id), d: gpath(f) as string }));
export const xy = (lon: number, lat: number): [number, number] => proj([lon, lat]) as [number, number];

export const CITY = {
  chicago: xy(-87.6298, 41.8781), detroit: xy(-83.0458, 42.3314), la: xy(-118.2437, 34.0522), nyc: xy(-73.9712, 40.7831), dc: xy(-77.0369, 38.9072),
};

type Key = { t: number; at: [number, number]; z: number };
/** camera: keyframes of (map point, zoom); returns the map-group transform and a projector into screen space */
const useCam = (keys: Key[]) => {
  const { t } = useClock();
  const ts = keys.map((k) => k.t);
  const e = (f: (k: Key) => number) => interpolate(t, ts, keys.map(f), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: eio });
  const z = e((k) => k.z), cx = e((k) => k.at[0]), cy = e((k) => k.at[1]);
  const to = (p: [number, number]): [number, number] => [960 + (p[0] - cx) * z, 540 + (p[1] - cy) * z];
  return { z, cx, cy, to, group: `translate(960 540) scale(${z}) translate(${-cx} ${-cy})` };
};

const Base: React.FC<{ cam: ReturnType<typeof useCam>; lit?: { id: string; at: number }[] }> = ({ cam, lit = [] }) => {
  const { t } = useClock();
  return (
    <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <g transform={cam.group}>
        {STATES.map((s) => {
          const l = lit.find((x) => x.id === s.id); const a = l ? prog(t, l.at, l.at + 0.9) : 0;
          return <path key={s.id} d={s.d} fill={l ? `rgba(214,176,96,${0.07 + 0.3 * a})` : "rgba(250,238,214,.055)"} stroke={`rgba(214,176,96,${0.28 + 0.4 * a})`} strokeWidth={1.1} vectorEffect="non-scaling-stroke" strokeLinejoin="round" />;
        })}
      </g>
    </svg>
  );
};

const Pin: React.FC<{ p: [number, number]; at: number; label: string; sub?: string; side?: "r" | "l" | "t" | "b"; big?: boolean }> = ({ p, at, label, sub, side = "r", big }) => {
  const { t } = useClock(); const ext = label.length * (big ? 34 : 26) + 60; const edge = Math.min(side === "l" ? p[0] - ext : p[0] - 40, side === "r" ? 1880 - ext - p[0] : 1880 - p[0], p[1] - 120, 1000 - p[1]); const a = prog(t, at, at + 0.5) * Math.max(0, Math.min(1, edge / 160));      // a pin whose label would leave the frame fades out first const ring = ((t - at) % 1.8) / 1.8;
  const ring = ((t - at) % 1.8) / 1.8;
  if (a <= 0.01) return null;
  const off = side === "r" ? { left: 34, top: -26 } : side === "l" ? { right: 34, top: -26, textAlign: "right" as const } : side === "t" ? { left: -150, top: -112, width: 300, textAlign: "center" as const } : { left: -150, top: 30, width: 300, textAlign: "center" as const };
  return (
    <div style={{ position: "absolute", left: p[0], top: p[1], opacity: a }}>
      <div style={{ position: "absolute", left: -9, top: -9, width: 18, height: 18, borderRadius: 18, background: C.gold, boxShadow: `0 0 24px ${C.gold}` }} />
      {t > at ? <div style={{ position: "absolute", left: -9 - ring * 38, top: -9 - ring * 38, width: 18 + ring * 76, height: 18 + ring * 76, borderRadius: 100, border: `2px solid ${C.gold}`, opacity: 1 - ring }} /> : null}
      <div style={{ position: "absolute", whiteSpace: "nowrap", ...off }}>
        <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: big ? 62 : 46, color: C.cream, lineHeight: 1.05, textShadow: "0 2px 18px rgba(0,0,0,.6)" }}>{label}</div>
        {sub ? <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: 5, color: C.gold, marginTop: 6, textTransform: "uppercase" }}>{sub}</div> : null}
      </div>
    </div>
  );
};

const Route: React.FC<{ a: [number, number]; b: [number, number]; at: number; dur: number; bend?: number }> = ({ a, b, at, dur, bend = 0.22 }) => {
  const { t } = useClock();
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1];
  const d = `M ${a[0]} ${a[1]} Q ${mx - dy * bend} ${my + dx * bend} ${b[0]} ${b[1]}`;
  const len = getLength(d); const p = prog(t, at, at + dur, eio); const ev = evolvePath(p, d);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <path d={d} fill="none" stroke="rgba(214,176,96,.22)" strokeWidth={3} strokeDasharray="2 12" strokeLinecap="round" />
      <path d={d} fill="none" stroke={C.gold} strokeWidth={4} strokeLinecap="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} opacity={p > 0 ? 1 : 0} style={{ filter: `drop-shadow(0 0 8px ${C.gold})` }} />
      <circle r={9} fill={C.cream} cx={0} cy={0} opacity={p > 0 && p < 1 ? 1 : 0} transform={`translate(${getPoint(d, p * len)})`} />
    </svg>
  );
};
// point along a quadratic path (sampled)
const getPoint = (d: string, at: number) => {
  const m = d.match(/M ([\d.-]+) ([\d.-]+) Q ([\d.-]+) ([\d.-]+) ([\d.-]+) ([\d.-]+)/)!; const [x0, y0, cx, cy, x1, y1] = m.slice(1).map(Number);
  const len = getLength(d); const u = Math.min(1, Math.max(0, at / len));
  return `${(1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * cx + u * u * x1} ${(1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * cy + u * u * y1}`;
};

const Chip: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, children, style }) => (
  <Rise at={at} dy={22} style={{ fontFamily: SANS, fontWeight: 600, fontSize: 25, letterSpacing: 4, textTransform: "uppercase", color: C.cream, padding: "14px 26px", border: `1.5px solid rgba(214,176,96,.7)`, background: "rgba(20,10,22,.55)", borderRadius: 40, whiteSpace: "nowrap", ...style }}>{children}</Rise>
);

const Lower: React.FC<{ kicker: string; title: string; at: number; sub?: string }> = ({ kicker, title, at, sub }) => (
  <div style={{ position: "absolute", left: 120, bottom: 118, width: 1120 }}>
    <Kicker at={at}>{kicker}</Kicker><Rule at={at + 0.15} w={320} style={{ margin: "14px 0 10px" }} />
    <Mask at={at + 0.2} size={92} fit={1080}>{title}</Mask>
    {sub ? <Rise at={at + 0.6} style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 38, color: "rgba(250,238,214,.85)", marginTop: 10 }}>{sub}</Rise> : null}
  </div>
);

// ---------------------------------------------------------------------------------------------------- scenes
export const Chicago: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock();
  const cam = useCam([{ t: 0, at: [960, 540], z: 1 }, { t: 2.6, at: CITY.chicago, z: 5.2 }]);
  const p = cam.to(CITY.chicago);
  const c = (n: string, f: number) => cue(cues, n, f);
  return (
    <Stage hue="ink">
      <Base cam={cam} lit={[{ id: "17", at: 1.4 }]} />
      <Pin p={p} at={c("chicago", 3.1) - 0.4} label="Chicago, Illinois" sub="Born June 14, 1931" side="r" big />
      <div style={{ position: "absolute", right: 120, top: 150, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-end" }}>
        <Chip at={c("depression", 6.6)}>The Great Depression</Chip>
        <Chip at={c("segregation", 7.9)}>Racial segregation</Chip>
        <Chip at={c("struggles", 9.8)}>The everyday struggles of Black families</Chip>
      </div>
      <Lower kicker="Her story begins" title="A Chicago childhood" at={0.4} />
    </Stage>
  );
};

export const Detroit: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const c = (n: string, f: number) => cue(cues, n, f);
  const cam = useCam([{ t: 0, at: [CITY.chicago[0] + 90, CITY.chicago[1]], z: 3.2 }, { t: 5, at: [CITY.chicago[0] + 150, CITY.chicago[1] - 10], z: 3.4 }]);
  const a = cam.to(CITY.chicago), b = cam.to(CITY.detroit);
  return (
    <Stage hue="ink">
      <Base cam={cam} lit={[{ id: "17", at: 0 }, { id: "26", at: c("detroit", 3.5) - 0.5 }]} />
      <Route a={a} b={b} at={c("chicago", 1.8) + 0.4} dur={1.6} />
      <Pin p={a} at={0.3} label="Chicago" side="l" />
      <Pin p={b} at={c("detroit", 3.5) - 0.3} label="Detroit" sub="A period in Detroit" side="r" />
      <Lower kicker="Her education" title="Chicago, and a period in Detroit" at={0.3} />
    </Stage>
  );
};

export const LosAngeles: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const c = (n: string, f: number) => cue(cues, n, f);
  const cam = useCam([{ t: 0, at: [CITY.chicago[0] - 40, CITY.chicago[1] + 40], z: 1.5 }, { t: 1.4, at: [(CITY.chicago[0] + CITY.la[0]) / 2, (CITY.chicago[1] + CITY.la[1]) / 2], z: 1.55 }, { t: 5.5, at: CITY.la, z: 3.4 }]);
  const a = cam.to(CITY.chicago), b = cam.to(CITY.la);
  const t0 = c("la", 1.5);
  return (
    <Stage hue="ink">
      <Base cam={cam} lit={[{ id: "06", at: t0 + 0.6 }, { id: "17", at: 0 }]} />
      <Pin p={a} at={0.2} label="Chicago" side="r" />
      <Route a={a} b={b} at={t0 - 0.2} dur={2.4} bend={0.18} />
      <Pin p={b} at={t0 + 1.8} label="Los Angeles" side="r" big />
      <div style={{ position: "absolute", right: 120, bottom: 150, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-end" }}>
        <Chip at={c("classes", 7.9)}>Acting classes</Chip>
        <Chip at={c("theater", 10.3)}>Local theater</Chip>
        <Chip at={c("stage", 15.0)}>Stepping on to a stage</Chip>
      </div>
      <Lower kicker="A new chapter" title="The move to Los Angeles" at={0.3} />
    </Stage>
  );
};

export const Setting227: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const c = (n: string, f: number) => cue(cues, n, f);
  const cam = useCam([{ t: 0, at: [960, 540], z: 1.1 }, { t: 3, at: CITY.dc, z: 4.6 }]);
  const p = cam.to(CITY.dc);
  return (
    <Stage hue="ink">
      <Base cam={cam} lit={[{ id: "11", at: 2.3 }]} />
      <Pin p={p} at={c("building", 1.9) - 0.2} label="Washington, DC" sub="Set in an apartment building" side="r" big />
      <div style={{ position: "absolute", right: 120, top: 150, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-end" }}>
        <Chip at={c("lives", 4.2)}>Neighbors, friends, families</Chip>
        <Chip at={c("humor", 9.9)}>Humor · love · occasional disagreement</Chip>
      </div>
      <div style={{ position: "absolute", left: 120, bottom: 118 }}>
        <Kicker at={0.3}>227 · 1985</Kicker><Rule at={0.45} w={320} style={{ margin: "14px 0 10px" }} />
        <Mask at={0.5} size={84} fit={1300}>A Washington, DC apartment building</Mask>
      </div>
    </Stage>
  );
};
export { Chip, Lower };
