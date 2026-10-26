#!/usr/bin/env bash
# Rebuild the (git-ignored) media each HyperFrames project reads from assets/.
#   clip.mp4         editor's cut, re-encoded with a keyframe every second (seek-safe)
#   clip-silent.mp4  same picture, no audio (the second camera panel)
#   bianca.png       guest portrait for short 1's guest card (committed)
#   logo.png         trimmed HOPE Chat Live logo (committed)
set -euo pipefail
cd "$(dirname "$0")/../.."
SRC="cut clips sent by my editor"
CLIPS=("$SRC/OCT26_CLIP1.mp4" "$SRC/OCT26_clip2.mp4" "$SRC/OCT26_clip3.mp4" "$SRC/OCT26_clip4.mp4")
GSAP_VERSION=3.14.2

tmp=$(mktemp -d)
(cd "$tmp" && npm pack "gsap@$GSAP_VERSION" --silent >/dev/null && tar xzf "gsap-$GSAP_VERSION.tgz")

for i in 1 2 3 4; do
  out="shorts/short$i/assets"
  mkdir -p "$out"
  ffmpeg -v error -y -i "${CLIPS[$((i - 1))]}" -c:v libx264 -preset veryfast -crf 17 -g 30 -keyint_min 30 \
    -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$out/clip.mp4"
  ffmpeg -v error -y -i "$out/clip.mp4" -an -c:v copy "$out/clip-silent.mp4"
  cp "$tmp/package/dist/gsap.min.js" "$out/gsap.min.js"
done
rm -rf "$tmp"
echo "media ready"
