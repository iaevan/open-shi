#!/bin/bash
# Build all four stings (intro/outro x 16:9, 9:16):  ./make_all.sh <work_dir> <out_dir>      needs: python3 (numpy scipy fonttools Pillow), node+playwright, ffmpeg
set -e; WORK=$1; OUT=$2; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$WORK" "$OUT"; export NODE_PATH=${NODE_PATH:-$(npm root -g)}
for kind in intro outro; do
  python3 -I "$HERE/make_audio.py" $kind "$WORK/$kind.wav" "$HERE/music/$kind.mp3"
  for asp in 16x9 9x16; do
    python3 -I "$HERE/build_sting.py" $kind $asp "$WORK"; read W H DUR < <(python3 -I -c "import json,sys;d=json.load(open('$WORK/${kind}_$asp.json'));print(d['w'],d['h'],d['dur'])")
    node "$HERE/render.js" "$WORK/${kind}_$asp.html" $W $H $DUR 30 "$WORK/${kind}_$asp.video.mp4"
    "$HERE/mux.sh" "$WORK/${kind}_$asp.video.mp4" "$WORK/$kind.wav" $([ $kind = intro ] && echo -14 || echo -16) "$OUT/ICONIC_HerStory_${kind}_$asp.mp4"
    echo "done ${kind}_$asp"
  done
done
