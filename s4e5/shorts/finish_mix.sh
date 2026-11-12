#!/usr/bin/env bash
# Re-mix a rendered Short's audio from its stems (voice, music, sfx) at chosen levels, then normalise to -14 LUFS.
#   shorts/finish_mix.sh <id> <slug> [sfx_volume]
# The render carries the same mix at the project's default levels; this lets the effects be set without re-rendering the picture.
set -euo pipefail
cd "$(dirname "$0")"
id=$1; slug=$2; sfx=${3:-0.55}
raw=renders/raw/short$id.mp4
tmp=renders/raw/short$id-mix.mp4
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$raw")
ffmpeg -v error -y -i "$raw" -i short$id/assets/voice.m4a -i short$id/assets/music.m4a -i short$id/assets/sfx.m4a \
  -filter_complex "[1:a]aresample=44100,apad[v];[2:a]aresample=44100,apad[m];[3:a]aresample=44100,volume=$sfx,apad[s];[v][m][s]amix=inputs=3:normalize=0:duration=first[a]" \
  -map 0:v -map "[a]" -t "$dur" -c:v copy -c:a aac -b:a 192k "$tmp"
bash ../tools/finish_audio.sh "$tmp" "renders/S4E5-short$id-$slug.mp4"
rm -f "$tmp"
