// Page entry.  ?trailer=16x9|9x16|1x1 plays the 30-second trailer; ?still=name renders one composed frame; otherwise the timeline (media/timeline.json) plays.  window.render(t) is deterministic.
import { fonts, W, H } from './util.js';

const out = document.getElementById('out'), g = out.getContext('2d');
const Q = new URLSearchParams(location.search), still = Q.get('still'), trailer = Q.get('trailer');
out.width = W; out.height = H;
await fonts();
let S;
if (trailer) { const { makeTrailer } = await import('./trailer.js'); S = await makeTrailer(); }
else if (still) { const { STILLS } = await import('./stills.js'); S = await STILLS[still](); }
else { const { makeFilm } = await import('./film.js'); S = await makeFilm(); }
window.DUR = S.dur ?? 1;
window.render = async t => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); await S.draw(g, t); };
window.frame = async (t, q = .95) => { await window.render(t); return out.toDataURL('image/jpeg', q); };
if (still) await window.render(0);
window.READY = true;
