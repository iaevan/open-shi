// Render Remotion scenes for ICONIC: HER STORY Episode 3.
//   node render.mjs stills  <Comp> <outDir> <t1,t2,...> [propsFile]        (PNG frames at those seconds, for review)
//   node render.mjs videos  <jobs.json> [concurrency]                       (jobs: [{id, comp, props, out}]; H.264 1920x1080 30 fps, +0.3 s tail)
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const browserExecutable = process.env.REMOTION_BROWSER || "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const [mode, ...args] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.join(here, "src/index.ts"), onProgress: () => undefined });
const FPS = 30, TAIL = 0.3;

if (mode === "jobsheet") {   // node render.mjs jobsheet <jobs.json> <outDir> [ids]: 5 frames per scene, with the film's real cues
  const [jf, outDir, ids] = args; fs.mkdirSync(outDir, { recursive: true }); const only = ids ? ids.split(",") : null;
  for (const j of JSON.parse(fs.readFileSync(jf, "utf8"))) {
    if (only && !only.includes(j.id)) continue;
    const inputProps = { ...(j.props || {}), dur: j.dur, cues: j.cues || {} };
    const c = await selectComposition({ serveUrl, id: j.comp, inputProps, browserExecutable });
    for (const f of [0.18, 0.38, 0.58, 0.78, 0.97]) await renderStill({ composition: c, serveUrl, frame: Math.round(f * j.dur * FPS), output: path.join(outDir, `${j.id}_${String(Math.round(f * 100)).padStart(2, "0")}.jpg`), imageFormat: "jpeg", jpegQuality: 80, scale: 0.4, inputProps, browserExecutable });
  }
  console.log("jobsheet ok");
} else if (mode === "sheet") {   // node render.mjs sheet <outDir> '{"Comp":[t,t,...],...}'   (one bundle, many stills)
  const [outDir, spec] = args; fs.mkdirSync(outDir, { recursive: true });
  for (const [comp, times] of Object.entries(JSON.parse(spec))) {
    const c = await selectComposition({ serveUrl, id: comp, inputProps: {}, browserExecutable });
    for (const t of times) { const frame = Math.min(c.durationInFrames - 1, Math.round(t * FPS)); await renderStill({ composition: c, serveUrl, frame, output: path.join(outDir, `${comp}_${String(t.toFixed(1)).padStart(5, "0")}.png`), inputProps: {}, browserExecutable }); }
  }
  console.log("sheet ok");
} else if (mode === "stills") {
  const [comp, outDir, times, propsFile] = args; fs.mkdirSync(outDir, { recursive: true });
  const inputProps = propsFile ? JSON.parse(fs.readFileSync(propsFile, "utf8")) : {};
  const c = await selectComposition({ serveUrl, id: comp, inputProps, browserExecutable });
  for (const t of times.split(",").map(Number)) {
    const frame = Math.min(c.durationInFrames - 1, Math.round(t * FPS));
    await renderStill({ composition: c, serveUrl, frame, output: path.join(outDir, `${comp}_${String(t.toFixed(1)).padStart(5, "0")}.png`), inputProps, browserExecutable });
  }
  console.log("stills ok", comp, c.durationInFrames / FPS, "s");
} else if (mode === "videos") {
  const jobs = JSON.parse(fs.readFileSync(args[0], "utf8")); const concurrency = Number(args[1] || 4);
  for (const j of jobs) {
    if (j.skip_existing && fs.existsSync(j.out)) continue;
    const inputProps = { ...(j.props || {}), dur: j.dur, cues: j.cues || {} };
    const c = await selectComposition({ serveUrl, id: j.comp, inputProps, browserExecutable });
    const t0 = Date.now(); fs.mkdirSync(path.dirname(j.out), { recursive: true });
    await renderMedia({ composition: { ...c, durationInFrames: Math.round((j.dur + TAIL) * FPS) }, serveUrl, codec: "h264", crf: 14, outputLocation: j.out, inputProps, browserExecutable, concurrency, imageFormat: "jpeg", jpegQuality: 96, pixelFormat: "yuv420p", overwrite: true, logLevel: "error" });
    console.log(`${j.id} (${j.comp}) ${(j.dur + TAIL).toFixed(1)} s in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
}
