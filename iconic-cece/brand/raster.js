// Rasterise SVG / HTML to PNG (transparent) or JPEG with Chromium.   node raster.js jobs.json
// job: {src, out, w, h?, type: "svg"|"html", format?: "png"|"jpeg", quality?: 85}
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const browser = await chromium.launch();
  for (const j of jobs) {
    const fmt = j.format || (j.out.endsWith(".jpg") ? "jpeg" : "png");
    if (j.type === "svg") {
      const svg = fs.readFileSync(j.src, "utf8");
      const m = svg.match(/viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"/); const ar = parseFloat(m[2]) / parseFloat(m[1]);
      const W = j.w, H = Math.round(W * ar);
      const page = await browser.newPage({ viewport: { width: W, height: H } });
      const inline = svg.replace(/(<svg[^>]*?)\swidth="[^"]*"\sheight="[^"]*"/, `$1 width="${W}" height="${H}"`);
      await page.setContent(`<html><body style="margin:0;background:transparent">${inline}</body></html>`);
      await page.screenshot({ path: j.out, omitBackground: true, type: "png" });
      await page.close();
    } else {
      const page = await browser.newPage({ viewport: { width: j.w, height: j.h } });
      await page.goto("file://" + path.resolve(j.src)); await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(150);
      const opt = { path: j.out, type: fmt }; if (fmt === "png") opt.omitBackground = true; else opt.quality = j.quality || 85;
      await page.screenshot(opt); await page.close();
    }
    console.log("rendered", path.basename(j.out));
  }
  await browser.close();
})();
