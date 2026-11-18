#!/usr/bin/env bash
# Swap the bed of the six Shorts for the ElevenLabs track and re-mix (picture is not re-rendered): shorts/remix_all.sh [ids...]
set -euo pipefail
cd "$(dirname "$0")"
declare -A SLUG=([1]=one-more-year-two-strokes [2]=who-is-that-my-own-voice [3]=why-prepared-women-still-freeze [4]=are-you-enforcing-your-boundaries [5]=stop-over-explaining-yourself [6]=stop-putting-it-on-pause)
ids=("$@"); [ ${#ids[@]} -eq 0 ] && ids=(1 2 3 4 5 6)
python3 -I tools/music_swap.py "${ids[@]}"
mkdir -p renders/old-music
for id in "${ids[@]}"; do
  f=renders/S4E6-short$id-${SLUG[$id]}.mp4
  [ -f "$f" ] && [ ! -f renders/old-music/$(basename "$f") ] && cp "$f" renders/old-music/
  bash finish_mix.sh "$id" "${SLUG[$id]}" 0.55
done
echo "remixed: ${ids[*]}"
