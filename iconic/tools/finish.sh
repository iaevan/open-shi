#!/usr/bin/env bash
# Join the four rendered acts, lay the master mix under them (about -15 LUFS integrated, -1.5 dBTP) and encode the deliverable.
#   iconic/tools/finish.sh [crf]      (default crf 21, capped at 4.2 Mbps so the file stays around 450 MB)
set -euo pipefail
WORK=${ICONIC_WORK:-/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/iconic}
CRF=${1:-21}
OUT="$WORK/out/ICONIC-HerStory-CeCe-Winans.mp4"
cd "$WORK/build/raw"
for a in act1 act2 act3 act4; do echo "file '$PWD/$a.mp4'"; done > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy video_joined.mp4
M="$WORK/out/master.wav"
# loudness: the mix peaks too high for a linear gain to reach -14 LUFS, so loudnorm runs in its dynamic mode (lands at about -15 LUFS, -1.5 dBTP)
LN="loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100"
ffmpeg -v error -y -i video_joined.mp4 -i "$M" -map 0:v -map 1:a -af "$LN" \
  -c:v libx264 -preset medium -crf "$CRF" -maxrate 4200k -bufsize 9000k -pix_fmt yuv420p -profile:v high -r 30 -g 60 \
  -c:a aac -b:a 256k -movflags +faststart -shortest "$OUT"
ls -la "$OUT"
ffprobe -v error -show_entries format=duration,size,bit_rate -of default=nw=1 "$OUT"
