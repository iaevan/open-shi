// The screen-print scenes (chapter 4).  A poster is a run of pulls; each pull is printed once, and the film drags the squeegee
// across it on the word.
import * as K from './silk_press.js';
import { W, H, canvas, image, json, clamp, eio, eo, ss, seg, mulberry, spaced } from './util.js';
import { P, lerp, put, slam, rise, textSprite } from './kit.js';
import { frameAt } from './scenes_dot.js';

const S = K.S, PAPER = K.PAPER;
const PLUM = '#3a1230', MAG = '#B2206F', GOLD = '#E2B457', SAND = '#EBC878', CREAM = '#F6E7C6', TEAL = '#2C7E86', DARK = '#2a0f22';
let tex = null;
const TEX = () => tex || (tex = S.makeTextures(PAPER));
const table = (() => {
  let c = null;
  return () => {
    if (c) return c;
    c = canvas(); const x = c.getContext('2d'), r = mulberry(5);
    const gr = x.createRadialGradient(W / 2, H * 4 / 9, 200, W / 2, H / 2, 1300); gr.addColorStop(0, '#3a1c36'); gr.addColorStop(1, '#150a14'); x.fillStyle = gr; x.fillRect(0, 0, W, H);
    for (let i = 0; i < 2600; i++) { const px = r() * W, py = r() * H; x.strokeStyle = r() < .5 ? 'rgba(255,225,200,.05)' : 'rgba(0,0,0,.16)'; x.lineWidth = .6 + r() * 1.6; x.beginPath(); x.moveTo(px, py); x.lineTo(px + 40 + r() * 190, py + (r() - .5) * 3); x.stroke(); }
    for (let i = 0; i < 26; i++) { const px = r() * W, py = r() * H, s = 6 + r() * 34; x.fillStyle = ['#B2206F', '#D6B060', '#FAEED6', '#2C7E86'][i % 4]; x.globalAlpha = .12 + r() * .2; x.beginPath(); x.ellipse(px, py, s, s * (.35 + r() * .5), r() * 3, 0, 7); x.fill(); } x.globalAlpha = 1;
    return c;
  };
})();

// ---------- the parts a pull can print ----------
const ink = (part, color, o = {}) => s => S.ink(s, part, { color, ...o });
const box = (x, y, w, h, color, o) => ink(K.shape(S.rectPath(x, y, w, h)), color, o);
const disc = (x, y, r, color, o) => ink(K.shape(S.circlePath(x, y, r)), color, o);
const path = (fn, color, o) => { const p = new Path2D(); fn(p); return ink(K.shape(p), color, o); };
/** type as an ink, shrunk to fit maxW */
function word(str, x, y, size, color, o = {}) {
  const probe = canvas(4, 4).getContext('2d'), fam = o.fam || 'Shoulders', weight = fam === 'Shoulders' ? 900 : 700, track = o.track ?? (fam === 'Montserrat' ? size * .28 : 2);
  const width = n => { probe.font = `${weight} ${n}px ${fam}`; return [...str].reduce((a, c) => a + probe.measureText(c).width, 0) + track * (str.length - 1); };
  let n = size; while (o.maxW && width(n) > o.maxW) n -= 3;
  return ink(K.type(str, x, y, `${weight} ${n}px ${fam}`, { track, align: o.align }), color, o);
}
const inks = (sep, rect, from, to, reg = [1, 0]) => s => { const [x, y, w, h] = rect; for (let i = from; i < Math.min(to, sep.layers.length); i++) s.drawImage(sep.layers[i], x + reg[0] * (i % 2 ? 1 : -1), y + reg[1], w, h); };
/** a whole portrait in three pulls, between two times */
const portraitPulls = (sep, rect, t0, t1) => { const n = sep.inks.length, cut = [0, 3, 6, n]; return [0, 1, 2].map(i => ({ at: lerp(t0, t1, i / 3), color: sep.inks[cut[i + 1] - 1], draw: inks(sep, rect, cut[i], cut[i + 1]) })); };
const sunRays = (x, y, color, field, n = 26) => { const p = new Path2D(); for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + i / n * Math.PI * 2, b = a + Math.PI / n * .86; p.moveTo(x, y); p.lineTo(x + 2200 * Math.cos(a), y + 2200 * Math.sin(a)); p.lineTo(x + 2200 * Math.cos(b), y + 2200 * Math.sin(b)); p.closePath(); }
  const f = S.rectPath(...field); return s => S.ink(s, { paint: (g, col) => { g.save(); g.clip(f); g.fillStyle = col; g.fill(p); g.restore(); } }, { color, reg: [2, 1] }); };

/** pulls: [{at, draw(sheet ctx), dir?, color?, d?}] in print order.  Returns a sheet drawn as it stands at time t. */
function poster(pulls, o = {}) {
  const [w, h] = o.size || [K.SHEET[2], K.SHEET[3]];
  const list = [...pulls].sort((a, b) => a.at - b.at), raw = [], done = [];
  const rawState = i => {
    if (!raw[i]) { const c = canvas(w, h), s = c.getContext('2d'); if (i === 0) S.paperSheet(s, TEX(), 0, 0, w, h); else { s.drawImage(rawState(i - 1), 0, 0); list[i - 1].draw(s); } raw[i] = c; }
    return raw[i];
  };
  const state = i => {
    if (!done[i]) {
      const c = canvas(w, h), s = c.getContext('2d'); s.drawImage(rawState(i), 0, 0); S.inkFinish(s, TEX(), 0, 0, w, h, .6, .8);
      s.strokeStyle = 'rgba(30,12,24,.7)'; s.lineWidth = 1.6; for (const [x, y] of [[24, 24], [w - 24, 24], [24, h - 24], [w - 24, h - 24]]) { s.beginPath(); s.arc(x, y, 8, 0, 7); s.moveTo(x - 15, y); s.lineTo(x + 15, y); s.moveTo(x, y - 15); s.lineTo(x, y + 15); s.stroke(); }
      done[i] = c;
    }
    return done[i];
  };
  /** place: {x, y (centre), sc, rot} */
  return (g, t, place = {}) => {
    const x = place.x ?? W / 2, y = place.y ?? H / 2, sc = place.sc ?? 1;
    g.save(); g.translate(x, y); g.rotate(place.rot || 0); g.scale(sc, sc); g.translate(-w / 2, -h / 2);
    g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 44; g.shadowOffsetX = 14; g.shadowOffsetY = 24; g.fillStyle = PAPER; g.fillRect(0, 0, w, h); g.restore();
    let n = 0; while (n < list.length && t >= list[n].at + (list[n].d ?? .5)) n++;
    g.drawImage(state(n), 0, 0);
    let pull = null;
    for (let i = n; i < list.length; i++) {
      const q = clamp((t - list[i].at + .12) / (list[i].d ?? .5)); if (q <= 0) break;
      const dir = list[i].dir || (i % 2 ? 'right' : 'down'), e = eio(q);
      g.save(); g.clip(S.wipeRegion([0, 0, w, h], dir, e, i + 3, 34)); g.drawImage(state(i + 1), 0, 0); g.restore();
      pull = { dir, e, color: list[i].color || PLUM, i };
    }
    if (pull && pull.e < 1) {
      const d = pull.dir, f = S.wipeFront([0, 0, w, h], d, pull.e, 34);
      const [a, b, lead] = d === 'down' ? [[-34, f], [w + 34, f], [0, 1]] : [[f, -24], [f, h + 24], [1, 0]];
      S.squeegee(g, a, b, lead, { color: pull.color, roll: t, scale: 1.25, bead: 30, seed: 4 });
    }
    g.restore();
  };
}
const bg = (g, t, sh) => { const z = 1 + .03 * seg(t, sh.t0, sh.t1); g.drawImage(table(), W / 2 * (1 - z), H / 2 * (1 - z), W * z, H * z); };
const settle = (sh, t, from = .93, to = 1.0, rot = -.012) => ({ sc: lerp(from, to, eo(seg(t, sh.t0, sh.t1))), rot: rot * (1 - eo(seg(t, sh.t0, sh.t0 + 1.4))) });

// ---------- Rabbit, pulled ink by ink ----------
async function rabbit(p, sh) {
  const sep = await K.separation('rabbit'), R = [88, 20, 684, 912], x = 836, field = [36, 36, 1548, 896];
  const [t0, tName, tEnd] = p.t;
  const draw = poster([
    { at: t0, color: GOLD, draw: s => { box(...field, GOLD)(s); sunRays(430, 300, SAND, field)(s); }, dir: 'right' },
    { at: p.year - .1, color: PLUM, draw: s => { word('2017', x + 2, 900, 246, CREAM, { reg: [8, 6], track: 10 })(s); word('2017', x + 2, 900, 246, PLUM, { track: 10 })(s); } },
    { at: p.year + .7, color: MAG, draw: disc(430, 300, 292, MAG, { reg: [-2, 1] }) },
    ...portraitPulls(sep, R, p.year + 1.3, tName - .3),
    { at: tName - .75, color: PLUM, draw: s => { word('MS. PAT', x + 8, 190, 52, PLUM, { fam: 'Montserrat', track: 22 })(s); box(x + 8, 216, 700, 10, PLUM)(s); } },
    { at: tName - .12, color: MAG, draw: word('RABBIT', x - 4, 520, 286, MAG, { reg: [9, 7] }) },
    { at: tName + .3, color: DARK, draw: word('RABBIT', x - 4, 520, 286, DARK) },
    { at: tEnd - .25, color: PLUM, draw: s => { box(x + 8, 568, 700, 96, PLUM)(s); word('A MEMOIR', x + 358, 635, 54, CREAM, { fam: 'Montserrat', track: 20, align: 'center' })(s); } },
  ]);
  return { draw(g, t) { bg(g, t, sh); draw(g, t, settle(sh, t, .94, 1.0)); } };
}

// ---------- the book, a longer form ----------
async function sbook(p, sh) {
  const sep = await K.separation('rabbit'), field = [36, 36, 1548, 896];
  const page = (x, dir) => path(q => { q.moveTo(810, 380); q.bezierCurveTo(810 + dir * 160, 310, 810 + dir * 420, 320, 810 + dir * 640, 372); q.lineTo(810 + dir * 640, 860); q.bezierCurveTo(810 + dir * 420, 808, 810 + dir * 160, 800, 810, 868); q.closePath(); }, CREAM);
  const lines = dir => s => { for (let i = 0; i < 9; i++) { const y = 440 + i * 42, a = dir > 0 ? 880 : 640, len = i === 8 ? 260 : 500; box(dir > 0 ? a : 230, y, len, 9, PLUM, { alpha: .75 })(s); } };
  const draw = poster([
    { at: sh.t0 - .3, color: TEAL, draw: s => { box(...field, TEAL)(s); sunRays(810, 620, '#3b8d95', field, 34)(s); }, dir: 'right' },
    { at: sh.t0 + .35, color: PLUM, draw: s => { path(q => { q.moveTo(140, 390); q.bezierCurveTo(400, 320, 640, 330, 810, 392); q.bezierCurveTo(980, 330, 1220, 320, 1480, 390); q.lineTo(1480, 890); q.bezierCurveTo(1200, 832, 960, 836, 810, 896); q.bezierCurveTo(660, 836, 420, 832, 140, 890); q.closePath(); }, PLUM)(s); } },
    { at: sh.t0 + .8, color: CREAM, draw: s => { page(810, -1)(s); page(810, 1)(s); } },
    { at: p.cue[0] - .15, color: DARK, draw: s => { lines(1)(s); inks(sep, [306, 420, 300, 400], 0, 9)(s); } },
    { at: p.cue[0] + .5, color: MAG, draw: word('HER LIFE, TO READERS', 810, 150, 62, CREAM, { fam: 'Montserrat', align: 'center' }) },
    { at: p.cue[1] - .1, color: DARK, draw: s => { word('A SUSTAINED FORM', 816, 300, 150, MAG, { align: 'center', maxW: 1420, reg: [8, 6] })(s); word('A SUSTAINED FORM', 810, 296, 150, CREAM, { align: 'center', maxW: 1420 })(s); } },
  ]);
  return { draw(g, t) { bg(g, t, sh); draw(g, t, settle(sh, t, 1.0, 1.05, .012)); } };
}

// ---------- beyond the length of a set ----------
async function stime(p, sh) {
  const sep = await K.separation(p.photo), field = [36, 36, 1548, 896], cx = 1150, cy = 560;
  const draw = poster([
    { at: sh.t0 - .3, color: '#E99262', draw: s => { box(...field, '#E99262')(s); }, dir: 'right' },
    { at: sh.t0 + .25, color: PLUM, draw: s => { disc(430, 520, 330, PLUM)(s); } },
    ...portraitPulls(sep, [130, 132, 600, 800], sh.t0 + .5, sh.t0 + 1.7),
    { at: sh.t0 + 1.0, color: CREAM, draw: s => { disc(cx, cy, 300, CREAM)(s); path(q => { for (let i = 0; i < 60; i++) { const a = i / 60 * 6.2832, r0 = i % 5 ? 262 : 232, w = i % 5 ? .006 : .014; q.moveTo(cx + Math.cos(a - w) * r0, cy + Math.sin(a - w) * r0); q.lineTo(cx + Math.cos(a - w) * 282, cy + Math.sin(a - w) * 282); q.lineTo(cx + Math.cos(a + w) * 282, cy + Math.sin(a + w) * 282); q.lineTo(cx + Math.cos(a + w) * r0, cy + Math.sin(a + w) * r0); q.closePath(); } }, PLUM)(s); } },
    { at: p.cue[0] - .15, color: MAG, draw: word('BEYOND', 1150, 200, 190, PLUM, { align: 'center' }) },
    { at: p.cue[1] - .2, color: PLUM, draw: word('THE TIME OF A SET', 1150, 930, 74, PLUM, { align: 'center', maxW: 760 }) },
  ]);
  return { draw(g, t) {
    bg(g, t, sh);
    const place = settle(sh, t, .95, 1.0); draw(g, t, place);
    if (t > sh.t0 + 1.4) {
      const u = (t - sh.t0 - 1.4) / Math.max(1, p.cue[1] - sh.t0 - 1.4), sc = place.sc;
      g.save(); g.translate(W / 2, H / 2); g.rotate(place.rot); g.scale(sc, sc); g.translate(cx - 810, cy - 484);
      g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(178,32,111,.8)'; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 215, -Math.PI / 2, -Math.PI / 2 + Math.min(1, u) * 6.2832); g.fill();
      if (u > 1) { g.fillStyle = 'rgba(58,18,48,.75)'; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 215, -Math.PI / 2, -Math.PI / 2 + Math.min(1, (u - 1) * 1.6) * 6.2832); g.fill(); }
      g.globalCompositeOperation = 'source-over'; g.rotate(-Math.PI / 2 + u * 6.2832); g.fillStyle = DARK; g.fillRect(-30, -9, 250, 18); g.beginPath(); g.arc(0, 0, 26, 0, 7); g.fill();
      g.restore();
    }
  } };
}

// ---------- the television set, with the programme playing in it ----------
async function stv(p, sh) {
  const field = [36, 36, 1548, 896], scr = [250, 150, 1120, 630];
  const draw = poster([
    { at: sh.t0 - .5, color: MAG, draw: s => { box(...field, MAG)(s); sunRays(810, 465, '#c13a80', field, 30)(s); }, dir: 'right' },
    { at: sh.t0 - .15, color: PLUM, draw: s => { path(q => q.roundRect(170, 90, 1280, 760, 54), PLUM)(s); path(q => { q.moveTo(560, 848); q.lineTo(500, 920); q.lineTo(560, 920); q.lineTo(640, 848); q.moveTo(1060, 848); q.lineTo(1120, 920); q.lineTo(1060, 920); q.lineTo(980, 848); }, PLUM)(s); box(scr[0] - 18, scr[1] - 18, scr[2] + 36, scr[3] + 36, DARK)(s); for (let i = 0; i < 2; i++) disc(1412, 640 + i * 90, 24, GOLD)(s); } },
  ]);
  const words = p.words.map(([s, at], i) => ({ spr: textSprite(s, '900 #px Shoulders', i ? 96 : 66, { color: CREAM, under: DARK, track: 3 }), at }));
  await frameAt(p.clip, Math.round(p.src * 30));
  return { async draw(g, t) {
    bg(g, t, sh);
    const z = lerp(.97, 1.05, eio(seg(t, sh.t0, sh.t1)));
    draw(g, t, { sc: z });
    const q = eo(P(t, sh.t0 + .05, .35)), [x, y, w, h] = scr, X = 960 + (x - 810) * z, Y = 540 + (y - 484) * z;
    const im = await frameAt(p.clip, Math.round((p.src + (t - sh.t0)) * 30));
    g.save(); g.beginPath(); g.roundRect(X, Y, w * z, h * z, 26); g.clip(); g.globalAlpha = q; g.drawImage(im, X, Y, w * z, h * z); g.globalAlpha = 1;
    g.fillStyle = 'rgba(0,0,0,.08)'; for (let k = Y; k < Y + h * z; k += 6) g.fillRect(X, k, w * z, 2); g.restore();
    g.fillStyle = `rgba(42,15,34,${.94 * eo(P(t, words[0].at - .1, .2))})`; g.fillRect(960 - words[0].spr.textW / 2 - 34, 26, words[0].spr.textW + 68, 92);
    slam(g, words[0].spr, 960, 73, t, words[0].at, { shadow: 0 });
    g.fillStyle = `rgba(42,15,34,${.92 * eo(P(t, words[1].at - .1, .2))})`; g.fillRect(960 - words[1].spr.textW / 2 - 40, 925, words[1].spr.textW + 80, 130);
    slam(g, words[1].spr, 960, 990, t, words[1].at, { shadow: 0 });
  } };
}

// ---------- the show: its key art as supplied, its name pulled beside it ----------
async function skeyart(p, sh) {
  const art = await image('media/p/K01.jpg'), size = [920, 960], field = [30, 30, 860, 900];
  const draw = poster([
    { at: sh.t0 - .3, color: GOLD, draw: s => { box(...field, GOLD)(s); sunRays(460, 480, SAND, field)(s); }, dir: 'down' },
    { at: sh.t0 + .25, color: PLUM, draw: word('THE', 460, 160, 82, PLUM, { fam: 'Montserrat', align: 'center', track: 34 }) },
    { at: p.cue[0] - .55, color: MAG, draw: s => { word('MS. PAT', 468, 392, 250, MAG, { align: 'center', maxW: 780, reg: [8, 6] })(s); word('MS. PAT', 460, 388, 250, DARK, { align: 'center', maxW: 780 })(s); } },
    { at: p.cue[0] - .05, color: DARK, draw: word('SHOW', 460, 620, 250, DARK, { align: 'center', maxW: 780 }) },
    { at: p.cue[1] - .2, color: PLUM, draw: s => { box(90, 672, 740, 82, PLUM)(s); word('DRAWN FROM HER LIFE', 460, 728, 42, CREAM, { fam: 'Montserrat', align: 'center', maxW: 680, track: 8 })(s); } },
    { at: p.cue[2] - .2, color: MAG, draw: word('A FAMILY SITCOM', 460, 870, 92, MAG, { align: 'center', maxW: 780 }) },
  ], { size });
  const s = 960 / art.height, aw = Math.round(art.width * s), card = canvas(aw + 40, 1000), c = card.getContext('2d');
  c.fillStyle = '#FBF7EC'; c.fillRect(0, 0, card.width, card.height); c.drawImage(art, 20, 20, aw, 960);
  return { draw(g, t) {
    bg(g, t, sh);
    const q = eo(P(t, sh.t0, .6)), z = 1 + .03 * seg(t, sh.t0, sh.t1);
    put(g, card, 500 - (1 - q) * 120, 540, { sc: z, rot: -.016, shadow: 44 });
    draw(g, t, { x: 1345, y: 540, sc: z, rot: .012 });
  } };
}

// ---------- one story in separate inks, then brought into register ----------
async function sexplode(p, sh) {
  const sep = await K.separation(p.sep), n = sep.inks.length;
  const sheets = Array.from({ length: n }, (_, i) => { const c = canvas(450, 600), g = c.getContext('2d'); g.drawImage(sep.layers[i], 0, 0, 450, 600); return c; });
  const under = canvas(450, 600), u = under.getContext('2d'); S.paperSheet(u, TEX(), 0, 0, 450, 600);
  const words = p.words.map(([s, at], i) => ({ spr: textSprite(s, '900 #px Shoulders', i ? 100 : 96, { color: i ? GOLD : CREAM, under: MAG, track: 3 }), at }));
  return { draw(g, t) {
    bg(g, t, sh);
    const join = eio(seg(t, p.words[1][1] - .25, p.words[1][1] + 1.1)), fan = eo(seg(t, sh.t0, sh.t0 + 1.0));
    const cy = 590;
    for (let i = 0; i < n; i++) {
      const sx = 190 + i * (1540 / (n - 1)), sy = cy + Math.sin(i * 1.7 + t * .9) * 14, x = lerp(960, lerp(sx, 960, join), fan), y = lerp(cy, lerp(sy, cy, join), fan), r = lerp((i - (n - 1) / 2) * .05, 0, join);
      if (join < .999 || i === 0) { g.globalAlpha = 1 - (i ? join : 0) * .999; put(g, under, x, y, { rot: r, sc: lerp(.62, 1.28, join), shadow: 24 }); g.globalAlpha = 1; }
      put(g, sheets[i], x, y, { rot: r, sc: lerp(.62, 1.28, join) });
    }
    slam(g, words[0].spr, 960, 105, t, words[0].at, { shadow: 0, alpha: 1 - P(t, p.words[1][1] - .3, .3) });
    slam(g, words[1].spr, 960, 105, t, words[1].at + .1, { shadow: 0 });
  } };
}

// ---------- what a scene needs ----------
async function swords(p, sh) {
  const art = await image('media/p/D05.jpg'), size = [1620, 968];
  const rows = [[TEAL, CREAM], [MAG, CREAM], [GOLD, PLUM]];
  const draw = poster([
    { at: sh.t0 - .3, color: PLUM, draw: box(36, 36, 1548, 896, PLUM), dir: 'right' },
    { at: sh.t0 + .2, color: CREAM, draw: word(p.head, 1200, 190, 70, CREAM, { fam: 'Montserrat', align: 'center', maxW: 660 }) },
    ...p.words.map(([s, at], i) => ({ at: at - .18, color: rows[i][0], dir: 'right', draw: q => { box(860, 260 + i * 222, 700, 178, rows[i][0], { reg: [3, 2] })(q); word(s, 1210, 388 + i * 222, 122, rows[i][1], { align: 'center', maxW: 640 })(q); } })),
  ], { size });
  const w = 740, h = Math.round(w * art.height / art.width), card = canvas(w + 36, h + 36), c = card.getContext('2d');
  c.fillStyle = '#FBF7EC'; c.fillRect(0, 0, card.width, card.height); c.drawImage(art, 18, 18, w, h);
  return { draw(g, t) {
    bg(g, t, sh); const place = settle(sh, t, .97, 1.02); draw(g, t, place);
    const q = eo(P(t, sh.t0 + .2, .5)); put(g, card, 560, 560 + (1 - q) * 60, { alpha: q, rot: -.022, shadow: 30, sc: place.sc });
  } };
}

// ---------- a remembered event, shaped larger ----------
async function sgrow(p, sh) {
  const sep = await K.separation(p.sep), field = [36, 36, 1548, 896];
  const draw = poster([
    { at: sh.t0 - .4, color: TEAL, draw: s => { box(...field, TEAL)(s); sunRays(460, 430, '#3b8d95', field)(s); }, dir: 'right' },
    { at: sh.t0 - .1, color: CREAM, draw: disc(460, 460, 330, CREAM) },
    ...portraitPulls(sep, [140, 92, 630, 840], sh.t0 + .1, sh.t0 + 1.2),
    { at: p.words[0][1] - .1, color: PLUM, draw: s => { word('A REMEMBERED', 1170, 300, 120, CREAM, { align: 'center', maxW: 740 })(s); word('EVENT', 1170, 440, 150, CREAM, { align: 'center' })(s); } },
    { at: p.words[1][1] - .1, color: MAG, draw: s => { box(790, 540, 760, 320, MAG, { reg: [4, 3] })(s); word('A LARGER', 1170, 680, 140, CREAM, { align: 'center', maxW: 700 })(s); word('NARRATIVE', 1170, 824, 140, CREAM, { align: 'center', maxW: 700 })(s); } },
  ]);
  return { draw(g, t) { bg(g, t, sh); const q = eio(seg(t, p.words[0][1], p.words[1][1] + .8)); draw(g, t, { sc: lerp(.56, 1.04, q), rot: lerp(-.05, 0, q) }); } };
}

// ---------- the other format ----------
async function ssettles(p, sh) {
  const sep = await K.separation(p.sep), field = [36, 36, 1548, 896];
  const gavel = color => path(q => { const m = new DOMMatrix().translate(1330, 790).rotate(-28); const add = (x, y, w, h) => { const r = new Path2D(); r.rect(x, y, w, h); q.addPath(r, m); }; add(-150, -70, 190, 120); add(-175, -80, 26, 140); add(38, -80, 26, 140); add(-72, 50, 36, 190); }, color);
  const draw = poster([
    { at: sh.t0 - .3, color: CREAM, draw: s => { box(...field, '#B9A2CE')(s); sunRays(430, 420, '#c9b6da', field)(s); }, dir: 'right' },
    { at: sh.t0 + .2, color: PLUM, draw: disc(430, 470, 340, PLUM) },
    ...portraitPulls(sep, [130, 92, 630, 840], sh.t0 + .45, p.cue[1] - .5),
    { at: p.cue[0] - .1, color: PLUM, draw: word('HER WORK EXTENDS', 1150, 160, 50, PLUM, { fam: 'Montserrat', align: 'center', maxW: 720 }) },
    { at: p.cue[1] - .25, color: DARK, draw: s => { word('MS. PAT', 1158, 372, 230, CREAM, { align: 'center', reg: [8, 6] })(s); word('MS. PAT', 1150, 368, 230, PLUM, { align: 'center' })(s); } },
    { at: p.cue[1] + .25, color: MAG, draw: s => { box(790, 420, 720, 190, PLUM)(s); word('SETTLES IT', 1150, 566, 160, GOLD, { align: 'center', maxW: 660 })(s); } },
    { at: p.cue[2] + .2, color: GOLD, draw: s => { gavel(PLUM)(s); box(1150, 900, 330, 34, PLUM)(s); } },
  ]);
  return { draw(g, t) { bg(g, t, sh); draw(g, t, settle(sh, t, .95, 1.03, .012)); } };
}

// ---------- the wall of prints ----------
async function threePrints(t0) {
  const [a, b, c] = await Promise.all(['rabbit', 'h05', 'h11'].map(K.separation)), size = [720, 940], field = [28, 28, 664, 884];
  const one = (sep, back, ray, title, sub, tc, at) => poster([
    { at, color: back, draw: s => { box(...field, back)(s); sunRays(360, 330, ray, field, 22)(s); }, dir: 'down' },
    ...portraitPulls(sep, [120, 40, 480, 640], at + .15, at + .75),
    { at: at + .8, color: tc, draw: s => { box(28, 660, 664, 252, tc)(s); word(title, 360, 800, 118, CREAM, { align: 'center', maxW: 600 })(s); word(sub, 360, 872, 36, CREAM, { fam: 'Montserrat', align: 'center', maxW: 600, track: 8 })(s); } },
  ], { size });
  return [one(a, GOLD, SAND, 'RABBIT', 'A MEMOIR', PLUM, t0[0]), one(b, TEAL, '#3b8d95', 'THE MS. PAT SHOW', 'FAMILY SITCOM', MAG, t0[1]), one(c, '#B9A2CE', '#c9b6da', 'SETTLES IT', 'MS. PAT', DARK, t0[2])];
}
async function swall(p, sh) {
  const grow = p.mode === 'grow';
  const prints = await threePrints(grow ? [sh.t0 - .9, sh.t0 + .5, p.cue[0] + .2] : [sh.t0 - 3, sh.t0 - 3, sh.t0 - 3]);
  const caps = (grow ? ['ONE STORY', 'ACROSS PLATFORMS'] : ['BOOKS', 'AND RECURRING PROGRAMS']).map((s, i) => textSprite(s, '900 #px Shoulders', 78, { color: i ? GOLD : CREAM, under: MAG, track: 4 }));
  return { draw(g, t) {
    bg(g, t, sh);
    const u = eio(seg(t, sh.t0, sh.t1));
    const z = grow ? lerp(1.18, .84, u) : lerp(1.08, 1.0, u), pan = grow ? lerp(330, 0, u) : lerp(560, -560, u);
    g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2 + pan, -H / 2);
    prints.forEach((draw, i) => draw(g, t, { x: 960 + (i - 1) * (grow ? 690 : 900), y: 520 + (i === 1 ? -18 : 14), sc: .9, rot: (i - 1) * .018 }));
    g.restore();
    const at = grow ? [p.cue[0], p.cue[1]] : [p.cue[0], p.cue[1]];
    g.fillStyle = `rgba(16,8,16,${.82 * eo(P(t, at[0] - .1, .3))})`; g.fillRect(0, 962, W, 118);
    if (grow) { if (t < at[1] - .12) rise(g, caps[0], 960, 1022, t, at[0]); else slam(g, caps[1], 960, 1022, t, at[1], { shadow: 0 }); }
    else { slam(g, caps[0], 560, 1022, t, at[0], { shadow: 0 }); slam(g, caps[1], 1280, 1022, t, at[1], { shadow: 0 }); }
  } };
}

// ---------- from the stage outward ----------
async function sstage(p, sh) {
  const sep = await K.separation(p.sep), field = [36, 36, 1548, 896];
  const draw = poster([
    { at: sh.t0 - .3, color: DARK, draw: box(...field, DARK), dir: 'right' },
    { at: sh.t0 + .15, color: GOLD, draw: path(q => { q.moveTo(360, 36); q.lineTo(520, 36); q.lineTo(860, 932); q.lineTo(40, 932); q.closePath(); }, '#E9C66E') },
    ...portraitPulls(sep, [130, 132, 600, 800], sh.t0 + .35, sh.t0 + 1.3),
    { at: p.words[0][1] - .15, color: MAG, draw: s => { word('A VOICE', 1180, 290, 170, CREAM, { align: 'center', maxW: 700 })(s); word('ON A STAGE', 1180, 440, 122, GOLD, { align: 'center', maxW: 700 })(s); } },
    { at: p.words[1][1] - .15, color: MAG, draw: s => { for (let i = 0; i < 5; i++) path(q => { q.arc(1180, 1250, 640 - i * 66, Math.PI * 1.36, Math.PI * 1.64); q.arc(1180, 1250, 616 - i * 66, Math.PI * 1.64, Math.PI * 1.36, true); q.closePath(); }, MAG, { alpha: .9 - i * .12 })(s); word('NOW REACHING', 1180, 800, 92, CREAM, { align: 'center', maxW: 700 })(s); word('PEOPLE', 1180, 908, 108, CREAM, { align: 'center' })(s); } },
  ]);
  return { draw(g, t) { bg(g, t, sh); draw(g, t, settle(sh, t, .95, 1.04)); } };
}

// ---------- the forms changed ----------
async function schange(p, sh) {
  const sep = await K.separation('h05'), size = [720, 940];
  const ways = [[GOLD, SAND, PLUM, 'STAGE'], [TEAL, '#3b8d95', MAG, 'PAGE'], ['#B9A2CE', '#c9b6da', DARK, 'SCREEN']];
  const prints = ways.map(([back, ray, tc, name], i) => poster([
    { at: -9, draw: s => { box(28, 28, 664, 884, back)(s); sunRays(360, 330, ray, [28, 28, 664, 884], 14 + i * 8)(s); inks(sep, [120, 40, 480, 640], 0, 9)(s); box(28, 660, 664, 252, tc)(s); word(name, 360, 842, 170, CREAM, { align: 'center', maxW: 600 })(s); } },
  ], { size }));
  const spr = textSprite('THE FORMS CHANGED', '900 #px Shoulders', 90, { color: CREAM, under: MAG, track: 4 });
  return { draw(g, t) {
    bg(g, t, sh);
    const q = [p.cue[0] - .25, p.cue[0] + .1, p.cue[1] - .05], n = t < q[1] ? 0 : t < q[2] ? 1 : 2;
    for (let i = 0; i < 3; i++) {
      const front = i === n, x = 960 + (i - n) * 560, k = front ? 1 : .0;
      prints[i](g, t, { x, y: 500 + (front ? 0 : 40), sc: front ? .94 : .72, rot: (i - n) * .06 });
    }
    prints[n](g, t, { x: 960, y: 500, sc: .94 });
    g.fillStyle = 'rgba(16,8,16,.82)'; g.fillRect(0, 962, W, 118); slam(g, spr, 960, 1022, t, p.cue[0], { shadow: 0 });
  } };
}

export const SILK = { rabbit, sbook, stime, stv, skeyart, sexplode, swords, sgrow, ssettles, swall, sstage, schange };

// the parts the trailer composes with
export { table, ink, box, disc, word, inks, portraitPulls, sunRays, poster };
