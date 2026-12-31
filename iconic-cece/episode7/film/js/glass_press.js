// The window: a stone hall with tall lancets.  Built on lemo-opuscar's stained-glass engine (glass pieces, lead, compositor: light through glass,
// bloom, flagstones with the projected patch).  Each lancet holds a figure cut from a supplied photograph (glass_prep.py).
import { Pass, COL, circle, brush, softPoly } from '../engines/glass.js';
import { makeComp } from '../engines/comp.js';
import { W, H, canvas, image, json, mulberry, hash, clamp, PAL } from './util.js';

export const FLOOR = 900, BOT = 660;
const BORDER = 40, RUBY = 24;

/** a lancet: centre x, width, height, sill at `bot` */
export function lancet(cx, w, h, bot = BOT) {
  const R = w * .75, off = R - w / 2, rise = Math.sqrt(R * R - off * off), apex = bot - h;
  return { cx, w, h, R, off, apex, spr: apex + rise, bot };
}
export const SIX = [-1200, -720, -240, 240, 720, 1200].map(x => lancet(x, 420, 1050));     // the window of six
export function archPath(L, inset = 0) {
  const x0 = L.cx - L.w / 2 + inset, x1 = L.cx + L.w / 2 - inset, r = L.R - inset, th = Math.acos(L.off / r);
  const p = new Path2D();
  p.moveTo(x0, L.bot - inset); p.lineTo(x0, L.spr);
  p.arc(L.cx + L.off, L.spr, r, Math.PI, Math.PI + th);
  p.arc(L.cx - L.off, L.spr, r, -th, 0);
  p.lineTo(x1, L.bot - inset); p.closePath(); return p;
}
function archSamples(L, inset, step) {
  const out = [], x0 = L.cx - L.w / 2 + inset, x1 = L.cx + L.w / 2 - inset, r = L.R - inset, th = Math.acos(L.off / r), n = Math.max(2, Math.round(r * th / step));
  for (let y = L.bot - inset - step * .6; y > L.spr; y -= step) out.push([x0, y]);
  for (let i = 0; i < n; i++) { const a = Math.PI + (i + .5) / n * th; out.push([L.cx + L.off + Math.cos(a) * r, L.spr + Math.sin(a) * r]); }
  for (let i = 0; i < n; i++) { const a = -th + (i + .5) / n * th; out.push([L.cx - L.off + Math.cos(a) * r, L.spr + Math.sin(a) * r]); }
  for (let y = L.spr + step * .4; y < L.bot - inset - step * .3; y += step) out.push([x1, y]);
  return out;
}

// ---------- the ground behind a figure: lozenge quarries with a painted vine curl (after the engine's demo window) ----------
function lozenges(box, d, seed) {
  const J = (k, m) => [k * d + (hash(k * 12.9 + m * 78.2 + seed) - .5) * d * .3, m * d + (hash(k * 39.3 + m * 11.1 + seed * 3) - .5) * d * .3];
  const out = [];
  for (let b = Math.floor(box[1] / d) - 1; b <= Math.ceil(box[3] / d) + 1; b++)
    for (let a = Math.floor(box[0] / d) - 1; a <= Math.ceil(box[2] / d) + 1; a++) {
      if ((a + b) & 1) continue;
      out.push({ path: softPoly([J(a - 1, b), J(a, b - 1), J(a + 1, b), J(a, b + 1)], .12), c: [a * d, b * d], h: hash(a * 3.3 + b * 7.9 + seed), id: seed * 1000 + (a + 500) * 97 + b, curl: hash(a * 5.1 + b * 2.3 + seed) });
    }
  return out;
}
function vineCurl(g, c, d, h) {
  const [x, y] = c, s = h > .5 ? 1 : -1, r = d * .32;
  brush(g, [[x - r * s, y + r * .6], [x - r * .2 * s, y - r * .4], [x + r * .5 * s, y - r * .2], [x + r * .35 * s, y + r * .35], [x, y + r * .15]], d * .09, { w0: .3, w1: .15, color: 'rgba(30,24,40,.45)' });
}
export const GROUNDS = {
  clear: ['#9fb2a6', '#b6c3b0', '#8fa4a0'], cobalt: ['#1d3a9c', '#142a70', '#2a52b0'], ruby: ['#8e0f1c', '#a8101c', '#6d0b16'],
  green: ['#22602e', '#2f7f36', '#1b4a2a'], purple: ['#4c2a5e', '#632a63', '#38204a'], teal: ['#1f5f6c', '#2f7f86', '#17464f'], amber: ['#b9761a', '#dc9a22', '#96601a']
};
function mosaic(P, L, ground, seed) {
  const cols = GROUNDS[ground] || GROUNDS.cobalt, clear = ground === 'clear';
  const outer = archPath(L, 0), mid = archPath(L, RUBY), inner = archPath(L, BORDER);
  P.piece(outer, clear ? '#6e2a30' : COL.ruby, { id: 900 + seed, lead: 7, mat: false, edge: 6 });
  const band = archSamples(L, (RUBY + BORDER) / 2, 3.4);
  P.piece(mid, clear ? '#b9c2ae' : COL.white, { id: 910 + seed, lead: 6, mat: false, edge: 4, paint: g => {
    g.lineCap = 'round';
    for (let k = 2; k < band.length - 2; k++) {
      const p = band[k], q = band[k + 1], dx = q[0] - p[0], dy = q[1] - p[1], D = Math.hypot(dx, dy) || 1, nx = -dy / D, ny = dx / D, ph = k * .9;
      g.strokeStyle = 'rgba(44,26,12,.75)'; g.lineWidth = 1.7; g.beginPath(); g.moveTo(p[0] + nx * Math.sin(ph) * 3.6, p[1] + ny * Math.sin(ph) * 3.6); g.lineTo(q[0] + nx * Math.sin(ph + .9) * 3.6, q[1] + ny * Math.sin(ph + .9) * 3.6); g.stroke();
      if (k % 4 === 0) { const s = Math.sin(ph) > 0 ? -1 : 1; g.fillStyle = 'rgba(44,26,12,.6)'; g.beginPath(); g.ellipse(p[0] + nx * s * 3.8, p[1] + ny * s * 3.8, 2.8, 1.4, Math.atan2(dy, dx) + s * .6, 0, 7); g.fill(); }
    }
  } });
  P.save(); P.g.clip(inner); if (P.s !== P.g) P.s.clip(inner);
  const box = [L.cx - L.w / 2 + BORDER - 4, L.apex - 4, L.cx + L.w / 2 - BORDER + 4, L.bot - BORDER + 4];
  for (const c of lozenges(box, 34, 11 + seed * 7)) if (c.c[0] > box[0] - 40 && c.c[0] < box[2] + 40)
    P.piece(c.path, cols[c.h < .12 ? 2 : c.h < .26 ? 1 : 0], { id: c.id, lead: 4.6, mat: false, edge: 7, paint: g => vineCurl(g, c.c, 62, c.curl) });
  P.restore();
  P.lead(inner, 7);
  for (const [x, y] of archSamples(L, RUBY / 2, 25)) P.piece(circle(x, y, 7), clear ? '#c9b35a' : COL.gold, { id: Math.round(700 + x * 3 + y), lead: 3.2, mat: false });
}

// ---------- figures ----------
const leadCache = new Map();
function leadCanvas(img) {
  if (!leadCache.has(img)) {
    const c = canvas(img.width, img.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height);
    for (let i = 0; i < d.data.length; i += 4) { d.data[i + 3] = d.data[i]; d.data[i] = 26; d.data[i + 1] = 27; d.data[i + 2] = 31; }
    g.putImageData(d, 0, 0);
    // a thin light along the upper-left of the came, so the lead reads as a rounded metal strip
    const hi = canvas(c.width, c.height), h = hi.getContext('2d'); h.drawImage(c, -2, -2); h.globalCompositeOperation = 'destination-out'; h.drawImage(c, 1.5, 1.5);
    h.globalCompositeOperation = 'source-in'; h.fillStyle = 'rgba(150,160,178,.55)'; h.fillRect(0, 0, c.width, c.height);
    g.globalCompositeOperation = 'source-atop'; g.drawImage(hi, 0, 0); g.globalCompositeOperation = 'source-over';
    leadCache.set(img, c);
  }
  return leadCache.get(img);
}
export async function loadPane(id) {
  const meta = await json(`media/g/${id}.json`), paint = await image(`media/g/${id}.png`);
  const lead = meta.pieces.length ? leadCanvas(await image(`media/g/${id}_lead.png`)) : null;
  return { id, meta, paint, lead };
}
/** where the pane's picture sits: covering the lancet's inner light, standing on the sill */
export function paneRect(L, pane) {
  if (pane.meta.fit === 'contain') {   // the whole picture, nothing cut off: set in the middle of the light
    const w = L.w - 2 * BORDER - 8, h = w / pane.meta.aspect; return [L.cx - w / 2, L.spr + (L.bot - L.spr) * .5 - h * .52, w, h]; }
  const h = L.h - 8, w = Math.max(L.w - 2 * BORDER, h * pane.meta.aspect), hh = w / pane.meta.aspect;
  let y = L.bot - 4 - hh;
  // a picture taller than the light is cut at the sill, never through the face
  if (hh > L.h) { const fc = pane.meta.face[1] + pane.meta.face[3] / 2, want = L.apex + L.h * .22; if (y + fc * hh < want) y = Math.min(L.apex - 4, want - fc * hh); }
  return [L.cx - w / 2, y, w, hh];
}
/** the union of the pieces set so far (k 0..1), cut in order from the sill upward */
function builtPath(rect, pane, k) {
  const [x, y, w, h] = rect, order = pane.meta.pieces.map((p, i) => [1 - p.cy + hash(i * 7.7) * .12, p]).sort((a, b) => a[0] - b[0]);
  const n = Math.round(order.length * k), path = new Path2D();
  for (let i = 0; i < n; i++) order[i][1].p.forEach(([u, v], j) => j ? path.lineTo(x + u * w, y + v * h) : path.moveTo(x + u * w, y + v * h));
  return path;
}

// ---------- composed lancet bitmaps (glass and lead), cached ----------
const bitmaps = new Map();
export function lancetBitmap(L, content, scale) {
  const k = content.build ?? 1;
  const key = [L.cx, L.w, L.h, content.ground, content.pane?.id || '-', scale, Math.round(k * 200), content.plain ? 1 : 0, content.glassPhoto ?? 1].join('|');
  let b = bitmaps.get(key); if (b) return b;
  const bx = L.cx - L.w / 2 - 8, by = L.apex - 8, bw = L.w + 16, bh = L.h + 16;
  const g = canvas(Math.ceil(bw * scale), Math.ceil(bh * scale)), s = canvas(g.width, g.height), G = g.getContext('2d'), S = s.getContext('2d');
  for (const c of [G, S]) c.setTransform(scale, 0, 0, scale, -bx * scale, -by * scale);
  const P = new Pass(G, S);
  mosaic(P, L, content.ground || 'clear', content.seed ?? 0);
  if (content.pane && k > 0) {
    const pane = content.pane, rect = paneRect(L, pane), inner = archPath(L, BORDER);
    G.save(); S.save(); G.clip(inner); S.clip(inner);
    if (k < 1 && pane.meta.pieces.length) { const bp = builtPath(rect, pane, k); G.clip(bp); S.clip(bp); }
    else if (k < 1) { const r = new Path2D(); r.rect(rect[0], rect[1] + rect[3] * (1 - k), rect[2], rect[3] * k); G.clip(r); S.clip(r); }
    S.globalCompositeOperation = 'destination-out'; S.drawImage(pane.paint, ...rect); S.globalCompositeOperation = 'source-over';
    G.drawImage(pane.paint, ...rect);
    if (pane.lead) S.drawImage(pane.lead, ...rect);
    G.restore(); S.restore();
    if (pane.meta.fit === 'contain') { const q = new Path2D(); q.rect(...rect); P.lead(q, 11); }
    P.lead(inner, 7);
  }
  // iron saddle bars
  S.fillStyle = '#17181b';
  for (const f of content.bars ?? [.37, .61, .84]) S.fillRect(L.cx - L.w / 2 - 6, L.apex + L.h * f, L.w + 12, 7);
  b = { g, s, x: bx, y: by, w: bw, h: bh };
  if (bitmaps.size > 40) bitmaps.delete(bitmaps.keys().next().value);
  bitmaps.set(key, b); return b;
}

// ---------- the stone wall ----------
let stoneTex = null;
function stonePattern(ctx) {
  if (!stoneTex) {
    const c = canvas(512, 512), x = c.getContext('2d'), im = x.createImageData(512, 512), rnd = mulberry(9);
    const N = (u, v, f) => { const X = u * f, Y = v * f, i = Math.floor(X), j = Math.floor(Y), a = X - i, b = Y - j, h = (p, q) => hash((p % f + f) % f * 57.1 + (q % f + f) % f * 131.7), s = t => t * t * (3 - 2 * t);
      return (h(i, j) * (1 - s(a)) + h(i + 1, j) * s(a)) * (1 - s(b)) + (h(i, j + 1) * (1 - s(a)) + h(i + 1, j + 1) * s(a)) * s(b); };
    for (let j = 0; j < 512; j++) for (let i = 0; i < 512; i++) {
      const u = i / 512, v = j / 512, n = N(u, v, 4) * .45 + N(u, v, 16) * .3 + N(u, v, 64) * .17 + rnd() * .08, k = (i + j * 512) * 4, val = 150 + (n - .5) * 130;
      im.data[k] = val; im.data[k + 1] = val * .96; im.data[k + 2] = val * .9; im.data[k + 3] = 255;
    }
    x.putImageData(im, 0, 0); stoneTex = c;
  }
  return ctx.createPattern(stoneTex, 'repeat');
}
function drawStone(S, M, view, lancets, o) {
  S.setTransform(M);
  const pat = stonePattern(S); pat.setTransform(new DOMMatrix().scale(.6));
  const [vx0, vy0, vx1, vy1] = view;
  S.fillStyle = '#3a342d'; S.fillRect(vx0 - 20, vy0 - 20, vx1 - vx0 + 40, Math.min(FLOOR, vy1 + 20) - vy0 + 20);
  for (let row = -2; row < 34; row++) {
    const CH = 92, y0 = FLOOR - (row + 1) * CH; if (y0 + CH < vy0 - 10 || y0 > vy1 + 10 || y0 >= FLOOR) continue;
    let x = -3400 + hash(row * 7.3) * 160;
    while (x < 3400) {
      const w = 150 + hash(row * 13.1 + x * .01) * 140;
      if (x + w > vx0 - 10 && x < vx1 + 10) {
        const t = .74 + hash(row * 3.7 + x * .13) * .34;
        S.fillStyle = `rgb(${(126 * t) | 0},${(116 * t) | 0},${(103 * t) | 0})`; S.fillRect(x + 2, y0 + 2, w - 4, CH - 4);
        S.fillStyle = 'rgba(255,240,214,.10)'; S.fillRect(x + 3, y0 + 3, w - 6, 3);
      }
      x += w;
    }
  }
  // splayed jambs: two orders of moulding round each light
  for (const L of lancets) {
    S.fillStyle = '#776d5c'; S.fill(archPath(L, -46));
    S.fillStyle = '#958a75'; S.fill(archPath(L, -30));
    S.fillStyle = '#655c4e'; S.fill(archPath(L, -16));
    S.fillStyle = '#a79c85'; S.fill(archPath(L, -9));
  }
  // sill and string course
  const x0 = Math.min(...lancets.map(L => L.cx - L.w / 2)) - 70, x1 = Math.max(...lancets.map(L => L.cx + L.w / 2)) + 70, bot = lancets[0].bot;
  S.fillStyle = '#a09580'; S.fillRect(x0, bot + 34, x1 - x0, 40); S.fillStyle = '#6a6152'; S.fillRect(x0, bot + 74, x1 - x0, 12);
  S.globalCompositeOperation = 'multiply'; S.globalAlpha = .6; S.fillStyle = pat; S.fillRect(vx0, vy0, vx1 - vx0, Math.min(FLOOR, vy1) - vy0);
  S.globalAlpha = 1; S.globalCompositeOperation = 'source-over';
  // inscription cut into the sill band
  for (const ins of o.inscription || []) {
    S.font = `700 ${ins.size}px Cinzel`; S.textAlign = 'center'; S.textBaseline = 'middle';
    const n = ins.text.length, shown = Math.ceil(n * clamp(ins.cut ?? 1)), str = ins.text.slice(0, shown) + ' '.repeat(0);
    const full = S.measureText(ins.text).width, lx = (ins.x ?? 0) - full / 2; S.textAlign = 'left';
    S.fillStyle = 'rgba(255,244,218,.45)'; S.fillText(str, lx, ins.y + 2.5);
    S.fillStyle = 'rgba(30,22,16,.92)'; S.fillText(str, lx, ins.y);
  }
  S.globalCompositeOperation = 'destination-out'; S.fillStyle = '#000';
  for (const L of lancets) S.fill(archPath(L, 0));
  S.globalCompositeOperation = 'source-over';
}

// ---------- a frame ----------
const PMW = 1024, PMH = 768;
export class Hall {
  constructor(w = W, h = H) {
    this.w = w; this.h = h;
    this.L = { G: canvas(w, h), S: canvas(w, h), R: canvas(w, h), O: canvas(w, h), P: canvas(PMW, PMH) };
    this.out = canvas(w, h); this.comp = makeComp(this.out);
  }
  /** st = { cam:[x,y,zoom], t, lancets:[L..], content:[{ground,pane,build,light}], floor:bool, inscription, overlay(ctx, M) } */
  render(st) {
    const { G, S, R, O, P } = this.L, ctx = {};
    for (const [k, c] of Object.entries(this.L)) { ctx[k] = c.getContext('2d'); ctx[k].setTransform(1, 0, 0, 1, 0, 0); ctx[k].clearRect(0, 0, c.width, c.height); }
    const cam = st.cam, t = st.t || 0, hw = this.w / 2, hh = this.h / 2;
    const M = new DOMMatrix().translate(hw, hh).scale(cam[2]).translate(-cam[0], -cam[1]);
    const view = [cam[0] - hw / cam[2], cam[1] - hh / cam[2], cam[0] + hw / cam[2], cam[1] + hh / cam[2]];
    const ls = st.lancets;
    drawStone(ctx.S, M, view, ls, st);
    const scale = Math.min(3.5, Math.max(.75, Math.ceil(cam[2] * 4) / 4));
    const bms = ls.map((L, i) => {
      const half = L.w / 2 + 60; const seen = L.cx + half > view[0] && L.cx - half < view[2];
      const c = st.content[i];
      const b = seen || (st.floor && c.light > .01) ? lancetBitmap(L, c, seen ? scale : .75) : null;
      if (b && seen) { ctx.G.setTransform(M); ctx.G.drawImage(b.g, b.x, b.y, b.w, b.h); ctx.S.setTransform(M); ctx.S.drawImage(b.s, b.x, b.y, b.w, b.h); }
      return b;
    });
    const fl = st.persp || { camD: 2600, eyeH: 330 }, sx = st.sx ?? .14, sz = st.sz ?? .95;
    let pmRect = [0, 0, 1, 1];
    if (st.floor) {
      // the coloured patch the sun throws through each lit light on to the flags
      const rx = -2400, rz = 0, rw = 4800, rh = 2600; pmRect = [rx, rz, rw, rh];
      const x = ctx.P; x.fillStyle = '#000'; x.fillRect(0, 0, PMW, PMH);
      const kx = PMW / rw, ky = PMH / rh, PM = new DOMMatrix([kx, 0, -sx * kx, -sz * ky, (FLOOR * sx - rx) * kx, (FLOOR * sz - rz) * ky]);
      x.setTransform(PM);
      bms.forEach((b, i) => { const c = st.content[i]; if (!b || !(c.light > .01)) return; x.globalAlpha = Math.min(1, c.light); x.drawImage(b.g, b.x, b.y, b.w, b.h); x.globalAlpha = 1;
        const lead = canvas(b.s.width, b.s.height); lead.getContext('2d').drawImage(b.s, 0, 0); const lg = lead.getContext('2d'); lg.globalCompositeOperation = 'source-in'; lg.fillStyle = '#000'; lg.fillRect(0, 0, lead.width, lead.height); x.drawImage(lead, b.x, b.y, b.w, b.h); });
      x.setTransform(1, 0, 0, 1, 0, 0);
      const soft = canvas(PMW, PMH), y = soft.getContext('2d'); y.filter = 'blur(4px)'; y.drawImage(P, 0, 0); x.clearRect(0, 0, PMW, PMH); x.drawImage(soft, 0, 0);
    }
    // shafts of light and dust in the air under each lit window
    const proj = (X, Hh, Z) => { const s = cam[2], dist = fl.camD - Z, yb = (FLOOR - cam[1]) * s + hh, y0 = yb - s * fl.eyeH; return [hw + (X - cam[0]) * s * fl.camD / dist, y0 + s * fl.camD * (fl.eyeH - Hh) / dist]; };
    const r = ctx.R; r.globalCompositeOperation = 'lighter';
    ls.forEach((L, i) => {
      const c = st.content[i], lit = c.light || 0; if (lit <= .02 || (st.rays ?? 1) <= 0) return;
      const tint = c.tint || [1, .86, .66], n = 10, rnd = mulberry(77 + i);
      for (let k = 0; k < n; k++) {
        const xa = L.cx - L.w / 2 + k / n * L.w, xb = xa + L.w / n, ytop = L.spr - 60, q = (x, y) => [proj(x, FLOOR - y, 0), proj(x + (FLOOR - y) * sx, 0, (FLOOR - y) * sz)];
        const [a0, a1] = q(xa, ytop), [b0, b1] = q(xb, ytop), [c0, c1] = q(xb, L.bot), [, d1] = q(xa, L.bot), d0 = proj(xa, FLOOR - L.bot, 0);
        const flick = .55 + .45 * Math.sin(k * 2.7 + t * .5 + hash(k + i * 9) * 6) * Math.sin(k * 1.3 + t * .2);
        const I = lit * .034 * flick * (st.rays ?? 1);
        const gr = r.createLinearGradient(a0[0], a0[1], a1[0], a1[1]);
        const col = m => `rgb(${Math.round(255 * Math.min(1, tint[0] * I * m))},${Math.round(255 * Math.min(1, tint[1] * I * m))},${Math.round(255 * Math.min(1, tint[2] * I * m))})`;
        gr.addColorStop(0, col(.05)); gr.addColorStop(.25, col(.8)); gr.addColorStop(.5, col(1)); gr.addColorStop(1, col(.25));
        r.fillStyle = gr; r.beginPath(); for (const [j, p] of [a0, b0, c0, c1, b1, a1].entries()) j ? r.lineTo(...p) : r.moveTo(...p); r.closePath(); r.fill();
      }
      for (let k = 0; k < 70; k++) {
        const u = rnd(), v = (rnd() + t * .012 * (.5 + rnd())) % 1, yw = L.apex + 80 + rnd() * (L.bot - L.apex - 80), x = L.cx - L.w / 2 + u * L.w, Hh = FLOOR - yw;
        const p = proj(x + Hh * sx * v + Math.sin(t * .7 + k) * 8, Hh * (1 - v) + Math.cos(t * .5 + k * 1.7) * 6, Hh * sz * v);
        const a = lit * .2 * (.5 + .5 * Math.sin(t * 2.2 + k * 3.1)) * (st.rays ?? 1);
        r.fillStyle = `rgb(${Math.round(255 * a)},${Math.round(232 * a)},${Math.round(196 * a)})`; r.beginPath(); r.arc(p[0], p[1], (.9 + rnd() * 1.8) * Math.sqrt(cam[2]), 0, 7); r.fill();
      }
    });
    r.globalCompositeOperation = 'source-over';
    if (st.overlay) st.overlay(ctx.O, M);
    this.comp.render(this.L, {
      cam, sunI: 1, sunCol: st.sunCol || [1.02, .98, .92], skyI: st.skyI ?? .1, skyCol: st.skyCol || [.62, .7, .95], amb: st.amb ?? .2, ambCol: st.ambCol || [.95, .86, .78], haze: st.haze ?? .16,
      lancets: ls.map((L, i) => ({ rect: [L.cx - L.w / 2, L.apex, L.cx + L.w / 2, L.bot], I: st.content[i].light || 0 })), glow: st.glow,
      floorMode: st.floor ? 1 : 0, floorY: FLOOR, camD: fl.camD, eyeH: fl.eyeH, patchK: st.patchK ?? .95, pmRect, expo: st.expo ?? 1.02, bloom: st.bloom ?? .3, thr: st.thr ?? .68,
      vign: st.vign ?? .42, sat: st.sat ?? 1.08, contrast: st.contrast ?? .16, fade: st.fade || 0, texK: st.texK ?? .8, time: t,
    });
    return this.out;
  }
}
