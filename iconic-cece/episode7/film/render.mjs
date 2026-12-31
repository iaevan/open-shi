// Renders the film page (needs lemo-opuscar, commit 439b98a, for its page loader).
//   node render.mjs <library_root> <film_dir> stills <out_dir> <t> [<t> ...]      single frames as JPEG
//   node render.mjs <library_root> <film_dir> seg <out.mp4> <first> <last+1>      a run of frames (frame numbers at 30 fps)
//   node render.mjs <library_root> <film_dir> bodies <out_dir> [jobs]             every chapter body, in resumable parts
import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

export const ENCODE = ['-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '30', '-threads', '2',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360'];
const FPS = 30;
const [root, dir, mode, out, ...rest] = process.argv.slice(2);

async function open() {
  const { openDemo, closeServer } = await import(root + '/core/render/page.mjs');
  const o = await openDemo(dir);
  return { ...o, done: async () => { await o.browser.close(); closeServer(); } };
}
const jpeg = url => Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');

if (mode === 'stills') {
  fs.mkdirSync(out, { recursive: true });
  const { page, done } = await open();
  for (const t of rest) {
    const t0 = Date.now();
    fs.writeFileSync(path.join(out, `t${(+t).toFixed(2).padStart(7, '0')}.jpg`), jpeg(await page.evaluate(t => window.frame(t), +t)));
    console.log(t, Date.now() - t0, 'ms');
  }
  await done();
} else if (mode === 'seg') {
  const [a, b] = rest.map(Number), part = out + '.part.mp4';
  const { page, done } = await open();
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', ...ENCODE, '-r', String(FPS), part], { stdio: ['pipe', 'inherit', 'inherit'] });
  const closed = new Promise((res, rej) => ff.on('close', c => c ? rej(new Error('ffmpeg ' + c)) : res()));
  const t0 = Date.now();
  for (let n = a; n < b; n++) {
    const buf = jpeg(await page.evaluate(t => window.frame(t), n / FPS));
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await closed; fs.renameSync(part, out);
  console.log(path.basename(out), b - a, 'frames', ((Date.now() - t0) / (b - a)).toFixed(0), 'ms/frame');
  await done();
} else if (mode === 'bodies') {
  fs.mkdirSync(out, { recursive: true });
  const tl = JSON.parse(fs.readFileSync(path.join(dir, 'media/timeline.json')));
  // parts end on shot boundaries and are about 20 s long
  const parts = [];
  for (const c of tl.chapters) {
    const last = Math.round(c.end * FPS); let a = Math.round(c.body0 * FPS);
    for (const s of tl.shots.filter(s => s.ch === c.n)) {
      const e = Math.min(last, Math.round(s.t1 * FPS));
      if (e - a >= 20 * FPS || e >= last) { if (e > a) parts.push([a, e]); a = e; }
    }
    if (a < last) parts.push([a, last]);
  }
  fs.writeFileSync(path.join(out, 'parts.json'), JSON.stringify(parts));
  const todo = parts.filter(([a, b]) => !fs.existsSync(path.join(out, `b${String(a).padStart(6, '0')}.mp4`)));
  console.log(parts.length, 'parts,', todo.length, 'to render');
  const self = fileURLToPath(import.meta.url), jobs = +rest[0] || 4;
  let failed = 0;
  await Promise.all(Array.from({ length: jobs }, async () => {
    while (todo.length) {
      const [a, b] = todo.shift(), file = path.join(out, `b${String(a).padStart(6, '0')}.mp4`);
      const code = await new Promise(res => spawn('node', [self, root, dir, 'seg', file, String(a), String(b)], { stdio: 'inherit' }).on('close', res));
      if (code) { failed++; console.error('part failed', a, b); }
    }
  }));
  process.exit(failed ? 1 : 0);
} else {
  console.error('mode: stills | seg | bodies'); process.exit(2);
}
