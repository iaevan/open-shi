#!/usr/bin/env bash
# Render the Shorts, two at a time, then loudness-normalise each to -14 LUFS:   shorts/render_all.sh [ids...]
set -u
cd "$(dirname "$0")"
ids=("$@"); [ ${#ids[@]} -eq 0 ] && ids=(1 2 3 4 5 6)
one() {
  id=$1
  (cd short$id && npx --yes hyperframes@0.8.205 render --video-bitrate 4500k -o ../renders/raw/short$id.mp4 > ../renders/raw/render$id.log 2>&1)
  echo "short$id rendered: $(ls -la renders/raw/short$id.mp4 2>/dev/null | awk '{print $5}') bytes"
}
export -f one
printf "%s\n" "${ids[@]}" | xargs -P 2 -I{} bash -c 'one {}'
echo "ALL DONE"
