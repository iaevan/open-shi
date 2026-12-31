// The window scenes (chapters 1 and 6).  Each picture is baked by the glass engine once per state of the light, then the camera,
// the lettering, a sheen through the glass and the dust move over it.
import { Hall, SIX, lancet, loadPane, paneRect, archPath, FLOOR, BOT } from './glass_press.js';
import { W, H, canvas, image, clamp, eio, eo, ss, seg, monotone } from './util.js';
import { P, lerp, textSprite, rise, pool, dust, camBlit, put, vignette } from './kit.js';

const halls = new Map();
const hall = k => { if (!halls.has(k)) halls.set(k, new Hall(Math.round(W * k), Math.round(H * k))); return halls.get(k); };
const GROUND6 = ['cobalt', 'green', 'ruby', 'teal', 'purple', 'amber'], PANE6 = ['l1', 'l2', 'l3', 'l4', 'l5', 'l6'];
const INSCRIPTION = 'THERE WILL BE LAUGHTER HERE';
const six = () => Promise.all(PANE6.map(loadPane));

/** bake(state) -> canvas, cached by the state's key */
function baker(k, make) {
  const cache = new Map();
  return state => {
    const key = JSON.stringify(state);
    if (!cache.has(key)) {
      const st = make(state), [x, y, z] = st.cam;
      const out = hall(k).render({ t: 3, ...st, cam: [x, y, z * k] });
      const c = canvas(out.width, out.height); c.getContext('2d').drawImage(out, 0, 0); cache.set(key, c);
    }
    return cache.get(key);
  };
}
/** a zoom that keeps the screen point (ax, ay) where it is */
const anchor = (z, ax, ay) => ({ z, x: (ax - W / 2) * (1 - 1 / z), y: (ay - H / 2) * (1 - 1 / z) });
const toScreen = (cam, x, y) => [W / 2 + (x - cam[0]) * cam[2], H / 2 + (y - cam[1]) * cam[2]];
/** screen-space outline of a lancet's glass after the bake camera and the blit */
function glassPath(L, cam, view) {
  const s = view.s, k = view.k, m = new DOMMatrix().scale(s).translate(-view.sx, -view.sy).scale(k).translate(W / 2, H / 2).scale(cam[2]).translate(-cam[0], -cam[1]);
  const p = new Path2D(); p.addPath(archPath(L, 40), m); return p;
}
/** a slow bright band travelling through the glass */
function sheen(g, paths, t, speed = 170, a = .2) {
  g.save(); const clip = new Path2D(); for (const p of paths) clip.addPath(p); g.clip(clip); g.globalCompositeOperation = 'screen';
  const x = ((t * speed) % (W + 1100)) - 550;
  const gr = g.createLinearGradient(x - 260, 0, x + 260, 260); gr.addColorStop(0, 'rgba(255,230,180,0)'); gr.addColorStop(.5, `rgba(255,236,196,${a})`); gr.addColorStop(1, 'rgba(255,230,180,0)');
  g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
}
/** draw the two bakes either side of a light value */
function lit(g, bake, levels, v, state, view, k) {
  let i = 0; while (i < levels.length - 2 && v > levels[i + 1]) i++;
  const a = levels[i], b = levels[Math.min(i + 1, levels.length - 1)], f = b > a ? clamp((v - a) / (b - a)) : 0;
  let r = null;
  if (f < .999) r = camBlit(g, bake(state(a)), k, view);
  if (f > .001) { g.globalAlpha = f < .999 ? f : 1; r = camBlit(g, bake(state(b)), k, view); g.globalAlpha = 1; }
  r.k = k; return r;
}
const keyed = keys => {
  const k = keys.map(([t, v]) => [t, v]);
  return (t, t0) => { const q = k.map(([a, v]) => [a === 0 ? t0 : a, v]); let i = 0; while (i < q.length - 1 && t > q[i + 1][0]) i++; if (i >= q.length - 1) return q[q.length - 1][1]; const [a, va] = q[i], [b, vb] = q[i + 1]; return lerp(va, vb, ss(clamp((t - a) / Math.max(.05, b - a)))); };
};
const gold = (str, size, it) => it ? textSprite(str, "700 #px PlayfairItalic", size, { gilt: true, shadow: 'rgba(0,0,0,.9)', track: 1 }) : textSprite(str, '700 #px Cinzel', size, { gilt: true, shadow: 'rgba(0,0,0,.9)', track: size * .04 });
const lettering = list => list.map(([s, at, x, y, size, it]) => ({ spr: gold(s, size, it), at, x, y }));
const drawText = (g, items, t) => { for (const q of items) rise(g, q.spr, q.x, q.y, t, q.at); };

// ---------------------------------------------------------------- the first picture, and the return to it
async function open(p, sh) {
  const pane = await loadPane('laugh'), L = lancet(0, 680, 1010), cam = [392, 158, 1.02], k = 1.6, back = !!p.lit0;
  const bake = baker(k, v => ({ cam, lancets: [L], floor: true, content: [{ pane, ground: 'cobalt', seed: 2, light: v }], amb: back ? .15 : .12, skyI: .05, vign: .5, sx: .2, sz: .9 }));
  const low = p.lit0 ?? .05, levels = [low, .97, 1.3], face = toScreen(cam, L.cx, L.apex + 250);
  const big = [textSprite(p.lines[0][0], '700 #px Cinzel', back ? 122 : 138, { gilt: true, shadow: 'rgba(0,0,0,.9)', track: 5 }), gold(p.lines[1][0], 52, true), gold(p.lines[2][0], 52, true)];
  return { draw(g, t) {
    const u = t - sh.t0, k1 = P(t, p.on - .12, .5), flare = Math.max(0, 1 - Math.abs(t - (p.on + .35)) / .55);
    const v = lerp(low, .97, ss(k1)) + .3 * flare;
    const z = back ? lerp(1.02, 1.22, seg(u, 0, sh.d)) : lerp(1.5, 1.0, eio(seg(u, .3, Math.min(sh.d, 4.2)))) + .03 * seg(u, 4.2, sh.d);
    const view = lit(g, bake, levels, v, x => x, anchor(z, face[0], face[1] + 60), k);
    sheen(g, [glassPath(L, cam, view)], t, 190, .16 * k1);
    dust(g, t, { a: .5 + .5 * k1 });
    const tx = back ? 1446 : 1350; rise(g, big[0], tx, 450, t, p.lines[0][1], { d: .5 }); rise(g, big[1], tx, 560, t, p.lines[1][1]); rise(g, big[2], tx, 628, t, p.lines[2][1]);
  } };
}

// ---------------------------------------------------------------- one lancet, the words beside it
async function lancetScene(p, sh) {
  const pane = await loadPane(p.pane), L = lancet(0, 640, 1010), zooms = p.cam, k = Math.max(...zooms) > 1.3 ? 1.6 : 1.25;
  const bz = .98, sxL = p.side === 'left' ? 1360 : 560, cam = [(W / 2 - sxL) / bz, 158 + (p.focus || 0), bz];
  const bake = baker(k, s => ({ cam, lancets: [L], floor: true, content: [{ pane, ground: p.ground, seed: 3, light: s.v, build: s.b }], amb: p.gold ? .22 : .15, ambCol: p.gold ? [1, .84, .62] : undefined, skyI: .07, vign: .46, sx: .2, sz: .9 }));
  const light = keyed(p.light), vals = [...new Set(p.light.map(q => q[1]))].sort((a, b) => a - b), levels = vals.length > 1 ? vals : [vals[0], vals[0]];
  const builds = [0, .14, .3, .46, .62, .78, .9, 1];
  const face = [sxL, H / 2 + (L.apex + 200 - cam[1]) * bz], words = lettering(p.text || []);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), z = lerp(zooms[0], zooms[1], eio(u));
    const v = light(t, sh.t0), view0 = anchor(z, face[0], clamp(face[1], 120, 620));
    let view;
    if (p.build) {
      const b = seg(t, p.build[0], Math.max(p.build[1], p.build[0] + .8)); let i = 0; while (i < builds.length - 2 && b > builds[i + 1]) i++;
      const f = clamp((b - builds[i]) / (builds[i + 1] - builds[i]));
      view = camBlit(g, bake({ v, b: builds[i] }), k, view0);
      if (f > .001) { g.globalAlpha = f; view = camBlit(g, bake({ v, b: builds[i + 1] }), k, view0); g.globalAlpha = 1; }
      view.k = k;
    } else view = lit(g, bake, levels, v, x => ({ v: x, b: 1 }), view0, k);
    sheen(g, [glassPath(L, cam, view)], t - sh.t0 + 2, 230, .2 * clamp(v));
    dust(g, t, { seed: 8 });
    pool(g, p.side === 'left' ? 520 : 1400, 560, 560, 320, .45 * P(t, sh.t0, .5));
    drawText(g, words, t);
  } };
}

// ---------------------------------------------------------------- close on the glass itself
async function macro(p, sh) {
  const pane = await loadPane(p.pane), L = lancet(0, 640, 1010), rect = paneRect(L, pane), k = 1.25;
  const bz = Math.min(...p.z), at = p.at[0], cam = [rect[0] + at[0] * rect[2], rect[1] + at[1] * rect[3] + 60, bz];
  const bake = baker(k, () => ({ cam, lancets: [L], content: [{ pane, ground: p.ground, seed: 2, light: .95, bars: [.45, .7] }], amb: .12, vign: .42, rays: 0 }));
  const words = lettering(p.text || []);
  return { draw(g, t) {
    const u = eio(seg(t, sh.t0, sh.t1)), z = lerp(p.z[0], p.z[1], u) / bz;
    const dy = (p.at[1][1] - p.at[0][1]) * rect[3] * bz * u;
    camBlit(g, bake(0), k, { z: z * 1.03, x: lerp(-18, 18, u), y: dy });
    // a ray of afternoon crossing the face on the word
    const q = P(t, p.sweep - .25, 1.3);
    if (q > 0 && q < 1) { g.save(); g.globalCompositeOperation = 'screen'; const x = lerp(-500, W + 500, eio(q)); const gr = g.createLinearGradient(x - 340, 0, x + 340, 300); gr.addColorStop(0, 'rgba(255,220,150,0)'); gr.addColorStop(.5, 'rgba(255,226,164,.42)'); gr.addColorStop(1, 'rgba(255,220,150,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore(); }
    dust(g, t, { seed: 3, n: 60 });
    if (words.length) { const a = P(t, words[0].at - .2, .6), gr = g.createLinearGradient(0, 740, 0, H); gr.addColorStop(0, 'rgba(8,5,10,0)'); gr.addColorStop(.5, `rgba(8,5,10,${.72 * a})`); gr.addColorStop(1, `rgba(8,5,10,${.9 * a})`); g.fillStyle = gr; g.fillRect(0, 740, W, H - 740); }
    for (const q2 of words) { pool(g, q2.x, q2.y - 20, 620, 130, .8 * P(t, q2.at, .4)); rise(g, q2.spr, q2.x, q2.y, t, q2.at); }
  } };
}

// ---------------------------------------------------------------- the window of six
const SIXCAM = [0, 318, .635];
async function sixScene(p, sh) {
  const panes = await six(), k = 1.6, cam = SIXCAM;
  const withText = p.mode === 'light' || p.mode === 'last' || p.mode === 'widen';
  const bake = baker(k, v => ({ cam, lancets: SIX, floor: true, content: panes.map((pane, i) => ({ pane, ground: GROUND6[i], seed: i, light: v[i] })), amb: .2, skyI: .09, vign: .36, patchK: 1.45,
    inscription: sh.ch === 5 ? [{ text: INSCRIPTION, size: 74, y: 752, cut: 1 }] : undefined }));
  const cx = i => toScreen(cam, SIX[i].cx, 0)[0], fy = toScreen(cam, 0, -150)[1], DIM = .1, FULL = .95;
  const state = n => SIX.map((_, i) => i < n ? FULL : DIM);
  let states, cues;
  if (p.mode === 'words') { states = [0, 1, 2, 3, 4].map(state); cues = p.words; }
  else if (p.mode === 'light') { states = [0, 1, 2, 3, 4, 5, 6].map(state); cues = p.cue; }
  else if (p.mode === 'last') { states = [state(5), state(6)]; cues = [p.cue[3]]; }
  else { states = [state(6)]; cues = []; }
  const labels = (p.labels || []).map(s => textSprite(s, '700 #px Cinzel', 46, { gilt: true, shadow: 'rgba(0,0,0,.95)', track: 3 }));
  const title = p.text ? [gold(p.text[0], 62), gold(p.text[1], 48, true)] : null;
  return { draw(g, t) {
    const u = t - sh.t0; let view;
    if (p.mode === 'words') {
      // truck from light to light as each is named, then step back
      const c = p.words, pos = [[c[0] - .5, 0], [c[0], 0], [c[1] - .25, 0], [c[1] + .2, 1], [c[2] - .25, 1], [c[2] + .2, 2], [c[3] - .25, 2], [c[3] + .2, 3], [sh.t1, 3.2]];
      let j = 0; while (j < pos.length - 2 && t > pos[j + 1][0]) j++;
      const i = lerp(pos[j][1], pos[j + 1][1], eio(seg(t, pos[j][0], Math.max(pos[j + 1][0], pos[j][0] + .05))));
      const z = lerp(1.55, 1.0, eio(seg(t, c[3] + .45, sh.t1 - .1)));
      const ax = lerp(SIX[Math.floor(i)].cx, SIX[Math.min(5, Math.floor(i) + 1)].cx, i - Math.floor(i));
      view = { z, x: clamp((toScreen(cam, ax, 0)[0] - W / 2) * (1 - 1 / z) * 1.9, -W * (1 - 1 / z) / 2, W * (1 - 1 / z) / 2), y: (fy - H / 2) * (1 - 1 / z) * .6 };
    } else if (p.mode === 'truck') { const z = 1.34 - .2 * eio(seg(t, p.cue[1], sh.t1)); view = { z, x: lerp(-1, 1, eio(seg(u, 0, sh.d))) * W * (1 - 1 / z) / 2, y: (fy - H / 2) * (1 - 1 / z) * .5 }; }
    else if (p.mode === 'widen') view = anchor(lerp(1.6, 1.0, eio(seg(t, p.cue[0] - .1, p.cue[2] + .5))), cx(1), fy);
    else if (p.mode === 'light') view = { z: lerp(1.12, 1.0, eio(seg(u, 0, sh.d))) };
    else view = { z: lerp(1.0, 1.1, seg(u, 0, sh.d)) };
    let x = 0; for (let n = 0; n < cues.length; n++) x += ss(P(t, cues[n] - .1, .42));
    const i0 = clamp(Math.floor(x), 0, states.length - 1), f = x - i0;
    const v = camBlit(g, bake(states[i0]), k, view);
    if (f > .002 && i0 + 1 < states.length) { g.globalAlpha = f; camBlit(g, bake(states[i0 + 1]), k, view); g.globalAlpha = 1; }
    v.k = k;
    const on = states[Math.min(states.length - 1, Math.round(x))];
    sheen(g, SIX.filter((_, i) => on[i] > .5).map(L => glassPath(L, cam, v)), u + 1, 260, .2);
    dust(g, t, { seed: 6 });
    // the names draw smaller as the view steps back and the lights crowd together
    const small = p.mode === 'words' ? lerp(1, .74, eio(seg(t, p.words[3] + .45, sh.t1 - .1))) : 1;
    labels.forEach((spr, i) => { const lx = (cx(i) * k - v.sx) * v.s; pool(g, lx, 985, 230, 80, .85 * P(t, p.words[i], .3)); rise(g, spr, lx, 985, t, p.words[i], { sc: small }); });
    if (title) {
      const y0 = withText ? 975 : 955, at0 = p.cue[0], at1 = p.mode === 'last' ? p.cue[2] : p.cue[1];
      pool(g, 960, y0 + 25, 900, 150, .9 * P(t, at0, .5));
      rise(g, title[0], 960, y0, t, at0); rise(g, title[1], 960, y0 + 70, t, at1);
    }
  } };
}

// ---------------------------------------------------------------- people settle: the hall, the lights coming up
async function settle(p, sh) {
  const panes = await six(), k = 1.25, cam = SIXCAM;
  const bake = baker(k, v => ({ cam, lancets: SIX, floor: true, content: panes.map((pane, i) => ({ pane, ground: GROUND6[i], seed: i, light: v })), amb: .17, skyI: .08, vign: .42, patchK: 1.7 }));
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), v = .08 + .5 * ss(seg(t, p.cue[1] - .2, p.cue[2] + .4)), z = lerp(1.18, 1.02, eio(u));
    lit(g, bake, [.08, .3, .58], v, x => x, { z, y: lerp(60, -10, eio(u)) }, k);
    dust(g, t, { seed: 2 });
  } };
}

// ---------------------------------------------------------------- two lights side by side
async function pair(p, sh) {
  const panes = await Promise.all(p.panes.map(loadPane)), Ls = [lancet(-330, 500, 1000), lancet(330, 500, 1000)], k = 1.25, cam = [0, 215, .84];
  const bake = baker(k, v => ({ cam, lancets: Ls, floor: true, content: panes.map((pane, i) => ({ pane, ground: p.grounds[i], seed: i + 4, light: v[i] })), amb: .16, skyI: .07, vign: .46 }));
  const labels = p.text.map(s => textSprite(s, '700 #px Cinzel', 56, { gilt: true, shadow: 'rgba(0,0,0,.95)', track: 4 }));
  const states = [[.1, .1], [.98, .1], [.98, .98]];
  return { draw(g, t) {
    const x = ss(P(t, p.cue[0] - .1, .4)) + ss(P(t, p.cue[1] - .1, .4)), i = Math.min(1, Math.floor(x)), z = lerp(1.08, 1.0, eio(seg(t, sh.t0, sh.t1)));
    const view = camBlit(g, bake(states[i]), k, { z });
    if (x - i > .002) { g.globalAlpha = Math.min(1, x - i); camBlit(g, bake(states[i + 1]), k, { z }); g.globalAlpha = 1; }
    view.k = k;
    sheen(g, Ls.map(L => glassPath(L, cam, view)), t - sh.t0 + 3, 250, .18); dust(g, t, { seed: 12 });
    labels.forEach((spr, j) => { const lx = (toScreen(cam, Ls[j].cx, 0)[0] * k - view.sx) * view.s; pool(g, lx, 1015, 300, 80, .9 * P(t, p.cue[j], .3)); rise(g, spr, lx, 1015, t, p.cue[j]); });
  } };
}
async function trio(p, sh) {
  const panes = await Promise.all(p.panes.map(loadPane)), Ls = [-540, 0, 540].map(x => lancet(x, 400, 960)), k = 1.25, cam = [0, 210, .86];
  const bake = baker(k, v => ({ cam, lancets: Ls, floor: true, content: panes.map((pane, i) => ({ pane, ground: p.grounds[i], seed: i + 2, light: v[i] })), amb: .17, ambCol: [1, .84, .62], skyI: .08, vign: .44 }));
  const state = n => [0, 1, 2].map(i => i < n ? .98 : .1), labels = p.text.map(s => textSprite(s, '700 #px Cinzel', 46, { gilt: true, shadow: 'rgba(0,0,0,.95)', track: 3 }));
  return { draw(g, t) {
    let x = 0; for (const c of p.cue) x += ss(P(t, c - .1, .42));
    const i = Math.min(2, Math.floor(x)), z = lerp(1.1, 1.0, eio(seg(t, sh.t0, sh.t1)));
    const view = camBlit(g, bake(state(i)), k, { z });
    if (x - i > .002) { g.globalAlpha = Math.min(1, x - i); camBlit(g, bake(state(i + 1)), k, { z }); g.globalAlpha = 1; }
    view.k = k;
    sheen(g, Ls.map(L => glassPath(L, cam, view)), t - sh.t0 + 3, 260, .18); dust(g, t, { seed: 14 });
    labels.forEach((spr, j) => { const lx = (toScreen(cam, Ls[j].cx, 0)[0] * k - view.sx) * view.s; pool(g, lx, 1015, 270, 80, .9 * P(t, p.cue[j], .3)); rise(g, spr, lx, 1015, t, p.cue[j]); });
  } };
}

// ---------------------------------------------------------------- the sun passing across a window: the same glass, a changed light
async function sun(p, sh) {
  const pane = await loadPane(p.pane), L = lancet(0, 640, 1010), k = 1.25, cam = [400 / .98, 158, .98];
  const bake = baker(k, v => ({ cam, lancets: [L], floor: true, content: [{ pane, ground: v > .7 ? 'amber' : 'purple', seed: 6, light: v }], amb: v > .7 ? .22 : .13, ambCol: v > .7 ? [1, .82, .58] : [.7, .74, .95], skyI: .08, vign: .46, sx: v > .7 ? .24 : .05, sz: .95 }));
  const band = canvas(), b = band.getContext('2d');
  const words = p.words.map(([s, at], i) => ({ spr: gold(s, 88), at, x: 1400, y: 500 + i * 130 }));
  const small = p.small ? { spr: gold(p.small[0], 44, true), at: p.small[1] } : null;
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), z = lerp(1.0, 1.1, eio(u)), view = anchor(z, 560, 420);
    camBlit(g, bake(.34), k, view);
    const q = eio(seg(t, p.words[0][1] - .5, p.words[p.words.length - 1][1] + .9)), x = lerp(-700, 2300, q);
    b.globalCompositeOperation = 'source-over'; b.clearRect(0, 0, W, H); camBlit(b, bake(1.05), k, view);
    b.globalCompositeOperation = 'destination-in';
    const gr = b.createLinearGradient(x - 520, 0, x + 40, 150); gr.addColorStop(0, '#000'); gr.addColorStop(1, 'rgba(0,0,0,0)'); b.fillStyle = gr; b.fillRect(0, 0, W, H);
    g.drawImage(band, 0, 0);
    if (q > 0 && q < 1) { g.save(); g.globalCompositeOperation = 'screen'; const l = g.createLinearGradient(x - 220, 0, x + 160, 100); l.addColorStop(0, 'rgba(255,200,120,0)'); l.addColorStop(.6, 'rgba(255,214,140,.22)'); l.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = l; g.fillRect(0, 0, W, H); g.restore(); }
    dust(g, t, { seed: 21 });
    pool(g, 1400, 560, 560, 300, .5); drawText(g, words, t);
    if (small) rise(g, small.spr, 1400, 770, t, small.at);
  } };
}

// ---------------------------------------------------------------- words cut into the sill
async function stone(p, sh) {
  const panes = await six(), k = 1.25, cam = [0, 690, 1.12];
  const total = INSCRIPTION.length, ends = []; let n = 0; for (const w of INSCRIPTION.split(' ')) { n += w.length + 1; ends.push(Math.min(1, n / total)); }
  const bake = baker(k, c => ({ cam, lancets: SIX, floor: true, content: panes.map((pane, i) => ({ pane, ground: GROUND6[i], seed: i, light: .8 })), amb: .34, skyI: .09, vign: .46, patchK: 1.3, inscription: [{ text: INSCRIPTION, size: 74, y: 752, cut: c }] }));
  return { draw(g, t) {
    let c = 0; p.words.forEach((at, i) => { const q = P(t, at - .08, .28); if (q > 0) c = lerp(i ? ends[i - 1] : 0, ends[i], q); });
    c = Math.round(c * 27) / 27;
    const z = lerp(1.0, 1.1, eio(seg(t, sh.t0, sh.t1))), view = camBlit(g, bake(c), k, anchor(z, 960, 610));
    dust(g, t, { seed: 30 });
    if (c > 0 && c < 1) {
      // chips of stone flying where the chisel is
      const g0 = canvas(4, 4).getContext('2d'); g0.font = '700 74px Cinzel'; const full = g0.measureText(INSCRIPTION).width, at = g0.measureText(INSCRIPTION.slice(0, Math.ceil(total * c))).width;
      const [wx, wy] = toScreen(cam, -full / 2 + at, 752), x = (wx * k - view.sx) * view.s, y = (wy * k - view.sy) * view.s;
      g.fillStyle = 'rgba(255,240,206,.85)'; for (let i = 0; i < 16; i++) { const a = -2.6 + (i / 16) * 2.2, r = 14 + ((i * 37 + Math.floor(t * 30) * 13) % 46); g.fillRect(x + Math.cos(a) * r, y + Math.sin(a) * r, 3, 3); }
    }
  } };
}

// ---------------------------------------------------------------- stepping back from one light to the whole window
async function pullback(p, sh) {
  const panes = await six(), k = 1.6, cam = SIXCAM;
  const bake = baker(k, () => ({ cam, lancets: SIX, floor: true, content: panes.map((pane, i) => ({ pane, ground: GROUND6[i], seed: i, light: .95 })), amb: .24, skyI: .1, vign: .34, patchK: 1.55, inscription: [{ text: INSCRIPTION, size: 74, y: 752, cut: 1 }] }));
  return { draw(g, t) {
    const q = eio(seg(t, sh.t0 + .3, p.cue[2] + .2)), z = lerp(1.6, 1.0, q);
    const view = camBlit(g, bake(0), k, anchor(z, toScreen(cam, SIX[2].cx, 0)[0], toScreen(cam, 0, -170)[1])); view.k = k;
    sheen(g, SIX.map(L => glassPath(L, cam, view)), t - sh.t0, 300, .2); dust(g, t, { seed: 41 });
  } };
}

// ---------------------------------------------------------------- the three questions
async function ask(p, sh) {
  const pane = await loadPane(p.pane), L = lancet(0, 640, 1010), k = 1.25, right = p.side === 'right';
  const sxL = right ? 400 : 1520, cam = [(W / 2 - sxL) / .96, 158, .96];
  const bake = baker(k, v => ({ cam, lancets: [L], floor: true, content: [{ pane, ground: p.ground, seed: 8, light: v }], amb: .18, ambCol: [1, .84, .62], skyI: .08, vign: .46, sx: .2, sz: .9 }));
  const x = right ? 1270 : 650;
  const lines = p.lines.map(([s, at], i) => { let size = 92; let spr = textSprite(s, '700 #px PlayfairItalic', size, { gilt: true, shadow: 'rgba(0,0,0,.92)' }); while (spr.textW > 1050) { size -= 4; spr = textSprite(s, '700 #px PlayfairItalic', size, { gilt: true, shadow: 'rgba(0,0,0,.92)' }); } return { spr, at, x, y: 420 + i * 145 }; });
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), z = lerp(1.0, 1.09, eio(u));
    const view = lit(g, bake, [.45, 1.0], .45 + .55 * ss(P(t, p.lines[0][1] - .2, 1.2)), v => v, anchor(z, sxL, 400), k);
    sheen(g, [glassPath(L, cam, view)], t - sh.t0 + 2, 220, .2); dust(g, t, { seed: 50 });
    pool(g, x, 560, 700, 340, .55);
    drawText(g, lines, t);
    const q = eo(P(t, p.lines[p.lines.length - 1][1] + .5, .8)); g.fillStyle = 'rgba(214,176,96,.85)'; g.fillRect(x - 260 * q, 800, 520 * q, 3);
  } };
}

// ---------------------------------------------------------------- the last picture
async function finale(p, sh) {
  const panes = await six(), k = 1.6, cam = SIXCAM;
  const bake = baker(k, v => ({ cam, lancets: SIX, floor: true, content: panes.map((pane, i) => ({ pane, ground: GROUND6[i], seed: i, light: v })), amb: .24, ambCol: [1, .84, .62], skyI: .12, vign: .36, patchK: 1.6, inscription: [{ text: INSCRIPTION, size: 74, y: 752, cut: 1 }] }));
  return { draw(g, t) {
    const q = eo(seg(t, sh.t0, sh.t1 - .8)), z = lerp(1.6, 1.0, q), flare = ss(P(t, p.listen - .2, 1.0));
    const view = lit(g, bake, [.95, 1.2], .95 + .25 * flare, v => v, anchor(z, 960, toScreen(cam, 0, 560)[1]), k);
    sheen(g, SIX.map(L => glassPath(L, cam, view)), t - sh.t0, 240, .22); dust(g, t, { seed: 60, n: 140 });
  } };
}

// ---------------------------------------------------------------- a photograph, as taken, set into each chapter's world
const tables = new Map();
async function world(name) {
  if (tables.has(name)) return tables.get(name);
  const c = canvas(), g = c.getContext('2d');
  if (name === 'glass') {
    const panes = await six();
    const out = hall(1).render({ t: 3, cam: [0, 260, .9], lancets: SIX, floor: true, content: panes.map((pane, i) => ({ pane, ground: GROUND6[i], seed: i, light: .5 })), amb: .14, skyI: .06, vign: .6, rays: .6 });
    g.filter = 'blur(9px) brightness(.5)'; g.drawImage(out, -20, -12, W + 40, H + 24); g.filter = 'none';
  } else if (name === 'paper') {
    g.fillStyle = '#EFE7D4'; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 2600; i++) { const x = (i * 733.7) % W, y = (i * 397.3 + i * i * .13) % H; g.fillStyle = i % 2 ? 'rgba(90,70,40,.10)' : 'rgba(255,252,240,.5)'; g.fillRect(x, y, 2 + i % 7, 1); }
    g.strokeStyle = '#150d12'; g.lineWidth = 14; g.strokeRect(34, 34, W - 68, H - 68); g.lineWidth = 4; g.strokeRect(58, 58, W - 116, H - 116);
    for (let i = 0; i < 90; i++) { const a = i / 90 * Math.PI * 2, x = 1320 + Math.cos(a) * 1500, y = 540 + Math.sin(a) * 1500; g.strokeStyle = 'rgba(21,13,18,.08)'; g.lineWidth = 3 + i % 5 * 2; g.beginPath(); g.moveTo(1320 + Math.cos(a) * 620, 540 + Math.sin(a) * 520); g.lineTo(x, y); g.stroke(); }
  } else if (name === 'dossier') { (await import('./dot_press.js')).paper(g); }
  else {
    const gr = g.createRadialGradient(960, 480, 200, 960, 540, 1300); gr.addColorStop(0, '#3a1c36'); gr.addColorStop(1, '#150a14'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    g.fillStyle = '#E2B457'; g.globalAlpha = .1; for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; g.beginPath(); g.moveTo(620, 560); g.lineTo(620 + 2000 * Math.cos(a), 560 + 2000 * Math.sin(a)); g.lineTo(620 + 2000 * Math.cos(a + .1), 560 + 2000 * Math.sin(a + .1)); g.fill(); } g.globalAlpha = 1;
  }
  tables.set(name, c); return c;
}
/** the photograph on its mount: nothing done to the picture itself */
function mount(img, world) {
  const maxW = 700, maxH = 920, s = Math.min(maxW / img.width, maxH / img.height), w = Math.round(img.width * s), h = Math.round(img.height * s), b = world === 'glass' ? 30 : 24;
  const c = canvas(w + 2 * b, h + 2 * b), g = c.getContext('2d');
  if (world === 'glass') { const gr = g.createLinearGradient(0, 0, c.width, c.height); gr.addColorStop(0, '#f0d488'); gr.addColorStop(.5, '#9c7127'); gr.addColorStop(1, '#e9c87a'); g.fillStyle = gr; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#17120d'; g.fillRect(11, 11, c.width - 22, c.height - 22); }
  else { g.fillStyle = '#FBF7EC'; g.fillRect(0, 0, c.width, c.height); }
  g.drawImage(img, b, b, w, h);
  return c;
}
async function framed(p, sh) {
  const bg = await world(p.world), img = await image(`media/p/${p.photo}.jpg`), card = mount(img, p.world);
  const dark = p.world === 'glass' || p.world === 'silk', left = p.side === 'left', cx = left ? 470 : 1450;
  const items = p.text.map(([s, at, x, y, size, it]) => {
    let spr, n = size;
    const make = () => dark ? gold(s, n, it) : it ? textSprite(s, '700 #px PlayfairItalic', n, { color: '#3a1230' })
      : textSprite(s, p.world === 'paper' ? '#px Slab' : '900 #px Shoulders', n, p.world === 'paper' ? { color: '#150d12' } : { color: '#191c3a', under: '#C8357A', track: n * .02 });
    spr = make(); while (spr.textW > 960) { n -= 4; spr = make(); }
    return { spr, at, x, y };
  });
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), z = lerp(p.z[0], p.z[1], u);
    const bz = 1 + .05 * u; g.drawImage(bg, -(W * (bz - 1)) / 2, -(H * (bz - 1)) / 2, W * bz, H * bz);
    const q = eo(P(t, sh.t0, .6));
    put(g, card, cx + (1 - q) * (left ? -60 : 60), 540 + (1 - q) * 30, { sc: z * Math.min(1, 1000 / card.height), rot: (left ? -.018 : .018) * (p.world === 'glass' ? 0 : 1), shadow: 46 });
    if (p.world === 'dossier' || p.world === 'paper') { g.fillStyle = 'rgba(222,203,150,.82)'; for (const [dx, r] of [[-card.width * .36, -.5], [card.width * .36, .45]]) { g.save(); g.translate(cx + dx, 540 - card.height * Math.min(1, 1000 / card.height) / 2 * z + 8); g.rotate(r); g.fillRect(-70, -20, 140, 40); g.restore(); } }
    if (dark) { pool(g, items[0].x, 560, 620, 360, .5); dust(g, t, { seed: 70, a: .6 }); }
    drawText(g, items, t);
  } };
}

export const GLASS = { open, lancet: lancetScene, macro, six: sixScene, settle, pair, trio, sun, stone, pullback, ask, finale, framed };
export { world, mount };
