#!/bin/bash
# mux.sh <video.mp4> <audio.wav> <target LUFS> <out.mp4>  - set the integrated loudness exactly (gain + -1 dBFS limiter), AAC 192k, video copied
set -e; V=$1; A=$2; T=$3; O=$4
I=$(ffmpeg -v info -nostats -i "$A" -af ebur128 -f null - 2>&1 | awk '/^ +I:/{v=$2} END{print v}')
G=$(awk -v t="$T" -v i="$I" 'BEGIN{printf "%.2f", t - i}')
ffmpeg -v error -y -i "$V" -i "$A" -filter_complex "[1:a]volume=${G}dB,alimiter=limit=0.89:level=disabled[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$O"
echo "$(basename "$O"): was $I LUFS, gain $G dB"
