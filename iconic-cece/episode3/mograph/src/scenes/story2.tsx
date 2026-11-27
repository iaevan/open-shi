import React from "react";
import { Img, interpolate, staticFile } from "remotion";
import { C, Cues, Equalizer, Kicker, Mask, Monogram, Rise, Rule, SERIF, SANS, Stage, cue, eio, eo, prog, useClock } from "../lib";
import hope from "../hope_wordmark.json";

const TXT = { fontFamily: SERIF, fontWeight: 700, color: C.cream, lineHeight: 1.12 } as const;
const Photo: React.FC<{ src: string; x: number; y: number; w: number; h: number; at: number; z?: number; pos?: string; out?: number; ring?: boolean }> = ({ src, x, y, w, h, at, z = 0.08, pos = "50% 30%", out }) => {
  const { t, dur } = useClock(); const a = prog(t, at, at + 0.9) * (out === undefined ? 1 : 1 - prog(t, out, out + 0.6, eio));
  return (
    <div data-g="photo" style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: a, translate: `${(1 - a) * 60}px 0`, border: `3px solid ${C.cream}`, boxShadow: "0 24px 60px rgba(0,0,0,.55)", overflow: "hidden", background: C.ink }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, scale: String(1 + z * ((t - at) / dur)) }} />
    </div>
  );
};
const GoldWord: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => {
  const { t } = useClock(); const a = prog(t, at, at + 0.5);
  return <span style={{ color: `rgb(${250 - 36 * a}, ${238 - 62 * a}, ${214 - 118 * a})`, fontStyle: "italic" }}>{children}</span>;
};

export const HopeMark: React.FC<{ w?: number; style?: React.CSSProperties }> = ({ w = 300, style }) => {
  const b = hope.bbox, tb = hope.tag_bbox; const vb = `${b[0]} ${b[1]} ${b[2] - b[0]} ${tb[3] - b[1]}`; const h = (w * (tb[3] - b[1])) / (b[2] - b[0]);
  return <svg width={w} height={h} viewBox={vb} style={style}><g fill={C.cream}><path d={hope.word} /><path d={hope.tag} /></g></svg>;
};

// ------------------------------------------------------------------------------------------------ chapter 5: 227
export const Cast227: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const rows: [string, string, string, number][] = [["Jackée Harry", "as Sandra Clark", "J", c("jackee", 0.1)], ["Regina King", "as Brenda, Mary's daughter", "R", c("regina", 9.3)], ["Hal Williams", "as Lester Jenkins, Mary's husband", "H", c("hal", 17.4)]];
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 96 }}>227 · the cast</Kicker>
      <Rise at={0.1} style={{ position: "absolute", left: 140, top: 170, display: "flex", alignItems: "center", gap: 36 }}>
        <Monogram label="M" at={0.2} size={150} fill />
        <div><div style={{ ...TXT, fontSize: 72, color: C.gold }}>Marla Gibbs</div><div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 5, color: C.cream, textTransform: "uppercase", marginTop: 8 }}>as Mary Jenkins</div></div>
      </Rise>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[[328, 412, 0.6], [578, 612, c("regina", 9.3) - 0.4], [778, 812, c("hal", 17.4) - 0.4]].map(([y0, y1, at], i) => <path key={i} d={`M 215 ${y0} L 215 ${y1}`} stroke="rgba(214,176,96,.55)" strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(t, at, at + 0.6, eio)} />)}
      </svg>
      {rows.map(([n, r, m, at], i) => (
        <Rise key={n} at={at} style={{ position: "absolute", left: 140, top: 420 + i * 200, display: "flex", alignItems: "center", gap: 36 }}>
          <Monogram label={m} at={at} size={150} />
          <div><div style={{ ...TXT, fontSize: 68 }}>{n}</div><div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 26, letterSpacing: 4, color: C.gold, textTransform: "uppercase", marginTop: 8 }}>{r}</div></div>
        </Rise>
      ))}
      <Photo src="photos/L_5687.jpg" x={1000} y={210} w={800} h={570} at={0.6} z={0.1} pos="50% 35%" />
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 6: building her own opportunities
export const BuildQuote: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const table = prog(t, c("table", 8.1) - 1.6, c("table", 8.1) + 0.6, eio), build = c("build", 12.9);
  const bricks = [[0, 0], [1, 0], [2, 0], [3, 0], [0.5, 1], [1.5, 1], [2.5, 1], [1, 2], [2, 2], [1.5, 3]];
  return (
    <Stage hue="ink">
      <Rise at={c("first", 2.3) - 0.2} style={{ position: "absolute", left: 140, top: 150, width: 1040, ...TXT, fontSize: 64, fontWeight: 500 }}>
        At first, we may simply want <GoldWord at={c("first", 2.3) + 0.9}>an opportunity,</GoldWord> <GoldWord at={c("chance", 6.4)}>a chance,</GoldWord> <GoldWord at={c("table", 8.1)}>a place at the table.</GoldWord>
      </Rise>
      <Rise at={c("but_", 10.5) - 0.2} style={{ position: "absolute", left: 140, top: 560, width: 1040, ...TXT, fontSize: 64, fontWeight: 500 }}>
        But eventually we begin thinking about <GoldWord at={build}>what we can build</GoldWord> for ourselves and for others.
      </Rise>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g transform="translate(1520 560)" opacity={1 - prog(t, build - 0.3, build + 0.5)}>
          <rect x={-190} y={-8} width={380} height={16} fill={C.gold} opacity={table} />
          <rect x={-150} y={8} width={14} height={150 * table} fill={C.gold} /><rect x={136} y={8} width={14} height={150 * table} fill={C.gold} />
          {[-250, 250].map((x) => <g key={x} opacity={table}><rect x={x - 38} y={-60 * table} width={76} height={14} fill="rgba(250,238,214,.7)" /><rect x={x - 5} y={-46 * table} width={10} height={170 * table} fill="rgba(250,238,214,.7)" /></g>)}
        </g>
        <g transform="translate(1330 800)">
          {bricks.map(([x, y], i) => { const a = prog(t, build + i * 0.13, build + 0.45 + i * 0.13, eo); return <rect key={i} x={x * 110} y={-(y + 1) * 62 - (1 - a) * 90} width={104} height={56} rx={4} fill={y === 3 ? C.gold : "rgba(214,176,96,.55)"} stroke={C.gold} strokeWidth={2} opacity={a} />; })}
        </g>
      </svg>
    </Stage>
  );
};

export const MemoryLane: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const glow = 0.85 + 0.15 * Math.sin(t * 5);
  return (
    <Stage hue="mauve">
      <Kicker at={c("lane", 1.6) - 1.2} style={{ position: "absolute", left: 0, right: 0, top: 150, textAlign: "center" }} align="center">Los Angeles · jazz</Kicker>
      <div style={{ position: "absolute", left: 0, right: 0, top: 250, textAlign: "center" }}>
        <Mask at={c("lane", 1.6) - 0.6} size={170} italic align="center" color={C.gold} style={{ textShadow: `0 0 ${40 * glow}px rgba(214,176,96,.6)` }}>Marla&apos;s Memory Lane</Mask>
      </div>
      <Rise at={c("jazz", 3.5)} style={{ position: "absolute", left: 0, right: 0, top: 500, textAlign: "center", fontFamily: SANS, fontWeight: 600, fontSize: 34, letterSpacing: 12, color: C.cream, textTransform: "uppercase" }}>A jazz supper club</Rise>
      <Equalizer x={360} y={860} w={1200} h={140} bars={48} at={c("live", 6.3)} />
      <Rise at={c("live", 6.3)} style={{ position: "absolute", left: 0, right: 0, top: 880, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 44, color: C.cream }}>live music and Black cultural life</Rise>
      <div style={{ position: "absolute", left: 0, right: 0, top: 600, display: "flex", justifyContent: "center", gap: 34 }}>
        <Rise at={c("theater", 9.6)} style={{ padding: "16px 34px", border: `1.5px solid ${C.gold}`, borderRadius: 50, fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 5, textTransform: "uppercase", background: "rgba(20,10,22,.5)" }}>Theater</Rise>
        <Rise at={c("spaces", 11.7)} style={{ padding: "16px 34px", border: `1.5px solid ${C.gold}`, borderRadius: 50, fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 5, textTransform: "uppercase", background: "rgba(20,10,22,.5)" }}>Performing arts spaces</Rise>
      </div>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 7: the music behind the laughter
export const Theme227: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const rot = t * 120, a = prog(t, 0.1, 1.2);
  return (
    <Stage hue="plum">
      <Kicker at={0.3} style={{ position: "absolute", left: 140, top: 96 }}>The music</Kicker>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(1380 520) rotate(${rot})`} opacity={a} style={{ filter: "drop-shadow(0 20px 40px rgba(0,0,0,.6))" }}>
          <circle r={330} fill="#140a16" stroke={C.gold} strokeWidth={3} />
          {[300, 270, 240, 210, 180, 150].map((r) => <circle key={r} r={r} fill="none" stroke="rgba(250,238,214,.14)" strokeWidth={2} />)}
          <path d="M -330 0 A 330 330 0 0 1 0 -330" fill="none" stroke="rgba(255,255,255,.18)" strokeWidth={14} />
          <circle r={105} fill={C.gold} /><circle r={9} fill="#140a16" />
          <text y={22} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={62} fill={C.plum} transform={`rotate(${-rot})`}>227</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 140, top: 230, width: 880 }}>
        <Rise at={c("sang", 0.1)} style={{ ...TXT, fontSize: 70 }}>She sang and helped write</Rise>
        <Rise at={c("theme", 2.0) - 0.2} style={{ ...TXT, fontSize: 84, color: C.gold, fontStyle: "italic", marginTop: 14 }}>the theme song for 227</Rise>
      </div>
      <Equalizer x={140} y={820} w={900} h={150} bars={40} at={c("theme", 2.0) + 0.6} />
      <div style={{ position: "absolute", left: 140, top: 870, display: "flex", gap: 24 }}>
        <Rise at={c("recording", 10.6)} style={{ padding: "16px 34px", border: `1.5px solid ${C.gold}`, borderRadius: 50, fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 5, textTransform: "uppercase", background: "rgba(20,10,22,.5)" }}>Recording projects</Rise>
        <Rise at={c("jazz", 13.3)} style={{ padding: "16px 34px", border: `1.5px solid ${C.gold}`, borderRadius: 50, fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 5, textTransform: "uppercase", background: "rgba(20,10,22,.5)" }}>The jazz traditions she loved</Rise>
      </div>
    </Stage>
  );
};

export const NotOnly: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const items: [string, number][] = [["an actress", c("actress", 3.1)], ["a comedian", c("comedian", 5.7)], ["a mother", c("mother", 8.3)], ["a businesswoman", c("business", 10.6)]];
  const g = c("gifts", 13.4), ch = c("choose", 18.7);
  const merge = prog(t, g - 0.2, g + 1.0, eio);
  return (
    <Stage hue="ink">
      <Rise at={c("one", 0.6)} out={c("actress", 3.1) + 0.2} style={{ position: "absolute", left: 140, top: 430, ...TXT, fontSize: 96 }}>She was never <span style={{ color: C.gold, fontStyle: "italic" }}>only one thing.</span></Rise>
      <div style={{ position: "absolute", left: 140, top: 190 }}>
        {items.map(([w, at], i) => (
          <div key={w} style={{ opacity: 1 - merge, translate: `${merge * 40}px ${merge * (i - 1.5) * -10}px` }}><Rise at={at - 0.15} style={{ display: "flex", alignItems: "baseline", gap: 26, height: 150 }}>
            <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 6, color: C.gold, textTransform: "uppercase" }}>not only</span>
            <span style={{ ...TXT, fontSize: 104 }}>{w}</span>
          </Rise></div>
        ))}
      </div>
      <Rise at={g} out={ch - 0.2} style={{ position: "absolute", left: 140, top: 380, width: 1500, ...TXT, fontSize: 112 }}>a woman with <span style={{ color: C.gold, fontStyle: "italic" }}>multiple gifts</span></Rise>
      <Rise at={ch} style={{ position: "absolute", left: 140, top: 380, width: 1500, ...TXT, fontSize: 74, fontWeight: 500 }}>She refused to believe she had to choose <span style={{ color: C.gold, fontStyle: "italic" }}>just one way</span> to express them.</Rise>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 4 }, (_, i) => <circle key={i} cx={1480 + (i % 2) * 90} cy={720 + Math.floor(i / 2) * 90} r={34} fill={C.gold} opacity={prog(t, g + 0.4 + i * 0.2, g + 0.9 + i * 0.2) * 0.9} />)}
      </svg>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 8: a legacy across generations
export const Shows: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const items: [string, number][] = [["The Hughleys", c("hughleys", 2.0)], ["The Fresh Prince of Bel-Air", c("fresh", 3.3)], ["Black-ish", c("blackish", 5.1)], ["This Is Us", c("thisisus", 6.2)]];
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 96 }}>As the decades passed</Kicker>
      <div style={{ position: "absolute", left: 140, top: 150 }}><Mask at={0.3} size={70}>New audiences. Longtime fans.</Mask></div>
      {items.map(([n, at], i) => {
        const a = prog(t, at - 0.3, at + 0.7, eo);
        return (
          <div key={n} style={{ position: "absolute", left: 140 + i * 40, top: 330 + i * 135, width: 1300, height: 112, borderLeft: `6px solid ${C.gold}`, background: "linear-gradient(90deg, rgba(214,176,96,.18), rgba(214,176,96,0))", display: "flex", alignItems: "center", padding: "0 44px", opacity: a, translate: `${(1 - a) * 220}px 0`, ...TXT, fontSize: 64 }}>{n}</div>
        );
      })}
      <Rise at={c("thisisus", 6.2) + 1.0} style={{ position: "absolute", left: 140, top: 910, fontFamily: SERIF, fontStyle: "italic", fontSize: 42, color: C.cream }}>…and other television projects</Rise>
    </Stage>
  );
};

export const AgeRuler: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const X0 = 170, X1 = 1750, ax = (age: number) => X0 + ((X1 - X0) * age) / 95, Y = 700;
  const draw = prog(t, 0.2, 2.0, eio);
  const band = (a: number, b: number, at: number, fill: string, stroke: string) => <rect x={ax(a)} y={Y - 100} width={ax(b) - ax(a)} height={100} fill={fill} stroke={stroke} strokeWidth={2} opacity={prog(t, at, at + 0.7)} />;
  const dec = c("decades", 7.9);
  return (
    <Stage hue="ink">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 96 }}>Her timeline</Kicker>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={X0} y1={Y} x2={X0 + (X1 - X0) * draw} y2={Y} stroke={C.cream} strokeWidth={4} />
        {Array.from({ length: 20 }, (_, i) => i * 5).map((a) => <g key={a} opacity={draw > a / 95 ? 1 : 0}><line x1={ax(a)} y1={Y} x2={ax(a)} y2={Y + (a % 10 === 0 ? 30 : 16)} stroke={C.cream} strokeWidth={3} />{a % 10 === 0 ? <text x={ax(a)} y={Y + 76} textAnchor="middle" fontFamily={SANS} fontWeight={600} fontSize={30} fill={C.cream}>{a}</text> : null}</g>)}
        <text x={X0 - 24} y={Y + 76} textAnchor="end" fontFamily={SANS} fontWeight={600} fontSize={22} letterSpacing={4} fill={C.gold} opacity={draw}>AGE</text>
        {band(13, 19, c("teen", 2.3) - 0.2, "rgba(250,238,214,.10)", "rgba(250,238,214,.4)")}
        {band(40, 49, c("forties", 5.9) - 0.2, "rgba(214,176,96,.4)", C.gold)}
        <path d={`M ${ax(51)} ${Y - 50} L ${ax(95) - 30} ${Y - 50}`} stroke={C.gold} strokeWidth={5} strokeDasharray="6 12" fill="none" style={{ clipPath: `inset(0 ${(1 - prog(t, dec - 0.2, dec + 2.4, eio)) * 100}% 0 0)` }} />
        <path d={`M ${ax(95) - 54} ${Y - 80} L ${ax(95) - 22} ${Y - 50} L ${ax(95) - 54} ${Y - 20}`} fill="none" stroke={C.gold} strokeWidth={5} opacity={prog(t, dec + 2.0, dec + 2.5)} />
      </svg>
      <Rise at={c("teen", 2.3)} style={{ position: "absolute", left: ax(16) - 170, top: Y - 190, width: 340, textAlign: "center", fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: 4, lineHeight: 1.4, color: "rgba(250,238,214,.8)", textTransform: "uppercase" }}>Not a household name as a teenager</Rise>
      <Rise at={c("forties", 5.9)} style={{ position: "absolute", left: ax(44.5) - 200, top: Y - 270, width: 400, textAlign: "center" }}>
        <div style={{ ...TXT, fontSize: 46, color: C.gold }}>Her major breakthrough</div>
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 24, letterSpacing: 5, color: C.cream, textTransform: "uppercase", marginTop: 10 }}>in her forties</div>
      </Rise>
      <Rise at={dec + 0.4} style={{ position: "absolute", left: ax(60), top: Y - 200, width: ax(95) - ax(60) - 10, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 40, lineHeight: 1.25, color: C.cream }}>decades later, her work and her legacy continued</Rise>
      <Rise at={c("reminder", 13.5)} out={c("timeline", 17.7) - 0.3} style={{ position: "absolute", left: 140, top: 860, ...TXT, fontSize: 60, fontWeight: 500, fontStyle: "italic" }}>That is an extraordinary reminder.</Rise>
      <Rise at={c("timeline", 17.7)} style={{ position: "absolute", left: 140, top: 860, width: 1640, ...TXT, fontSize: 58 }}>Our lives do not have to follow <span style={{ color: C.gold, fontStyle: "italic" }}>somebody else&apos;s timeline.</span></Rise>
      <Photo src="photos/L_3816.jpg" x={1480} y={110} w={290} h={285} at={dec + 2.6} z={0.06} pos="50% 30%" />
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 9: it's never too late
export const NinetyFive: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const p = prog(t, c("n95", 0.1) + 0.2, c("n95", 0.1) + 2.6, eio), n = Math.round(95 * p);
  const R = 250, circ = 2 * Math.PI * R;
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 96 }}>It&apos;s never too late</Kicker>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g transform="translate(560 540) rotate(-90)">
          <circle r={R} fill="none" stroke="rgba(250,238,214,.14)" strokeWidth={22} />
          <circle r={R} fill="none" stroke={C.gold} strokeWidth={22} strokeLinecap="round" strokeDasharray={circ} strokeDashoffset={circ * (1 - 0.95 * p)} style={{ filter: `drop-shadow(0 0 14px ${C.gold})` }} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: 160, top: 400, width: 800, textAlign: "center", fontFamily: SERIF, fontWeight: 700, fontSize: 250, color: C.gold }}>{n}</div>
      <div style={{ position: "absolute", left: 1040, top: 330, width: 760 }}>
        <Mask at={0.4} size={78}>At ninety-five,</Mask>
        <Rise at={c("longevity", 4.4) - 3.2} style={{ ...TXT, fontSize: 60, fontWeight: 500, marginTop: 14 }}>her life stands as an example of</Rise>
        <Rise at={c("longevity", 4.4) - 1.4} style={{ ...TXT, fontSize: 72, color: C.gold, fontStyle: "italic", marginTop: 14 }}>longevity, purpose,</Rise>
        <Rise at={c("longevity", 4.4) - 0.4} style={{ ...TXT, fontSize: 72, color: C.gold, fontStyle: "italic" }}>and reinvention.</Rise>
      </div>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 10: the recap
export const Recap: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const roles: [string, string, number][] = [["The little girl", "from Chicago", c("girl", 0.1)], ["The mother", "determined to provide for her children", c("mother", 3.0)], ["The employee", "who held on to her job while pursuing a new career", c("employee", 7.0)], ["The actress", "who discovered her gift in adulthood", c("actress", 12.2)], ["The woman", "who became a star", c("star", 16.4)], ["The creative force", "who continued building opportunities for others", c("creative", 19.6)]];
  const cur = roles.reduce((k, r, i) => (t >= r[2] - 0.2 ? i : k), 0);
  return (
    <Stage hue="plum">
      <Kicker at={0.2} style={{ position: "absolute", left: 140, top: 80 }}>The woman behind those moments</Kicker>
      {roles.map(([a, b, at], i) => {
        const on = i === cur, past = i < cur; const ap = prog(t, at - 0.2, at + 0.7);
        return (
          <div key={a} style={{ position: "absolute", left: 140, top: 160 + i * 138, width: 1000, opacity: ap * (on ? 1 : past ? 0.38 : 1), translate: `${(1 - ap) * 80}px 0`, display: "flex", alignItems: "center", gap: 30 }}>
            <div style={{ width: 16, height: on ? 100 : 54, background: on ? C.gold : "rgba(214,176,96,.5)", transition: "none" }} />
            <div><div style={{ ...TXT, fontSize: on ? 62 : 48, color: on ? C.gold : C.cream }}>{a}</div><div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: on ? 38 : 30, color: C.cream, opacity: 0.9 }}>{b}</div></div>
          </div>
        );
      })}
      <Photo src="photos/L_5670_1934.jpg" x={1220} y={200} w={480} h={600} at={c("girl", 0.1) + 0.2} out={c("mother", 3.0) - 0.2} z={0.05} pos="50% 35%" />
      <Photo src="photos/L_5670_1958.jpg" x={1220} y={200} w={480} h={600} at={c("mother", 3.0) + 0.2} out={c("employee", 7.0) - 0.2} z={0.05} pos="50% 35%" />
      <Photo src="photos/V12_airline.jpg" x={1160} y={200} w={600} h={600} at={c("employee", 7.0) + 0.2} out={c("actress", 12.2) - 0.2} z={0.05} pos="45% 35%" />
      <Photo src="photos/L_5686.jpg" x={1160} y={200} w={600} h={600} at={c("actress", 12.2) + 0.2} out={c("star", 16.4) - 0.2} z={0.05} pos="50% 25%" />
      <Photo src="photos/L_5666.jpg" x={1160} y={200} w={600} h={600} at={c("star", 16.4) + 0.2} out={c("creative", 19.6) - 0.2} z={0.05} pos="50% 30%" />
      <Photo src="photos/L_5688.jpg" x={1160} y={200} w={600} h={600} at={c("creative", 19.6) + 0.2} z={0.05} pos="50% 30%" />
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ chapter 11: the HOPE reflection
export const HopeIntro: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const words: [string, number][] = [["grow", c("grow", 8.3)], ["change", c("change", 11.1)], ["begin again", c("again", 14.9)], ["dream new dreams", c("dream", 17.8)]];
  const cur = words.reduce((k, w, i) => (t >= w[1] - 0.2 ? i : k), -1);
  const seasons = prog(t, c("season", 5.7) - 1.5, c("season", 5.7) + 0.4);
  const ring = interpolate(t, [c("season", 5.7), c("season", 5.7) + 2.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: eio });
  return (
    <Stage hue="mauve" mark={false}>
      <Rise at={0.2} style={{ position: "absolute", left: 140, top: 100 }}><HopeMark w={340} /></Rise>
      <Rise at={0.6} style={{ position: "absolute", left: 140, top: 270, width: 1100, ...TXT, fontSize: 60, fontWeight: 500 }}>At HOPE, we celebrate women who remind us that life is not defined by <span style={{ color: C.gold, fontStyle: "italic" }}>a single season.</span></Rise>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g transform="translate(1530 380)" opacity={seasons}>
          {[0, 1, 2, 3].map((i) => <path key={i} d={`M 0 0 L ${150 * Math.cos((i * Math.PI) / 2)} ${150 * Math.sin((i * Math.PI) / 2)} A 150 150 0 0 1 ${150 * Math.cos(((i + 1) * Math.PI) / 2)} ${150 * Math.sin(((i + 1) * Math.PI) / 2)} Z`} fill={["#d6b060", "#9c3d70", "#faeed6", "#6a2a62"][i]} opacity={0.25 + 0.45 * (ring > i / 4 ? 1 : 0)} stroke={C.ink} strokeWidth={3} />)}
        </g>
      </svg>
      {words.map(([w, at], i) => (
        <Rise key={w} at={at - 0.1} out={i < words.length - 1 ? words[i + 1][1] - 0.2 : undefined} style={{ position: "absolute", left: 140, top: 640, width: 1640 }}>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: C.cream, textTransform: "uppercase", marginBottom: 16 }}>We are allowed to</div>
          <div style={{ ...TXT, fontSize: 150, color: C.gold, fontStyle: "italic" }}>{w}.</div>
        </Rise>
      ))}
      {cur < 0 ? null : null}
    </Stage>
  );
};

export const WhatIf: React.FC<{ cues?: Cues; idx?: number }> = ({ cues, idx = 1 }) => {
  const { t, dur } = useClock();
  const lines: Record<number, React.ReactNode> = {
    1: <>What if the dream you&apos;ve been carrying <span style={{ color: C.gold, fontStyle: "italic" }}>is still waiting for you?</span></>,
    2: <>What if the opportunity you thought you missed <span style={{ color: C.gold, fontStyle: "italic" }}>is simply arriving in a different season?</span></>,
    3: <>What if the woman you are becoming <span style={{ color: C.gold, fontStyle: "italic" }}>has even more to offer than the woman you once were?</span></>,
  };
  const a = prog(t, 0.2, 1.4);
  const orb = (cx: number, cy: number, r: number, o: number) => <circle cx={cx} cy={cy} r={r} fill="url(#og)" opacity={o} />;
  return (
    <Stage hue="mauve" mark={false}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <defs><radialGradient id="og"><stop offset="0" stopColor={C.gold} stopOpacity=".7" /><stop offset="1" stopColor={C.gold} stopOpacity="0" /></radialGradient></defs>
        {idx === 1 ? <>{orb(1530, 540, 230 + 25 * Math.sin(t * 2), a)}<circle cx={1500} cy={540} r={40} fill={C.gold} opacity={a} /></> : null}
        {idx === 2 ? <g transform={`translate(1500 540) rotate(${t * 25})`} opacity={a}>{[0, 1, 2, 3].map((i) => <circle key={i} cx={Math.cos((i * Math.PI) / 2) * 150} cy={Math.sin((i * Math.PI) / 2) * 150} r={64} fill={["#d6b060", "#9c3d70", "#faeed6", "#6a2a62"][i]} opacity={0.8} />)}</g> : null}
        {idx === 3 ? <g transform="translate(1500 540)" opacity={a}><circle r={90 + 30 * prog(t, 1, dur - 0.5, eio)} fill="none" stroke={C.cream} strokeWidth={3} strokeDasharray="10 12" /><circle r={180 + 50 * prog(t, 1, dur - 0.5, eio)} fill="none" stroke={C.gold} strokeWidth={5} /><circle r={42} fill={C.gold} /></g> : null}
      </svg>
      <Rise at={0.1} style={{ position: "absolute", left: 140, top: 130 }}><HopeMark w={260} /></Rise>
      <Rise at={0.3} style={{ position: "absolute", left: 140, top: 330, width: 1080, ...TXT, fontSize: 72, fontWeight: 500 }}>{lines[idx]}</Rise>
    </Stage>
  );
};

// ------------------------------------------------------------------------------------------------ closing
export const Closing: React.FC<{ cues?: Cues }> = ({ cues }) => {
  const { t, dur } = useClock(); const c = (n: string, f: number) => cue(cues, n, f);
  const lock = Math.max(c("legacy", 3.4) + 3.5, 8);
  return (
    <Stage hue="plum" mark={false}>
      <Photo src="photos/L_5664.jpg" x={1290} y={110} w={470} h={700} at={c("story", 0.5) + 0.8} z={0.07} pos="50% 18%" out={lock - 0.4} />
      <Rise at={c("story", 0.5)} out={lock - 0.4} style={{ position: "absolute", left: 140, top: 250, width: 1100, whiteSpace: "nowrap", ...TXT, fontSize: 84 }}>Every woman has a story.</Rise>
      <Rise at={c("legacy", 3.4)} out={lock - 0.4} style={{ position: "absolute", left: 140, top: 470, width: 1100, ...TXT, fontSize: 76, fontStyle: "italic", color: C.gold }}>And some stories become a legacy.</Rise>
      <Rise at={lock} style={{ position: "absolute", left: 0, right: 0, top: 330, display: "flex", flexDirection: "column", alignItems: "center", gap: 40 }}>
        <Img src={staticFile("brand/ICONIC_logo_horizontal_for-dark-bg.png")} style={{ width: 900 }} />
        <Rule at={lock + 0.3} w={420} />
        <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 54, color: C.cream }}>A legacy of laughter, courage, and reinvention</div>
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: 14, color: C.gold, textTransform: "uppercase" }}>Bold. Brilliant. Beautiful.</div>
      </Rise>
    </Stage>
  );
};
