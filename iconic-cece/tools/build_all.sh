#!/bin/bash
# ICONIC: HER STORY · Episode One · CeCe Winans: full rebuild from the supplied assets.
#
# Prerequisites (see ../README.md): the Drive assets under $ICONIC_WORK/assets, the Higgsfield narration in
# $ICONIC_WORK/narr/beats (tools/fetch_narration.py), the score cues in $ICONIC_WORK/music, ffmpeg, python3 with
# numpy opencv-python-headless pillow scipy sherpa-onnx, and the brand fonts in $ICONIC_WORK/fonts.
set -euo pipefail
cd "$(dirname "$0")"
WORK="${ICONIC_WORK:-/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad}"
export ICONIC_WORK="$WORK"
OUT="$(cd .. && pwd)/renders"; mkdir -p "$OUT" "$WORK/parts"
NAME="ICONIC-Her-Story-E01-CeCe-Winans"

python3 plan.py                  # timeline.json + script/storyboard.md (cuts snapped to spoken words)
python3 windows.py               # clean (cut-free) window of every footage scene
python3 prep_clips.py            # cut / fit every footage shot to a 1080p30 clip
python3 mix.py                   # audio: dialogue + soundbites + score + sound design -> mix.wav (-14 LUFS)
python3 make_srt.py "$OUT/$NAME"  # subtitles (.srt / .vtt)

# video: four parallel parts, then stream-copy join
FRAMES=$(python3 -c "import json,os;print(int(json.load(open('$WORK/timeline.json'))['duration']*30))")
Q=$(( (FRAMES + 3) / 4 ))
for k in 0 1 2 3; do
  a=$(( k * Q )); b=$(( (k + 1) * Q )); [ $b -gt $FRAMES ] && b=$FRAMES
  python3 render.py --frames $a $b --out "$WORK/parts/part$k.mp4" > "$WORK/parts/part$k.log" 2>&1 &
done
wait
printf "file '%s'\n" "$WORK"/parts/part{0,1,2,3}.mp4 > "$WORK/parts/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$WORK/parts/list.txt" -c copy "$WORK/video_only.mp4"
ffmpeg -v error -y -i "$WORK/video_only.mp4" -i "$WORK/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
       -movflags +faststart -shortest "$OUT/$NAME.mp4"
echo "done -> $OUT/$NAME.mp4"
