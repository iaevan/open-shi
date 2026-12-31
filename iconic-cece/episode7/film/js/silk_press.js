// Screen prints.  Built on lemo-opuscar's silk engine (opaque flat inks, a slipped register, the squeegee's pull and its bead of wet
// ink).  The portrait inks are separated from a supplied photograph by silk_prep.py, so skin and clothes keep their own tones.
import * as S from '../engines/silk.js';
import { W, H, canvas, image, json, mulberry, clamp, spaced, PAL } from './util.js';

export const SHEET = [150, 56, 1620, 968];   // x, y, w, h of the paper on the table
const PAPER = '#F2E8D3';
let tex = null, table = null;

function printTable(g) {
  if (!table) {
    table = canvas(); const x = table.getContext('2d'), r = mulberry(5);
    const gr = x.createRadialGradient(960, 480, 200, 960, 540, 1300); gr.addColorStop(0, '#3a1c36'); gr.addColorStop(1, '#150a14'); x.fillStyle = gr; x.fillRect(0, 0, W, H);
    for (let i = 0; i < 2600; i++) { const px = r() * W, py = r() * H; x.strokeStyle = r() < .5 ? 'rgba(255,225,200,.05)' : 'rgba(0,0,0,.16)'; x.lineWidth = .6 + r() * 1.6; x.beginPath(); x.moveTo(px, py); x.lineTo(px + 40 + r() * 190, py + (r() - .5) * 3); x.stroke(); }
    for (let i = 0; i < 26; i++) { const px = r() * W, py = r() * H, s = 6 + r() * 34; x.fillStyle = ['#B2206F', '#D6B060', '#FAEED6', '#2C7E86'][i % 4]; x.globalAlpha = .12 + r() * .2; x.beginPath(); x.ellipse(px, py, s, s * (.35 + r() * .5), r() * 3, 0, 7); x.fill(); } x.globalAlpha = 1;
  }
  g.drawImage(table, 0, 0);
}

export async function separation(id) {
  const meta = await json(`media/s/${id}.json`);
  const layers = await Promise.all(meta.inks.map(async (col, i) => {
    const m = await image(`media/s/${id}_${i}.png`), c = canvas(meta.w, meta.h), g = c.getContext('2d');
    g.drawImage(m, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, meta.w, meta.h);
    return c;
  }));
  return { ...meta, layers };
}

/** type printed as an ink layer */
export function type(str, x, y, font, o = {}) {
  return { paint: (g, colour) => { g.font = font; g.fillStyle = colour; g.textBaseline = 'alphabetic'; spaced(g, str, x, y, o.track ?? 0, o.align || 'left'); } };
}
export const shape = path => ({ path });

export class Poster {
  constructor() { this.c = canvas(SHEET[2], SHEET[3]); this.g = this.c.getContext('2d'); tex = tex || S.makeTextures(PAPER); }
  /**
   * items: [{part | sep, box, color, p, dir, reg, lead}] in sheet coordinates, printed in order; p 0..1 is how far that pull has gone.
   * o.squeegee: {at (index of the item being pulled), color}
   */
  render(g, items, o = {}) {
    const [sx, sy, sw, sh] = SHEET, s = this.g;
    s.setTransform(1, 0, 0, 1, 0, 0); s.globalAlpha = 1; s.globalCompositeOperation = 'source-over';
    S.paperSheet(s, tex, 0, 0, sw, sh);
    for (const it of items) {
      const p = it.p ?? 1; if (p <= 0) continue;
      s.save();
      if (p < 1) s.clip(S.wipeRegion([0, 0, sw, sh], it.dir || 'down', p, it.seed || 3, 34));
      if (it.sep) {
        const [bx, by, bw, bh] = it.box, reg = it.reg || [0, 0];
        for (const i of it.pulls) s.drawImage(it.sep.layers[i], bx + reg[0] * (i % 2 ? 1 : -1), by + reg[1], bw, bh);
      } else S.ink(s, it.part, { color: it.color, reg: it.reg, trap: it.trap, alpha: it.alpha });
      s.restore();
    }
    S.inkFinish(s, tex, 0, 0, sw, sh, .6, .8);
    this._marks(s, sw, sh, o.swatches || []);
    printTable(g);
    g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 44; g.shadowOffsetX = 14; g.shadowOffsetY = 24; g.drawImage(this.c, sx, sy); g.restore();
    if (o.pull && o.pull.p > 0 && o.pull.p < 1) {
      const d = o.pull.dir || 'down', f = S.wipeFront([sx, sy, sw, sh], d, o.pull.p, 34);
      const [a, b, lead] = d === 'down' ? [[sx - 34, f], [sx + sw + 34, f], [0, 1]] : [[f, sy - 24], [f, sy + sh + 24], [1, 0]];
      S.squeegee(g, a, b, lead, { color: o.pull.color, roll: o.pull.roll || 0, scale: 1.25, bead: 30, seed: 4 });
    }
  }
  _marks(s, sw, sh, swatches) {
    s.save(); s.strokeStyle = 'rgba(30,12,24,.75)'; s.lineWidth = 1.6;
    for (const [x, y] of [[24, 24], [sw - 24, 24], [24, sh - 24], [sw - 24, sh - 24]]) { s.beginPath(); s.arc(x, y, 8, 0, 7); s.moveTo(x - 15, y); s.lineTo(x + 15, y); s.moveTo(x, y - 15); s.lineTo(x, y + 15); s.stroke(); }
    swatches.forEach((col, i) => { s.fillStyle = col; s.fillRect(sw - 66 - (swatches.length - i) * 30, sh - 35, 26, 22); });
    s.restore();
  }
}
export { S, PAPER };
