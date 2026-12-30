#!/usr/bin/env bash
# Episode Five, end to end (sources under $ICONIC_WORK/ep5, downloaded from the two Drive folders; see ../README.md):
#   plan5.py -> timeline.json      prep5.py -> footage windows (clips/)      mix5.py -> mix.wav
#   render5.py x4 -> picture parts (the light table, the double exposures, the brand cards, credits, stings)      join + mux -> ICONIC-Her-Story-E05-Tina-Knowles.mp4
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; EP="${ICONIC_WORK:-/tmp/claude-0/s/758651711873/scratchpad}/ep5"; OUT="${1:-$EP/out/ICONIC-Her-Story-E05-Tina-Knowles.mp4}"
cd "$HERE"; python3 plan5.py > "$EP/plan.log"; tail -3 "$EP/plan.log"; python3 prep5.py
python3 mix5.py
mkdir -p "$EP/parts" "$(dirname "$OUT")"
for i in 0 1 2 3; do OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 render5.py --seg $i/4 --out "$EP/parts/part$i.mp4" > "$EP/parts/part$i.log" 2>&1 & done; wait
printf "file '%s'\n" "$EP"/parts/part{0,1,2,3}.mp4 > "$EP/parts/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$EP/parts/list.txt" -i "$EP/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart \
  -t "$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['total'])")" "$OUT"
echo "wrote $OUT"
