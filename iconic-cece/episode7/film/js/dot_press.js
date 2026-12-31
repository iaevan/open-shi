// The halftone dossier.  After lemo-opuscar's halftone-dossier style: paper, a dot screen at an angle, flat spot colours out of register,
// numbered exhibits, tape, pins and string, rubber stamps.  Drawn on canvas; every likeness is a supplied photograph put through the screen.
import { W, H, canvas, image, json, mulberry, clamp, hash, spaced, PAL } from './util.js';

export const DOT = { paper: '#EDE4CF', navy: '#191c3a', pink: '#C8357A', gold: '#F0C352', teal: '#2C7E86', red: '#C0252E' };

let paperTex = null;
export function paper(g) {
  if (!paperTex) {
    paperTex = canvas(); const x = paperTex.getContext('2d'), r = mulberry(12);
    x.fillStyle = DOT.paper; x.fillRect(0, 0, W, H);
    for (let i = 0; i < 700; i++) { const px = r() * W, py = r() * H, s = 30 + r() * 160; const gr = x.createRadialGradient(px, py, 0, px, py, s); gr.addColorStop(0, r() < .5 ? 'rgba(255,252,240,.07)' : 'rgba(150,120,80,.028)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(px - s, py - s, 2 * s, 2 * s); }
    for (let i = 0; i < 5200; i++) { const px = r() * W, py = r() * H, a = r() * 6.28, L = 2 + r() * 9; x.strokeStyle = r() < .5 ? 'rgba(255,255,250,.35)' : 'rgba(110,88,60,.16)'; x.lineWidth = .7; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * L, py + Math.sin(a) * L); x.stroke(); }
  }
  g.drawImage(paperTex, 0, 0);
}

/** a picture ready to be screened: darkness sampled on a fine grid (0 where there is nothing) */
export function plate(img, crop, o = {}) {
  const [sx, sy, sw, sh] = crop || [0, 0, img.width, img.height], k = (o.res ?? 520) / Math.max(sw, sh);
  const c = canvas(Math.max(2, Math.round(sw * k)), Math.max(2, Math.round(sh * k))), g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, sx, sy, sw, sh, 0, 0, c.width, c.height);
  const d = g.getImageData(0, 0, c.width, c.height).data, v = new Float32Array(c.width * c.height);
  for (let i = 0; i < v.length; i++) {
    const a = d[i * 4 + 3] / 255, L = (.299 * d[i * 4] + .587 * d[i * 4 + 1] + .114 * d[i * 4 + 2]) / 255;
    v[i] = a * Math.pow(clamp(1 - (L - (o.black ?? .02)) / ((o.white ?? .8) - (o.black ?? .02))), o.gamma ?? 1.35);
  }
  return { v, w: c.width, h: c.height };
}
/** print the plate as round dots on a turned grid into dst [x,y,w,h]; swell > 1 makes the dots bigger (her voice) */
export function screen(g, P, dst, o = {}) {
  const [x0, y0, w, h] = dst, step = o.step ?? 9, a = (o.angle ?? 15) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), swell = o.swell ?? 1;
  const n = Math.ceil(Math.hypot(w, h) / step / 2) + 1, cx = x0 + w / 2, cy = y0 + h / 2;
  const path = new Path2D();
  for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) {
    const x = cx + (i * ca - j * sa) * step, y = cy + (i * sa + j * ca) * step;
    if (x < x0 || x >= x0 + w || y < y0 || y >= y0 + h) continue;
    const u = (x - x0) / w * P.w | 0, v = (y - y0) / h * P.h | 0, s = P.v[v * P.w + u];
    if (s < .035) continue;
    const r = Math.sqrt(s) * step * .62 * swell;
    path.moveTo(x + r, y); path.arc(x, y, r, 0, 6.2832);
  }
  g.fillStyle = o.color || DOT.navy; g.fill(path);
}

export function sticker(g, x, y, w, h, rot, draw, o = {}) {
  g.save(); g.translate(x, y); g.rotate(rot);
  g.shadowColor = 'rgba(30,20,10,.33)'; g.shadowBlur = o.lift ?? 22; g.shadowOffsetX = 8; g.shadowOffsetY = 14;
  g.fillStyle = o.fill || '#F7F2E4'; g.fillRect(-w / 2, -h / 2, w, h);
  g.shadowColor = 'transparent';
  g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip(); draw(g); g.restore();
  g.restore();
}
export function tape(g, x, y, rot, w = 150, h = 44) {
  g.save(); g.translate(x, y); g.rotate(rot);
  g.fillStyle = 'rgba(222,203,150,.78)'; g.beginPath();
  g.moveTo(-w / 2, -h / 2); for (let i = 0; i <= 6; i++) g.lineTo(-w / 2 + w * i / 6, -h / 2 + (i % 2) * 2);
  g.lineTo(w / 2 + 6, -h / 4); g.lineTo(w / 2, 0); g.lineTo(w / 2 + 5, h / 4); g.lineTo(w / 2, h / 2); g.lineTo(-w / 2, h / 2); g.lineTo(-w / 2 - 6, h / 6); g.lineTo(-w / 2 - 1, -h / 6); g.closePath(); g.fill();
  g.restore();
}
export function pin(g, x, y, color = DOT.red) {
  g.save(); g.fillStyle = 'rgba(30,20,10,.35)'; g.beginPath(); g.ellipse(x + 9, y + 13, 17, 12, .5, 0, 7); g.fill();
  const gr = g.createRadialGradient(x - 6, y - 7, 2, x, y, 20); gr.addColorStop(0, '#fff5'); gr.addColorStop(.18, color); gr.addColorStop(1, '#4a0b10');
  g.fillStyle = color; g.beginPath(); g.arc(x, y, 18, 0, 7); g.fill(); g.fillStyle = gr; g.fill(); g.restore();
}
export function string(g, pts, k = 1) {
  g.save(); g.lineCap = 'round';
  for (const [dx, dy, col, lw] of [[5, 9, 'rgba(30,20,10,.25)', 5], [0, 0, DOT.red, 4.2]]) {
    g.strokeStyle = col; g.lineWidth = lw; g.beginPath();
    let total = 0; const L = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])); const sum = L.reduce((a, b) => a + b, 0) * k;
    g.moveTo(pts[0][0] + dx, pts[0][1] + dy);
    for (let i = 0; i < L.length; i++) {
      const f = clamp((sum - total) / L[i]); if (f <= 0) break;
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], ex = ax + (bx - ax) * f, ey = ay + (by - ay) * f;
      g.quadraticCurveTo((ax + ex) / 2 + dx, (ay + ey) / 2 + dy + 22 * f, ex + dx, ey + dy); total += L[i];
    }
    g.stroke();
  }
  g.restore();
}
/** big headline with the two spot colours slipped out of register behind the key */
export function headline(g, str, x, y, size, o = {}) {
  g.save(); g.font = `900 ${size}px Shoulders`; g.textBaseline = 'alphabetic'; const tr = o.track ?? size * .012, al = o.align || 'left';
  g.globalCompositeOperation = 'multiply';
  g.fillStyle = o.under || DOT.pink; spaced(g, str, x + size * .035, y + size * .028, tr, al);
  g.fillStyle = o.color || DOT.navy; const w = spaced(g, str, x, y, tr, al);
  g.restore(); return w;
}
export function label(g, str, x, y, size, o = {}) {
  g.save(); g.font = `${o.weight ?? 700} ${size}px Montserrat`; g.fillStyle = o.color || DOT.navy; const w = spaced(g, str, x, y, o.track ?? size * .22, o.align || 'left'); g.restore(); return w;
}
/** a rubber stamp: double ruled box, ink that did not quite take.  k 0..1 is the strike */
export function stamp(g, str, x, y, size, rot, k = 1, color = DOT.red) {
  if (k <= 0) return;
  g.save(); g.font = `900 ${size}px Shoulders`;
  const tr = size * .08, w = [...str].reduce((a, c) => a + g.measureText(c).width, 0) + tr * (str.length - 1) + size * .8, h = size * 1.32;
  const c = canvas(Math.ceil(w + 60), Math.ceil(h + 60)), s = c.getContext('2d');
  s.translate(c.width / 2, c.height / 2); s.strokeStyle = color; s.fillStyle = color; s.lineWidth = size * .085; s.strokeRect(-w / 2, -h / 2, w, h); s.lineWidth = size * .03; s.strokeRect(-w / 2 + size * .15, -h / 2 + size * .15, w - size * .3, h - size * .3);
  s.font = `900 ${size}px Shoulders`; s.textBaseline = 'middle'; spaced(s, str, 0, size * .04, tr, 'center');
  const r = mulberry(str.length * 131); s.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < w * h / 190; i++) { s.globalAlpha = .25 + r() * .7; s.beginPath(); s.arc((r() - .5) * w * 1.05, (r() - .5) * h * 1.1, .6 + r() * r() * size * .03, 0, 7); s.fill(); }
  const sc = 1 + 1.4 * Math.pow(1 - clamp(k), 3);
  g.translate(x, y); g.rotate(rot); g.scale(sc, sc); g.globalAlpha = clamp(k * 1.6) * .93; g.globalCompositeOperation = 'multiply'; g.drawImage(c, -c.width / 2, -c.height / 2);
  g.restore();
}
/** silhouette polygons filled with one spot colour, slipped from the dots */
export function silhouette(g, polys, map, color, dx = 0, dy = 0) {
  g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = color; g.beginPath();
  for (const P of polys) { P.forEach((p, i) => { const [x, y] = map(p); i ? g.lineTo(x + dx, y + dy) : g.moveTo(x + dx, y + dy); }); g.closePath(); }
  g.fill('evenodd'); g.restore();
}
export async function figurePlate(photo, o = {}) {
  const meta = (await json('media/p/meta.json'))[photo], tone = await image(`media/p/${photo}_tone.png`);
  const [bx, by, bw, bh] = meta.box, crop = o.crop || [bx, by, bw, Math.min(bh, bh * (o.zoom ?? 1))];
  return { meta, crop, P: plate(tone, crop, { res: o.res ?? 620, black: o.black ?? .02, white: o.white ?? .72, gamma: o.gamma ?? 1.5 }) };
}
