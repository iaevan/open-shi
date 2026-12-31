// The timeline player: finds the shot for a film time, builds its picture (baked once, then moved), and joins it to the one before.
import { W, H, FPS, canvas, json, image, clamp } from './util.js';
import { join, TR_DUR, put, P } from './kit.js';
import { GLASS } from './scenes_glass.js';
import { WOOD } from './scenes_wood.js';
import { DOTS } from './scenes_dot.js';
import { SILK } from './scenes_silk.js';

const SCENES = { ...GLASS, ...WOOD, ...DOTS, ...SILK };

export async function makeFilm() {
  const tl = await json('media/timeline.json'), shots = tl.shots;
  const env = await json('media/env.json');
  const lts = await Promise.all(tl.lower_thirds.map(async (l, i) => ({ ...l, im: await image(`media/lt/${i}.png`) })));
  const built = new Map();                        // shot index -> promise of its scene
  const scratch = canvas(), tail = canvas(); let tailOf = -1;
  const scene = i => {
    if (!built.has(i)) {
      const sh = shots[i], make = SCENES[sh.s];
      if (!make) throw new Error('no scene ' + sh.s);
      built.set(i, make(sh.p, { ...sh, d: sh.t1 - sh.t0, env, tl }));
      for (const k of built.keys()) if (k < i - 1 || k > i + 1) built.delete(k);
    }
    return built.get(i);
  };
  const find = t => { let lo = 0, hi = shots.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (shots[m].t0 <= t + 1e-6) lo = m; else hi = m - 1; } return lo; };

  async function draw(g, t) {
    const i = find(t), sh = shots[i];
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.fillStyle = '#060307'; g.fillRect(0, 0, W, H);
    if (t < sh.t0 || t >= sh.t1 + 1e-6) return;                         // cards and stings are made elsewhere
    const S = await scene(i);
    g.save(); await S.draw(g, t); g.restore();
    const kind = sh.tr || 'cut', d = TR_DUR[kind] ?? 0, u = t - sh.t0;
    if (d && u < d) {
      let old = null;
      if (kind !== 'black' && i > 0 && Math.abs(shots[i - 1].t1 - sh.t0) < .01) {
        if (tailOf !== i) {
          const Q = await scene(i - 1), q = tail.getContext('2d');
          q.setTransform(1, 0, 0, 1, 0, 0); q.save(); await Q.draw(q, sh.t0 - 1 / FPS); q.restore(); tailOf = i;
        }
        old = tail;
      }
      g.save(); join(g, kind, old, u / d, scratch); g.restore();
    }
    // the end of a chapter breathes out to black
    const c = tl.chapters[sh.ch];
    if (c.end - t < .5) { g.fillStyle = `rgba(6,3,7,${clamp(1 - (c.end - t) / .5)})`; g.fillRect(0, 0, W, H); }
    for (const l of lts) {
      const a = P(t, l.t0, .6) * (1 - P(t, l.t1 - .5, .5)); if (a <= .01) continue;
      const low = sh.s === 'dclip';                 // footage in a frame: the label sits under it
      g.globalAlpha = a; g.drawImage(l.im, (low ? 40 : 96) - (1 - a) * 80, H - (low ? 140 : 250)); g.globalAlpha = 1;
    }
  }
  return { dur: tl.total, draw };
}
