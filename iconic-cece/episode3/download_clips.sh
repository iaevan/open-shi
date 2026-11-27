#!/usr/bin/env bash
# Marla Gibbs episode: download from SEVERAL videos (see PLAN.md, section 6). Needs yt-dlp and ffmpeg.
# Output: ./marla_clips/V<n>_<name>.mp4 (720p at most). Start with the MUST block.
# The footage is not licensed to us by this script or by the research document: confirm rights before it is published.
# Pages that yt-dlp cannot read (some ET/PBS/ABC7 players): play the page and screen-record at 1080p; it is only b-roll.
set -uo pipefail
mkdir -p marla_clips; cd marla_clips
FMT='bv*[height<=720]+ba/b[height<=720]'
all()  { yt-dlp -f "$FMT" --merge-output-format mp4 -o "$1.%(ext)s" "$2" || echo "!! $1: yt-dlp could not read $2 : download it another way"; }
part() { yt-dlp -f "$FMT" --download-sections "*$3-$4" --force-keyframes-at-cuts --merge-output-format mp4 -o "$1.%(ext)s" "$2" || echo "!! $1 failed"; }

# ================= MUST: six different videos =================
# V2  PBS American Masters archive interview, 28 Jan 2015, 50:20 (whole; its transcript has no time codes)
all  V2_PBS_2015_interview   "https://www.pbs.org/wnet/americanmasters/archive/interview/marla-gibbs"
# V1  Television Academy Foundation interview (2006): FOUR short sections only
TA="https://www.youtube.com/watch?v=if6Ojpd1nBQ"
part V1a_name_0000-0130       "$TA" 0:00:00 0:01:30
part V1b_jeffersons_1520-1710 "$TA" 0:15:20 0:17:10
part V1c_theater_6225-6340    "$TA" 1:02:25 1:03:40
part V1d_aging_6650-6750      "$TA" 1:06:50 1:07:50
# V3, V4  Entertainment Tonight (2024)
all  V3_ET_Jeffersons_Lear   "https://www.etonline.com/media/videos/marla-gibbs-reflects-on-starring-on-the-jeffersons-and-her-bond-with-norman-lear-tv"
all  V4_ET_Lear_memoir       "https://www.etonline.com/media/videos/the-jeffersons-star-marla-gibbs-remembers-hero-norman-lear-and-teases-memoir-exclusive"
# V5  75th Emmys, Marla Gibbs and Quinta Brunson (direct file link printed on the Blexmedia page)
curl -L -o V5_Emmys2024.mp4 "https://blexmedia.com/wp-content/uploads/2024/01/Q_vOVuwL_70xJ-kt.mp4" || echo "!! V5 failed"
# V6  ABFF Honors 2025: Regina King presents Marla Gibbs the Hollywood Legacy Award
all  V6_ABFF2025_ReginaKing  "https://twitter.com/brooklynrwhite/status/1892572269458628779"
# (alternative for V6: the ABFF Instagram reel https://www.instagram.com/reel/DGM2_JiO16p/ )

# ================= SHOULD =================
# all  V7_WalkOfFame2021     "https://abc7.com/amp/marla-gibbs-walk-of-fame-star-unveiling/10900348/"
# all  V11_ReelUrban2018     "https://eurweb.com/2018/marla-gibbs-reminds-never-late-watch/"
# part V1e_losangeles_0925-1025 "$TA" 0:09:25 0:10:25
# V10 : the YouTube video embedded on https://www.kickmag.net/?p=58865  (content unverified)
# all  V10_227_clip          "https://www.youtube.com/watch?v=beiTw8b-CiQ"
# V9  (ABC "Live in Front of a Studio Audience: All in the Family and The Jeffersons", Florence): search YouTube for
#     "Live in Front of a Studio Audience Jeffersons Marla Gibbs Florence"  (no verified link)
