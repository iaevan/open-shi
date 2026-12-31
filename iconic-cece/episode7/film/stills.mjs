// Renders composed frames with the lemo-opuscar page loader (commit 439b98a, npm installed):
//   node stills.mjs <library_root> <film_dir> <out_dir> name[:t] ...
const [root, dir, out, ...names] = process.argv.slice(2);
const { openDemo, closeServer } = await import(root + '/core/render/page.mjs');
for (const n of names) {
  const [name, t = '0'] = n.split(':'); const t0 = Date.now();
  const { browser, page } = await openDemo(dir, { q: 'still=' + name });
  const t1 = Date.now();
  await page.evaluate(t => window.render(t), +t);
  await page.screenshot({ path: `${out}/${name}.png` });
  console.log(name, 'load', t1 - t0, 'ms  frame', Date.now() - t1, 'ms');
  await browser.close();
}
closeServer();
