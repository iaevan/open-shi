// Layout audit: node audit.mjs <all_jobs.json> [ids,comma]  -> prints overlaps/clipping that persist >= 1 s in each scene
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition } from "@remotion/renderer";
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const browserExecutable = process.env.REMOTION_BROWSER || "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); const only = process.argv[3] ? process.argv[3].split(",") : null;
const serveUrl = await bundle({ entryPoint: path.join(here, "src/index.ts"), onProgress: () => undefined });
const N = 6; let total = 0;
for (const j of jobs) {
  if (only && !only.includes(j.id)) continue;
  const inputProps = { ...(j.props || {}), dur: j.dur, cues: j.cues || {}, audit: true };
  const c = await selectComposition({ serveUrl, id: j.comp, inputProps, browserExecutable });
  const seen = new Map();
  await renderFrames({ composition: { ...c, durationInFrames: Math.round(j.dur * 30) }, serveUrl, inputProps, browserExecutable, imageFormat: "none", everyNthFrame: N, concurrency: 4, outputDir: null, onStart: () => undefined, onFrameUpdate: () => undefined,
    onBrowserLog: (l) => { if (!l.text.startsWith("AUDIT ")) return; const d = JSON.parse(l.text.slice(6)); for (const k of d.issues) { if (!seen.has(k)) seen.set(k, []); seen.get(k).push(d.frame); } } });
  const out = [];
  for (const [k, fr] of seen) { fr.sort((a, b) => a - b); let run = 1, best = 1, st = fr[0], bs = fr[0]; for (let i = 1; i < fr.length; i++) { if (fr[i] - fr[i - 1] <= N) { run++; if (run > best) { best = run; bs = st; } } else { run = 1; st = fr[i]; } } if (best * N >= 30) out.push(`  ${(bs / 30).toFixed(1)}s +${(best * N / 30).toFixed(1)}s  ${k}`); }
  total += out.length; console.log(`${j.id} (${j.comp}) ${out.length ? "" : "ok"}`); out.forEach((o) => console.log(o));
}
console.log("TOTAL", total);
