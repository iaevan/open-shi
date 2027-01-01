// The woodcut scenes (chapters 2 and 5).  The knife's work is pulled once by the relief engine; the film then carves it into view
// along the knife's own strokes, moves the camera over it, and slams the lettering down on the words.
import { Block, figure, sunburst, carvedType, plank, WC, drawStrokes } from './wood_press.js';
import { W, H, canvas, image, json, clamp, eio, eo, ss, seg, mulberry, hash } from './util.js';
import { P, lerp, put, slam, camBlit, textSprite, rise } from './kit.js';

const K = 1.3, INK = '#150d12', PAPER = '#EFE7D4', MAG = '#B2206F', AMBER = '#E08A2E';
const blocks = new Map();
const block = k => { if (!blocks.has(k)) blocks.set(k, new Block(Math.round(W * k), Math.round(H * k))); return blocks.get(k); };
const copy = src => { const c = canvas(src.width, src.height); c.getContext('2d').drawImage(src, 0, 0); return c; };
/** print one state of a plate at k times the frame */
function print(k, draw, opt = {}) { return copy(block(k).print([W / 2, H / 2, k], draw, opt)); }
const figs = new Map();
function fig(spec) {
  const key = [spec.photo, spec.x, spec.y, spec.fw, spec.sp || 0].join();
  if (!figs.has(key)) { figs.set(key, figure(spec.photo, { x: spec.x, y: spec.y, faceW: spec.fw, sp: spec.sp, reveal: { t0: 0, t1: 1, mode: 'light' } })); if (figs.size > 3) figs.delete(figs.keys().next().value); }
  return figs.get(key);
}
const sunAtPoint = (x, y, fw = 300) => sunburst(x, y, { r0: fw * 1.15, w: 24, n: 88, seed: 8 + (x % 7) });

// ---------- lettering: each plank or word is pulled once, then used as a sheet of its own ----------
function plankSprite(str, size, o = {}) {
  const probe = canvas(4, 4).getContext('2d'); probe.font = `${size}px Slab`;
  const w = probe.measureText(str).width + size * 1.1, h = size * 1.55;
  const pulled = block(1).print([W / 2, H / 2, 1], m => plank(m, str, W / 2, H / 2, size), { print: {}, inkSeed: str.length });
  const c = canvas(Math.ceil(w + 16), Math.ceil(h + 16));
  c.getContext('2d').drawImage(pulled, W / 2 - c.width / 2, H / 2 - c.height / 2, c.width, c.height, 0, 0, c.width, c.height);
  return c;
}
function typeSprite(str, size, o = {}) {
  const probe = canvas(4, 4).getContext('2d'); probe.font = `${size}px Slab`;
  const w = probe.measureText(str).width, cw = Math.ceil(w + size * .5), ch = Math.ceil(size * 1.35), base = H / 2 + size * .36;
  const pulled = block(1).print([W / 2, H / 2, 1], (m, c) => {
    carvedType(m, str, W / 2, base, size, { align: 'center' });
    if (o.plate) { c.font = `${size}px Slab`; c.textAlign = 'center'; c.fillStyle = '#000'; c.fillText(str, W / 2, base); }
  }, { print: o.plate ? { plate: o.plate, ink: o.ink || '#4a0c2c' } : {}, inkSeed: str.length + 2 });
  const out = canvas(cw, ch), g = out.getContext('2d');
  g.drawImage(pulled, W / 2 - cw / 2, H / 2 - ch / 2, cw, ch, 0, 0, cw, ch);
  // keep the letters and a margin of paper round them, as one shape
  const mask = canvas(cw, ch), m = mask.getContext('2d'); m.font = `${size}px Slab`; m.textAlign = 'center'; m.lineJoin = 'round'; m.lineWidth = size * .24; m.strokeStyle = m.fillStyle = '#000';
  m.strokeText(str, cw / 2, ch / 2 + size * .36); m.fillText(str, cw / 2, ch / 2 + size * .36);
  g.globalCompositeOperation = 'destination-in'; g.drawImage(mask, 0, 0);
  out.textW = w; return out;
}
const planks = list => (list || []).map(([s, at, x, y, size, o], i) => { const spr = plankSprite(s, size, o || {}); if (x - spr.width / 2 < 0 || x + spr.width / 2 > W) console.error('plank off the frame: ' + s + ' ' + Math.round(x - spr.width / 2) + '..' + Math.round(x + spr.width / 2)); return { spr, at, x, y, rot: (i % 2 ? .014 : -.018) }; });
const drawPlanks = (g, list, t) => { for (const q of list) slam(g, q.spr, q.x, q.y, t, q.at, { rot: q.rot }); };
/** a big carved word, cut into view from the left with the gouge's glint travelling ahead */
function cutIn(g, spr, x, y, t, at, o = {}) {
  const q = eo(P(t, at - .08, .55)); if (q <= 0) return;
  const w = spr.width, h = spr.height, x0 = x - w / 2;
  g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.translate(-x, -y);
  g.drawImage(spr, 0, 0, Math.max(1, w * q), h, x0, y - h / 2, Math.max(1, w * q), h);
  if (q < 1) { g.strokeStyle = 'rgba(255,250,235,.95)'; g.lineWidth = 6; g.beginPath(); g.moveTo(x0 + w * q, y - h * .42); g.lineTo(x0 + w * q - 30, y + h * .42); g.stroke(); }
  g.restore();
}

// ---------- the carving: the pulled print comes into view along the strokes that cut it ----------
function revealer(k, strokes) {
  const s = k / 2, mask = canvas(Math.round(W * s), Math.round(H * s)), fat = canvas(mask.width, mask.height), layer = canvas(), m = mask.getContext('2d'), f = fat.getContext('2d'), l = layer.getContext('2d');
  return (g, before, after, q, view) => {
    if (q >= 1) return camBlit(g, after, k, view);
    const r = camBlit(g, before, k, view); if (q <= 0) return r;
    m.setTransform(1, 0, 0, 1, 0, 0); m.clearRect(0, 0, mask.width, mask.height); m.setTransform(s, 0, 0, s, 0, 0); drawStrokes(m, strokes, { t: q * 1.02, color: '#000' });
    f.clearRect(0, 0, fat.width, fat.height); for (const [dx, dy] of [[0, 0], [7, 0], [-7, 0], [0, 7], [0, -7], [5, 5], [-5, -5]]) f.drawImage(mask, dx, dy);
    l.globalCompositeOperation = 'source-over'; l.clearRect(0, 0, W, H); camBlit(l, after, k, view);
    l.globalCompositeOperation = 'destination-in'; camBlit(l, fat, k, view);
    g.drawImage(layer, 0, 0);
    if (q > .82) { g.globalAlpha = (q - .82) / .18; camBlit(g, after, k, view); g.globalAlpha = 1; }
    return r;
  };
}
const viewOf = (p, sh, t) => {
  const [a, b] = p.cam || [[960, 540, 1], [960, 540, 1.04]], [t0, t1] = p.camT || [sh.t0, sh.t1], u = eio(seg(t, t0, t1));
  return { z: lerp(a[2], b[2], u), x: lerp(a[0], b[0], u) - W / 2, y: lerp(a[1], b[1], u) - H / 2 };
};

// ---------- the general woodcut: a figure, a ground of rays, planks and carved words ----------
/** a block with no figure still shows the knife: a cut border and gouge marks down the sides */
function blockMarks(m) {
  const r = mulberry(31); m.strokeStyle = '#000'; m.lineCap = 'round';
  m.lineWidth = 14; m.strokeRect(34, 34, W - 68, H - 68); m.lineWidth = 4; m.strokeRect(60, 60, W - 120, H - 120);
  for (let i = 0; i < 420; i++) {
    const side = i % 4, d = r() * r() * 270, u = r(), L = 30 + r() * 120;
    const x = side === 0 ? 70 + d : side === 1 ? W - 70 - d : 90 + u * (W - 180), y = side === 2 ? 70 + d * .45 : side === 3 ? H - 70 - d * .45 : 80 + u * (H - 160);
    m.lineWidth = 2 + r() * 6 * (1 - d / 320); m.beginPath(); m.moveTo(x, y); m.lineTo(x + (side < 2 ? (side ? -L : L) : L * .3), y + (side < 2 ? (r() - .5) * 8 : (side === 2 ? L : -L) * .22)); m.stroke();
  }
}
async function wood(p, sh) {
  const F = p.fig ? await fig(p.fig) : null, zmax = Math.max(...(p.cam || [[0, 0, 1.05]]).map(c => c[2])), k = zmax > 1.5 ? 1.6 : K;
  const sun = p.sun ? sunAtPoint(p.sun[0], p.sun[1], p.fig ? p.fig.fw : 320) : null;
  const ink = p.warm ? { plate: p.plate || AMBER, ink: '#22100a' } : p.plate ? { plate: p.plate, ink: INK } : { ink: INK };
  const state = (withSun, carved) => print(k, (m, c) => {
    if (withSun && sun) sun.draw(m, 99);
    if (!F) blockMarks(m);
    if (p.warm) { c.fillStyle = 'rgba(0,0,0,.92)'; c.fillRect(-200, -200, W + 400, H + 400); if (F) { c.save(); c.globalCompositeOperation = 'destination-out'; WC.fillPoly(c, F.polys, '#000'); c.restore(); } }
    else if (p.plate && withSun && sun) { c.save(); c.globalAlpha = .9; sun.draw(c, 99); c.restore(); if (F) { c.save(); c.globalCompositeOperation = 'destination-out'; WC.fillPoly(c, F.polys, '#000'); c.restore(); } }
    if (F) { if (carved) F.draw(m, 99); else { m.strokeStyle = '#fff'; m.lineWidth = 26; m.lineJoin = 'round'; for (const poly of F.polys) { m.beginPath(); poly.forEach(([x, y], i) => i ? m.lineTo(x, y) : m.moveTo(x, y)); m.closePath(); m.stroke(); } WC.fillPoly(m, F.polys, '#000'); } }
  }, { print: ink, tints: F && carved && !p.mono ? [x => F.tint(x)] : undefined });
  const carve = p.fig?.carve && p.fig.carve[1] - p.fig.carve[0] > .3 ? p.fig.carve : null;
  const sunLater = p.sunAt != null;
  const full = state(true, true), before = carve ? state(!sunLater, false) : null, noSun = sunLater && F ? state(false, true) : null, bare = sunLater && !F ? state(false, true) : null;
  const rev = carve ? revealer(k, F.strokes) : null;
  const items = planks(p.planks);
  const types = (p.types || []).map(([s, at, x, y, size]) => ({ spr: typeSprite(s, size), at, x, y }));
  const layer = canvas(), l = layer.getContext('2d');
  return { draw(g, t) {
    const view = viewOf(p, sh, t);
    const punch = p.burst != null ? Math.max(0, 1 - Math.abs(t - p.burst - .12) / .2) : 0; view.z *= 1 + .045 * punch;
    const q = carve ? seg(t, carve[0], carve[1]) : 1;
    let r;
    if (carve && q < 1) r = rev(g, before, sunLater ? noSun : full, q, view);
    else r = camBlit(g, sunLater ? (noSun || bare) : full, k, view);
    if (sunLater) {
      const e = eo(P(t, p.sunAt - .1, .75));
      if (e > 0) { l.globalCompositeOperation = 'source-over'; l.clearRect(0, 0, W, H); camBlit(l, full, k, view); l.globalCompositeOperation = 'destination-in'; const [sx, sy] = r.map(p.sun[0] * k, p.sun[1] * k); l.beginPath(); l.arc(sx, sy, 20 + e * 2300, 0, 7); l.fill(); g.drawImage(layer, 0, 0); }
    }
    if (p.burst != null) rays2d(g, ...r.map(p.sun[0] * k, p.sun[1] * k), t - p.burst, p.fig.fw * 1.3);
    if (p.voice) rings(g, p.voice[1], p.voice[2] + 90, t - p.voice[0], 130);
    drawPlanks(g, items, t);
    for (const q2 of types) cutIn(g, q2.spr, q2.x, q2.y, t, q2.at);
  } };
}
/** wedges of ink bursting outward on a word */
function rays2d(g, x, y, u, r0) {
  if (u < 0 || u > .9) return;
  const e = eo(u / .55); g.save(); g.fillStyle = MAG; g.globalCompositeOperation = 'multiply'; g.globalAlpha = clamp(1 - (u - .45) / .45);
  for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283 + .15, r1 = r0 + 40 + e * 260, r2 = r1 + 90 + (i % 3) * 50; g.beginPath(); g.moveTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); g.lineTo(x + Math.cos(a - .035) * r2, y + Math.sin(a - .035) * r2); g.lineTo(x + Math.cos(a + .035) * r2, y + Math.sin(a + .035) * r2); g.fill(); }
  g.restore();
}
/** rings of the voice, printed one after another */
function rings(g, x, y, u, r0) {
  if (u < 0) return;
  g.save(); g.globalCompositeOperation = 'multiply'; g.strokeStyle = MAG;
  for (let i = 0; i < 4; i++) { const a = (u * .9 - i * .25) % 1; if (u * .9 < i * .25) continue; g.globalAlpha = .75 * (1 - a); g.lineWidth = 18 * (1 - a) + 4; g.beginPath(); g.arc(x, y, r0 + a * 520, 0, 7); g.stroke(); }
  g.restore();
}

// ---------- a photograph as taken, pinned beside the lettering ----------
async function wpair(p, sh) {
  const img = await image(`media/p/${p.photo}.jpg`), sun = sunAtPoint(1340, 530, 330);
  const base = print(1, m => { sun.draw(m, 99); }, {});
  const s = Math.min(700 / img.width, 930 / img.height), card = canvas(Math.round(img.width * s) + 44, Math.round(img.height * s) + 44), c = card.getContext('2d');
  c.fillStyle = '#FBF7EC'; c.fillRect(0, 0, card.width, card.height); c.drawImage(img, 22, 22, card.width - 44, card.height - 44);
  const items = planks(p.planks), head = plankSprite(p.head[0], 52);
  return { draw(g, t) {
    camBlit(g, base, 1, { z: 1 + .05 * seg(t, sh.t0, sh.t1), x: 40, y: 0 });
    const q = eo(P(t, sh.t0, .6));
    put(g, card, 490 - (1 - q) * 80, 545, { rot: -.022, shadow: 34, sc: 1 + .035 * seg(t, sh.t0, sh.t1) });
    pinDot(g, 490, 545 - card.height / 2 + 26);
    slam(g, head, 1340, 250, t, p.head[1]); drawPlanks(g, items, t);
  } };
}
function pinDot(g, x, y) { g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.arc(x + 6, y + 9, 15, 0, 7); g.fill(); g.fillStyle = MAG; g.beginPath(); g.arc(x, y, 15, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.arc(x - 5, y - 5, 4, 0, 7); g.fill(); }

// ---------- the open mic: one colour belongs to the microphone, and spreads from it ----------
async function wmic(p, sh) {
  const F = await fig({ photo: 'H10', x: 1330, y: 360, fw: 340 }), sun = sunburst(1330, 390, { r0: 380 });
  const [mx, my] = F.toPlate([340, 798]), r = 60 * F.scale;
  const state = (nr, carved) => print(K, (m, c) => {
    sun.draw(m, 99);
    for (let i = 1; i <= nr; i++) { const R = r + i * 62; m.strokeStyle = '#fff'; m.lineWidth = 34; m.beginPath(); m.arc(mx, my, R, 0, 7); m.stroke(); c.strokeStyle = `rgba(0,0,0,${1 - i * .16})`; c.lineWidth = 30; c.beginPath(); c.arc(mx, my, R, 0, 7); c.stroke(); }
    if (carved) F.draw(m, 99); else { m.strokeStyle = '#fff'; m.lineWidth = 26; for (const poly of F.polys) { m.beginPath(); poly.forEach(([x, y], i) => i ? m.lineTo(x, y) : m.moveTo(x, y)); m.closePath(); m.stroke(); } WC.fillPoly(m, F.polys, '#000'); }
    m.save(); m.beginPath(); m.arc(mx, my, r, 0, 7); m.clip(); m.fillStyle = '#fff'; m.fillRect(mx - r, my - r, 2 * r, 2 * r);
    m.strokeStyle = '#000'; m.lineWidth = 4.2; for (let k = -12; k <= 12; k++) { m.beginPath(); m.moveTo(mx + k * 13 - r, my - r); m.lineTo(mx + k * 13 + r, my + r); m.stroke(); m.beginPath(); m.moveTo(mx + k * 13 + r, my - r); m.lineTo(mx + k * 13 - r, my + r); m.stroke(); } m.restore();
    m.strokeStyle = '#000'; m.lineWidth = 10; m.beginPath(); m.arc(mx, my, r, 0, 7); m.stroke(); c.fillStyle = '#000'; c.beginPath(); c.arc(mx, my, r, 0, 7); c.fill();
  }, { tints: carved ? [x => F.tint(x)] : undefined });
  const before = state(0, false), states = [0, 1, 2, 3, 4].map(n => state(n, true)), rev = revealer(K, F.strokes);
  const words = p.planks.map(([s, at, x, y]) => ({ spr: typeSprite(s, 190), at, x, y }));
  const foot = plankSprite(p.foot[0], 54);
  return { draw(g, t) {
    const view = { z: lerp(1.09, 1.0, eio(seg(t, sh.t0, sh.t1))), x: 30, y: -10 };
    const q = seg(t, p.carve[0], p.carve[1]), x = clamp((t - p.spread + .1) / .28, 0, 4);
    if (q < 1) rev(g, before, states[0], q, view);
    else { const i = Math.floor(x); camBlit(g, states[i], K, view); if (x - i > .01 && i < 4) { g.globalAlpha = x - i; camBlit(g, states[i + 1], K, view); g.globalAlpha = 1; } }
    if (t > p.spread + 1.2) rings(g, (mx - 30) , my, t - p.spread - 1.2, r + 40);
    for (const w of words) cutIn(g, w.spr, w.x + w.spr.textW / 2, w.y - 70, t, w.at);
    slam(g, foot, 540, 935, t, p.foot[1], { rot: -.01 });
  } };
}

// ---------- a small amount of time: a clock cut in the block, its hand coming round ----------
async function wclock(p, sh) {
  const cx = 560, cy = 540, R = 390;
  const base = print(1, m => {
    const sun = sunburst(cx, cy, { r0: R + 60, w: 18, n: 70, seed: 3 }); sun.draw(m, 99);
    m.fillStyle = '#fff'; m.beginPath(); m.arc(cx, cy, R + 40, 0, 7); m.fill(); m.fillStyle = '#000'; m.beginPath(); m.arc(cx, cy, R + 8, 0, 7); m.fill();
    m.fillStyle = '#fff'; m.beginPath(); m.arc(cx, cy, R - 34, 0, 7); m.fill();
    m.strokeStyle = '#000'; for (let i = 0; i < 60; i++) { const a = i / 60 * 6.2832, long = i % 5 === 0; m.lineWidth = long ? 14 : 5; m.beginPath(); m.moveTo(cx + Math.cos(a) * (R - 60), cy + Math.sin(a) * (R - 60)); m.lineTo(cx + Math.cos(a) * (R - (long ? 132 : 92)), cy + Math.sin(a) * (R - (long ? 132 : 92))); m.stroke(); }
    m.strokeStyle = '#fff'; m.lineWidth = 3; for (let i = 0; i < 120; i++) { const a = i / 120 * 6.2832; m.beginPath(); m.moveTo(cx + Math.cos(a) * (R - 26), cy + Math.sin(a) * (R - 26)); m.lineTo(cx + Math.cos(a + .02) * (R + 2), cy + Math.sin(a + .02) * (R + 2)); m.stroke(); }
  }, {});
  const items = planks(p.planks);
  return { draw(g, t) {
    g.drawImage(base, 0, 0);
    const u = eio(seg(t, p.spin[0] - .2, p.spin[1] + .5)), a = -Math.PI / 2 + u * Math.PI * .5 + Math.max(0, t - p.spin[1] - .5) * .12;
    g.save(); g.translate(cx, cy);
    g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(178,32,111,.85)'; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, R - 140, -Math.PI / 2, a); g.fill(); g.globalCompositeOperation = 'source-over';
    g.rotate(a); g.fillStyle = INK; g.beginPath(); g.moveTo(-60, -16); g.lineTo(R - 80, -3); g.lineTo(R - 80, 3); g.lineTo(-60, 16); g.fill(); g.rotate(-a); g.beginPath(); g.arc(0, 0, 30, 0, 7); g.fill(); g.fillStyle = PAPER; g.beginPath(); g.arc(0, 0, 9, 0, 7); g.fill();
    g.restore();
    rings(g, cx, cy, t - p.rings + .1, R + 50);
    drawPlanks(g, items, t);
  } };
}

// ---------- the words connect, or they do not ----------
async function wsplit(p, sh) {
  const base = print(1, m => {
    const s = sunburst(480, 500, { r0: 300, r1: [700, 900], w: 20, n: 60, seed: 5 }); s.draw(m, 99);
    m.fillStyle = '#fff'; m.fillRect(960, 0, 960, H);
    m.strokeStyle = '#000'; m.lineWidth = 4; for (let y = 80; y < H; y += 44) { m.beginPath(); m.moveTo(1060, y); m.lineTo(1820, y + (hash(y) - .5) * 6); m.stroke(); }
    m.fillStyle = '#000'; m.fillRect(948, 0, 24, H);
  }, {});
  const yes = typeSprite('CONNECT', 144), no = typeSprite('OR NOT', 144);
  return { draw(g, t) {
    g.drawImage(base, 0, 0);
    rings(g, 480, 500, t - p.cue[0], 40);
    g.fillStyle = `rgba(239,231,212,${.72 * P(t, p.cue[0] - .2, .3)})`; if (t > p.cue[0] - .2) g.fillRect(70, 380, 820, 250);
    cutIn(g, yes, 480, 505, t, p.cue[0]);
    const q = P(t, p.cue[1] - .1, .3); g.fillStyle = `rgba(239,231,212,${q})`; g.fillRect(1090, 380, 700, 250);
    slam(g, no, 1440, 505, t, p.cue[1], { shadow: 0 });
    if (t > p.cue[2]) { g.fillStyle = 'rgba(21,13,18,.14)'; g.fillRect(972, 0, 948, H); }
  } };
}

// ---------- the block, then the sheet pulled from it ----------
async function wblock(p, sh) {
  const F = await fig({ photo: p.photo, x: p.x, y: p.y, fw: p.fw }), sun = sunAtPoint(p.x, p.y + 40, p.fw);
  const draw = (m) => { sun.draw(m, 99); F.draw(m, 99); };
  const blk = print(K, draw, { print: { mode: 'block', ink: '#1a0d14', wood: '#C9A776', sheen: .22 } }), sheet = print(K, draw, { print: { plate: MAG }, tints: [x => F.tint(x)] });
  const items = planks(p.planks), layer = canvas(), l = layer.getContext('2d');
  return { draw(g, t) {
    const view = { z: lerp(1.12, 1.0, eio(seg(t, sh.t0, sh.t1))), x: 0, y: 0 };
    camBlit(g, blk, K, view);
    const q = eio(P(t, p.pull - .35, .85));
    if (q > 0) {
      const x = -300 + q * (W + 600);
      l.clearRect(0, 0, W, H); camBlit(l, sheet, K, view);
      g.save(); g.beginPath(); g.moveTo(-10, -10); g.lineTo(x + 150, -10); g.lineTo(x - 150, H + 10); g.lineTo(-10, H + 10); g.clip(); g.drawImage(layer, 0, 0); g.restore();
      if (q < 1) { const gr = g.createLinearGradient(x - 90, 0, x + 40, 0); gr.addColorStop(0, 'rgba(246,239,220,0)'); gr.addColorStop(.6, '#f6efdc'); gr.addColorStop(1, '#a99f86'); g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 40; g.fillStyle = gr; g.beginPath(); g.moveTo(x + 150, -10); g.lineTo(x + 40, -10); g.lineTo(x - 260, H + 10); g.lineTo(x - 150, H + 10); g.fill(); g.restore(); }
    }
    drawPlanks(g, items, t);
  } };
}

// ---------- an ordinary disagreement becomes a story ----------
async function wbubbles(p, sh) {
  const sun = sunburst(960, 560, { r0: 520, w: 22, n: 90, seed: 12 });
  const base = print(1, (m, c) => { sun.draw(m, 99); c.fillStyle = 'rgba(0,0,0,.9)'; c.fillRect(0, 0, W, H); }, { print: { plate: AMBER, ink: '#22100a' } });
  const bubble = (mark, flip) => {
    const pulled = block(1).print([W / 2, H / 2, 1], m => {
      m.translate(960, 540); if (flip) m.scale(-1, 1);
      m.fillStyle = '#000'; m.beginPath(); m.ellipse(0, -30, 300, 220, 0, 0, 7); m.fill(); m.beginPath(); m.moveTo(-170, 120); m.lineTo(-250, 270); m.lineTo(-40, 170); m.fill();
      m.fillStyle = '#fff'; m.beginPath(); m.ellipse(0, -30, 272, 194, 0, 0, 7); m.fill();
      m.strokeStyle = '#000'; m.lineWidth = 3; for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283; m.beginPath(); m.moveTo(Math.cos(a) * 232, -30 + Math.sin(a) * 162); m.lineTo(Math.cos(a) * 262, -30 + Math.sin(a) * 186); m.stroke(); }
      if (flip) m.scale(-1, 1);
      m.fillStyle = '#000'; m.font = '300px Slab'; m.textAlign = 'center'; m.textBaseline = 'middle'; m.fillText(mark, 0, -10);
    }, {});
    const c = canvas(700, 620), g = c.getContext('2d'); g.drawImage(pulled, 610, 230, 700, 620, 0, 0, 700, 620);
    const mk = canvas(700, 620), q = mk.getContext('2d'); q.translate(350, 310); if (flip) q.scale(-1, 1); q.beginPath(); q.ellipse(0, -30, 300, 220, 0, 0, 7); q.fill(); q.beginPath(); q.moveTo(-170, 120); q.lineTo(-250, 270); q.lineTo(-40, 170); q.fill();
    g.globalCompositeOperation = 'destination-in'; g.drawImage(mk, 0, 0);
    return c;
  };
  const a = bubble('!', false), b = bubble('?', true), story = plankSprite('A STORY', 190), head = plankSprite('AN ORDINARY DISAGREEMENT', 56);
  return { draw(g, t) {
    camBlit(g, base, 1, { z: 1 + .06 * seg(t, sh.t0, sh.t1) });
    const q = eo(P(t, sh.t0, .7)), hit = P(t, p.cue[1] - .1, .25), shake = t > p.cue[1] && t < p.cue[2] ? Math.sin(t * 38) * 9 * (1 - P(t, p.cue[1], 1.1)) : 0;
    const gone = eio(P(t, p.cue[2] - .2, .5));
    put(g, a, lerp(-300, 580, q) + hit * 80 - gone * 340 + shake, 520 - gone * 80, { rot: -.05 - gone * .12, shadow: 30, sc: 1 - gone * .28 });
    put(g, b, lerp(2220, 1340, q) - hit * 80 + gone * 340 - shake, 560 - gone * 80, { rot: .05 + gone * .12, shadow: 30, sc: 1 - gone * .28 });
    slam(g, head, 960, 140, t, p.cue[0]);
    slam(g, story, 960, 800, t, p.cue[2], { rot: -.02 });
  } };
}

// ---------- the season: her portrait inside a cut border of sprigs and stars ----------
async function wseason(p, sh) {
  const F = await fig({ photo: p.photo, x: 1400, y: 330, fw: 270 });
  const border = m => {
    const r = mulberry(17);
    const star = (x, y, R) => { m.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, q = i % 2 ? R * .28 : i % 4 ? R * .6 : R; m[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); } m.fill(); };
    const sprig = (x, y, a, L) => { m.save(); m.translate(x, y); m.rotate(a); m.strokeStyle = '#000'; m.lineCap = 'round'; m.lineWidth = 9; m.beginPath(); m.moveTo(0, 0); m.quadraticCurveTo(L * .5, -14, L, 0); m.stroke(); m.lineWidth = 5; for (let i = 14; i < L - 6; i += 13) for (const s of [-1, 1]) { m.beginPath(); m.moveTo(i, -14 * Math.sin(i / L * Math.PI) * .5); m.lineTo(i + 30, s * (34 - i / L * 14)); m.stroke(); } m.restore(); };
    m.fillStyle = '#000';
    for (let x = 40; x < W; x += 190) { sprig(x, 60, (r() - .5) * .3, 170); sprig(x + 90, H - 56, Math.PI + (r() - .5) * .3, 170); }
    for (let y = 120; y < H - 100; y += 200) { sprig(54, y, Math.PI / 2 + (r() - .5) * .3, 170); sprig(W - 54, y + 90, -Math.PI / 2 + (r() - .5) * .3, 170); }
    for (let i = 0; i < 26; i++) star(930 + r() * 940, 130 + r() * 780, 8 + r() * 26);
  };
  const state = carved => print(K, (m, c) => {
    border(m); c.fillStyle = 'rgba(0,0,0,.92)'; c.fillRect(0, 0, W, H); c.save(); c.globalCompositeOperation = 'destination-out'; WC.fillPoly(c, F.polys, '#000'); c.restore();
    if (carved) F.draw(m, 99); else { m.strokeStyle = '#fff'; m.lineWidth = 26; for (const poly of F.polys) { m.beginPath(); poly.forEach(([x, y], i) => i ? m.lineTo(x, y) : m.moveTo(x, y)); m.closePath(); m.stroke(); } WC.fillPoly(m, F.polys, '#000'); }
  }, { print: { plate: '#D9A44E', ink: '#1c1a12' }, tints: carved ? [x => F.tint(x)] : undefined });
  const before = state(false), full = state(true), rev = revealer(K, F.strokes), items = planks(p.planks);
  return { draw(g, t) {
    const view = { z: lerp(1.1, 1.0, eio(seg(t, sh.t0, sh.t1))) };
    rev(g, before, full, seg(t, p.carve[0], p.carve[1]), view);
    const r = mulberry(4); g.fillStyle = 'rgba(255,250,236,.85)'; for (let i = 0; i < 110; i++) { const x = r() * W, y = (r() * H + (t - sh.t0) * (26 + r() * 50)) % H; g.beginPath(); g.arc(x + Math.sin(t + i) * 10, y, 2 + r() * 4, 0, 7); g.fill(); }
    drawPlanks(g, items, t);
  } };
}

// ---------- the familiar things: a game, a kitchen ----------
async function wobject(p, sh) {
  const sun = sunburst(p.obj === 'cards' ? 560 : 1360, 540, { r0: 480, w: 22, n: 80, seed: 14 });
  const ox = p.obj === 'cards' ? 560 : 1360;
  const base = print(K, (m, c) => {
    sun.draw(m, 99); c.fillStyle = 'rgba(0,0,0,.9)'; c.fillRect(0, 0, W, H);
    if (p.obj === 'kettle') {
      m.fillStyle = '#fff'; m.beginPath(); m.ellipse(ox, 600, 400, 380, 0, 0, 7); m.fill();
      m.fillStyle = '#000'; m.beginPath(); m.moveTo(ox - 240, 800); m.bezierCurveTo(ox - 290, 560, ox - 190, 430, ox, 430); m.bezierCurveTo(ox + 190, 430, ox + 290, 560, ox + 240, 800); m.closePath(); m.fill();
      m.beginPath(); m.moveTo(ox + 190, 580); m.quadraticCurveTo(ox + 360, 540, ox + 370, 420); m.lineTo(ox + 420, 440); m.quadraticCurveTo(ox + 410, 610, ox + 240, 690); m.fill();
      m.strokeStyle = '#000'; m.lineWidth = 42; m.beginPath(); m.arc(ox, 450, 200, Math.PI * 1.08, Math.PI * 1.92); m.stroke();
      m.fillRect(ox - 60, 390, 120, 46); m.fillRect(ox - 320, 820, 640, 40); for (let i = -3; i <= 3; i++) m.fillRect(ox + i * 92 - 12, 860, 24, 60);
      m.strokeStyle = '#fff'; m.lineCap = 'round'; for (let i = 0; i < 9; i++) { m.lineWidth = 17 - i * 1.6; m.beginPath(); m.moveTo(ox - 208 + i * 22, 770 - i * 3); m.bezierCurveTo(ox - 248 + i * 24, 600, ox - 160 + i * 20, 490, ox - 40 + i * 12, 462 + i * 3); m.stroke(); }
      m.lineWidth = 7; m.beginPath(); m.moveTo(ox - 232, 792); m.lineTo(ox + 232, 792); m.stroke();
    }
  }, { print: { plate: AMBER, ink: '#22100a' } });
  let cards = [];
  if (p.obj === 'cards') {
    const suits = ['\u2665', '\u2660', '\u2666', '\u2663', '\u2665'];
    cards = suits.map((s, i) => {
      const red = s === '\u2665' || s === '\u2666';
      const pulled = block(1).print([W / 2, H / 2, 1], (m, c) => {
        m.translate(960, 540); m.fillStyle = '#000'; m.fillRect(-190, -280, 380, 560); m.fillStyle = '#fff'; m.fillRect(-174, -264, 348, 528); m.strokeStyle = '#000'; m.lineWidth = 6; m.strokeRect(-150, -240, 300, 480);
        m.fillStyle = '#000'; m.textAlign = 'center'; m.textBaseline = 'middle'; m.font = '250px serif'; m.fillText(s, 0, 8); m.font = '80px serif'; m.fillText(s, -102, -188); m.fillText(s, 102, 190);
        if (red) { c.fillStyle = '#000'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.setTransform(1, 0, 0, 1, 960, 540); c.font = '250px serif'; c.fillText(s, 0, 8); c.font = '80px serif'; c.fillText(s, -102, -188); c.fillText(s, 102, 190); }
      }, { print: red ? { plate: MAG, ink: '#5a0e34' } : {} });
      const c = canvas(380, 560); c.getContext('2d').drawImage(pulled, 770, 260, 380, 560, 0, 0, 380, 560); return c;
    });
  }
  const items = planks(p.planks);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1);
    camBlit(g, base, K, { z: 1 + .06 * u });
    if (p.obj === 'cards') cards.forEach((c, i) => { const q = eo(P(t, sh.t0 + i * .13, .45)), a = (i - 2) * .22 * q; put(g, c, 560 + Math.sin(a) * 440, 880 - Math.cos(a) * 340 + (1 - q) * 700, { rot: a, shadow: 30, sc: .95 }); });
    else { g.save(); g.lineCap = 'round'; for (let i = 0; i < 3; i++) { g.strokeStyle = 'rgba(247,240,222,.92)'; g.lineWidth = 16 - i * 3; g.beginPath(); for (let k = 0; k <= 30; k++) { const y = 380 - k * 9 - i * 8, x = 1745 + i * 34 + Math.sin(k * .28 - t * 4 + i * 2) * (8 + k * 1.5) - i * 60; k ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } g.restore(); }
    drawPlanks(g, items, t);
  } };
}

// ---------- what we planned, and what actually happens ----------
async function wplanned(p, sh) {
  const F = await fig({ photo: 'H05', x: 1425, y: 350, fw: 292 }), sun = sunburst(1425, 380, { r0: 330, w: 26, n: 82, seed: 21 });
  const state = carved => print(K, (m, c) => {
    sun.draw(m, 99); c.fillStyle = 'rgba(0,0,0,.92)'; c.fillRect(-200, -200, 2320, 1480); c.save(); c.globalCompositeOperation = 'destination-out'; WC.fillPoly(c, F.polys, '#000'); c.restore();
    if (carved) F.draw(m, 99); else { m.strokeStyle = '#fff'; m.lineWidth = 26; for (const poly of F.polys) { m.beginPath(); poly.forEach(([x, y], i) => i ? m.lineTo(x, y) : m.moveTo(x, y)); m.closePath(); m.stroke(); } WC.fillPoly(m, F.polys, '#000'); }
  }, { print: { plate: AMBER, ink: '#22100a' }, tints: carved ? [x => F.tint(x)] : undefined });
  const full = state(true), before = state(false), rev = revealer(K, F.strokes);
  const label = (() => {
    const pulled = block(1).print([W / 2, H / 2, 1], m => { m.translate(960 - 407, 540 - 250); m.fillStyle = '#fff'; m.fillRect(62, 112, 690, 276); m.strokeStyle = '#000'; m.lineWidth = 5; m.strokeRect(76, 126, 662, 248); carvedType(m, 'WHAT WE', 407, 236, 108, { align: 'center', halo: 0 }); carvedType(m, 'PLANNED', 407, 350, 108, { align: 'center', halo: 0 }); }, {});
    const c = canvas(690, 276); c.getContext('2d').drawImage(pulled, 615, 402, 690, 276, 0, 0, 690, 276); return c;
  })();
  const items = planks([['AND WHAT', p.cue[1], 420, 520, 74], ['ACTUALLY', p.cue[2], 434, 668, 108], ['HAPPENS', p.cue[3], 462, 858, 132]]);
  return { draw(g, t) {
    const view = { z: lerp(1.08, 1.0, eio(seg(t, sh.t0, sh.t1))) };
    rev(g, before, full, seg(t, sh.t0, sh.t0 + 1.4), view);
    slam(g, label, 407, 250, t, p.cue[0] - .4, { rot: -.012 });
    const s = eio(P(t, p.cue[1] - .05, .35));
    if (s > 0) { g.lineCap = 'round'; for (const [col, lw] of [['#EFE7D4', 24], [INK, 12]]) { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.moveTo(132, 330); g.lineTo(132 + 558 * s, 330 - 48 * s); g.stroke(); } }
    drawPlanks(g, items, t);
  } };
}

// ---------- the quieter question, cut line by line ----------
async function wask(p, sh) {
  const base = print(1, m => { m.strokeStyle = '#000'; m.lineWidth = 3; const r = mulberry(8); for (let i = 0; i < 240; i++) { const x = r() < .5 ? r() * 260 : W - r() * 260, y = r() * H; m.beginPath(); m.moveTo(x, y); m.lineTo(x + 30 + r() * 70, y + (r() - .5) * 4); m.stroke(); } m.lineWidth = 12; m.strokeRect(34, 34, W - 68, H - 68); }, {});
  let y = 180;
  const lines = p.words.map(([s, at, size, col]) => { const spr = typeSprite(s, size, col !== INK ? { plate: col } : {}); y += size * .72; const q = { spr, at, y }; y += size * .62; return q; });
  return { draw(g, t) {
    camBlit(g, base, 1, { z: 1 + .05 * seg(t, sh.t0, sh.t1) });
    for (const q of lines) cutIn(g, q.spr, 960, q.y, t, q.at);
  } };
}

// ---------- the list that is never finished ----------
async function wlist(p, sh) {
  const base = print(1, (m, c) => { c.fillStyle = 'rgba(0,0,0,.55)'; c.fillRect(0, 0, W, H); m.strokeStyle = '#000'; m.lineWidth = 3; for (let y = 90; y < H; y += 60) { m.beginPath(); m.moveTo(80, y); m.lineTo(W - 80, y); m.stroke(); } m.fillStyle = '#fff'; m.fillRect(170, 60, 1580, 960); m.lineWidth = 10; m.strokeRect(186, 76, 1548, 928); }, { print: { plate: AMBER, ink: '#22100a' } });
  const box = (() => { const pulled = block(1).print([W / 2, H / 2, 1], m => { m.fillStyle = '#000'; m.fillRect(900, 480, 120, 120); m.fillStyle = '#fff'; m.fillRect(914, 494, 92, 92); }, {}); const c = canvas(120, 120); c.getContext('2d').drawImage(pulled, 900, 480, 120, 120, 0, 0, 120, 120); return c; })();
  const rows = p.rows.map(([s, at, tick], i) => ({ spr: typeSprite(s, 72), at, tick, y: 250 + i * 165 }));
  // the bar is inked in the second colour; the paper letters stay paper
  const last = plankSprite(p.last[0], 130), lc = last.getContext('2d'); lc.globalCompositeOperation = 'lighten'; lc.fillStyle = '#8c1656'; lc.fillRect(8, 8, last.width - 16, last.height - 16);
  return { draw(g, t) {
    g.drawImage(base, 0, 0);
    for (const r of rows) {
      const q = eo(P(t, r.at - .1, .4)); if (q <= 0) continue;
      g.globalAlpha = q; g.drawImage(box, 300, r.y - 60); g.drawImage(r.spr, 450 + (1 - q) * 80, r.y - r.spr.height / 2); g.globalAlpha = 1;
      const k = P(t, r.tick, .25); if (k > 0) { g.strokeStyle = MAG; g.lineWidth = 17; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(322, r.y - 4); const a = Math.min(1, k * 2.5), b = clamp((k - .4) / .6); g.lineTo(322 + 30 * a, r.y - 4 + 34 * a); if (b > 0) g.lineTo(352 + 86 * b, r.y + 30 - 112 * b); g.stroke(); }
    }
    // "enjoyment" is set down under the list, and keeps being put off
    const sink = Math.max(0, t - p.last[2] + .1);
    slam(g, last, 960, 800 + Math.min(150, sink * sink * 110 + sink * 30), t, p.last[1], { rot: -.015 - Math.min(.06, sink * .04) });
  } };
}

export const WOOD = { wood, wpair, wmic, wclock, wsplit, wblock, wbubbles, wseason, wobject, wplanned, wask, wlist };
export { rings, typeSprite, plankSprite };

// the parts the trailer composes with
export { print, fig, sunAtPoint, cutIn, revealer, rays2d };
