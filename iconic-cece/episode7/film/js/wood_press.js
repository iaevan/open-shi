// Relief prints.  Built on lemo-opuscar's woodcut engine: a knife carves the block live (the photograph's own light decides how wide
// each cut is and which way it runs), then the block is inked and pulled on laid paper, with one optional colour plate.
import * as WC from '../engines/woodcut/index.js';
import { drawStrokes } from '../engines/woodcut/knife.js';
import { W, H, canvas, image, json, mulberry, clamp } from './util.js';

export class Block {
  constructor(w = W, h = H) {
    this.w = w; this.h = h;
    this.mask = canvas(w, h); this.colour = canvas(w, h);
    this.m = this.mask.getContext('2d'); this.c = this.colour.getContext('2d');
    this.printer = WC.makePrinter(w, h);
  }
  /** draw(mask ctx, colour ctx) in plate coordinates under the camera, then print; o.tints: washes laid on the pulled print (her skin tone) */
  print(cam, draw, o = {}) {
    const { m, c } = this;
    const { w, h } = this;
    m.setTransform(1, 0, 0, 1, 0, 0); m.fillStyle = o.ground || '#fff'; m.fillRect(0, 0, w, h);
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, w, h);
    const M = new DOMMatrix().translate(w / 2, h / 2).scale(cam[2]).translate(-cam[0], -cam[1]); m.setTransform(M); c.setTransform(M);
    draw(m, c);
    const pulled = this.printer.render(this.mask, this.colour, { paper: '#EFE7D4', ink: '#150d12', plate: '#B2206F', seed: 3, inkSeed: o.inkSeed ?? 3, reg: [4, 3], edge: .9, plateAmt: 1, ...o.print });
    if (!o.tints) return pulled;
    const out = this.out || (this.out = canvas(this.w, this.h)), g = out.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.drawImage(pulled, 0, 0);
    g.globalCompositeOperation = 'multiply'; g.setTransform(M); for (const f of o.tints) f(g); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over';
    return out;
  }
}

/** a figure from a photograph, placed by its face: faceW plate px wide, face centre at (x, y) */
export async function figure(photo, o) {
  const meta = (await json('media/p/meta.json'))[photo], tone = await image(`media/p/${photo}_tone.png`), skin = await image(`media/p/${photo}_skin.png`);
  const [fx, fy, fw, fh] = meta.face, s = o.faceW / fw, ox = o.x - (fx + fw / 2) * s, oy = o.y - (fy + fh / 2) * s;
  const toPlate = ([x, y]) => [ox + x * s, oy + y * s];
  const polys = meta.sil.map(P => P.map(toPlate));
  const [bx, by, bw, bh] = meta.box;
  const x0 = Math.max(-160, ox + bx * s - 4), y0 = Math.max(-120, oy + by * s - 4), x1 = Math.min(W + 160, ox + (bx + bw) * s + 4), y1 = Math.min(H + 120, oy + (by + bh) * s + 4);
  const rect = [x0, y0, x1 - x0, y1 - y0];
  const src = canvas(Math.round(rect[2]), Math.round(rect[3])), g = src.getContext('2d');
  g.setTransform(s, 0, 0, s, ox - x0, oy - y0); g.drawImage(tone, 0, 0);
  const sp = o.sp ?? 7.2;
  // the face is cut on its own, the way an engraver would: finer, calmer lines that follow only the large forms, so skin stays smooth
  const [cx, cy] = [o.x, o.y + fh * s * .03], ax = fw * s * .56, ay = fh * s * .56;
  const oval = Array.from({ length: 48 }, (_, k) => [cx + Math.cos(k / 48 * Math.PI * 2) * ax, cy + Math.sin(k / 48 * Math.PI * 2) * ay]);
  const body = WC.woodcutFilter(src, {
    rect, region: new WC.Region([...polys, oval], { res: 3 }), sp, wmax: sp * 1.04, lo: .08, hi: 1, black: o.black ?? .04, white: o.white ?? .86, gamma: o.gamma ?? .95, res: 2,
    seg: [sp * 5, sp * 22], tensor: 6, smooth: 4, seed: o.seed ?? 3, reveal: o.reveal,
  });
  const fsp = o.faceSp ?? sp * .68, line = await image(`media/p/${photo}_line.png`);
  const face = WC.woodcutFilter(src, {
    rect, region: new WC.Region([oval], { res: 2 }), sp: fsp, wmax: fsp * 1.02, lo: .07, hi: .96, black: .12, white: .93, gamma: 1.12, res: 2, pre: 1,
    seg: [fsp * 12, fsp * 40], gap: [0, .4], tensor: 18, smooth: 14, coh: .45, a0: -.32, seed: 17, reveal: o.reveal,
  });
  const F = { strokes: body.strokes.concat(face.strokes) };
  const halo = polys.flatMap((P, i) => WC.cutAlong(WC.offsetPoly(P, 9), { closed: true, w: o.halo ?? 13, seg: [70, 220], gap: [0, 3], seed: 31 + i, reveal: o.reveal ? { t0: o.reveal.t0, t1: o.reveal.t0 + (o.reveal.t1 - o.reveal.t0) * .45, speed: 2600 } : null }));
  return {
    meta, polys, toPlate, scale: s, strokes: F.strokes, halo,
    /** her skin, in the tone the photograph has it */
    tint(g, k = 1) { g.save(); g.globalAlpha = k; g.translate(ox, oy); g.scale(s, s); g.drawImage(skin, 0, 0); g.restore(); },
    draw(m, t) {
      drawStrokes(m, halo, { t, color: '#fff' });
      WC.fillPoly(m, polys, '#000');
      drawStrokes(m, F.strokes, { t, color: '#fff' });
      const k = o.reveal ? clamp((t - o.reveal.t0 - (o.reveal.t1 - o.reveal.t0) * .7) / ((o.reveal.t1 - o.reveal.t0) * .3 + .3)) : 1;
      if (k > 0) { m.save(); m.globalAlpha = k; m.translate(ox, oy); m.scale(s, s); m.drawImage(line, 0, 0); m.restore(); }
    },
  };
}

/** rays carved outward from a point: the ground behind a figure */
export function sunburst(cx, cy, o = {}) {
  const strokes = WC.rays(cx, cy, { n: o.n ?? 96, r0: o.r0 ?? 300, r1: o.r1 ?? [1300, 1900], w: o.w ?? 22, bend: .035, jit: .7, seed: o.seed ?? 8, reveal: o.reveal });
  return { draw: (m, t, colour = '#000') => drawStrokes(m, strokes, { t, color: colour }) };
}

/** block lettering: ink capitals on the paper, each letter with a knife line running inside it */
export function carvedType(m, str, x, y, size, o = {}) {
  m.save(); m.font = `${size}px Slab`; m.textAlign = o.align || 'left'; m.textBaseline = 'alphabetic'; m.translate(x, y); m.rotate(o.rot || 0);
  const w = m.measureText(str).width, n = str.length, shown = str.slice(0, Math.ceil(n * clamp(o.k ?? 1)));
  if (o.halo !== 0) { m.strokeStyle = '#fff'; m.lineJoin = 'round'; m.lineWidth = o.halo ?? size * .14; m.strokeText(shown, 0, 0); }
  m.fillStyle = o.fill || '#000'; m.fillText(shown, 0, 0);
  if (o.inline !== false) { m.strokeStyle = o.fill === '#fff' ? '#000' : '#fff'; m.lineWidth = Math.max(2, size * .016); m.strokeText(shown, -size * .035, -size * .035); }
  m.restore(); return w;
}

/** a carved plank: an ink bar with a double cut border and paper lettering */
export function plank(m, str, x, y, size, o = {}) {
  m.save(); m.translate(x, y); m.rotate(o.rot || 0); m.font = `${size}px Slab`;
  const w = m.measureText(str).width + size * 1.1, h = size * 1.55, rnd = mulberry(str.length * 7 + 3);
  if (o.colour) { o.colour.save(); o.colour.translate(x, y); o.colour.rotate(o.rot || 0); o.colour.clearRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28); o.colour.restore(); }
  m.fillStyle = '#fff'; m.fillRect(-w / 2 - 10, -h / 2 - 10, w + 20, h + 20);
  m.fillStyle = '#000'; m.fillRect(-w / 2, -h / 2, w, h);
  m.strokeStyle = '#fff'; m.lineWidth = 3.5; m.strokeRect(-w / 2 + 12, -h / 2 + 12, w - 24, h - 24);
  m.lineWidth = 2.2; m.beginPath();
  for (let i = 0; i < 46; i++) { const px = -w / 2 + 20 + rnd() * (w - 60), py = (rnd() < .5 ? -1 : 1) * Math.max(h / 2 - 22 - rnd() * 6, size * .5), L = 14 + rnd() * 50; m.moveTo(px, py); m.lineTo(px + L, py + (rnd() - .5) * 2); }
  m.stroke();
  m.fillStyle = '#fff'; m.textAlign = 'center'; m.textBaseline = 'middle'; m.fillText(str, 0, size * .05);
  m.restore(); return w;
}
export { WC, drawStrokes };
