"""S4E2 · The Art of Celebration with Bianca B. King: edit plan for the Spotify cut.

All times are seconds on the continuous episode timeline (the five chunks in "video_chunks/" joined). This recording
is already trimmed to the start of the show, so there is no dead air to drop; the cuts are the two stream-only asides
(the microphone check at the top, "I'll put it on here for you" at the end). Cut points are placed from the audio
energy (inside a gated pause or between two words), because the ASR word times drift.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E2",
    "chunks": [os.path.join(ROOT, "video_chunks", f"chunk{i}.mp4") for i in range(5)],

    # 2 s of quiet noise, then "Hello, hello": start 0.2 s ahead of the first word
    "start": 1.85,
    "start_fade": 0.012,
    # the last word ("time.") ends at 2231.4 s; 0.5 s of room, then fade
    "end": 2231.88,
    "end_fade": 0.08,

    "cuts": [
        dict(a=14.49, b=29.45, xf=0.012, pad=0.20,
             note='Mic-check aside: drops "and I want to double check and make sure my microphone is on because '
                  'last week... It all looks good. So" so it reads "I\'m Cheryl Pullins. Welcome to episode two '
                  'of season four."'),
        dict(a=2206.60, b=2211.40, xf=0.020,
             note='Drops the on-screen aside "at myhope.com, and I\'ll put it on here for you" so the sign-off '
                  'reads "...visit Hope Magazine at myhope.com for more inspiring stories..."'),
    ],

    # Pause tightening, same rule as S4E1: pauses of at least `min_len` are shortened to `base` + `slope` x (the extra
    # length over min_len), never more than `max`.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020),

    "filename": "HOPE-Chat-Live_S4E2_The-Art-of-Celebration_Bianca-B-King.mp3",
    "cover": "S4E2_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "The Art of Celebration with Bianca B. King",
        "artist": "Cheryl Pullins",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "2",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 2. Cheryl Pullins talks with Bianca B. King about celebrating milestones and joy. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bCheryl Poland\b", "Cheryl Pullins"),
        (r"\bhearty hard biscuits\b", "hardy hibiscus"),
        (r"\bhearty hibiscus\b", "hardy hibiscus"),
        (r"\btuning your home or own horn\b", "tooting your own horn"),
    ],
}
