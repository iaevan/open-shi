#!/usr/bin/env bash
# Swap the bed of the eight S4E8 Shorts for the ElevenLabs track and re-mix (picture is not re-rendered): shorts/remix_all.sh [ids...]
set -euo pipefail
cd "$(dirname "$0")"
declare -A SLUG=([1]=whats-your-name-then-act-like-one [2]=i-flopped-taking-command-of-500-people [3]=perfectionism-the-silent-killer-of-leadership [4]=when-someone-demeans-you-stop-running [5]=giving-from-a-place-of-lack [6]=who-is-your-doris-woods [7]=the-unicorn-and-the-crickets [8]=never-give-anyone-the-key-to-your-destiny)
ids=("$@"); [ ${#ids[@]} -eq 0 ] && ids=(1 2 3 4 5 6 7 8)
python3 -I tools/music_swap.py "${ids[@]}"
mkdir -p renders/old-music
for id in "${ids[@]}"; do
  f=renders/S4E8-short$id-${SLUG[$id]}.mp4
  [ -f "$f" ] && [ ! -f renders/old-music/$(basename "$f") ] && cp "$f" renders/old-music/
  bash finish_mix.sh "$id" "${SLUG[$id]}" 0.55
done
echo "remixed: ${ids[*]}"
