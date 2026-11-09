// Frame-exact render of a sting page:  node render.js <page.html> <w> <h> <dur> <fps> <out.mp4>      (video only, H.264)
//                       stills:  node render.js <page.html> <w> <h> <t1,t2,..> still <outPrefix>    (JPEG stills)
const { chromium } = require("playwright"); const { spawn } = require("child_process"); const path = require("path");
(async () => {
  const [page_, w, h, durOrTimes, fpsOrStill, out] = process.argv.slice(2); const W = +w, H = +h;
  const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: W, height: H } });
  await page.goto("file://" + path.resolve(page_)); await page.waitForFunction(() => window.READY === true);
  if (fpsOrStill === "still") {
    for (const t of durOrTimes.split(",")) { await page.evaluate(t => window.setT(t), +t); await page.screenshot({ path: `${out}_${(+t).toFixed(2)}.jpg`, type: "jpeg", quality: 90 }); }
  } else {
    const dur = +durOrTimes, fps = +fpsOrStill, n = Math.round(dur * fps);
    const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", String(fps), "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
    for (let i = 0; i < n; i++) {
      await page.evaluate(t => window.setT(t), i / fps);
      const buf = await page.screenshot({ type: "jpeg", quality: 96 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
      if (i % 60 === 0) console.error(`frame ${i}/${n}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on("close", r));
  }
  await browser.close();
})();
