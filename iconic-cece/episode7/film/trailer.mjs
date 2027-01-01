// Renders the trailer.  Each format is its own composition (js/trailer.js), not a crop.
//   node trailer.mjs <lemo-opuscar> <film_dir> stills <out_dir> <16x9|9x16|1x1> t...     single frames to look at
//   node trailer.mjs <lemo-opuscar> <film_dir> video  <out_dir> <16x9|9x16|1x1> [jobs]  <out_dir>/<format>.mp4, picture only
//   node trailer.mjs <lemo-opuscar> <film_dir> seg    <out.mp4> <format> <first> <last+1>
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

// the film's encoder settings (render.mjs), kept the same so the two match
const ENCODE = ['-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '30', '-threads', '2',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360'];
const FPS = 30, FRAMES = 900, SIZE = { '16x9': [1920, 1080], '9x16': [1080, 1920], '1x1': [1080, 1080] };
const [root, dir, mode, out, fmt, ...rest] = process.argv.slice(2);
if (!SIZE[fmt]) { console.error('format must be 16x9, 9x16 or 1x1'); process.exit(2); }
const { openDemo, closeServer } = await import(pathToFileURL(path.join(root, 'core/render/page.mjs')));
const open = async () => { const o = await openDemo(dir, { w: SIZE[fmt][0], h: SIZE[fmt][1], q: 'trailer=' + fmt }); return { ...o, done: async () => { await o.browser.close(); closeServer(); } }; };
const jpeg = url => Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');

if (mode === 'stills') {
  fs.mkdirSync(out, { recursive: true });
  const { page, done } = await open();
  for (const t of rest.map(Number)) {
    const t0 = Date.now(), url = await page.evaluate(t => window.frame(t), t);
    fs.writeFileSync(path.join(out, `${fmt}_${t.toFixed(2).padStart(5, '0')}.jpg`), jpeg(url));
    console.log(fmt, t.toFixed(2), Date.now() - t0, 'ms');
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
  console.log(fmt, path.basename(out), b - a, 'frames', ((Date.now() - t0) / (b - a)).toFixed(0), 'ms/frame');
  await done();
} else if (mode === 'video') {
  const tmp = path.join(out, 'parts_' + fmt), jobs = +rest[0] || 2, self = fileURLToPath(import.meta.url);
  fs.mkdirSync(tmp, { recursive: true });
  const step = 90, todo = Array.from({ length: Math.ceil(FRAMES / step) }, (_, i) => [i * step, Math.min(FRAMES, (i + 1) * step)]), parts = todo.map(([a]) => path.join(tmp, `p${String(a).padStart(4, '0')}.mp4`));
  let failed = 0;
  await Promise.all(Array.from({ length: jobs }, async () => {
    while (todo.length) {
      const [a, b] = todo.shift(), file = path.join(tmp, `p${String(a).padStart(4, '0')}.mp4`);
      const code = await new Promise(res => spawn('node', [self, root, dir, 'seg', file, fmt, String(a), String(b)], { stdio: 'inherit' }).on('close', res));
      if (code) { failed++; console.error('part failed', a, b); }
    }
  }));
  if (failed) process.exit(1);
  const list = path.join(tmp, 'list.txt'), video = path.join(out, fmt + '.mp4');
  fs.writeFileSync(list, parts.map(p => `file '${path.resolve(p)}'`).join('\n') + '\n');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-video_track_timescale', '15360', video], { stdio: 'inherit' });
  console.log('wrote', video);
} else {
  console.error('mode: stills | seg | video'); process.exit(2);
}
