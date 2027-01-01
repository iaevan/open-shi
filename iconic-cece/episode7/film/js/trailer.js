// The 30-second trailer, composed for 16x9, 9x16 and 1x1 from the film's own four presses (stained glass, woodcut, halftone, screen
// print).  Each format has its own layout: nothing is cropped from another.  The edit is media/trailer.json (trailer_spec.py).
import { W, H, FPS, canvas, image, json, clamp, eio, eo, ss, seg, mulberry, spaced } from './util.js';
import { P, lerp, put, slam, camBlit, textSprite, rise, pool, dust, join, TR_DUR } from './kit.js';
import { Hall, SIX, lancet, loadPane } from './glass_press.js';
import { sunburst } from './wood_press.js';
import * as D from './dot_press.js';
import { print, fig, cutIn, typeSprite, plankSprite, rings, rays2d } from './scenes_wood.js';
import { portrait, headSprite, italic, caps, push } from './scenes_dot.js';
import { table, ink, box, word, inks, sunRays, poster } from './scenes_silk.js';
import { separation } from './silk_press.js';
import { gilt } from './type.js';

const FMT = H > W ? 'tall' : W === H ? 'sq' : 'wide';
/** one value per format */
const at = (wide, tall, sq) => FMT === 'tall' ? tall : FMT === 'sq' ? sq : wide;
const GOLD = '#D6B060', CREAM = '#FAEED6', MAG = '#B2206F', INK = '#150d12';
const GROUND6 = ['cobalt', 'green', 'ruby', 'teal', 'purple', 'amber'];
const bump = (t, a, d = .55) => Math.max(0, 1 - Math.abs(t - a - d * .5) / d);

// ---------------------------------------------------------------- her words, lettered as she says them
/** words: [[word, time]]; rows: how many words to a line.  The lines are set once, so nothing shifts as they arrive */
function spoken(words, rows, o) {
  const font = o.italic ? '700 #px PlayfairItalic' : '700 #px Cinzel';
  const probe = canvas(4, 4).getContext('2d');
  const track = s => o.italic ? 1 : s * .04;
  const widthOf = (str, s) => { probe.font = font.replace('#', s); return [...str].reduce((a, c) => a + probe.measureText(c).width, 0) + track(s) * (str.length - 1); };
  let k = 0; const lines = rows.map(n => words.slice(k, k += n));
  if (k !== words.length) throw new Error('rows do not add up for ' + words.map(w => w[0]).join(' '));
  let size = o.size;
  const rowWidth = (l, s) => l.reduce((a, [w]) => a + widthOf(w, s), 0) + s * .3 * (l.length - 1);
  while (Math.max(...lines.map(l => rowWidth(l, size))) > o.maxW) size -= 2;
  const lh = o.lh ? o.lh * size / o.size : size * 1.32;
  const items = [];
  lines.forEach((l, j) => {
    let x = o.x - rowWidth(l, size) / 2;
    for (const [w, when] of l) {
      const spr = textSprite(w, font, size, { gilt: true, shadow: 'rgba(0,0,0,.92)', track: track(size) });
      items.push({ spr, when, x: x + spr.textW / 2, y: o.y + j * lh - size * .34 }); x += spr.textW + size * .3;
    }
  });
  return (g, t) => { for (const q of items) rise(g, q.spr, q.x, q.y, t, q.when, { d: .3, dy: 22 }); };
}
const tag = (str, size, color = GOLD) => textSprite(str, '700 #px Montserrat', size, { color, track: size * .42, shadow: 'rgba(0,0,0,.85)' });

// ---------------------------------------------------------------- stained glass
let hallAt = null;
const hall = () => hallAt || (hallAt = new Hall(W, H));

/** 1. close on her face in the glass, drawing back to the whole window as she says the first line */
async function laugh(sh, L0) {
  const pane = await loadPane('laugh'), L = lancet(0, 640, 1010), words = L0.words;
  const cam = at([-440, 232, .9], [0, 382, 1.15], [0, 344, .72]);
  const near = at([-262, -60, 1.5], [0, -10, 1.9], [0, -20, 1.4]);
  const say = spoken(words, [4, 2, 3], at({ x: 540, y: 430, size: 82, maxW: 960, lh: 116 }, { x: 540, y: 1420, size: 74, maxW: 950, lh: 98 }, { x: 540, y: 860, size: 60, maxW: 960, lh: 76 }));
  const name = tag('MS. PAT', at(34, 36, 28));
  const [nx, ny] = at([530, 800], [540, 1750], [150, 70]);
  return { draw(g, t) {
    const lit = lerp(.86, 1.02, ss(P(t, words[1][1] - .1, .6))) + .25 * bump(t, words[5][1], .7);
    const q = eo(seg(t, 0, at(2.9, 2.0, 2.0))), drift = lerp(1.04, 1.0, seg(t, 0, sh.t1));
    g.drawImage(hall().render({ t: t + 3, cam: [lerp(near[0], cam[0], q), lerp(near[1], cam[1], q), lerp(near[2], cam[2], q) * drift], lancets: [L], floor: true, content: [{ pane, ground: 'cobalt', seed: 2, light: lit }], amb: .14, skyI: .06, vign: .46, sx: .2, sz: .9 }), 0, 0);
    dust(g, t, { a: .8, n: at(90, 110, 70) });
    if (FMT !== 'wide') pool(g, W / 2, at(0, 1505, 935), W * .72, at(0, 250, 190), .85 * eo(P(t, words[0][1] - .3, .4)));
    say(g, t);
    rise(g, name, nx, ny, t, 2.5);
  } };
}

/** 3. the theme stops; in the quiet her words are cut into the stone of the hall */
async function here(sh, L2) {
  const words = L2.words, panes = await Promise.all(['l2', 'l4'].map(loadPane));
  const lancets = at([lancet(-780, 330, 880), lancet(780, 330, 880)], [lancet(0, 460, 900)], [lancet(0, 290, 640)]);
  const cam = at([0, 250, 1], [0, 520, 1], [0, 500, 1]);
  const rows = at([['THERE WILL BE', 3], ['LAUGHTER HERE', 2]], [['THERE WILL BE', 3], ['LAUGHTER', 1], ['HERE', 1]], [['THERE WILL BE', 3], ['LAUGHTER', 1], ['HERE', 1]]);
  const o = at({ y: 470, size: 112, lh: 180 }, { y: 1330, size: 110, lh: 150 }, { y: 822, size: 84, lh: 98 });
  const probe = canvas(4, 4).getContext('2d'); let k = 0;
  const items = rows.flatMap(([text, n], j) => {
    probe.font = `700 ${o.size}px Cinzel`;
    const parts = text.split(' '), tr = o.size * .05, ws = parts.map(s => [...s].reduce((a, c) => a + probe.measureText(c).width, 0) + tr * (s.length - 1)), gap = o.size * .36;
    let x = W / 2 - (ws.reduce((a, b) => a + b, 0) + gap * (parts.length - 1)) / 2;
    return parts.map((s, i) => { const q = { s, x, w: ws[i], y: o.y + j * o.lh, when: words[k + i][1], tr }; x += ws[i] + gap; if (i === parts.length - 1) k += n; return q; });
  });
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), glow = ss(P(t, words[3][1] - .1, 1.6)), z = lerp(1.0, 1.06, eio(u));
    g.drawImage(hall().render({ t: t + 3, cam: [cam[0], cam[1], cam[2] * z], lancets, floor: true, content: lancets.map((_, i) => ({ pane: panes[i % 2], ground: i ? 'teal' : 'green', seed: i + 3, light: .14 + .52 * glow })), amb: .2 + .1 * glow, ambCol: [1, .86, .68], skyI: .06, vign: .55, patchK: 1.4 }), 0, 0);
    pool(g, W / 2, at(560, o.y + o.lh, o.y + o.lh), W * .6, at(330, 300, 220), .5);
    for (const q of items) {
      const c = eo(P(t, q.when - .06, .3)); if (c <= 0) continue;
      g.save(); g.beginPath(); g.rect(q.x - 10, q.y - o.size, (q.w + 20) * c, o.size * 1.35); g.clip();
      gilt(g, q.s, q.x, q.y, o.size, { align: 'left', track: q.tr }); g.restore();
      const age = t - q.when;
      if (c < 1 || age < .22) { g.fillStyle = 'rgba(255,240,206,.9)'; for (let i = 0; i < 18; i++) { const a = -2.9 + (i / 18) * 2.6, r = 12 + age * 260 + ((i * 37) % 30); g.globalAlpha = clamp(1 - age / .24); g.fillRect(q.x + q.w * c + Math.cos(a) * r, q.y - o.size * .35 + Math.sin(a) * r, 4, 4); } g.globalAlpha = 1; }
    }
    dust(g, t, { seed: 30, a: .5 + .5 * glow });
  } };
}

/** 9. the drop's last cut: one light ablaze */
async function settles(sh) {
  const pane = await loadPane('h04'), L = lancet(0, 640, 1010);
  const cam = at([-440, 232, .9], [0, 382, 1.15], [0, 344, .72]);
  const lines = at([['MS. PAT', 120, 430], ['SETTLES IT', 150, 610]], [['MS. PAT', 110, 1450], ['SETTLES IT', 136, 1600]], [['MS. PAT', 78, 870], ['SETTLES IT', 104, 990]]);
  const x = at(530, W / 2, W / 2), maxW = at(880, 960, 960);
  const heads = lines.map(([s, size, y]) => { let n = size, spr; do { spr = textSprite(s, '900 #px Cinzel', n, { gilt: true, shadow: 'rgba(0,0,0,.92)', track: n * .03 }); n -= 4; } while (spr.textW > maxW); return { spr, y: y - size * .34 }; });
  return { draw(g, t) {
    const u = t - sh.t0, z = lerp(1.14, 1.02, eo(seg(t, sh.t0, sh.t1)));
    g.drawImage(hall().render({ t: t + 3, cam: [cam[0], cam[1], cam[2] * z], lancets: [L], floor: true, content: [{ pane, ground: 'ruby', seed: 5, light: 1.12 + .3 * bump(t, sh.t0, .4) }], amb: .18, skyI: .08, vign: .42, sx: .2, sz: .9 }), 0, 0);
    dust(g, t, { a: 1, n: 120, seed: 9 });
    heads.forEach((h, i) => slam(g, h.spr, x, h.y, t, sh.t0 + .12 + i * .16));
  } };
}

/** 10 and 11. the question, stepping back from one light to the window; then the title over it */
async function windowScene(spec) {
  const ids = at(['l1', 'l2', 'l3', 'l4', 'l5', 'h04'], ['l3', 'l1', 'l4'], ['l3', 'l1', 'l4']);
  const panes = await Promise.all(ids.map(loadPane));
  const lancets = at(SIX, [-480, 0, 480].map(x => lancet(x, 420, 1050)), [-480, 0, 480].map(x => lancet(x, 420, 1050)));
  const grounds = at(GROUND6, ['ruby', 'cobalt', 'teal'], ['ruby', 'cobalt', 'teal']);
  const from = at([-240, -60, 1.5], [0, -20, 1.45], [0, -40, 1.15]), to = at([0, 318, .635], [0, 517, .68], [0, 375, .68]);
  const words = spec.words;
  return (g, t, { pull, flare }) => {
    const q = eio(pull), cam = [lerp(from[0], to[0], q), lerp(from[1], to[1], q), lerp(from[2], to[2], q)];
    g.drawImage(hall().render({ t: t + 3, cam, lancets, floor: true, content: panes.map((pane, i) => ({ pane, ground: grounds[i], seed: i, light: .82 + .38 * flare })), amb: .24, ambCol: [1, .85, .66], skyI: .1, vign: .4, patchK: 1.55 }), 0, 0);
    dust(g, t, { seed: 60, n: 120 });
  };
}
async function question(sh, L3, win) {
  const say = spoken(L3.words, at([6, 7], [4, 5, 4], [4, 5, 4]), at({ x: 960, y: 872, size: 82, maxW: 1700, lh: 112, italic: true }, { x: 540, y: 1360, size: 86, maxW: 980, lh: 112, italic: true }, { x: 540, y: 846, size: 68, maxW: 1000, lh: 82, italic: true }));
  const joy = L3.words[5][1];
  return { draw(g, t) {
    win(g, t, { pull: seg(t, sh.t0, sh.t1 - .5), flare: ss(P(t, joy - .15, .5)) * (1 - .45 * ss(P(t, joy + .8, 1.2))) });
    pool(g, W / 2, at(920, 1470, 930), W * .66, at(200, 300, 190), .72);
    say(g, t);
  } };
}
async function card(sh, C, win) {
  const c = at({ k: [960, 356, 40], n: [960, 556, 176], t: [['Finding Joy in the Life She Built'], 690, 74, 0], rule: 606 },
    { k: [540, 690, 40], n: [540, 900, 196], t: [['Finding Joy in', 'the Life She Built'], 1078, 92, 120], rule: 955 },
    { k: [540, 318, 32], n: [540, 500, 160], t: [['Finding Joy in', 'the Life She Built'], 652, 72, 92], rule: 548 });
  const kick = tag(C.kicker, c.k[2]);
  const name = textSprite(C.name, '900 #px Cinzel', c.n[2], { gilt: true, shadow: 'rgba(0,0,0,.92)', track: 6 });
  const title = c.t[0].map(s => textSprite(s, '700 #px PlayfairItalic', c.t[2], { color: CREAM, shadow: 'rgba(0,0,0,.92)' }));
  return { draw(g, t) {
    win(g, t, { pull: 1, flare: 0 });
    g.fillStyle = `rgba(12,5,14,${.64 * eo(P(t, sh.t0, .5))})`; g.fillRect(0, 0, W, H);
    rise(g, kick, c.k[0], c.k[1] - c.k[2] * .34, t, sh.t0 + .18);
    slam(g, name, c.n[0], c.n[1] - c.n[2] * .34, t, sh.t0 + .42, { spin: 0 });
    const r = eo(P(t, sh.t0 + .7, .6)); g.fillStyle = 'rgba(214,176,96,.9)'; g.fillRect(W / 2 - 250 * r, c.rule, 500 * r, 3);
    title.forEach((s, i) => rise(g, s, W / 2, c.t[1] + i * c.t[3] - c.t[2] * .34, t, sh.t0 + .8 + i * .2));
  } };
}

/** 12. the series lockup, on the theme's last hit */
async function lockup(sh, C) {
  const logo = await image('media/tr/lockup.svg');
  const c = at({ lw: 850, ly: 450, k: 846, t: [['Finding Joy in the Life She Built'], 930, 56, 0], ks: 36 },
    { lw: 900, ly: 790, k: 1262, t: [['Finding Joy in', 'the Life She Built'], 1370, 72, 94], ks: 36 },
    { lw: 660, ly: 408, k: 758, t: [['Finding Joy in the Life She Built'], 850, 50, 0], ks: 30 });
  const lh = c.lw * 656.1 / 920.4;
  const bg = canvas(), b = bg.getContext('2d');
  const gr = b.createRadialGradient(W / 2, H * .44, 0, W / 2, H * .44, Math.hypot(W, H) * .6); gr.addColorStop(0, '#652a5c'); gr.addColorStop(.62, '#451a43'); gr.addColorStop(1, '#250b26');
  b.fillStyle = gr; b.fillRect(0, 0, W, H);
  // a fine grain, so the gradient does not band once it is compressed
  const r = mulberry(8), im = b.getImageData(0, 0, W, H);
  for (let i = 0; i < im.data.length; i += 4) { const n = (r() + r() - 1) * 3.2; im.data[i] += n; im.data[i + 1] += n; im.data[i + 2] += n; }
  b.putImageData(im, 0, 0);
  const kick = tag(C.kicker + '  \u00b7  ' + C.name, c.ks);
  const title = c.t[0].map(s => textSprite(s, '700 #px PlayfairItalic', c.t[2], { color: CREAM }));
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), s = lerp(1.06, 1.0, eo(seg(t, sh.t0, sh.t0 + 1.4))) + .012 * u;
    g.drawImage(bg, 0, 0);
    g.drawImage(logo, W / 2 - c.lw * s / 2, c.ly - lh * s / 2, c.lw * s, lh * s);
    rise(g, kick, W / 2, c.k, t, sh.t0 + .35);
    title.forEach((sp, i) => rise(g, sp, W / 2, c.t[1] + i * c.t[3] - c.t[2] * .34, t, sh.t0 + .55 + i * .14));
    dust(g, t, { seed: 5, n: 70, a: .6 });
  } };
}

// ---------------------------------------------------------------- woodcut
/** a carved figure with rays behind her, printed once at k times the frame */
async function carved(spec, plate, k = 1.16) {
  const F = await fig(spec), sun = sunburst(spec.x, spec.y, { r0: spec.fw * 1.15, w: 26, n: 88, seed: 11 });
  const img = print(k, (m, c) => {
    sun.draw(m, 99);
    c.save(); c.globalAlpha = .92; sun.draw(c, 99); c.restore();
    c.save(); c.globalCompositeOperation = 'destination-out'; for (const p of F.polys) { c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); } c.restore();
    F.draw(m, 99);
  }, { print: { plate, ink: INK }, tints: [x => F.tint(x)] });
  return { F, img, k };
}
function bigType(str, size, maxW) { let n = size, s = typeSprite(str, n); while (s.textW > maxW) { n -= 6; s = typeSprite(str, n); } return s; }

/** 2a. "direct" */
async function direct(sh, L1) {
  const c = at({ fig: { photo: 'H01', x: 1390, y: 385, fw: 330 }, p: [560, 380, 68], w: [575, 640, 270, 900] },
    { fig: { photo: 'H01', x: 545, y: 520, fw: 400 }, p: [540, 1330, 70], w: [540, 1545, 260, 960] },
    { fig: { photo: 'H01', x: 545, y: 330, fw: 270 }, p: [540, 780, 50], w: [540, 930, 210, 930] });
  const { img, k } = await carved(c.fig, '#E08A2E'), pl = plankSprite('HER COMEDY IS', c.p[2]), big = bigType('DIRECT', c.w[2], c.w[3]);
  const t1 = L1.words[0][1], t2 = L1.words[3][1];
  return { draw(g, t) {
    const punch = bump(t, t2 - .05, .3), z = lerp(1.12, 1.02, eo(seg(t, sh.t0, sh.t1))) * (1 + .04 * punch);
    camBlit(g, img, k, { z, x: 0, y: 0 });
    slam(g, pl, c.p[0], c.p[1], t, t1 + .05, { rot: -.018 });
    cutIn(g, big, c.w[0], c.w[1], t, t2);
  } };
}

/** 6. the microphone */
async function standup(sh) {
  const c = at({ fig: { photo: 'H10', x: 1360, y: 360, fw: 340 }, w: [500, 420, 240, 860], f: [500, 680, 80] },
    { fig: { photo: 'H10', x: 640, y: 600, fw: 300 }, w: [540, 1500, 250, 980], f: [540, 1700, 76] },
    { fig: { photo: 'H10', x: 640, y: 340, fw: 235 }, w: [540, 880, 185, 960], f: [540, 1016, 52] });
  const { F, img, k } = await carved(c.fig, MAG), [mx, my] = F.toPlate([340, 798]), big = bigType('STAND-UP', c.w[2], c.w[3]), foot = plankSprite('COMEDY', c.f[2]);
  return { draw(g, t) {
    const view = { z: lerp(1.13, 1.0, eo(seg(t, sh.t0, sh.t1))), x: 0, y: 0 };
    const r = camBlit(g, img, k, view);
    rings(g, ...r.map(mx * k, my * k), t - sh.t0, 70);
    cutIn(g, big, c.w[0], c.w[1], t, sh.t0 + .1);
    slam(g, foot, c.f[0], c.f[1], t, sh.t0 + .55, { rot: .014 });
  } };
}

// ---------------------------------------------------------------- halftone
const paperSheet = () => { const c = canvas(); D.paper(c.getContext('2d')); return c; };

/** 2b. "personal" */
async function personal(sh, L1) {
  const c = at({ fig: { fw: 280, x: 440, y: 400 }, h: [1390, 580, 300, 940], n: [1390, 780, 54], k: [1390, 270] },
    { fig: { fw: 390, x: 540, y: 560 }, h: [540, 1560, 270, 980], n: [540, 1660, 58], k: [540, 130] },
    { fig: { fw: 248, x: 540, y: 405 }, h: [540, 920, 220, 940], n: [540, 1000, 40], k: [540, 56] });
  const A = await portrait('H09', { ...c.fig, spot: '#E9A7C5' }), pic = A.make(), bg = paperSheet();
  const head = headSprite('PERSONAL', c.h[2], c.h[3]), note = italic('her own story, her own voice', c.n[2], at(900, 960, 900), D.DOT.pink);
  const kick = caps('HER COMEDY IS', at(40, 40, 28));
  const when = L1.words[4][1];
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1);
    g.drawImage(bg, 0, 0);
    push(g, pic, 1.04 + .05 * u, c.fig.x, c.fig.y);
    if (FMT !== 'wide') { g.fillStyle = 'rgba(237,228,207,.94)'; g.fillRect(0, at(0, 1370, 790), W, H); }
    rise(g, kick, c.k[0], c.k[1], t, sh.t0 + .05);
    slam(g, head, c.h[0], c.h[1], t, when, { shadow: 0 });
    D.tape(g, c.fig.x - at(330, 380, 260), c.fig.y - at(330, 400, 250), -.55); D.pin(g, at(1800, 990, 990), at(120, 250, 120), D.DOT.teal);
  } };
}

/** 8. the sitcom */
async function show(sh) {
  const c = at({ fig: { fw: 150, x: 390, y: 320 }, h: [[1460, 390, 230], [1460, 660, 330]], n: [1460, 900, 58], s: [1460, 120] },
    { fig: { fw: 140, x: 540, y: 520 }, h: [[540, 1390, 190], [540, 1630, 270]], n: [540, 1805, 54], s: [540, 130] },
    { fig: { fw: 112, x: 540, y: 240 }, h: [[540, 772, 140], [540, 930, 180]], n: [540, 1043, 36], s: [540, 52] });
  const A = await portrait('H08', { ...c.fig, spot: D.DOT.gold }), pic = A.make({ step: 7 }), bg = paperSheet();
  const heads = [headSprite('THE MS. PAT', c.h[0][2], at(820, 980, 960)), headSprite('SHOW', c.h[1][2], at(820, 980, 960))];
  const note = italic('a family sitcom', c.n[2], 900, D.DOT.pink), kick = caps('ON TELEVISION', at(34, 36, 24), D.DOT.teal);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1);
    g.drawImage(bg, 0, 0);
    push(g, pic, 1.03 + .05 * u, c.fig.x, c.fig.y);
    if (FMT !== 'wide') { g.fillStyle = 'rgba(237,228,207,.93)'; g.fillRect(0, at(0, 1240, 690), W, H); }
    rise(g, kick, c.s[0], c.s[1], t, sh.t0 + .05);
    heads.forEach((h, i) => slam(g, h, c.h[i][0], c.h[i][1], t, sh.t0 + .1 + .18 * i, { shadow: 0 }));
    rise(g, note, c.n[0], c.n[1], t, sh.t0 + .55);
    D.tape(g, at(110, 90, 90), at(90, 100, 80), -.6); D.tape(g, at(1810, 990, 990), at(1010, 1180, 640), -.5);
  } };
}

// ---------------------------------------------------------------- screen print
const SHEET = at([1620, 968], [980, 1760], [1010, 1010]);
const PLUM = '#3a1230', DARK = '#2a0f22', TEAL = '#1f5f6c', SILKGOLD = '#E2B457', SILKCREAM = '#F6E7C6';
/** a poster word with its dark second pull behind it */
const headline = (str, x, y, size, maxW, when) => [
  { at: when, d: .22, dir: 'right', color: DARK, draw: word(str, x + size * .045, y + size * .045, size, DARK, { maxW, align: 'center' }) },
  { at: when + .06, d: .22, dir: 'right', color: SILKCREAM, draw: word(str, x, y, size, SILKCREAM, { maxW, align: 'center' }) },
];
function onTable(g, t, sh, draw) {
  g.drawImage(table(), 0, 0);
  const u = seg(t, sh.t0, sh.t1);
  draw(g, t, { x: W / 2, y: H / 2, sc: lerp(1.0, 1.035, u), rot: lerp(-.006, .002, u) });
}

/** 2c. "unmistakably her own" */
async function own(sh, L1) {
  const sep = await separation('h11'), [w, h] = SHEET;
  const rect = at([880, 24, 690, 920], [100, 40, 780, 1040], [250, 26, 510, 680]);
  const uns = L1.words[6][1], mine = L1.words[7][1];
  const n = sep.inks.length, cut = [0, 3, 6, n];
  const pulls = [
    { at: sh.t0 - .25, d: .3, color: MAG, draw: box(0, 0, w, h, MAG) },
    { at: sh.t0 - .12, d: .3, color: SILKGOLD, draw: sunRays(rect[0] + rect[2] / 2, rect[1] + rect[3] * .3, SILKGOLD, [0, 0, w, h]) },
    ...[0, 1, 2].map(i => ({ at: sh.t0 + .02 + i * .3, d: .32, color: sep.inks[cut[i + 1] - 1], draw: inks(sep, rect, cut[i], cut[i + 1]) })),
    { at: uns - .1, d: .25, color: PLUM, draw: at(box(40, 250, 800, 590, PLUM), box(40, 1150, w - 80, 570, PLUM), box(36, 690, w - 72, 304, PLUM)) },
    ...headline('UNMISTAKABLY', at(440, w / 2, w / 2), at(420, 1330, 798), at(150, 150, 100), at(740, 850, 860), uns),
    ...headline('HER OWN', at(440, w / 2, w / 2), at(750, 1630, 964), at(330, 300, 164), at(750, 860, 860), mine),
  ];
  const draw = poster(pulls, { size: SHEET });
  return { draw(g, t) { onTable(g, t, sh, draw); } };
}

/** 7. the memoir */
async function rabbit(sh) {
  const sep = await separation('rabbit'), [w, h] = SHEET;
  const rect = at([60, 24, 690, 920], [100, 40, 780, 1040], [250, 26, 510, 680]);
  const n = sep.inks.length, cut = [0, 3, 6, n], t0 = sh.t0;
  const pulls = [
    { at: t0 - .2, d: .24, color: TEAL, draw: box(0, 0, w, h, TEAL) },
    { at: t0 - .1, d: .24, color: SILKGOLD, draw: sunRays(rect[0] + rect[2] / 2, rect[1] + rect[3] * .3, SILKGOLD, [0, 0, w, h]) },
    ...[0, 1, 2].map(i => ({ at: t0 + i * .13, d: .2, color: sep.inks[cut[i + 1] - 1], draw: inks(sep, rect, cut[i], cut[i + 1]) })),
    { at: t0 + .2, d: .2, color: PLUM, draw: at(box(790, 250, 790, 520, PLUM), box(40, 1140, w - 80, 590, PLUM), box(36, 722, w - 72, 262, PLUM)) },
    ...headline('RABBIT', at(1185, w / 2, w / 2), at(550, 1470, 875), at(330, 330, 185), at(720, 850, 880), t0 + .3),
    { at: t0 + .55, d: .22, dir: 'right', color: SILKGOLD, draw: word('A MEMOIR  \u00b7  2017', at(1185, w / 2, w / 2), at(680, 1610, 945), at(52, 54, 40), SILKGOLD, { fam: 'Montserrat', maxW: at(700, 850, 880), align: 'center' }) },
  ];
  const draw = poster(pulls, { size: SHEET });
  return { draw(g, t) { onTable(g, t, sh, draw); } };
}

// ---------------------------------------------------------------- the player
export async function makeTrailer() {
  const tr = await json('media/trailer.json'), shots = tr.shots;
  const line = id => tr.lines.find(l => l.id === id);
  const built = new Map(), scratch = canvas(), tail = canvas(); let tailOf = -1, win = null;
  const theWindow = async () => win || (win = await windowScene(line('joy')));
  const MAKE = {
    laugh: sh => laugh(sh, line('laugh')), direct: sh => direct(sh, line('comedy')), personal: sh => personal(sh, line('comedy')),
    own: sh => own(sh, line('comedy')), here: sh => here(sh, line('here')), standup, rabbit, show, settles,
    question: async sh => question(sh, line('joy'), await theWindow()), card: async sh => card(sh, tr.card, await theWindow()),
    lockup: sh => lockup(sh, tr.card),
  };
  const scene = i => { if (!built.has(i)) built.set(i, MAKE[shots[i].s](shots[i])); return built.get(i); };
  const find = t => { let i = 0; while (i < shots.length - 1 && shots[i + 1].t0 <= t + 1e-6) i++; return i; };
  async function draw(g, t) {
    const i = find(t), sh = shots[i], S = await scene(i);
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.fillStyle = '#060307'; g.fillRect(0, 0, W, H);
    g.save(); await S.draw(g, t); g.restore();
    const kind = sh.tr, d = TR_DUR[kind] ?? 0, u = t - sh.t0;
    if (i > 0 && d && u < d) {
      let old = null;
      if (kind !== 'black') {
        if (tailOf !== i) { const Q = await scene(i - 1), q = tail.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.fillStyle = '#060307'; q.fillRect(0, 0, W, H); q.save(); await Q.draw(q, sh.t0 - 1 / FPS); q.restore(); tailOf = i; }
        old = tail;
      }
      g.save(); join(g, kind, old, u / d, scratch); g.restore();
    }
    if (t > tr.dur - .45) { g.fillStyle = `rgba(6,3,7,${clamp((t - (tr.dur - .45)) / .45)})`; g.fillRect(0, 0, W, H); }
  }
  return { dur: tr.dur, draw };
}
