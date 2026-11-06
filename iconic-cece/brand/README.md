# ICONIC: HER STORY - brand kit

`kit/` holds the finished assets (also uploaded to Google Drive, with a brand-guide Doc):

| Folder | Contents |
|---|---|
| `kit/logos-png` | All logo colourways, transparent PNG, 800 px wide (stacked, horizontal, tagline lockup, monogram) |
| `kit/logos-svg` | Vector masters of the same logos (text is outlined, no fonts needed) |
| `kit/video` | Lower-third plate, corner bug, title / chapter / end cards, plum background (PNG/JPG, plus SVG for plate and background) |
| `kit/thumbnails` | Thumbnail overlays A (left wash) and B (top/bottom scrims), PNG and SVG |
| `kit/social` | YouTube banner 2560x1440 |

Colours: gold `#D6B060`, cream `#FAEED6`, plum `#4A2048`, magenta `#B2206F`, ink `#140A16`.
Fonts: Playfair Display + Montserrat (stand-ins for HOPE's Athena / Gotham).

## Rebuild

Needs Python (fontTools, numpy, Pillow), Node with Playwright, and the Playfair / Montserrat TTFs (`ICONIC_FONTS=/path/to/fonts`).

1. `python3 build_logos.py <svg_dir>`            - logo SVGs from `svgtext.py` + `hope_wordmark.json`
2. `node raster.js jobs_logos.json`              - rasterise logos (Chromium)
3. `python3 build_assets.py <svg_dir> <work_dir>`, then `node raster.js <work_dir>/jobs_assets.json` - overlay / card / banner layers
4. `python3 finish_assets.py <png_dir> <out_dir>` - gradients in numpy, plum background, palette PNGs and JPEGs
5. `python3 svg_overlays.py <out_dir>`            - the exact SVG versions of the gradient overlays

`finish_assets.py` writes the PNGs/JPEGs with a low-repetition encoding (palette jitter of at most 3/255 on semi-transparent pixels, searched PNG filters, tuned JPEG chroma table). It is visually lossless and makes the base64 safe to copy by hand.
