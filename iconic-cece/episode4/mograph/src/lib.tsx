import React, { useMemo } from "react";
import { AbsoluteFill, Easing, Img, continueRender, delayRender, getInputProps, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { measureText } from "@remotion/layout-utils";

// ---------------------------------------------------------------------------------------------------- brand + fonts
export const C = { plum: "#4A2048", mauve: "#9C3D70", cream: "#FAEED6", gold: "#D6B060", ink: "#140A16", deep: "#1B0C1C", ruby: "#C23A4B", pine: "#2F6B52", ember: "#FFD27A" };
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


// ---------------------------------------------------------------------------------------------------- holiday dressing: soft snow + a string of lights
export const Snow: React.FC<{ n?: number; alpha?: number }> = ({ n = 64, alpha = 1 }) => {
  const { t } = useClock();
  const fl = useMemo(() => Array.from({ length: n }, (_, i) => ({ x: random(`sx${i}`) * 1920, y: random(`sy${i}`) * 1100, r: 0.9 + random(`sr${i}`) ** 2 * 3.0, v: 22 + random(`sv${i}`) * 46, p: random(`sp${i}`) * 6.28, a: 0.16 + random(`sa${i}`) * 0.42, big: random(`sb${i}`) > 0.86 })), [n]);
  return (
    <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: alpha }}>
      <defs><radialGradient id="flake"><stop offset="0%" stopColor="#fff6e8" stopOpacity="0.95" /><stop offset="100%" stopColor="#fff6e8" stopOpacity="0" /></radialGradient></defs>
      {fl.map((f, i) => {
        const x = (((f.x + Math.sin(t * 0.55 + f.p) * 34 + t * 9) % 1980) + 1980) % 1980 - 30, y = ((f.y + t * f.v) % 1120) - 20;
        return f.big ? <circle key={i} cx={x} cy={y} r={f.r * 6} fill="url(#flake)" opacity={f.a * 0.3} /> : <circle key={i} cx={x} cy={y} r={f.r} fill="#fff6e8" opacity={f.a} />;
      })}
    </svg>
  );
};

/** a string of warm lights in swags across the top edge (the same dressing as the episode's thumbnail) */
export const Garland: React.FC<{ at?: number; y?: number }> = ({ at = 0, y = 0 }) => {
  const { t } = useClock(); const a = prog(t, at, at + 0.9);
  const cols = [C.ember, "#fff3df", "#ff8a80", C.ember, "#fff3df", "#9be3b4"];
  const nsw = 8, sw = 2000 / nsw; const wire: string[] = []; const bulbs: { x: number; y: number; c: string }[] = [];
  for (let k = 0; k < nsw; k++) {
    const xa = -40 + k * sw; const pts: string[] = [];
    for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push(`${(xa + u * sw).toFixed(1)},${(8 + 22 * Math.sin(Math.PI * u)).toFixed(1)}`); }
    wire.push("M " + pts.join(" L "));
    for (let j = 1; j <= 5; j++) { const u = j / 6; bulbs.push({ x: xa + u * sw, y: 8 + 22 * Math.sin(Math.PI * u) + 12, c: cols[(k * 5 + j) % cols.length] }); }
  }
  return (
    <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: a, translate: `0 ${y - (1 - a) * 30}px` }}>
      {wire.map((d, i) => <path key={i} d={d} fill="none" stroke="rgba(120,92,52,.85)" strokeWidth={1.6} />)}
      {bulbs.map((b, i) => { const tw = 0.62 + 0.38 * Math.sin(t * 2.3 + i * 1.9); return (
        <g key={i} opacity={tw}><circle cx={b.x} cy={b.y} r={17} fill={b.c} opacity={0.16} /><circle cx={b.x} cy={b.y} r={9} fill={b.c} opacity={0.22} /><ellipse cx={b.x} cy={b.y} rx={4.6} ry={6.2} fill={b.c} /><ellipse cx={b.x - 1.2} cy={b.y - 1.6} rx={1.3} ry={1.9} fill="#fff" opacity={0.8} /></g>
      ); })}
    </svg>
  );
};

// ---------------------------------------------------------------------------------------------------- backdrop
export const Backdrop: React.FC<{ hue?: "plum" | "ink" | "mauve"; lights?: boolean }> = ({ hue = "plum", lights = true }) => {
  const { t } = useClock();
  const dots = useMemo(() => Array.from({ length: 46 }, (_, i) => ({ x: random(`x${i}`) * 1920, y: random(`y${i}`) * 1080, s: 0.6 + random(`s${i}`) * 2.2, v: 5 + random(`v${i}`) * 16, p: random(`p${i}`) * 6.28 })), []);
  const g = hue === "ink" ? ["#2b1230", "#170a19", "#0b050c"] : hue === "mauve" ? ["#6a2a62", "#401c40", "#170a19"] : ["#552756", "#331735", "#150a17"];
  const cx = 34 + Math.sin(t * 0.25) * 6, cy = 26 + Math.cos(t * 0.2) * 5;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 75% at ${cx}% ${cy}%, ${g[0]} 0%, ${g[1]} 48%, ${g[2]} 100%)` }}>
      <svg data-bg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {dots.map((d, i) => (
          <circle key={i} cx={(d.x + Math.sin(t * 0.3 + d.p) * 18) % 1920} cy={(((d.y - t * d.v) % 1080) + 1080) % 1080} r={d.s} fill={C.gold} opacity={0.12 + 0.2 * (0.5 + 0.5 * Math.sin(t * 1.3 + d.p))} />
        ))}
      </svg>
      <Snow />
      {lights ? <Garland at={0.1} /> : null}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(8,3,9,.55) 100%)" }} />
    </AbsoluteFill>
  );
};

export const BrandMark: React.FC = () => {
  const { t } = useClock();
  return <Img data-nomark src={staticFile("brand/ICONIC_logo_horizontal_for-dark-bg.png")} style={{ position: "absolute", right: 54, bottom: 46, width: 250, opacity: 0.78 * prog(t, 0.5, 1.2) }} />;
};

/** common frame for every scene: backdrop + brand mark + a fade-out in the last 0.3 s */
export const Stage: React.FC<{ hue?: "plum" | "ink" | "mauve"; children: React.ReactNode; mark?: boolean }> = ({ hue, children, mark = true }) => (
  <AbsoluteFill style={{ fontFamily: SANS, color: C.cream, textWrap: "balance" } as React.CSSProperties}>
    <Backdrop hue={hue} />
    {children}
    {mark ? <BrandMark /> : null}
    <Audit />
  </AbsoluteFill>
);


// ---------------------------------------------------------------------------------------------------- layout audit (render with inputProps.audit = true)
/** Measures every visible text run and photo on the frame and logs overlaps and clipping ("AUDIT {...}"); used by audit.mjs, invisible otherwise. */
const AUDIT = Boolean((getInputProps() as { audit?: boolean }).audit);
const effOpacity = (el: Element | null) => { let o = 1; while (el && el instanceof Element) { const cs = getComputedStyle(el); o *= parseFloat(cs.opacity || "1"); if (cs.visibility === "hidden" || cs.display === "none") return 0; el = el.parentElement; } return o; };
export const Audit: React.FC = () => {
  const frame = useCurrentFrame();
  React.useLayoutEffect(() => {
    if (!AUDIT) return; const h = delayRender("audit");
    requestAnimationFrame(() => {
      const items: { kind: string; txt: string; r: DOMRect; el: Element }[] = [];
      document.querySelectorAll("div, span, text").forEach((el) => {
        const own = Array.from(el.childNodes).filter((n) => n.nodeType === 3 && (n.textContent || "").trim());
        if (!own.length) return; const op = effOpacity(el); if (op < 0.06) return;
        const rg = document.createRange(); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
        const cs = getComputedStyle(el); const ctx = (Audit as unknown as { c?: CanvasRenderingContext2D }).c || ((Audit as unknown as { c?: CanvasRenderingContext2D }).c = document.createElement("canvas").getContext("2d")!);
        ctx.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
        const sc = el instanceof SVGElement ? 1 : (el.getBoundingClientRect().height ? 1 : 1);
        own.forEach((n) => { rg.selectNodeContents(n); const m = ctx.measureText((n.textContent || "").trim()); Array.from(rg.getClientRects()).forEach((q) => {
          // ink box of the glyphs, not the font's line box
          const top = q.top + (m.fontBoundingBoxAscent - m.actualBoundingBoxAscent) * sc, bot = q.top + (m.fontBoundingBoxAscent + m.actualBoundingBoxDescent) * sc;
          x0 = Math.min(x0, q.left); y0 = Math.min(y0, top); x1 = Math.max(x1, q.right + 2); y1 = Math.max(y1, bot); }); });
        if (x1 > x0) items.push({ kind: "text", txt: (el.textContent || "").trim().slice(0, 40) + (op < 0.2 ? " (faint)" : ""), r: new DOMRect(x0, y0, x1 - x0, y1 - y0), el, op } as never);
      });
      document.querySelectorAll("img, [data-g]").forEach((el) => { if (el.closest("[data-nomark]") || effOpacity(el) < 0.2) return; const r = el.getBoundingClientRect(); if (r.width > 40) items.push({ kind: (el as HTMLElement).dataset.g || "img", txt: (el.getAttribute("src") || "").split("/").pop() || "", r, el }); });
      const shapes: { txt: string; pts?: DOMPoint[]; r?: DOMRect }[] = [];
      document.querySelectorAll("svg path, svg line, svg polygon, svg circle, svg rect").forEach((el) => {
        if (el.closest("[data-bg]") || el.closest("defs") || effOpacity(el) < 0.2) return; const g = el as SVGGeometryElement; const cs = getComputedStyle(el);
        const filled = cs.fill !== "none" && parseFloat(cs.fillOpacity || "1") > 0.15;
        if (filled && el.tagName !== "path") { const r = el.getBoundingClientRect(); if (r.width * r.height > 60) shapes.push({ txt: el.tagName + (el.closest("[data-g]") ? ":" + (el.closest("[data-g]") as HTMLElement).dataset.g : ""), r }); return; }
        if (cs.stroke === "none") return; const L = g.getTotalLength ? g.getTotalLength() : 0; if (!L) return; const m = g.getScreenCTM(); if (!m) return; const pts: DOMPoint[] = [];
        const dash = (el.getAttribute("stroke-dashoffset") ? parseFloat(el.getAttribute("stroke-dashoffset")!) : 0); const plen = el.getAttribute("pathLength") ? parseFloat(el.getAttribute("pathLength")!) : L;
        const drawn = el.getAttribute("stroke-dasharray") && el.getAttribute("pathLength") ? Math.max(0, 1 - dash / plen) : 1;
        for (let k = 0; k <= 160; k++) { const p = g.getPointAtLength((L * drawn * k) / 160); pts.push(new DOMPoint(p.x, p.y).matrixTransform(m)); }
        shapes.push({ txt: el.tagName + (el.closest("[data-g]") ? ":" + (el.closest("[data-g]") as HTMLElement).dataset.g : ""), pts });
      });
      const issues: string[] = [];
      for (const a of items) {
        if (a.kind !== "text" || (a as unknown as { op: number }).op < 0.2) continue; const R = a.r;
        for (const sh of shapes) {
          if (sh.r) { const ov = Math.max(0, Math.min(R.right, sh.r.right) - Math.max(R.left, sh.r.left)) * Math.max(0, Math.min(R.bottom, sh.r.bottom) - Math.max(R.top, sh.r.top)); if (ov > 300 && ov > 0.06 * R.width * R.height) issues.push(`ONSHAPE "${a.txt}" x ${sh.txt}`); }
          else if (sh.pts && sh.pts.filter((p) => p.x > R.left + 3 && p.x < R.right - 3 && p.y > R.top + 3 && p.y < R.bottom - 3).length >= 3) issues.push(`ONLINE "${a.txt}" x ${sh.txt}`);
        }
      }
      const inter = (a: DOMRect, b: DOMRect) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
      for (let i = 0; i < items.length; i++) {
        const a = items[i];
        if (a.kind === "text") {
          if (a.r.left < 20 || a.r.right > 1900 || a.r.top < 10 || a.r.bottom > 1070) issues.push(`OFFFRAME "${a.txt}"`);
          let p = a.el.parentElement;
          while (p) { const cs = getComputedStyle(p); if (cs.overflow !== "visible" || (cs.clipPath && cs.clipPath !== "none")) { const pr = p.getBoundingClientRect(); if (a.r.left < pr.left - 2 || a.r.right > pr.right + 2 || a.r.top < pr.top - 2 || a.r.bottom > pr.bottom + 2) issues.push(`CLIP "${a.txt}"`); } p = p.parentElement; }
        }
        for (let j = i + 1; j < items.length; j++) {
          const b = items[j]; if (a.kind !== "text" && b.kind !== "text") continue;
          if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
          if (a.kind === "text" && b.kind === "text" && ((a as unknown as { op: number }).op < 0.2 && (b as unknown as { op: number }).op < 0.2)) continue;
          if (a.el.tagName === "SPAN" && b.el.tagName === "SPAN" && a.el.parentElement === b.el.parentElement) continue;
          if ((a.el.tagName === "SPAN" && a.el.parentElement === b.el) || (b.el.tagName === "SPAN" && b.el.parentElement === a.el)) continue;
          const ov = inter(a.r, b.r); const mn = Math.min(a.r.width * a.r.height, b.r.width * b.r.height);
          if (ov > 150 && ov > 0.04 * mn) issues.push(`OVERLAP "${a.txt}" x ${b.kind === "text" ? "" : b.kind + ":"}"${b.txt}"`);
        }
      }
      // eslint-disable-next-line no-console
      console.log("AUDIT " + JSON.stringify({ frame, issues: Array.from(new Set(issues)) }));
      continueRender(h);
    });
  }, [frame]);
  return null;
};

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
export const Mask: React.FC<{ at: number; children: React.ReactNode; size?: number; weight?: number; italic?: boolean; color?: string; align?: "left" | "center"; style?: React.CSSProperties; dur?: number; font?: string; fit?: number }> = ({ at, children, size = 96, weight = 700, italic, color = C.cream, align = "left", style, dur = 0.9, font = SERIF, fit }) => {
  const { t } = useClock();
  const p = prog(t, at, at + dur);
  // fit: keep the line on one line inside `fit` px by lowering the size (never clipped, never wrapped)
  const fs = fit && typeof children === "string" ? fitSize(children, fit, size, font, weight, italic) : size;
  const pad = fs * 0.22;
  return (
    <div style={{ padding: `${pad}px ${pad}px ${fs * 0.3}px`, margin: `${-pad}px ${-pad}px ${-fs * 0.26}px`, textAlign: align, WebkitMaskImage: "linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 72%, rgba(0,0,0,0) 100%)", WebkitMaskRepeat: "no-repeat", ...style }}>
      <div style={{ fontFamily: font, fontWeight: weight, fontStyle: italic ? "italic" : "normal", fontSize: fs, lineHeight: 1.1, color, whiteSpace: fit ? "nowrap" : undefined, translate: `0 ${(1 - p) * 55}%`, opacity: p }}>{children}</div>
    </div>
  );
};
/** largest font size <= max at which `text` fits in `width` px on one line */
export const fitSize = (text: string, width: number, max: number, font = SERIF, weight = 700, italic?: boolean) => {
  const w = measureText({ text, fontFamily: font.split(",")[0].replace(/"/g, ""), fontSize: max, fontWeight: String(weight), fontVariantNumeric: "normal", validateFontIsLoaded: false, ...(italic ? { fontStyle: "italic" } : {}) } as never).width;
  return w <= width ? max : Math.floor((max * width) / w);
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
    <div style={{ width: size, height: size, borderRadius: size, border: `3px solid ${C.gold}`, background: fill ? C.gold : "#2c1530", color: fill ? C.plum : C.gold, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SERIF, fontWeight: 700, fontSize: size * 0.46, scale: String(p), opacity: Math.min(1, p * 2) }}>{label}</div>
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
