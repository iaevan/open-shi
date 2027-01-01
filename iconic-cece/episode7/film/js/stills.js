// Composed frames, one per press, drawn with the same code as the film.
import { Hall, SIX, lancet, loadPane } from './glass_press.js';
import { gilt } from './type.js';
import { Block, figure, sunburst, carvedType, plank, WC } from './wood_press.js';
import * as D from './dot_press.js';
import * as K from './silk_press.js';
import { image, json } from './util.js';

let hall = null;
const getHall = () => (hall ||= new Hall());

export const STILLS = {
  /** the thumbnail's glass: her face large in one light, set to the right so the title panel has the left */
  async thumb() {
    const pane = await loadPane('laugh'), L = lancet(0, 640, 1010), H = getHall();
    return { draw: (g, t) => g.drawImage(H.render({
      cam: [-322, -92, 1.5], t, lancets: [L], floor: false,
      content: [{ pane, ground: 'cobalt', seed: 2, light: 1.02, bars: [.45, .7] }],
      amb: .2, skyI: .06, vign: .38, rays: 0, expo: 1.06,
    }), 0, 0) };
  },
  async thumbTrailer() {
    const pane = await loadPane('l5'), L = lancet(0, 640, 1010), H = getHall();
    return { draw: (g, t) => g.drawImage(H.render({
      cam: [-322, -92, 1.5], t, lancets: [L], floor: false,
      content: [{ pane, ground: 'purple', seed: 2, light: 1.02, bars: [.45, .7] }],
      amb: .2, skyI: .06, vign: .38, rays: 0, expo: 1.06,
    }), 0, 0) };
  },
  async window() {
    const panes = await Promise.all(['l1', 'l2', 'l3', 'l4', 'l5', 'l6'].map(loadPane));
    const grounds = ['cobalt', 'green', 'ruby', 'teal', 'purple', 'amber'];
    const H = getHall();
    return { draw: (g, t) => g.drawImage(H.render({
      cam: [0, 318, .635], t, lancets: SIX, floor: true,
      content: panes.map((pane, i) => ({ pane, ground: grounds[i], seed: i, light: .95 })),
      inscription: [{ text: 'THERE WILL BE LAUGHTER HERE', size: 74, y: 752, cut: 1 }],
      amb: .24, skyI: .1, vign: .34, patchK: 1.5,
    }), 0, 0) };
  },
  async open() {
    const pane = await loadPane('laugh');
    const L = lancet(0, 680, 1010);
    const H = getHall();
    return { draw: (g, t) => g.drawImage(H.render({
      cam: [392, 158, 1.02], t, lancets: [L], floor: true,
      content: [{ pane, ground: 'cobalt', seed: 2, light: .95 }],
      amb: .13, skyI: .06, vign: .5, sx: .2, sz: .9,
      overlay: (o) => {
        gilt(o, 'A LAUGH', 1350, 470, 138);
        gilt(o, 'can change the atmosphere', 1350, 560, 50, { font: 'PlayfairItalic', weight: 700, track: 1 });
        gilt(o, 'of a conversation', 1350, 628, 50, { font: 'PlayfairItalic', weight: 700, track: 1 });
      },
    }), 0, 0) };
  },
  async mic() {
    const B = new Block();
    const F = await figure('H10', { x: 1330, y: 360, faceW: 340, reveal: { t0: 0, t1: 2.4, mode: 'light' } });
    const sun = sunburst(1330, 390, { reveal: { t0: 0, t1: 1.4 }, r0: 380 });
    const [mx, my] = F.toPlate([340, 798]), r = 60 * F.scale;                       // the microphone in her hand
    return { dur: 6, draw: (g, t) => g.drawImage(B.print([960, 540, 1], (m, c) => {
      sun.draw(m, t);
      // the one colour plate belongs to the microphone, and spreads from it
      for (let i = 1; i <= 4; i++) { const R = r + i * 62; m.strokeStyle = '#fff'; m.lineWidth = 34; m.beginPath(); m.arc(mx, my, R, 0, 7); m.stroke();
        c.strokeStyle = `rgba(0,0,0,${1 - i * .16})`; c.lineWidth = 30; c.beginPath(); c.arc(mx, my, R, 0, 7); c.stroke(); }
      F.draw(m, t);
      m.save(); m.beginPath(); m.arc(mx, my, r, 0, 7); m.clip(); m.fillStyle = '#fff'; m.fillRect(mx - r, my - r, 2 * r, 2 * r);
      m.strokeStyle = '#000'; m.lineWidth = 4.2; for (let k = -12; k <= 12; k++) { m.beginPath(); m.moveTo(mx + k * 13 - r, my - r); m.lineTo(mx + k * 13 + r, my + r); m.stroke(); m.beginPath(); m.moveTo(mx + k * 13 + r, my - r); m.lineTo(mx + k * 13 - r, my + r); m.stroke(); } m.restore();
      m.strokeStyle = '#000'; m.lineWidth = 10; m.beginPath(); m.arc(mx, my, r, 0, 7); m.stroke();
      c.fillStyle = '#000'; c.beginPath(); c.arc(mx, my, r, 0, 7); c.fill();
      carvedType(m, 'OPEN', 80, 250, 190); carvedType(m, 'MIC', 80, 460, 190);
      plank(m, 'A SMALL AMOUNT OF TIME', 540, 930, 46, { colour: c });
    }, { tints: [x => F.tint(x)] }), 0, 0) };
  },
  async dossier() {
    const M = (await json('media/p/meta.json')).H09, A = await D.figurePlate('H09', { crop: M.box, res: 900 }), line = await image('media/p/H09_line.png'), skin = await image('media/p/H09_skin.png'), white = await image('media/p/H09_white.png');
    const judge = await image('media/clip/still_judge.jpg'), J = D.plate(judge, [420, 60, 1080, 772], { res: 900, black: .02, white: .66, gamma: 1.5 });
    const photo = await image('media/p/H08.jpg'), env = (await json('media/env.json'))['2'];
    return { dur: 6, draw: (g, t) => {
      D.paper(g);
      // exhibit A: her portrait, placed by the face, printed over a spot silhouette with the drawn line on top
      const k = 262 / M.face[2], ox = 420 - (M.face[0] + M.face[2] / 2) * k, oy = 330 - (M.face[1] + M.face[3] / 2) * k;
      const map = ([x, y]) => [ox + x * k, oy + y * k], box = [...map([M.box[0], M.box[1]]), M.box[2] * k, M.box[3] * k];
      D.silhouette(g, M.sil, map, D.DOT.gold, 24, 15);
      g.drawImage(skin, ox, oy, M.w * k, M.h * k);                  // her skin tone under the dots
      g.drawImage(white, ox, oy, M.w * k, M.h * k);
      D.screen(g, A.P, box, { step: 7.4, color: D.DOT.navy });
      g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = .7; g.drawImage(line, ox, oy, M.w * k, M.h * k); g.restore();
      D.label(g, 'CHAPTER FILE \u00b7 THE CRAFT', 890, 112, 24);
      D.headline(g, 'RHYTHM', 880, 318, 230);
      g.save(); g.fillStyle = D.DOT.navy; for (let i = 0; i < 118; i++) { const v = env[Math.floor(130 + i * 2)] || 0; g.fillRect(890 + i * 8.4, 396 - v * 40, 4.6, 4 + v * 80); } g.restore();
      D.sticker(g, 1160, 700, 540, 440, -.03, s => { D.screen(s, J, [-250, -200, 500, 357], { step: 5.4 }); D.label(s, 'EXHIBIT 02 \u00b7 EMPHASIS', -246, 196, 19); });
      D.sticker(g, 1660, 705, 360, 500, .045, s => { s.drawImage(photo, 200, 420, 1150, 1360, -162, -232, 324, 406); D.label(s, 'EXHIBIT 03', -162, 214, 17); D.label(s, 'THE MOMENT', -162, 238, 17, { color: D.DOT.pink }); });
      D.tape(g, 1005, 490, -.5); D.tape(g, 1312, 482, .42);
      D.string(g, [[790, 560], [925, 512], [1520, 488], [1872, 366]]);
      D.pin(g, 790, 560); D.pin(g, 925, 512); D.pin(g, 1520, 488); D.pin(g, 1872, 366, D.DOT.teal);
      D.stamp(g, 'WORK', 1150, 990, 120, -.07);
    } };
  },
  async rabbit() {
    const sep = await K.separation('rabbit'), P = new K.Poster(), S = K.S;
    const box = [88, 968 - 36 - 912, 684, 912], n = sep.inks.length, last = n - 2, pull = .63;
    const rays = new Path2D(); for (let i = 0; i < 26; i++) { const a = -Math.PI / 2 + i / 26 * Math.PI * 2, b = a + Math.PI / 30; rays.moveTo(430, 300); rays.lineTo(430 + 900 * Math.cos(a), 300 + 900 * Math.sin(a)); rays.lineTo(430 + 900 * Math.cos(b), 300 + 900 * Math.sin(b)); rays.closePath(); }
    const field = S.rectPath(36, 36, 1548, 896), clipRays = { paint: (g, col) => { g.save(); g.clip(field); g.fillStyle = col; g.fill(rays); g.restore(); } };
    const x = 836;
    const items = [
      { part: K.shape(field), color: '#E2B457' },
      { part: clipRays, color: '#EBC878', reg: [2, 1] },
      { part: K.shape(S.circlePath(430, 300, 292)), color: '#B2206F', reg: [-2, 1] },
      { sep, box, pulls: [...Array(last).keys()], reg: [1, 0] },
      { part: K.type('MS. PAT', x + 8, 190, '700 52px Montserrat', { track: 22 }), color: '#3a1230' },
      { part: K.shape(S.rectPath(x + 8, 216, 700, 10)), color: '#3a1230' },
      { part: K.type('RABBIT', x - 4, 520, '900 286px Shoulders', { track: 2 }), color: '#B2206F', reg: [9, 7] },
      { part: K.type('RABBIT', x - 4, 520, '900 286px Shoulders', { track: 2 }), color: '#2a0f22', p: pull },
      { part: K.shape(S.rectPath(x + 8, 568, 700, 96)), color: '#3a1230', p: pull },
      { part: K.type('A MEMOIR', x + 358, 635, '700 54px Montserrat', { track: 20, align: 'center' }), color: '#F6E7C6', p: pull },
      { part: K.type('2017', x + 2, 900, '900 246px Shoulders', { track: 10 }), color: '#F6E7C6', reg: [8, 6], p: pull },
      { part: K.type('2017', x + 2, 900, '900 246px Shoulders', { track: 10 }), color: '#3a1230', p: pull },
      { sep, box, pulls: [last, last + 1], reg: [1, 0], p: pull },
    ];
    return { dur: 6, draw: (g, t) => P.render(g, items, { swatches: ['#E2B457', '#B2206F', ...sep.inks], pull: { p: pull, color: sep.inks[n - 2], roll: t } }) };
  },
  async planned() {
    const B = new Block();
    const F = await figure('H05', { x: 1425, y: 350, faceW: 292, reveal: { t0: 0, t1: 2.4, mode: 'light' } });
    const sun = sunburst(1425, 380, { reveal: { t0: 0, t1: 1.4 }, r0: 330, w: 26, n: 82, seed: 21 });
    return { dur: 6, draw: (g, t) => g.drawImage(B.print([960, 540, 1], (m, c) => {
      sun.draw(m, t);
      c.fillStyle = 'rgba(0,0,0,.92)'; c.fillRect(-200, -200, 2320, 1480);                 // the amber plate under the whole sheet ...
      c.save(); c.globalCompositeOperation = 'destination-out'; WC.fillPoly(c, F.polys, '#000'); c.restore();              // ... but not on her: she keeps her own colour
      F.draw(m, t);
      m.fillStyle = '#000';
      c.clearRect(62, 112, 690, 276);
      m.fillStyle = '#fff'; m.fillRect(62, 112, 690, 276); m.strokeStyle = '#000'; m.lineWidth = 5; m.strokeRect(76, 126, 662, 248);
      carvedType(m, 'WHAT WE', 407, 236, 108, { align: 'center', halo: 0 }); carvedType(m, 'PLANNED', 407, 350, 108, { align: 'center', halo: 0 });
      m.strokeStyle = '#fff'; m.lineWidth = 22; m.beginPath(); m.moveTo(132, 330); m.lineTo(690, 282); m.stroke();
      m.strokeStyle = '#000'; m.lineWidth = 11; m.beginPath(); m.moveTo(132, 330); m.lineTo(690, 282); m.stroke();
      plank(m, 'AND WHAT', 420, 520, 74, { rot: -.025, colour: c });
      plank(m, 'ACTUALLY', 434, 668, 108, { rot: .018, colour: c });
      plank(m, 'HAPPENS', 440, 858, 132, { rot: -.012, colour: c });
    }, { print: { plate: '#E08A2E', ink: '#22100a' }, tints: [x => F.tint(x)] }), 0, 0) };
  },
};
