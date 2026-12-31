#!/usr/bin/env bash
# Episode Seven, third cut, end to end.   ICONIC_WORK=<work> ./build.sh [out.mp4]
# Expects under $ICONIC_WORK:
#   ep7/drive (the Drive folder "Episode 07 - Ms. Pat"), ep7/dbx_headshots/x, ep7/dbx_clips/x (the two Dropbox folders in its source guide), ep7/s5art/f (Season 5 key art),
#   ep7/newvoice/cheryl_full.mp3 and cheryl_voice.mp3 (the two recordings), ext/lemo-opuscar (commit 439b98a, npm installed), ext/sfx-kit, fonts/ (the TTFs js/util.js names),
#   models/modnet.onnx and models/yunet.onnx, and for the narration step the Parakeet model named in ../tools/build7.sh.
# Steps whose output is already there are skipped where they are slow; the picture parts are redone whenever the edit or a scene script has changed.
set -euo pipefail
: "${ICONIC_WORK:?set ICONIC_WORK}"
HERE="$(cd "$(dirname "$0")" && pwd)"; EP="$ICONIC_WORK/ep7"; MEDIA="$EP/film_media"; LIB="$ICONIC_WORK/ext/lemo-opuscar"
OUT="${1:-$EP/out/ICONIC-Her-Story-E07-Ms-Pat.mp4}"; JOBS="${JOBS:-4}"
cd "$HERE"
mkdir -p "$MEDIA" "$EP/bodies" "$EP/cards" "$EP/mix" "$(dirname "$OUT")"
ln -sfn "$MEDIA" media; ln -sfn "$ICONIC_WORK/fonts" fonts

[ -d "$EP/photos" ] || python3 -I ../tools/prep_photos7.py "$EP/dbx_headshots/x" "$EP/drive/Photos — Collection" "$EP/s5art/f" "$EP/photos"
if [ ! -f "$EP/narr/beats.json" ]; then
  PARAKEET_DIR="$ICONIC_WORK/work/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8" python3 -I ../tools/voice7.py \
    "$EP/newvoice/cheryl_full.mp3" "$EP/newvoice/cheryl_voice.mp3" "$EP/drive/Ms. Pat — Narration Script — 15-Minute Episode Draft.txt" "$EP/narr"
fi
[ -f "$EP/sting/ICONIC_HerStory_outro_16x9.mp4" ] || ../../sting/make_all.sh "$EP/stingwork" "$EP/sting"

[ -f "$MEDIA/p/meta.json" ] || python3 -I prep.py "$EP/photos" "$ICONIC_WORK/models" "$MEDIA/p"
python3 -I glass_prep.py "$MEDIA"
python3 -I silk_prep.py "$MEDIA"
python3 -I envelopes.py "$EP/narr" "$MEDIA/env.json"
python3 plan.py "$EP/narr" "$MEDIA/timeline.json"
python3 media_prep.py "$MEDIA"

# picture: chapter bodies (resumable), then stings, cards, title slot and credits
stamp="$(cat "$MEDIA/timeline.json" js/*.js engines/*.js engines/woodcut/*.js | md5sum | cut -d' ' -f1)"
if [ "$(cat "$EP/bodies/.stamp" 2>/dev/null || true)" != "$stamp" ]; then rm -f "${EP:?}"/bodies/b*.mp4; echo "$stamp" > "$EP/bodies/.stamp"; fi
node render.mjs "$LIB" "$HERE" bodies "$EP/bodies" "$JOBS"
python3 cards.py "$MEDIA" "$EP/cards"

python3 mix.py "$MEDIA/timeline.json" "$EP/narr" "$EP/mix"
python3 publish.py "$MEDIA/timeline.json" "$EP/narr"
python3 assemble.py "$MEDIA/timeline.json" "$EP/bodies" "$EP/cards" "$EP/mix/mix.wav" "$OUT"
