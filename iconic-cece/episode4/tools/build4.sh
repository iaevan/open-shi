#!/usr/bin/env bash
# Episode Four, end to end (assets under $ICONIC_WORK/ep4; sources downloaded from the Drive folder by tools/dl.py-style gdown calls, see README.md):
#   plan4.py -> timeline.json      cut4.py -> clips, scene assets, real-audio analysis      node render.mjs videos -> Remotion scenes
#   mix4.py -> mix.wav             render4.py x4 -> picture parts                           join + mux -> renders/ICONIC-Her-Story-E04-B-Smith.mp4
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; EP="${ICONIC_WORK:-/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad}/ep4"; OUT="$HERE/../../renders/ICONIC-Her-Story-E04-B-Smith.mp4"
cd "$HERE"; python3 plan4.py; python3 cut4.py
(cd ../mograph && node render.mjs videos "$EP/mog_jobs.json" 4)
python3 mix4.py
mkdir -p "$EP/parts"
for i in 0 1 2 3; do python3 render4.py --seg $i/4 --out "$EP/parts/part$i.mp4" & done; wait
printf "file '%s'\n" "$EP"/parts/part{0,1,2,3}.mp4 > "$EP/parts/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$EP/parts/list.txt" -i "$EP/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t "$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['total'])")" "$OUT"
echo "wrote $OUT"
