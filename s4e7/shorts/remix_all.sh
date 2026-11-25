#!/usr/bin/env bash
# Swap the bed of the eight Shorts for the ElevenLabs track and re-mix (picture is not re-rendered): shorts/remix_all.sh [ids...]
set -euo pipefail
cd "$(dirname "$0")"
declare -A SLUG=([1]=an-obgyn-missed-her-own-perimenopause [2]=does-menopause-look-different-for-black-women [3]=hysterectomy-and-menopause [4]=why-midlife-weight-goes-to-your-belly [5]=30-symptoms-is-it-menopause [6]=when-your-doctor-dismisses-your-symptoms [7]=am-i-going-crazy-or-is-it-menopause [8]=menopause-the-best-time-of-your-life)
ids=("$@"); [ ${#ids[@]} -eq 0 ] && ids=(1 2 3 4 5 6 7 8)
python3 -I tools/music_swap.py "${ids[@]}"
mkdir -p renders/old-music
for id in "${ids[@]}"; do
  f=renders/S4E7-short$id-${SLUG[$id]}.mp4
  [ -f "$f" ] && [ ! -f renders/old-music/$(basename "$f") ] && cp "$f" renders/old-music/
  bash finish_mix.sh "$id" "${SLUG[$id]}" 0.55
done
echo "remixed: ${ids[*]}"
