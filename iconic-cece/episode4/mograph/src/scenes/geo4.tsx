import React from "react";
import { interpolate } from "remotion";
import { geoAlbersUsa, geoPath } from "d3-geo";
import { feature } from "topojson-client";
// eslint-disable-next-line @typescript-eslint/no-explicit-any
import us from "us-atlas/states-10m.json";
import { C, Cues, Kicker, Rule, SANS, SERIF, Stage, cue, eio, prog, useClock } from "../lib";

const proj = geoAlbersUsa().scale(2100).translate([960, 540]); const gpath = geoPath(proj);
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const STATES = ((feature(us as any, (us as any).objects.states) as any).features as any[]).map((f) => ({ id: String(f.id), d: gpath(f) as string }));
const xy = (lon: number, lat: number): [number, number] => proj([lon, lat]) as [number, number];

export type Pin = { label: string; sub?: string; lon: number; lat: number; cue: string; dx?: number; dy?: number; side?: "l" | "r" };
export type MapProps = { kicker?: string; lit?: string[]; pins: Pin[]; routes?: { from: number; to: number; cue: string }[]; cam: { t: number; lon: number; lat: number; z: number }[]; cues?: Cues; headline?: string };

export const MapPins: React.FC<MapProps> = ({ kicker = "B. SMITH", lit = [], pins, routes = [], cam, cues, headline }) => {
  const { t } = useClock(); const ts = cam.map((k) => k.t); const e = (f: (k: (typeof cam)[0]) => number) => interpolate(t, ts, cam.map(f), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: eio });
  const z = e((k) => k.z), cxy = cam.map((k) => xy(k.lon, k.lat)); const cx = interpolate(t, ts, cxy.map((p) => p[0]), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: eio }), cy = interpolate(t, ts, cxy.map((p) => p[1]), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: eio });
  const to = (p: [number, number]): [number, number] => [960 + (p[0] - cx) * z, 540 + (p[1] - cy) * z];
  const P = pins.map((p) => ({ ...p, at: cue(cues, p.cue, 1), s: to(xy(p.lon, p.lat)) }));
  return (
    <Stage hue="ink">
      <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(960 540) scale(${z}) translate(${-cx} ${-cy})`}>
          {STATES.map((s) => { const on = lit.includes(s.id); const a = on ? prog(t, 0.3, 1.4) : 0; return <path key={s.id} d={s.d} fill={on ? `rgba(214,176,96,${0.06 + 0.3 * a})` : "rgba(250,238,214,.06)"} stroke={`rgba(214,176,96,${0.3 + 0.4 * a})`} strokeWidth={1.2} vectorEffect="non-scaling-stroke" strokeLinejoin="round" />; })}
        </g>
        {routes.map((r, i) => { const a = P[r.from].s, b = P[r.to].s; const p = prog(t, cue(cues, r.cue, 3), cue(cues, r.cue, 3) + 1.4, eio); const mx = (a[0] + b[0]) / 2 + (b[1] - a[1]) * 0.18, my = (a[1] + b[1]) / 2 - (b[0] - a[0]) * 0.18;
          return <path key={i} d={`M ${a[0]} ${a[1]} Q ${mx} ${my} ${b[0]} ${b[1]}`} fill="none" stroke={C.gold} strokeWidth={3} strokeDasharray="2 12" strokeLinecap="round" pathLength={1} style={{ strokeDasharray: `${p} 1`, strokeDashoffset: 0 }} opacity={0.85} />; })}
      </svg>
      <div style={{ position: "absolute", left: 140, top: 128 }}><Kicker at={0.2}>{kicker}</Kicker><Rule at={0.35} w={300} style={{ marginTop: 16 }} />
        {headline ? <div style={{ fontFamily: SERIF, fontStyle: "italic", fontWeight: 500, fontSize: 42, color: C.gold, marginTop: 20, opacity: prog(t, 0.5, 1.2) }}>{headline}</div> : null}</div>
      {P.map((p, i) => {
        const a = prog(t, p.at, p.at + 0.8); const pulse = (t - p.at) % 2.2; const left = p.side === "l";
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: p.s[0] - 40, top: p.s[1] - 40, width: 80, height: 80, borderRadius: 80, border: `3px solid ${C.gold}`, opacity: a * Math.max(0, 0.55 - pulse * 0.28) * (t > p.at ? 1 : 0), scale: String(0.4 + pulse * 0.6) }} />
            <div style={{ position: "absolute", left: p.s[0] - 13, top: p.s[1] - 13, width: 26, height: 26, borderRadius: 26, background: C.ember, boxShadow: "0 0 30px rgba(255,210,122,.95)", border: `3px solid ${C.cream}`, opacity: a, scale: String(0.4 + 0.6 * a) }} />
            <div style={{ position: "absolute", top: p.s[1] + (p.dy ?? -26), ...(left ? { right: 1920 - p.s[0] + (p.dx ?? 40) } : { left: p.s[0] + (p.dx ?? 40) }), textAlign: left ? "right" : "left", opacity: a, translate: `${(1 - a) * (left ? -24 : 24)}px 0`, whiteSpace: "nowrap" }}>
              <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 52, color: C.cream, lineHeight: 1.05 }}>{p.label}</div>
              {p.sub ? <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 25, letterSpacing: 4, color: C.gold, textTransform: "uppercase", marginTop: 6 }}>{p.sub}</div> : null}
            </div>
          </React.Fragment>
        );
      })}
    </Stage>
  );
};
