#!/usr/bin/env bash
# Render the four acts (video only) one after another; the frame-extraction cache is cleared between acts to save disk.
#   iconic/tools/render_all.sh [act1 act2 ...]
set -uo pipefail
WORK=${ICONIC_WORK:-/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/iconic}
mkdir -p "$WORK/build/raw"
acts=("$@")
[ ${#acts[@]} -eq 0 ] && acts=(act1 act2 act3 act4)
for a in "${acts[@]}"; do
  echo "=== $a $(date +%T)"
  (cd "$WORK/build/$a" && npx --yes hyperframes@0.8.205 render --crf 18 -o "$WORK/build/raw/$a.mp4" 2>&1 | grep -E "Render complete|rendered in|beginframe|error|Error|FAIL" )
  rm -rf /tmp/hyperframes-extract-cache-0
done
echo "=== done $(date +%T)"
