#!/usr/bin/env bash
# Download ONLY the sections of the research videos that the Marla Gibbs episode needs (see PLAN.md, section 6).
# Needs yt-dlp and ffmpeg.  Output: ./marla_clips/<priority>_<doc item>_<start>.mp4 (720p max).
# The research document is a list of leads, not licensed clips; confirm rights before the footage is published.
# Order = priority: run only P1-P6 (the MUST list) first.
set -euo pipefail
mkdir -p marla_clips; cd marla_clips
TA="https://www.youtube.com/watch?v=if6Ojpd1nBQ"        # Television Academy interview (doc items 1-26)
ET="https://www.youtube.com/watch?v=ZPkJ-zNwyWY"        # Entertainment Tonight, recent home interview (doc item 27)
get() { # name url start end
  yt-dlp -f "bv*[height<=720]+ba/b[height<=720]" --download-sections "*$3-$4" --force-keyframes-at-cuts --merge-output-format mp4 -o "$1.%(ext)s" "$2"
}
# ---- MUST (P1-P6) ----
get P1_name_0000-0130            "$TA" 0:00:00 0:01:30
get P2_jeffersons_1520-1710      "$TA" 0:15:20 0:17:10
get P3_unitedairlines_1940-2055  "$TA" 0:19:40 0:20:55
get P4_producing227_4205-4325    "$TA" 0:42:05 0:43:25
get P5_jazzclub_6040-6155        "$TA" 1:00:40 1:01:55
get P6_theater_6225-6340         "$TA" 1:02:25 1:03:40
# ---- SHOULD (P7-P10): uncomment to download ----
# get P7_chicago_0215-0330       "$TA" 0:02:15 0:03:30
# get P8_losangeles_0925-1025    "$TA" 0:09:25 0:10:25
# get P9_aging_6650-6750         "$TA" 1:06:50 1:07:50
# get P10_ET_0000-0300           "$ET" 0:00:00 0:03:00
# ---- NICE ----
# get N1_hemsley_2610-2700       "$TA" 0:26:10 0:27:00
# get N2_sanford_2810-2900       "$TA" 0:28:10 0:29:00
# get N3_kingharry_4415-4515     "$TA" 0:44:15 0:45:15
# get N4_socialissues_5415-5515  "$TA" 0:54:15 0:55:15
# get N5_childhood_0350-0450     "$TA" 0:03:50 0:04:50
