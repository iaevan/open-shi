import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile } from "remotion";
import { C, Cues, Kicker, Mask, Monogram, Equalizer, Rise, Rule, SERIF, SANS, Stage, cue, eio, eo, prog, useClock } from "../lib";

const TXT = { fontFamily: SERIF, fontWeight: 700, color: C.cream, lineHeight: 1.12 } as const;
const Gold: React.FC<{ children: React.ReactNode; at?: number }> = ({ children, at }) => {
  const { t } = useClock(); const a = at === undefined ? 1 : prog(t, at, at + 0.6);
  return <span style={{ color: a > 0.01 ? `rgb(${250 - 36 * a}, ${238 - 62 * a}, ${214 - 118 * a})` : C.cream, fontStyle: "italic" }}>{children}</span>;
};
/** framed photo with a slow push-in */
const Photo: React.FC<{ src: string; x: number; y: number; w: number; h: number; at: number; z?: number; pos?: string; out?: number }> = ({ src, x, y, w, h, at, z = 0.08, pos = "50% 30%", out }) => {
  const { t, dur } = useClock(); const a = prog(t, at, at + 0.9) * (out === undefined ? 1 : 1 - prog(t, out, out + 0.6, eio));
  return (
    <div data-g="photo" style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: a, translate: `${(1 - a) * 60}px 0`, border: `3px solid ${C.cream}`, boxShadow: "0 24px 60px rgba(0,0,0,.55)", overflow: "hidden", background: C.ink }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, scale: String(1 + z * ((t - at) / dur)) }} />
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ cold open: her own timeline
export const OwnTimeline: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const trad = prog(t, c("trad", 2.3) - 0.3, c("trad", 2.3) + 2.2, eio), own = prog(t, c("own", 3.7) - 0.2, c("own", 3.7) + 4.2, eio);
  // chart on the right (x 620-1780, y 170-760); photo + legend in the left column; the spoken lines along the bottom
  const ownD = "M 620 760 C 760 760, 770 600, 900 630 S 1060 790, 1200 590 S 1420 330, 1540 400 S 1680 260, 1780 190";
  const lines: [string, number, number][] = [["Talent has no expiration date.", c("expiry", 7.5), c("reinvent", 10.1) - 0.2], ["Reinvention can happen at any stage of life.", c("reinvent", 10.1), c("chapters", 14.2) - 0.2], ["The most beautiful chapters begin long after we think the story has been written.", c("chapters", 14.2), 99]];
  return (
    <Stage hue="ink">
      <Kicker at={0.3} style={{ position: "absolute", left: 140, top: 96 }}>Marla Gibbs</Kicker>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M 620 800 L 1780 800" stroke="rgba(250,238,214,.25)" strokeWidth={2} fill="none" opacity={prog(t, 0.5, 1.2)} />
        <path d="M 620 760 L 1780 300" stroke="rgba(250,238,214,.55)" strokeWidth={4} fill="none" strokeDasharray="14 14" style={{ clipPath: `inset(0 ${(1 - trad) * 100}% 0 0)` }} />
        <path d={ownD} stroke={C.gold} strokeWidth={7} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - own} style={{ filter: `drop-shadow(0 0 12px ${C.gold})` }} />
        {own > 0.98 ? <circle cx={1780} cy={190} r={14 + 6 * Math.sin(t * 4)} fill={C.gold} /> : null}
      </svg>
      <Photo src="photos/L_5692.jpg" x={140} y={160} w={330} h={330} at={c("own", 3.7) + 2.6} pos="50% 25%" />
      <div style={{ position: "absolute", left: 140, top: 560, display: "flex", flexDirection: "column", gap: 26 }}>
        <Rise at={c("trad", 2.3)} style={{ display: "flex", alignItems: "center", gap: 22 }}>
          <svg width={70} height={10}><path d="M 0 5 L 70 5" stroke="rgba(250,238,214,.7)" strokeWidth={4} strokeDasharray="10 8" /></svg>
          <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 24, letterSpacing: 5, color: "rgba(250,238,214,.85)", textTransform: "uppercase" }}>Hollywood&apos;s traditional timeline</span>
        </Rise>
        <Rise at={c("own", 3.7) + 0.6} style={{ display: "flex", alignItems: "center", gap: 22 }}>
          <svg width={70} height={12}><path d="M 0 6 L 70 6" stroke={C.gold} strokeWidth={7} strokeLinecap="round" /></svg>
          <span style={{ fontFamily: SERIF, fontStyle: "italic", fontWeight: 700, fontSize: 56, color: C.gold }}>Her own</span>
        </Rise>
      </div>
      <div style={{ position: "absolute", left: 140, top: 860, width: 1640, height: 150 }}>
        {lines.map(([txt, a, b], i) => <Rise key={i} at={a} out={b < 99 ? b : undefined} style={{ position: "absolute", left: 0, top: 0, width: 1640, fontFamily: SERIF, fontWeight: 700, fontSize: i === 2 ? 52 : 66, color: C.cream, lineHeight: 1.1 }}>{txt}</Rise>)}
      </div>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 2: jobs
export const Jobs: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const steps = [["Clerical", c("clerical", 4.8)], ["Administrative", c("admin", 5.7)], ["United Airlines", c("united", 9.8)]] as [string, number][];
  const lines: [string, number, number][] = [["Stable employment.", c("stable", 12.5), c("family", 14.7) - 0.2], ["It helped her provide for her family.", c("family", 14.7), c("decided", 21.1) - 0.2], ["A professional future that seemed already decided.", c("decided", 21.1), 99]];
  return (
    <Stage hue="plum">
      <Kicker at={0.3} style={{ position: "absolute", left: 140, top: 96 }}>The woman before Hollywood</Kicker>
      <div style={{ position: "absolute", left: 140, top: 160 }}><Mask at={0.5} size={84}>A variety of jobs</Mask></div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M 260 760 L 760 760 L 760 640 L 1260 640 L 1260 520 L 1760 520" fill="none" stroke="rgba(214,176,96,.35)" strokeWidth={3} strokeDasharray="4 10" />
      </svg>
      {steps.map(([name, at], i) => {
        const a = prog(t, at - 0.3, at + 0.5), hi = i === 2; const x = 140 + i * 500, y = 600 - i * 120;
        return (
          <div key={name} style={{ position: "absolute", left: x, top: y, width: 480, height: 140, opacity: a, translate: `0 ${(1 - a) * 40}px`, border: `2px solid ${hi ? C.gold : "rgba(250,238,214,.5)"}`, background: hi ? "rgba(214,176,96,.18)" : "rgba(20,10,22,.45)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SERIF, fontWeight: 700, fontSize: hi ? 52 : 46, color: hi ? C.gold : C.cream, boxShadow: hi ? `0 0 50px rgba(214,176,96,.3)` : undefined }}>{name}</div>
        );
      })}
      <div style={{ position: "absolute", left: 140, top: 830, width: 1500, height: 120 }}>
        {lines.map(([txt, a, b], i) => <Rise key={i} at={a} out={b < 99 ? b : undefined} style={{ position: "absolute", left: 0, top: 0, fontFamily: SERIF, fontStyle: "italic", fontWeight: 500, fontSize: 54, color: C.cream }}>{txt}</Rise>)}
      </div>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 3: the courage to begin
export const Beginner: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t, dur } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const tCl = c("classroom", 6.1), tAu = c("audition", 10.9), tIm = c("imagine", 15.0), tRe = c("responsibilities", 17.0);
  // the protagonist: one gold dot that travels through the four situations
  const dot = { x: 0, y: 0 };
  const row = Array.from({ length: 9 }, (_, i) => i);
  const dx = tCl, // joins the group
    ph = t < tCl ? 0 : t < tAu ? 1 : t < tIm ? 2 : t < tRe ? 3 : 4;
  dot.x = interpolate(t, [0, tCl - 0.5, tCl + 1, tAu, tIm, tRe], [260, 260, 1060, 1010, 1010, 1010], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: eio });
  dot.y = 640;
  const cap = (txt: React.ReactNode, a: number, b: number) => <Rise at={a} out={b} dy={30} style={{ position: "absolute", left: 140, top: 150, width: 1640, ...TXT, fontSize: 64 }}>{txt}</Rise>;
  return (
    <Stage hue="ink">
      {cap(<>There is a particular courage required to <Gold at={c("courage", 0.1) + 1.2}>become a beginner</Gold> when you&apos;re no longer young.</>, c("courage", 0.1), tCl - 0.4)}
      {cap(<>To walk into a classroom where others may have <Gold at={tCl + 0.5}>more experience</Gold></>, tCl, tAu - 0.4)}
      {cap(<>To audition without knowing whether you&apos;ll be <Gold at={tAu + 0.6}>chosen</Gold></>, tAu, tIm - 0.4)}
      {cap(<>To <Gold at={tIm + 0.3}>imagine a different life</Gold></>, tIm, tRe - 0.4)}
      {cap(<>…while still carrying the <Gold at={tRe + 0.4}>responsibilities</Gold> of the one you already have.</>, tRe, 999)}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* the classroom */}
        {row.map((i) => <circle key={i} cx={1060 + (i % 5) * 120 - 100} cy={560 + Math.floor(i / 5) * 160} r={34} fill="rgba(250,238,214,.28)" opacity={prog(t, tCl - 0.2 + i * 0.07, tCl + 0.5 + i * 0.07) * (1 - prog(t, tAu - 0.4, tAu + 0.3))} />)}
        {/* audition: a spotlight */}
        <polygon points="1010,300 800,900 1220,900" fill="url(#spot)" opacity={prog(t, tAu, tAu + 0.8) * (1 - prog(t, tIm - 0.4, tIm + 0.3))} />
        <defs><linearGradient id="spot" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor={C.cream} stopOpacity=".55" /><stop offset="1" stopColor={C.cream} stopOpacity="0" /></linearGradient></defs>
        {/* imagine: the dot has a second, different self */}
        <circle cx={dot.x + 280 * prog(t, tIm, tIm + 1.4)} cy={dot.y} r={46} fill="none" stroke={C.gold} strokeWidth={3} strokeDasharray="8 10" opacity={prog(t, tIm, tIm + 0.8) * (1 - prog(t, tRe + 2, tRe + 3))} />
        {/* responsibilities: blocks stacked on her */}
        {[0, 1, 2, 3].map((i) => <rect key={i} x={dot.x - 52 + (i % 2) * 8} y={dot.y - 92 - i * 44} width={104} height={38} rx={6} fill={i % 2 ? "rgba(250,238,214,.7)" : "rgba(156,61,112,.9)"} opacity={prog(t, tRe + 0.3 + i * 0.4, tRe + 0.8 + i * 0.4)} />)}
        <circle cx={dot.x} cy={dot.y} r={46} fill={C.gold} style={{ filter: `drop-shadow(0 0 18px ${C.gold})` }} />
      </svg>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 4: The Jeffersons
export const SpinOff: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const arrow = prog(t, c("aitf", 1.9) + 0.9, c("aitf", 1.9) + 2.0, eio);
  const skyline = [[0, 180], [70, 300], [140, 240], [210, 380], [290, 270], [360, 330], [430, 210]];
  return (
    <Stage hue="plum">
      <Kicker at={0.3} style={{ position: "absolute", left: 140, top: 96 }}>1975 · The Jeffersons</Kicker>
      <div style={{ position: "absolute", left: 140, top: 190, display: "flex", alignItems: "center", gap: 70 }}>
        <Rise at={c("aitf", 1.9) - 0.3} style={{ border: `2px solid rgba(250,238,214,.6)`, padding: "34px 54px", ...TXT, fontSize: 56, background: "rgba(20,10,22,.5)" }}>All in the Family</Rise>
        <svg width={260} height={60} style={{ overflow: "visible" }}><path d="M 0 30 L 220 30" stroke={C.gold} strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - arrow} /><path d="M 196 8 L 236 30 L 196 52" fill="none" stroke={C.gold} strokeWidth={5} opacity={arrow > 0.9 ? 1 : 0} /></svg>
        <Rise at={c("aitf", 1.9) + 1.7} style={{ border: `2px solid ${C.gold}`, padding: "34px 54px", ...TXT, fontSize: 64, background: "rgba(214,176,96,.16)", color: C.gold, boxShadow: "0 0 60px rgba(214,176,96,.25)" }}>The Jeffersons</Rise>
      </div>
      <Rise at={c("aitf", 1.9) + 0.6} style={{ position: "absolute", left: 140, top: 150, fontFamily: SANS, fontWeight: 600, fontSize: 24, letterSpacing: 6, color: "rgba(250,238,214,.7)", textTransform: "uppercase" }}>A spin-off</Rise>
      <div style={{ position: "absolute", left: 140, top: 560, display: "flex", gap: 36, alignItems: "center" }}>
        <Monogram label="G" at={c("george", 4.4)} size={130} /><Monogram label="L" at={c("george", 4.4) + 0.5} size={130} />
        <Rise at={c("george", 4.4) + 0.3} style={{ ...TXT, fontSize: 52, fontWeight: 500 }}>George and Louise Jefferson</Rise>
      </div>
      <svg width={520} height={420} style={{ position: "absolute", right: 150, top: 460 }}>
        {skyline.map(([x, h], i) => <rect key={i} x={x} y={400 - h * prog(t, c("manhattan", 8.3) - 1.2 + i * 0.12, c("manhattan", 8.3) + 0.6 + i * 0.12)} width={56} height={h * prog(t, c("manhattan", 8.3) - 1.2 + i * 0.12, c("manhattan", 8.3) + 0.6 + i * 0.12)} fill="rgba(214,176,96,.35)" stroke={C.gold} strokeWidth={2} />)}
        <line x1={0} y1={402} x2={500 * prog(t, c("manhattan", 8.3) - 1.6, c("manhattan", 8.3) - 0.6)} y2={402} stroke={C.gold} strokeWidth={3} />
      </svg>
      <Rise at={c("manhattan", 8.3)} style={{ position: "absolute", right: 150, top: 880, fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: C.cream, width: 520, textAlign: "center" }}>a luxurious Manhattan apartment</Rise>
    </Stage>
  );
};

export const JeffCast: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const rows: [string, string, number, boolean][] = [["Sherman Hemsley", "as George Jefferson", c("sherman", 1.2), false], ["Isabel Sanford", "as Louise Jefferson", c("isabel", 3.9), false], ["Marla Gibbs", "as Florence Johnston", c("florence", 7.0), true]];
  return (
    <Stage hue="plum">
      <Kicker at={0.3} style={{ position: "absolute", left: 140, top: 96 }}>The Jeffersons · the cast</Kicker>
      <Photo src="photos/L_5685_geo.jpg" x={1010} y={150} w={780} h={645} at={0.4} z={0.12} pos="50% 40%" />
      {rows.map(([n, r, at, hi], i) => (
        <Rise key={n} at={at - 0.2} style={{ position: "absolute", left: 140, top: 230 + i * 220, display: "flex", alignItems: "center", gap: 36 }}>
          <Monogram label={n[0]} at={at - 0.2} size={hi ? 150 : 124} fill={hi} />
          <div><div style={{ ...TXT, fontSize: hi ? 78 : 62, color: hi ? C.gold : C.cream }}>{n}</div><div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 5, color: hi ? C.cream : C.gold, textTransform: "uppercase", marginTop: 8 }}>{r}</div></div>
        </Rise>
      ))}
    </Stage>
  );
};

export const TwoJobs: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const onTv = prog(t, c("tv", 8.8) - 0.3, c("tv", 8.8) + 0.8) * (1 - prog(t, c("job", 13.8) - 0.3, c("job", 13.8) + 0.5)), atJob = prog(t, c("job", 13.8) - 0.3, c("job", 13.8) + 0.8);
  const Panel: React.FC<{ x: number; title: string; sub: string; on: number; line: string }> = ({ x, title, sub, on, line }) => (
    <div style={{ position: "absolute", left: x, top: 250, width: 760, height: 560, border: `2px solid ${on > 0.2 ? C.gold : "rgba(250,238,214,.35)"}`, background: `rgba(214,176,96,${0.04 + 0.16 * on})`, boxShadow: on > 0.2 ? `0 0 70px rgba(214,176,96,${0.3 * on})` : undefined, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 22, opacity: prog(t, 0.4, 1.2) }}>
      <div style={{ ...TXT, fontSize: 70, color: on > 0.2 ? C.gold : C.cream }}>{title}</div>
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 26, letterSpacing: 6, color: C.cream, textTransform: "uppercase", opacity: 0.8 }}>{sub}</div>
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 44, color: C.cream, opacity: on, height: 60 }}>{line}</div>
    </div>
  );
  return (
    <Stage hue="ink">
      <Kicker at={0.3} style={{ position: "absolute", left: 140, top: 96 }}>Behind the scenes</Kicker>
      <div style={{ position: "absolute", left: 140, top: 150 }}><Mask at={0.5} size={70}>Even then, she kept her job.</Mask></div>
      <Panel x={140} title="The Jeffersons" sub="On a television set" on={onTv} line="making audiences laugh" />
      <Panel x={1020} title="United Airlines" sub="Her regular job" on={atJob} line="answering calls" />
      <Rise at={0.9} style={{ position: "absolute", left: 903, top: 495, ...TXT, fontSize: 80, color: C.gold }}>+</Rise>
      <Equalizer x={190} y={770} w={660} h={110} bars={32} at={c("tv", 8.8)} />
      <Rise at={c("tv", 8.8)} style={{ position: "absolute", left: 140, top: 850, fontFamily: SERIF, fontStyle: "italic", fontSize: 46, color: C.cream }}>One moment, she was on a television set…</Rise>
      <Rise at={c("job", 13.8)} style={{ position: "absolute", left: 140, top: 920, fontFamily: SERIF, fontStyle: "italic", fontSize: 46, color: C.gold }}>…another moment, she was back at her regular job.</Rise>
    </Stage>
  );
};

export const Emmys: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const years = [1981, 1982, 1983, 1984, 1985]; const n = Math.min(5, Math.floor((t - c("five", 2.4) + 0.6) / 0.42) + 1);
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 96 }}>The Jeffersons</Kicker>
      <div style={{ position: "absolute", left: 140, top: 150, display: "flex", alignItems: "flex-end", gap: 40 }}>
        <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 420, lineHeight: 0.9, color: C.gold, minWidth: 250, opacity: prog(t, c("five", 2.4) - 0.6, c("five", 2.4) - 0.2) }}>{Math.max(1, Math.min(5, n))}</div>
        <div style={{ paddingBottom: 60 }}><Mask at={0.6} size={64}>Primetime Emmy</Mask><Mask at={0.8} size={64}>nominations</Mask></div>
      </div>
      <div style={{ position: "absolute", left: 140, top: 700, display: "flex", gap: 28 }}>
        {years.map((y, i) => {
          const at = c("five", 2.4) - 0.6 + i * 0.42; const a = prog(t, at, at + 0.45, eo);
          return <div key={y} style={{ width: 200, height: 150, border: `2px solid ${C.gold}`, background: "rgba(214,176,96,.16)", display: "flex", alignItems: "center", justifyContent: "center", ...TXT, fontSize: 64, color: C.gold, opacity: a, scale: String(0.8 + 0.2 * a) }}>{y}</div>;
        })}
      </div>
      <Rise at={c("nominations", 4.0) - 0.4} style={{ position: "absolute", left: 140, top: 900, fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: C.cream }}>Outstanding Supporting Actress in a Comedy Series</Rise>
    </Stage>
  );
};

export const Seasons: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const n = Math.max(0, Math.min(11, Math.floor((t - c("eleven", 1.4) + 0.2) / 0.2) + 1));
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 96 }}>The Jeffersons</Kicker>
      <div style={{ position: "absolute", left: 140, top: 150, display: "flex", alignItems: "flex-end", gap: 40 }}>
        <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 420, lineHeight: 0.9, color: C.gold, minWidth: 420, opacity: prog(t, c("eleven", 1.4) - 0.3, c("eleven", 1.4)) }}>{Math.max(1, n)}</div>
        <div style={{ paddingBottom: 60 }}><Mask at={0.5} size={72}>seasons</Mask></div>
      </div>
      <div style={{ position: "absolute", left: 140, top: 720, display: "flex", gap: 14 }}>
        {Array.from({ length: 11 }, (_, i) => { const at = c("eleven", 1.4) - 0.2 + i * 0.2; const a = prog(t, at, at + 0.3, eo); return <div key={i} style={{ width: 128, height: 130, background: `rgba(214,176,96,${0.12 + 0.75 * a})`, border: `2px solid ${C.gold}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 700, fontSize: 34, color: a > 0.5 ? C.plum : C.gold }}>{i + 1}</div>; })}
      </div>
      <div style={{ position: "absolute", left: 140, top: 890, width: 1640, display: "flex", justifyContent: "space-between", fontFamily: SERIF, fontWeight: 700, fontSize: 56, color: C.cream }}>
        <Rise at={0.8}>1975</Rise><Rise at={c("ending", 2.8)}>ending in 1985</Rise>
      </div>
    </Stage>
  );
};
