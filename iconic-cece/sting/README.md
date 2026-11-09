# ICONIC: HER STORY - intro and outro

Animated stings in the series look (plum background, gold/cream type, HOPE magenta + the HOPE logo), styled after the
reference title sting that was shared with us: letter-by-letter title reveal, concentric line-art rings, two-tone corner
brackets, a light glint across the title, a soft fade out. Built entirely in code - no stock footage, no sampled music.

| File | Length | Use |
|---|---|---|
| `ICONIC_HerStory_intro_16x9.mp4` | 8.4 s | Start of every YouTube episode (1920x1080, 30 fps) |
| `ICONIC_HerStory_outro_16x9.mp4` | 15 s | End screen. Leaves a "WATCH NEXT" 16:9 slot and a "SUBSCRIBE" circle for YouTube end-screen elements |
| `ICONIC_HerStory_intro_9x16.mp4`, `..._outro_9x16.mp4` | 8.4 s / 15 s | Shorts / Reels / WhatsApp (1080x1920) |

Music is real instrumental music generated with ElevenLabs Music v2.5 (through Higgsfield) - see `music/README.md` for the prompts, job ids and the alternates.
`make_audio.py` conforms it to the picture (the intro's build is time-stretched so the orchestral hit lands exactly on the title at 3.3 s; the outro starts on the first chord), and adds only a faint unpitched riser, a sub hit and a glint whoosh.
Loudness is set exactly: -14 LUFS (intro) / -16 LUFS (outro), -1 dBFS limiter (`mux.sh`). Without a music file `make_audio.py` falls back to its built-in synth.

## Rebuild / change the wording

`./make_all.sh <work_dir> <out_dir>` (needs Python with numpy, scipy, fontTools, Pillow; Node + Playwright; ffmpeg; the Playfair / Montserrat
TTFs via `ICONIC_FONTS`). The text, timings and layout live in `sting_template.html` (one `setT(t)` function drives every frame);
logo glyphs come from `../brand/svgtext.py`, the HOPE logo from `../brand/hope_wordmark.json`.
