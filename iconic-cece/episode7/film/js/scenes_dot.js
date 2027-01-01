// The halftone dossier (chapter 3): paper, screened portraits, exhibits, string and stamps.  Each portrait is screened once per
// dot size; the sizes then follow how loud she is speaking.
import * as D from './dot_press.js';
import { W, H, canvas, image, json, clamp, eio, eo, ss, seg, back, mulberry, spaced } from './util.js';
import { P, lerp, put, slam, textSprite, rise } from './kit.js';

const base = () => { const c = canvas(); D.paper(c.getContext('2d')); return c; };
const loud = (sh, beat, b0, t) => { const e = sh.env[beat] || [], i = Math.round((t - b0) * 30); let v = 0, n = 0; for (let k = i - 2; k <= i + 1; k++) if (k >= 0 && k < e.length) { v += e[k]; n++; } return n ? v / n : 0; };
const beatOf = (sh, t) => sh.tl.beats.find(b => t >= b.t0 - .3 && t <= b.t1 + .3) || sh.tl.beats[0];
/** the voice as it is spoken: the last few seconds of its loudness, scrolling */
function wave(g, sh, t, x, y, w, h = 56, color = D.DOT.navy) {
  const b = beatOf(sh, t), e = sh.env[String(b.i)] || [], n = Math.floor(w / 9), i1 = Math.round((t - b.t0) * 30);
  g.fillStyle = color;
  for (let k = 0; k < n; k++) { const v = e[i1 - (n - 1 - k) * 2] || 0; g.fillRect(x + k * 9, y - v * h / 2 - 2, 5, v * h + 4); }
}
function fit(str, font, size, maxW, o) { let s = size, spr = textSprite(str, font, s, o); while (spr.textW > maxW) { s -= 4; spr = textSprite(str, font, s, o); } return spr; }
const headSprite = (str, size, maxW = 900, color = D.DOT.navy) => fit(str, '900 #px Shoulders', size, maxW, { color, under: D.DOT.pink, track: size * .012 });
const italic = (str, size, maxW = 900, color = D.DOT.navy) => fit(str, '700 #px PlayfairItalic', size, maxW, { color });
const caps = (str, size, color = D.DOT.navy, maxW = 1400) => fit(str, '700 #px Montserrat', size, maxW, { color, track: size * .22 });

/** a photograph put through the screen: placed by the face (width fw px, centre at x, y) */
async function portrait(photo, o) {
  const M = (await json('media/p/meta.json'))[photo], A = await D.figurePlate(photo, { crop: M.box, res: 900 });
  const [line, skin, white] = await Promise.all(['line', 'skin', 'white'].map(n => image(`media/p/${photo}_${n}.png`)));
  const k = o.fw / M.face[2], ox = o.x - (M.face[0] + M.face[2] / 2) * k, oy = o.y - (M.face[1] + M.face[3] / 2) * k;
  const map = ([x, y]) => [ox + x * k, oy + y * k], box = [...map([M.box[0], M.box[1]]), M.box[2] * k, M.box[3] * k];
  const make = ({ step = 7.4, swell = 1, spot = o.spot || D.DOT.gold } = {}) => {
    const c = canvas(), g = c.getContext('2d');
    D.silhouette(g, M.sil, map, spot, 24, 15);
    g.drawImage(skin, ox, oy, M.w * k, M.h * k); g.drawImage(white, ox, oy, M.w * k, M.h * k);
    D.screen(g, A.P, box, { step, swell, color: D.DOT.navy });
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = .7; g.drawImage(line, ox, oy, M.w * k, M.h * k); g.restore();
    return c;
  };
  return { make, M, k, ox, oy, map, box };
}
/** draw a full-frame sprite pushed in about (x, y) */
const push = (g, img, z, x, y, dx = 0, dy = 0) => g.drawImage(img, x - x * z + dx, y - y * z + dy, W * z, H * z);

// ---------- a portrait and a headline ----------
async function dhero(p, sh) {
  const left = p.side === 'left', A = await portrait(p.photo, { fw: 330, x: left ? 480 : 1440, y: 360, spot: left ? D.DOT.gold : D.DOT.pink });
  const bg = base(), pic = A.make({ spot: left ? D.DOT.gold : '#E9A7C5' });
  const hx = left ? 1446 : 500, n = p.head.length;
  const heads = p.head.map(([s, at], i) => ({ spr: headSprite(s, n > 1 ? 230 : 200, 940), at, y: 420 + (i - (n - 1) / 2) * 220 }));
  const kicker = caps(p.kicker, 28), note = italic(p.note[0], 46, 690, D.DOT.pink);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1);
    g.drawImage(bg, 0, 0);
    const q = eo(P(t, sh.t0, .7));
    push(g, pic, 1 + .045 * u, left ? 480 : 1440, 420, (1 - q) * (left ? -240 : 240));
    rise(g, kicker, hx, 140, t, sh.t0 + .15);
    for (const h of heads) slam(g, h.spr, hx, h.y, t, h.at, { shadow: 0 });
    rise(g, note, hx, 420 + n * 110 + 130, t, p.note[1]);
    wave(g, sh, t, hx - 350, 990, 700, 70);
    D.tape(g, hx - 430, 92, -.4); D.pin(g, hx + 450, 170, D.DOT.teal);
  } };
}

// ---------- rhythm, emphasis, the moment: the file builds up ----------
async function dossier(p, sh) {
  const M = (await json('media/p/meta.json')).H09, bg = base();
  const A = await portrait('H09', { fw: 262, x: 420, y: 330 }), pic = A.make();
  const judge = await image('media/clip/still_judge.jpg'), J = D.plate(judge, [420, 60, 1080, 772], { res: 900, black: .02, white: .66, gamma: 1.5 });
  const photo = await image('media/p/H08.jpg');
  const sticker = (w, h, draw) => { const c = canvas(w + 60, h + 60), g = c.getContext('2d'); D.sticker(g, (w + 60) / 2, (h + 60) / 2, w, h, 0, draw); return c; };
  const ex2 = sticker(540, 440, s => { D.screen(s, J, [-250, -200, 500, 357], { step: 5.4 }); D.label(s, 'EXHIBIT 02 \u00b7 EMPHASIS', -246, 196, 19); });
  const ex3 = sticker(360, 500, s => { s.drawImage(photo, 200, 420, 1150, 1360, -162, -232, 324, 406); D.label(s, 'EXHIBIT 03', -162, 214, 17); D.label(s, 'THE MOMENT', -162, 238, 17, { color: D.DOT.pink }); });
  const head = headSprite('RHYTHM', 230, 900), kicker = caps('CHAPTER FILE \u00b7 THE CRAFT', 24);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), z = 1 + .035 * u;
    g.save(); g.translate(W / 2 * (1 - z), H / 2 * (1 - z)); g.scale(z, z);
    g.drawImage(bg, 0, 0);
    const q = eo(P(t, sh.t0, .6)); push(g, pic, 1, 0, 0, (1 - q) * -200);
    rise(g, kicker, 1120, 112, t, sh.t0 + .2);
    slam(g, head, 1150, 262, t, p.cue[0], { shadow: 0 });
    if (t > p.cue[0] - .1) wave(g, sh, t, 890, 396, 990, 80);
    slam(g, ex2, 1160, 700, t, p.cue[1], { rot: -.03, shadow: 0 });
    slam(g, ex3, 1660, 705, t, p.cue[2], { rot: .045, shadow: 0 });
    if (t > p.cue[1]) D.tape(g, 1005, 490, -.5);
    if (t > p.cue[1] + .1) D.tape(g, 1312, 482, .42);
    const s = eio(P(t, p.cue[2] - .2, .9));
    if (s > 0) { D.string(g, [[790, 560], [925, 512], [1520, 488], [1872, 366]], s); D.pin(g, 790, 560); if (s > .2) D.pin(g, 925, 512); if (s > .75) D.pin(g, 1520, 488); if (s >= 1) D.pin(g, 1872, 366, D.DOT.teal); }
    D.stamp(g, 'READY', 1150, 985, 112, -.07, P(t, p.cue[3], .2));
    g.restore();
  } };
}

// ---------- footage, taped into the file, a dot screen laid over it ----------
const frames = new Map();
function frameAt(clip, n) {
  const key = `media/clip/${clip}/${String(n).padStart(4, '0')}.jpg`;
  if (!frames.has(key)) { frames.set(key, new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('missing ' + key)); i.src = key; })); if (frames.size > 6) frames.delete(frames.keys().next().value); }
  return frames.get(key);
}
let screenTile = null;
function dotsOver(g, x, y, w, h) {
  if (!screenTile) { screenTile = canvas(10, 10); const t = screenTile.getContext('2d'); t.fillStyle = '#2a1c48'; t.beginPath(); t.arc(5, 5, 2.3, 0, 7); t.fill(); }
  g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = .34; g.fillStyle = g.createPattern(screenTile, 'repeat'); g.translate(x + w / 2, y + h / 2); g.rotate(.26); g.beginPath(); g.rotate(-.26); g.rect(-w / 2, -h / 2, w, h); g.clip(); g.rotate(.26); g.fillRect(-w, -w, 2 * w, 2 * w); g.restore();
}
async function dclip(p, sh) {
  const bg = base(), tag = caps(p.tag, 24, D.DOT.pink), head = headSprite(p.head[0], 104, 700);
  await frameAt(p.clip, Math.round(p.src * 30));
  return { async draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), im = await frameAt(p.clip, Math.round((p.src + (t - sh.t0)) * 30));
    g.drawImage(bg, 0, 0);
    const z = 1 + .035 * u, w = 1380 * z, h = 776 * z, x = 960 - w / 2, y = 488 - h / 2, q = eo(P(t, sh.t0, .35));
    g.save(); g.translate(960, 488); g.rotate(-.008 * (1 - u)); g.scale(.94 + .06 * q, .94 + .06 * q); g.translate(-960, -488);
    g.shadowColor = 'rgba(30,20,10,.38)'; g.shadowBlur = 30; g.shadowOffsetY = 16; g.fillStyle = '#F7F2E4'; g.fillRect(x - 24, y - 24, w + 48, h + 48); g.shadowColor = 'transparent';
    g.drawImage(im, x, y, w, h); dotsOver(g, x, y, w, h);
    D.tape(g, x + 60, y - 20, -.6); D.tape(g, x + w - 60, y - 20, .6);
    g.restore();
    rise(g, tag, 960, 36, t, sh.t0 + .2);
    slam(g, head, 960, 978, t, p.head[1], { shadow: 0 });
    wave(g, sh, t, 1540, 1000, 320, 56);
  } };
}

// ---------- one word, slammed ----------
async function dslam(p, sh) {
  const A = await portrait(p.photo, { fw: 380, x: 960, y: 420, spot: '#E9A7C5' }), pic = A.make({ step: 9 }), bg = base();
  const word = headSprite(p.word, 340, 1640), sub = italic(p.sub, 66);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1), hit = P(t, p.hit - .05, .35), shake = t > p.hit ? (1 - hit) * 16 : 0;
    g.save(); g.translate(Math.sin(t * 77) * shake, Math.cos(t * 91) * shake);
    g.drawImage(bg, 0, 0);
    push(g, pic, 1.02 + .08 * u + .08 * eo(hit), 960, 420);
    g.fillStyle = `rgba(237,228,207,${.9 * eo(P(t, sh.t0 + .1, .2))})`; g.fillRect(0, 662, W, 418);
    rise(g, sub, 960, 706, t, sh.t0 + .15);
    slam(g, word, 960, 928, t, p.hit, { shadow: 0, spin: -.02 });
    g.restore();
  } };
}

// ---------- the glass over the print: the photograph itself shows through ----------
async function dloupe(p, sh) {
  const A = await portrait(p.photo, { fw: 420, x: 1330, y: 430 }), pic = A.make({ step: 11 }), bg = base(), photo = await image(`media/p/${p.photo}.jpg`);
  const word = headSprite(p.word, 240, 780), sub = italic(p.sub, 60);
  return { draw(g, t) {
    const u = seg(t, sh.t0, sh.t1);
    g.drawImage(bg, 0, 0); g.drawImage(pic, 0, 0);
    const q = eio(seg(t, sh.t0 + .2, p.hit + .2)), lx = lerp(1700, 1330, q), ly = lerp(820, 430, q), R = 250, m = 1.12;
    g.save(); g.shadowColor = 'rgba(30,20,10,.45)'; g.shadowBlur = 34; g.shadowOffsetY = 18; g.beginPath(); g.arc(lx, ly, R, 0, 7); g.fillStyle = '#EDE4CF'; g.fill(); g.shadowColor = 'transparent'; g.clip();
    g.translate(lx, ly); g.scale(m, m); g.translate(-lx, -ly); g.drawImage(photo, A.ox, A.oy, A.M.w * A.k, A.M.h * A.k); g.restore();
    g.lineWidth = 22; g.strokeStyle = D.DOT.navy; g.beginPath(); g.arc(lx, ly, R, 0, 7); g.stroke(); g.lineWidth = 6; g.strokeStyle = D.DOT.gold; g.beginPath(); g.arc(lx, ly, R + 16, 0, 7); g.stroke();
    g.lineCap = 'round'; g.lineWidth = 46; g.strokeStyle = D.DOT.navy; g.beginPath(); g.moveTo(lx + R * .72, ly + R * .72); g.lineTo(lx + R * 1.5, ly + R * 1.5); g.stroke();
    rise(g, sub, 480, 420, t, sh.t0 + .1);
    slam(g, word, 480, 610, t, p.hit, { shadow: 0 });
  } };
}

// ---------- index cards on the board ----------
function card(w, h, draw, o = {}) {
  const c = canvas(w + 80, h + 80), g = c.getContext('2d');
  g.translate(c.width / 2, c.height / 2);
  g.shadowColor = 'rgba(30,20,10,.33)'; g.shadowBlur = 22; g.shadowOffsetX = 8; g.shadowOffsetY = 14; g.fillStyle = o.fill || '#F7F2E4'; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent';
  g.strokeStyle = 'rgba(200,53,122,.55)'; g.lineWidth = 3; g.beginPath(); g.moveTo(-w / 2 + 20, -h / 2 + 62); g.lineTo(w / 2 - 20, -h / 2 + 62); g.stroke();
  g.strokeStyle = 'rgba(44,126,134,.28)'; g.lineWidth = 1.5; for (let y = -h / 2 + 100; y < h / 2 - 20; y += 42) { g.beginPath(); g.moveTo(-w / 2 + 20, y); g.lineTo(w / 2 - 20, y); g.stroke(); }
  draw(g, w, h);
  return c;
}
/** words broken into lines that fit */
function wrap(g, str, maxW) { const out = []; let cur = ''; for (const w of str.split(' ')) { const s = (cur + ' ' + w).trim(); if (g.measureText(s).width > maxW && cur) { out.push(cur); cur = w; } else cur = s; } out.push(cur); return out; }
const ICONS = [
  g => { g.beginPath(); g.moveTo(-110, 10); g.lineTo(0, -90); g.lineTo(110, 10); g.lineTo(80, 10); g.lineTo(80, 120); g.lineTo(-80, 120); g.lineTo(-80, 10); g.closePath(); g.stroke(); g.strokeRect(-22, 50, 44, 70); },
  g => { g.beginPath(); g.arc(-48, 15, 78, 0, 7); g.stroke(); g.beginPath(); g.arc(48, 15, 78, 0, 7); g.stroke(); },
  g => { g.strokeRect(-90, -85, 180, 210); for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(-62, -45 + i * 46); g.lineTo(-46, -31 + i * 46); g.lineTo(-22, -62 + i * 46); g.stroke(); g.beginPath(); g.moveTo(2, -44 + i * 46); g.lineTo(66, -44 + i * 46); g.stroke(); } },
];
async function dcards(p, sh) {
  const bg = base(), kicker = caps('WHAT LISTENERS RECOGNIZE', 30);
  const cards = p.cards.map(([name], i) => card(500, 560, g => {
    D.label(g, 'DETAIL 0' + (i + 1), -225, -204, 22, { color: D.DOT.pink });
    g.strokeStyle = D.DOT.navy; g.lineWidth = 11; g.lineJoin = 'round'; g.lineCap = 'round'; g.save(); g.translate(0, -60); ICONS[i](g); g.restore();
    g.font = '900 82px Shoulders'; g.fillStyle = D.DOT.navy; const ls = wrap(g, name, 420); ls.forEach((l, j) => spaced(g, l, 0, 165 + j * 82 - (ls.length - 1) * 12, 2, 'center'));
  }));
  const pos = [[400, 570, -.045], [960, 535, .03], [1520, 575, -.02]];
  return { draw(g, t) {
    const z = 1 + .04 * seg(t, sh.t0, sh.t1);
    g.save(); g.translate(W / 2 * (1 - z), H / 2 * (1 - z)); g.scale(z, z);
    g.drawImage(bg, 0, 0); rise(g, kicker, 960, 130, t, sh.t0 + .2);
    cards.forEach((c, i) => { const [x, y, r] = pos[i]; slam(g, c, x, y, t, p.cards[i][1], { rot: r, shadow: 0 }); if (t > p.cards[i][1] + .2) D.pin(g, x + 4, y - 273, i === 1 ? D.DOT.teal : D.DOT.red); });
    const s = eio(P(t, p.cards[2][1] + .1, .8)); if (s > 0) D.string(g, [[404, 297], [964, 262], [1524, 302]], s);
    wave(g, sh, t, 555, 970, 810, 70);
    g.restore();
  } };
}

// ---------- recognition, then connection ----------
async function dlink(p, sh) {
  const A = await portrait(p.photo, { fw: 250, x: 470, y: 300, spot: D.DOT.teal }), pic = A.make({ spot: '#9CC7C9' }), bg = base();
  const words = p.words.map(([s, at], i) => ({ spr: headSprite(s, 165, 960), at, y: 340 + i * 420 })), mid = italic('is part of the', 70, 800, D.DOT.pink);
  return { draw(g, t) {
    g.drawImage(bg, 0, 0); push(g, pic, 1 + .05 * seg(t, sh.t0, sh.t1), 470, 400);
    slam(g, words[0].spr, 1350, words[0].y, t, words[0].at, { shadow: 0 });
    rise(g, mid, 1350, 560, t, lerp(words[0].at, words[1].at, .55));
    slam(g, words[1].spr, 1350, words[1].y, t, words[1].at, { shadow: 0 });
    const s = eio(P(t, words[0].at + .25, words[1].at - words[0].at - .2));
    D.pin(g, 850, 340);
    if (s > 0) D.string(g, [[850, 340], [800, 560], [850, 760]], s);
    if (s >= 1) D.pin(g, 850, 760, D.DOT.teal);
  } };
}

// ---------- the work, stamped ----------
async function dstamp(p, sh) {
  const A = await portrait(p.photo, { fw: 250, x: 560, y: 300 }), pic = A.make(), bg = base(), sub = italic(p.sub, 80), kicker = caps('THE CRAFT \u00b7 CHOICES', 28);
  return { draw(g, t) {
    const hit = P(t, p.hit, .2), shake = t > p.hit ? Math.max(0, 1 - (t - p.hit) / .3) * 10 : 0;
    g.save(); g.translate(Math.sin(t * 83) * shake, Math.cos(t * 67) * shake);
    g.drawImage(bg, 0, 0); push(g, pic, 1 + .05 * seg(t, sh.t0, sh.t1), 560, 400);
    rise(g, kicker, 1370, 190, t, sh.t0 + .2); rise(g, sub, 1370, 320, t, sh.t0 + .15);
    D.stamp(g, p.word, 1370, 700, 270, -.08, hit);
    g.restore();
  } };
}

// ---------- choices: the notes are put in order ----------
async function dnotes(p, sh) {
  const bg = base(), head = headSprite('MAKING CHOICES', 150, 1500);
  const notes = p.notes.map(([s], i) => card(520, 420, g => {
    D.label(g, 'NOTE ' + (i + 1), -235, -162, 22, { color: D.DOT.pink });
    g.font = '700 62px PlayfairItalic'; g.fillStyle = D.DOT.navy; g.textAlign = 'center'; const ls = wrap(g, s, 440); ls.forEach((l, j) => g.fillText(l, 0, -20 + j * 84 - (ls.length - 2) * 30));
  }));
  const from = [[640, 640, .06], [1280, 700, -.07], [960, 560, .02]], to = [[380, 640, -.02], [960, 640, .015], [1540, 640, -.012]];
  return { draw(g, t) {
    g.drawImage(bg, 0, 0); slam(g, head, 960, 190, t, sh.t0 + .25, { shadow: 0 });
    const sort = eio(P(t, p.notes[2][1] - .2, .7));
    const order = [1, 0, 2];
    order.forEach(i => { const [x, y, r] = from[i], [x1, y1, r1] = to[i]; const lift = Math.sin(Math.PI * sort) * (i === 1 ? -110 : 60); slam(g, notes[i], lerp(x, x1, sort), lerp(y, y1, sort) + lift, t, p.notes[i][1], { rot: lerp(r, r1, sort), shadow: 0 }); if (t > p.notes[i][1] + .2) D.pin(g, lerp(x, x1, sort) + 4, lerp(y, y1, sort) + lift - 195); });
    wave(g, sh, t, 555, 1000, 810, 60);
  } };
}

// ---------- it develops over time: the screen grows finer ----------
async function dresolve(p, sh) {
  const A = await portrait(p.photo, { fw: 300, x: 1380, y: 330, spot: '#E9A7C5' }), bg = base();
  const steps = [34, 25, 19, 14, 10.5, 7.4], levels = steps.map(step => A.make({ step }));
  const head = headSprite(p.head[0], 130, 900), sub = headSprite(p.sub[0], 130, 900, D.DOT.pink);
  return { draw(g, t) {
    const q = seg(t, p.t[0], p.t[1] + .2), x = q * (levels.length - 1), i = Math.floor(x);
    g.drawImage(bg, 0, 0); g.drawImage(levels[i], 0, 0);
    if (x - i > .02 && i + 1 < levels.length) { g.globalAlpha = x - i; g.drawImage(levels[i + 1], 0, 0); g.globalAlpha = 1; }
    for (const [spr, y, at] of [[head, 390, p.head[1]], [sub, 560, p.sub[1]]]) { g.fillStyle = 'rgba(237,228,207,.93)'; const k2 = eo(P(t, at - .1, .25)); g.fillRect(560 - spr.textW / 2 - 30, y - 78, (spr.textW + 60) * k2, 156); slam(g, spr, 560, y, t, at, { shadow: 0 }); }
    g.fillStyle = D.DOT.navy; g.fillRect(150, 700, 820, 8);
    for (let k = 0; k <= 10; k++) g.fillRect(150 + k * 82, 686, 4, k % 5 ? 22 : 36);
    g.fillStyle = D.DOT.pink; g.fillRect(150, 700, 820 * q, 8); g.beginPath(); g.arc(150 + 820 * q, 704, 20, 0, 7); g.fill();
    D.label(g, 'TIME', 560, 776, 26, { align: 'center' });
  } };
}

// ---------- her voice, in the dots ----------
async function dvoice(p, sh) {
  const A = await portrait(p.photo, { fw: 640, x: 560, y: 520, spot: D.DOT.gold }), bg = base();
  const sw = [.86, .97, 1.07, 1.17, 1.27], levels = sw.map(s => A.make({ step: 12, swell: s }));
  const heads = p.head.map(([s, at], i) => ({ spr: headSprite(s, 112, 800), at, y: 360 + i * 220 }));
  return { draw(g, t) {
    const v = loud(sh, p.beat, p.b0, t), i = clamp(Math.round(v * (levels.length - 1)), 0, levels.length - 1);
    g.drawImage(bg, 0, 0); push(g, levels[i], 1 + .06 * seg(t, sh.t0, sh.t1), 560, 520);
    for (const h of heads) { g.save(); g.fillStyle = 'rgba(237,228,207,.92)'; const q = eo(P(t, h.at - .1, .25)); g.fillRect(1450 - (h.spr.textW / 2 + 36), h.y - 80, (h.spr.textW + 72) * q, 160); g.restore(); slam(g, h.spr, 1450, h.y, t, h.at, { shadow: 0 }); }
    wave(g, sh, t, 1095, 820, 710, 160, D.DOT.pink);
  } };
}

// ---------- the board ----------
async function dboard(p, sh) {
  const BW = 2900, c0 = canvas(BW, H), b = c0.getContext('2d'); D.paper(b); { const one = canvas(W, H); one.getContext('2d').drawImage(c0, 0, 0, W, H, 0, 0, W, H); b.save(); b.translate(2 * W, 0); b.scale(-1, 1); b.drawImage(one, 0, 0); b.restore(); }
  const polaroid = async (id, cap, w = 440, h = 560) => {
    const im = await image(`media/p/${id}.jpg`), M = (await json('media/p/meta.json'))[id];
    return card(w, h, g => {
      const iw = w - 44, ih = h - 110, s = Math.max(iw / im.width, ih / im.height), fx = M.face[0] + M.face[2] / 2, fy = M.face[1] + M.face[3] * 1.3;
      const sx = clamp(fx - iw / s / 2, 0, im.width - iw / s), sy = clamp(fy - ih / s * .38, 0, im.height - ih / s);
      g.fillStyle = '#F7F2E4'; g.fillRect(-w / 2, -h / 2, w, h); g.drawImage(im, sx, sy, iw / s, ih / s, -iw / 2, -h / 2 + 22, iw, ih); D.label(g, cap, 0, h / 2 - 36, 22, { align: 'center' });
    });
  };
  const note = (s, color = D.DOT.navy) => card(560, 260, g => { g.font = '900 76px Shoulders'; g.fillStyle = color; const ls = wrap(g, s, 500); ls.forEach((l, j) => spaced(g, l, 0, 30 + j * 80 - (ls.length - 1) * 38, 2, 'center')); });
  const work = p.mode === 'work';
  const items = work
    ? [[await polaroid('H01', 'THE CRAFT'), 360, 470, -.04, sh.t0], [note('THE CONTINUING WORK'), 900, 320, .02, p.cue[0]], [await polaroid('D02', 'ONE VOICE'), 1420, 590, .03, p.cue[1] - .5], [note('USING THAT VOICE', D.DOT.pink), 2000, 380, -.025, p.cue[1]], [await polaroid('H05', 'EFFECTIVELY'), 2530, 560, .035, p.cue[2]]]
    : [[await polaroid('H10', 'STAGE'), 400, 520, -.035, sh.t0], [await polaroid('D04', 'A TV SET'), 960, 545, .028, p.cue[0]], [await polaroid('D07', 'BOOKS'), 1520, 515, -.02, p.cue[1]], [await polaroid('D03', 'CONVERSATIONS'), 2080, 545, .03, p.cue[1] + .5], [note('DIFFERENT KINDS OF PERFORMANCE', D.DOT.pink), 2540, 520, -.02, p.cue[2]]];
  const board = canvas(BW, H), bg = board.getContext('2d');
  return { draw(g, t) {
    const u = eio(seg(t, sh.t0, sh.t1)), x = lerp(0, BW - W, u);
    g.drawImage(c0, x, 0, W, H, 0, 0, W, H);
    g.save(); g.translate(-x, 0);
    const pts = [];
    for (const [spr, ix, iy, r, at] of items) { slam(g, spr, ix, iy, t, at, { rot: r, shadow: 0 }); if (t > at + .15) pts.push([ix, iy - spr.height / 2 + 62]); }
    if (pts.length > 1) D.string(g, pts, 1);
    for (const [px, py] of pts) D.pin(g, px, py);
    g.restore();
    wave(g, sh, t, 555, 1010, 810, 60);
  } };
}

export const DOTS = { dhero, dossier, dclip, dslam, dloupe, dcards, dlink, dstamp, dnotes, dresolve, dvoice, dboard };
export { wave, frameAt, card, wrap };

// the parts the trailer composes with
export { portrait, headSprite, italic, caps, push };
