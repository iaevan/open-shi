// Page entry.  ?still=name renders one composed frame; otherwise the timeline (media/timeline.json) plays.  window.render(t) is deterministic.
import { fonts, W, H } from './util.js';

const out = document.getElementById('out'), g = out.getContext('2d');
const still = new URLSearchParams(location.search).get('still');
await fonts();
let S;
if (still) { const { STILLS } = await import('./stills.js'); S = await STILLS[still](); }
else { const { makeFilm } = await import('./film.js'); S = await makeFilm(); }
window.DUR = S.dur ?? 1;
window.render = async t => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); await S.draw(g, t); };
window.frame = async (t, q = .95) => { await window.render(t); return out.toDataURL('image/jpeg', q); };
if (still) await window.render(0);
window.READY = true;
