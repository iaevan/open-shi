// Shared helpers for the timeline: easing, sprites, text that arrives on a spoken word, and the joins between shots.
import { W, H, canvas, clamp, seg, ss, eio, eo, back, hash, spaced, mulberry } from './util.js';
import * as S from '../engines/silk.js';

export const P = (t, a, d = .4) => clamp((t - a) / d);                 // 0..1 progress of something that starts at a
export const lerp = (a, b, k) => a + (b - a) * k;
export const lerp2 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

/** draw a sprite centred at (x, y) */
export function put(g, img, x, y, o = {}) {
  const a = o.alpha ?? 1; if (a <= .002) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); if (o.rot) g.rotate(o.rot); if (o.sc != null) g.scale(o.sc, o.sc);
  if (o.shadow) { g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = o.shadow; g.shadowOffsetX = o.shadow * .25; g.shadowOffsetY = o.shadow * .5; }
  g.drawImage(img, -img.width / 2, -img.height / 2); g.restore();
}
/** a card slammed down on the table: big and faint, then settled, with a little rebound */
export function slam(g, img, x, y, t, t0, o = {}) {
  const p = P(t, t0 - .06, .22); if (p <= 0) return;
  const q = P(t, t0 + .16, .3), bounce = Math.sin(q * Math.PI) * .025 * (1 - q);
  put(g, img, x, y, { ...o, sc: (o.sc ?? 1) * (1 + .55 * Math.pow(1 - p, 2) - bounce), alpha: (o.alpha ?? 1) * Math.min(1, p * 1.7), rot: (o.rot || 0) + (1 - p) * (o.spin ?? -.04), shadow: o.shadow ?? 26 - 14 * p });
}
/** the camera over a baked picture: the picture is k times the frame; view {z (1..k, relative), x, y (offsets in frame px)} */
export function camBlit(g, img, k, view = {}) {
  const z = view.z ?? 1, sw = img.width / z, sh = img.height / z;
  let sx = (img.width - sw) / 2 + (view.x || 0) * k, sy = (img.height - sh) / 2 + (view.y || 0) * k;
  sx = clamp(sx, 0, img.width - sw); sy = clamp(sy, 0, img.height - sh);
  g.drawImage(img, sx, sy, sw, sh, 0, 0, W, H);
  return { sx, sy, sw, sh, map: (x, y) => [(x - sx) * W / sw, (y - sy) * H / sh], s: W / sw };
}
/** pick between baked states: states[k] is the picture at step k; x is fractional */
export function blend(g, states, x, draw) {
  const n = states.length - 1, i = clamp(Math.floor(x), 0, n), f = clamp(x - i);
  draw(g, states[i], 1);
  if (i < n && f > .002) draw(g, states[i + 1], f);
}

/** letter-spaced text drawn once into a sprite */
export function textSprite(str, font, size, o = {}) {
  const c0 = canvas(8, 8), m = c0.getContext('2d'); m.font = `${font.replace('#', size)}`;
  const tr = o.track ?? 0, w = [...str].reduce((a, ch) => a + m.measureText(ch).width, 0) + tr * (str.length - 1);
  const pad = Math.ceil(size * .5), c = canvas(Math.ceil(w) + pad * 2, Math.ceil(size * 1.6) + pad), g = c.getContext('2d');
  g.font = m.font; g.textBaseline = 'alphabetic';
  const x = c.width / 2, y = c.height / 2 + size * .34;
  if (o.shadow) { g.shadowColor = o.shadow; g.shadowBlur = size * .25; g.shadowOffsetY = size * .05; }
  if (o.stroke) { g.strokeStyle = o.stroke; g.lineWidth = o.lineWidth ?? size * .1; g.lineJoin = 'round'; let cx = x - w / 2; for (const ch of str) { g.strokeText(ch, cx, y); cx += g.measureText(ch).width + tr; } }
  if (o.gilt) {
    g.fillStyle = '#1b1005'; spaced(g, str, x, y, tr, 'center'); g.shadowColor = 'transparent';
    const gr = g.createLinearGradient(0, y - size * .75, 0, y + size * .1);
    gr.addColorStop(0, '#fff0c4'); gr.addColorStop(.45, '#e3bd68'); gr.addColorStop(.62, '#a97a2c'); gr.addColorStop(1, '#e9c87a'); g.fillStyle = gr;
  } else g.fillStyle = o.color || '#fff';
  if (o.under) { g.save(); g.fillStyle = o.under; spaced(g, str, x + size * .035, y + size * .028, tr, 'center'); g.restore(); }
  spaced(g, str, x, y, tr, 'center');
  c.textW = w; return c;
}
/** a line of text rising into place at time t0 */
export function rise(g, spr, x, y, t, t0, o = {}) {
  const p = eo(P(t, t0 - .05, o.d ?? .42)); if (p <= 0) return;
  put(g, spr, x, y + (1 - p) * (o.dy ?? 30), { alpha: p * (o.alpha ?? 1), sc: o.sc });
}
/** a soft dark pool behind lettering, so it reads over anything */
export function pool(g, x, y, rx, ry, a = .6) {
  g.save(); g.translate(x, y); g.scale(1, ry / rx);
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, `rgba(8,4,8,${a})`); gr.addColorStop(.6, `rgba(8,4,8,${a * .6})`); gr.addColorStop(1, 'rgba(8,4,8,0)');
  g.fillStyle = gr; g.fillRect(-rx, -rx, 2 * rx, 2 * rx); g.restore();
}
/** motes of dust drifting in the light */
export function dust(g, t, o = {}) {
  const n = o.n ?? 90, r = mulberry(o.seed ?? 5);
  g.save(); g.globalCompositeOperation = 'screen';
  for (let i = 0; i < n; i++) {
    const x0 = r() * W, y0 = r() * H, sp = 6 + r() * 20, ph = r() * 7, rad = .8 + r() * 2.4;
    const x = (x0 + t * sp * .7 + Math.sin(t * .6 + ph) * 14 + W) % W, y = (y0 + t * sp * .45 + Math.cos(t * .4 + ph) * 10 + H) % H;
    g.fillStyle = `rgba(255,226,178,${(.10 + .16 * (.5 + .5 * Math.sin(t * 1.7 + ph))) * (o.a ?? 1)})`;
    g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
  }
  g.restore();
}
export function vignette(g, a = .45) {
  const gr = g.createRadialGradient(W / 2, H / 2, H * .42, W / 2, H / 2, W * .66);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = gr; g.fillRect(0, 0, W, H);
}

// ---------- the joins between shots ----------
export const TR_DUR = { black: .5, cross: .45, cut: 0, flash: .3, shard: .7, peel: .65, pull: .6, paper: .45 };
let shards = null;
function shardMesh() {
  if (shards) return shards;
  const nx = 9, ny = 6, r = mulberry(41), pts = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) pts.push([i / nx * W + (i && i < nx ? (r() - .5) * W / nx * .7 : 0), j / ny * H + (j && j < ny ? (r() - .5) * H / ny * .7 : 0)]);
  const at = (i, j) => pts[j * (nx + 1) + i]; shards = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1);
    for (const tri of (r() < .5 ? [[a, b, c], [a, c, d]] : [[a, b, d], [b, c, d]])) {
      const cx = (tri[0][0] + tri[1][0] + tri[2][0]) / 3, cy = (tri[0][1] + tri[1][1] + tri[2][1]) / 3;
      shards.push({ tri, cx, cy, delay: Math.hypot(cx - W / 2, cy - H / 2) / 1400 * .35 + r() * .08, vx: (cx - W / 2) * (.12 + r() * .2), vy: 90 + r() * 260, rot: (r() - .5) * 1.1 });
    }
  }
  return shards;
}
/** g already holds the new frame; `old` is the last frame of the shot before; k 0..1 */
export function join(g, kind, old, k, scratch) {
  if (k >= 1) return;
  if (kind === 'black') { g.fillStyle = `rgba(6,3,7,${1 - ss(k)})`; g.fillRect(0, 0, W, H); return; }
  if (!old) return;
  if (kind === 'cross') { g.globalAlpha = 1 - ss(k); g.drawImage(old, 0, 0); g.globalAlpha = 1; return; }
  if (kind === 'flash') { if (k < .34) { g.globalAlpha = 1 - k / .34; g.drawImage(old, 0, 0); g.globalAlpha = 1; } const a = Math.max(0, 1 - Math.abs(k - .34) / .5); g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = `rgba(255,236,196,${.8 * a * a})`; g.fillRect(0, 0, W, H); g.restore(); return; }
  if (kind === 'shard') {
    for (const s of shardMesh()) {
      const u = clamp((k - s.delay) / (1 - .45)); if (u >= 1) continue;
      const e = u * u;
      g.save(); g.globalAlpha = 1 - e; g.translate(s.cx + s.vx * e, s.cy + s.vy * e); g.rotate(s.rot * e); g.translate(-s.cx, -s.cy);
      g.beginPath(); g.moveTo(...s.tri[0]); g.lineTo(...s.tri[1]); g.lineTo(...s.tri[2]); g.closePath(); g.save(); g.clip(); g.drawImage(old, 0, 0); g.restore();
      g.strokeStyle = `rgba(255,232,190,${.7 * (1 - u) * Math.min(1, u * 8)})`; g.lineWidth = 2.2; g.stroke(); g.restore();
    }
    return;
  }
  if (kind === 'peel') {     // the old sheet is lifted off from the right, its blank back showing along the fold
    const e = eio(k), x = W + 260 - e * (W + 620), lean = 240;
    g.save(); g.beginPath(); g.moveTo(-10, -10); g.lineTo(x + lean, -10); g.lineTo(x - lean, H + 10); g.lineTo(-10, H + 10); g.closePath(); g.clip(); g.drawImage(old, 0, 0); g.restore();
    const fw = 170 * Math.sin(Math.PI * clamp(k * .9 + .05));
    g.save(); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 40; g.shadowOffsetX = 22;
    const gr = g.createLinearGradient(x - fw, 0, x + 6, 0); gr.addColorStop(0, '#d9cfb6'); gr.addColorStop(.55, '#f6efdc'); gr.addColorStop(1, '#a99f86');
    g.fillStyle = gr; g.beginPath(); g.moveTo(x + lean, -10); g.lineTo(x + lean - fw, -10); g.lineTo(x - lean - fw, H + 10); g.lineTo(x - lean, H + 10); g.closePath(); g.fill(); g.restore();
    return;
  }
  if (kind === 'pull') {     // the new print is pulled across by the squeegee
    const p = eio(k), done = S.wipeRegion([0, 0, W, H], 'right', p, 7, 44);
    const c = scratch.getContext('2d'); c.save(); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, H); c.drawImage(old, 0, 0); c.globalCompositeOperation = 'destination-out'; c.fill(done); c.restore();
    g.drawImage(scratch, 0, 0);
    const f = S.wipeFront([0, 0, W, H], 'right', p, 44);
    if (p > 0 && p < 1) S.squeegee(g, [f, -30], [f, H + 30], [1, 0], { color: '#B2206F', scale: 1.5, bead: 34, seed: 4, roll: k * 8 });
    return;
  }
  if (kind === 'paper') {
    const e = eio(k), x = (1 - e) * (W + 60);
    scratch.getContext('2d').drawImage(g.canvas, 0, 0);
    g.drawImage(old, 0, 0);
    g.fillStyle = `rgba(10,6,4,${.35 * e})`; g.fillRect(0, 0, W, H);
    g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 50; g.shadowOffsetX = -20; g.drawImage(scratch, x, 0); g.restore();
  }
}
export { W, H, canvas, clamp, seg, ss, eio, eo, back, hash, mulberry };
