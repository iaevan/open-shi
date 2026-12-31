// Page entry.  ?still=name renders one composed frame; otherwise the timeline (timeline.json) plays.  window.render(t) is deterministic.
import { fonts, canvas, W, H } from './util.js';
import { STILLS } from './stills.js';

const out = document.getElementById('out'), g = out.getContext('2d');
const params = new URLSearchParams(location.search), still = params.get('still') || 'window';
await fonts();
const S = await STILLS[still]();
window.DUR = S.dur ?? 1;
window.render = async t => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); await S.draw(g, t); };
await window.render(0);
window.READY = true;
