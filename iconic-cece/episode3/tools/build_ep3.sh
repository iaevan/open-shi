#!/bin/bash
# ICONIC: HER STORY - Episode Three (Marla Gibbs): rebuild from the Drive assets (see ../PLAN.md).
#   assets under $ICONIC_WORK/ep3 : audio/intro.mp3 + audio/full_trim.mp3, asr_{intro,full}.json, ph/ (stills + L_fr frames), clips/ + lib_manifest.json (tools/clips3.py), sting_drive/ (intro + outro mp4)
set -euo pipefail
cd "$(dirname "$0")"
WORK="${ICONIC_WORK:-/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad}"; export ICONIC_WORK="$WORK"; EP="$WORK/ep3"; mkdir -p "$EP/parts"
OUT="$(cd ../.. && pwd)/renders"; mkdir -p "$OUT"; NAME="ICONIC-Her-Story-E03-Marla-Gibbs"
if [ -z "${ONLY_FINISH:-}" ]; then
python3 plan3.py
[ -n "${SKIP_MIX:-}" ] || { python3 mix3.py A; python3 mix3.py B; }
CRF="${CRF:-20}"     # CRF=12 for a high-quality master (about 3x the size)
render() { part=$1; a=$2; b=$3; out=$4; python3 render2.py --part "$part" --frames "$a" "$b" --crf "$CRF" --out "$out" > "${out%.mp4}.log" 2>&1; }
FA=$(python3 -c "import json;print(int(json.load(open('$EP/timeline_A.json'))['duration']*30))"); FB=$(python3 -c "import json;print(int(json.load(open('$EP/timeline_B.json'))['duration']*30))")
Q=$(( (FB + 3) / 4 ))
for k in 0 1 2 3; do a=$(( k * Q )); b=$(( (k + 1) * Q )); [ $b -gt $FB ] && b=$FB; render B $a $b "$EP/parts/B$k.mp4" & done
wait
render A 0 $FA "$EP/parts/A.mp4"
fi    # ONLY_FINISH=1: the parts are already rendered (and spliced); only mux and join
printf "file '%s'\n" "$EP"/parts/B{0,1,2,3}.mp4 > "$EP/parts/listB.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$EP/parts/listB.txt" -c copy "$EP/video_B.mp4"
[ -n "${KEEP_PARTS:-}" ] || rm -f "$EP"/parts/B{0,1,2,3}.mp4      # disk: the joined copy replaces the four parts
ENC="-c:v libx264 -preset fast -crf ${CRF:-20} -maxrate 40M -bufsize 80M -pix_fmt yuv420p -g 60 -r 30"
ffmpeg -v error -y -i "$EP/parts/A.mp4" -i "$EP/mix_A.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest "$EP/partA.mp4"
ffmpeg -v error -y -i "$EP/video_B.mp4" -i "$EP/mix_B.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest "$EP/partB.mp4"
rm -f "$EP/video_B.mp4"
# the series stings, exactly as delivered in the Drive 'Intro and Outro' folder, re-encoded to match the parts so the four can be joined without re-encoding the episode
for s in intro outro; do ffmpeg -v error -y -i "$EP/sting_drive/ICONIC_HerStory_${s}_16x9.mp4" $ENC -c:a aac -b:a 256k -ar 48000 -ac 2 "$EP/sting_$s.mp4"; done
# ICONIC_ORDER=intro_first (default): intro sting, cold open, chapters+credits, outro sting.  ICONIC_ORDER=cold_open_first: cold open, intro sting, chapters, outro
if [ "${ICONIC_ORDER:-intro_first}" = "cold_open_first" ]; then L=("$EP/partA.mp4" "$EP/sting_intro.mp4" "$EP/partB.mp4" "$EP/sting_outro.mp4"); else L=("$EP/sting_intro.mp4" "$EP/partA.mp4" "$EP/partB.mp4" "$EP/sting_outro.mp4"); fi
printf "file '%s'\n" "${L[@]}" > "$EP/parts/final.txt"
# video is copied, the audio is decoded and encoded ONCE across the four pieces (no AAC joins), with a -1 dBFS sample ceiling
ffmpeg -v error -y -f concat -safe 0 -i "$EP/parts/final.txt" -c:v copy -af "alimiter=limit=0.89:attack=3:release=60:level=disabled" -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$OUT/$NAME.mp4"
echo "done -> $OUT/$NAME.mp4"
