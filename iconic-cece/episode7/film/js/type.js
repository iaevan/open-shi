// Lettering laid over a press: gilded capitals for the window, and the soft shadow that keeps it readable.
import { spaced } from './util.js';
export function gilt(g, str, x, y, size, o = {}) {
  g.save();
  g.font = `${o.weight ?? 700} ${size}px ${o.font ?? 'Cinzel'}`; g.textBaseline = 'alphabetic';
  const gr = g.createLinearGradient(0, y - size * .75, 0, y + size * .1);
  gr.addColorStop(0, '#fff0c4'); gr.addColorStop(.45, '#e3bd68'); gr.addColorStop(.62, '#a97a2c'); gr.addColorStop(1, '#e9c87a');
  g.globalAlpha = o.alpha ?? 1;
  g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = size * .22; g.shadowOffsetY = size * .05;
  g.fillStyle = '#1b1005'; spaced(g, str, x, y, o.track ?? size * .04, o.align ?? 'center');
  g.shadowBlur = 0; g.shadowOffsetY = 0;
  g.fillStyle = gr; const w = spaced(g, str, x, y, o.track ?? size * .04, o.align ?? 'center');
  g.restore(); return w;
}
