#!/usr/bin/env bash
# Loudness-normalise a rendered short for social (-14 LUFS integrated, -1.5 dBTP), video stream copied.
#   tools/finish_audio.sh renders/raw/x.mp4 renders/x.mp4
set -euo pipefail
in=$1
out=$2
stats=$(ffmpeg -hide_banner -i "$in" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 |
  python3 -c 'import sys, json; t = sys.stdin.read(); print(json.dumps(json.loads(t[t.rindex("{"):])))')
get() { python3 -c "import json, sys; print(json.loads(sys.argv[1])[sys.argv[2]])" "$stats" "$1"; }
ffmpeg -v error -y -i "$in" -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,aresample=44100" \
  -c:a aac -b:a 192k -movflags +faststart "$out"
