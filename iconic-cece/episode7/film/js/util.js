// Shared helpers: media loading, canvases, camera matrices, palette.
export { clamp, lerp, seg, ss, eio, eo, ei, back, spring, mulberry, hash, monotone, track, env } from '/core/lib.js';
// the film is 1920x1080; the trailer asks for its own frame with ?trailer=16x9|9x16|1x1 and every press builds to it
const ASKED = new URLSearchParams(globalThis.location?.search ?? '').get('trailer');
export const [W, H] = { '9x16': [1080, 1920], '1x1': [1080, 1080] }[ASKED] || [1920, 1080];
export const FPS = 30;
export const PAL = { gold: '#D6B060', cream: '#FAEED6', plum: '#4A2048', magenta: '#B2206F', ink: '#140A16' };

export function canvas(w = W, h = H) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
export const ctx2d = (c, o) => c.getContext('2d', o);
export const camMatrix = cam => new DOMMatrix().translate(W / 2, H / 2).scale(cam[2]).translate(-cam[0], -cam[1]);

const cache = new Map();
export function image(path) {
  if (!cache.has(path)) cache.set(path, new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('missing ' + path)); i.src = path; }));
  return cache.get(path);
}
export function json(path) {
  if (!cache.has(path)) cache.set(path, fetch(path).then(r => { if (!r.ok) throw new Error('missing ' + path); return r.json(); }));
  return cache.get(path);
}
export async function fonts() {
  const faces = [['Cinzel', 'Cinzel_Variable', '400 900'], ['Playfair', 'PlayfairDisplay_Variable', '400 900'], ['Montserrat', 'Montserrat_Variable', '100 900'],
    ['Shoulders', 'BigShouldersDisplay_Variable', '100 900'], ['Slab', 'AlfaSlabOne_Regular', '400'], ['PlayfairItalic', 'PlayfairDisplay_700Bold_Italic', '700']];
  await Promise.all(faces.map(async ([fam, file, weight]) => { const f = new FontFace(fam, `url(fonts/${file}.ttf)`, { weight }); await f.load(); document.fonts.add(f); }));
}
/** letter-spaced text centred (or left / right aligned) at x, baseline y */
export function spaced(g, str, x, y, track = 0, align = 'center') {
  g.textAlign = 'left';
  const ws = [...str].map(ch => g.measureText(ch).width), total = ws.reduce((a, b) => a + b, 0) + track * (ws.length - 1);
  let cx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  [...str].forEach((ch, i) => { g.fillText(ch, cx, y); cx += ws[i] + track; });
  return total;
}
