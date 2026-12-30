#!/usr/bin/env bash
# Episode Seven, end to end (sources under $ICONIC_WORK/ep7: the Drive folder "Episode 07 - Ms. Pat", the two Dropbox folders named in its source guide, the series stings;
# toolkits under $ICONIC_WORK/ext; see ../README.md).  Run from anywhere; ICONIC_WORK must be set.
#   prep_photos7.py -> ep7/photos      glass_bake7.py -> ep7/cache/glass      lexfix7.py + tts7.py -> ep7/narr (stand-in narration, beats 0-56)
#   voice7.py -> cuts the supplied recording of the opening (ep7/newvoice/cheryl_voice.mp3, the supplied "Opening Voiceover" recording) into narr/b00..b07.wav + narr/title.wav (Cheryl's voice), over the stand-in
#   asr7.py -> word timings            plan7.py -> timeline.json     mix7.py -> mix.wav     render7.py x12 (four at a time) -> picture parts     join + mux -> ICONIC-Her-Story-E07-Ms-Pat.mp4
# The narration step is skipped when ep7/narr/beats.json exists: replace more bNN.wav files with recorded takes (same names), then run asr7.py and this script again.
set -euo pipefail
: "${ICONIC_WORK:?set ICONIC_WORK}"
HERE="$(cd "$(dirname "$0")" && pwd)"; EP="$ICONIC_WORK/ep7"; NARR="$EP/drive/Ms. Pat — Narration Script — 15-Minute Episode Draft.txt"; OUT="${1:-$EP/out/ICONIC-Her-Story-E07-Ms-Pat.mp4}"; PARTS=12
cd "$HERE"
[ -d "$EP/photos" ] || python3 -I prep_photos7.py "$EP/dbx_headshots/x" "$EP/drive/Photos — Collection" "$EP/s5art/f" "$EP/photos"
[ -f "$EP/cache/glass/meta.json" ] || python3 -I glass_bake7.py "$EP/cache/glass"
if [ ! -f "$EP/narr/beats.json" ]; then
  python3 -I lexfix7.py "$NARR" "$ICONIC_WORK/tts_model/kokoro-multi-lang-v1_0/lexicon-us-en.txt" "$EP/narr_lexicon_extra.txt"
  KOKORO_EXTRA_LEXICON="$EP/narr_lexicon_extra.txt" python3 -I tts7.py "$NARR" "$ICONIC_WORK/tts_model/kokoro-multi-lang-v1_0" "$EP/narr" 3 0.84
  [ -f "$EP/newvoice/cheryl_voice.mp3" ] && python3 -I voice7.py "$EP/newvoice/cheryl_voice.mp3" "$EP/narr"
  PARAKEET_DIR="$ICONIC_WORK/work/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8" python3 -I asr7.py "$EP/narr"
fi
python3 -I plan7.py | tail -n 3
python3 -I mix7.py | tail -n 12
mkdir -p "$EP/render" "$(dirname "$OUT")"
export OMP_NUM_THREADS=1
seq 0 $((PARTS - 1)) | xargs -P4 -I{} sh -c "python3 -I '$HERE/render7.py' --seg {}/$PARTS --out '$EP/render/part\$(printf %02d {}).mp4' > '$EP/render/log{}.txt' 2>&1"
for i in $(seq 0 $((PARTS - 1))); do printf "file '%s'\n" "$EP/render/part$(printf %02d "$i").mp4"; done > "$EP/render/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$EP/render/list.txt" -i "$EP/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart \
  -t "$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['total'])")" "$OUT"
echo "wrote $OUT"
