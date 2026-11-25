"""S4E7 · The Art of Simplicity with Dr. Kudzai Dombo: edit plan for the Spotify cut.

The source is a single MP4 (downloaded from Drive into spotify/.cache/s4e7_source.mp4, git-ignored). This was a clean
stream with no connection drops, so the cuts are few: the stream-only "share this live with your besties" promo, one
stumbling aside from the host, two on-screen references (the guest's Instagram and website, the sponsor's book link).
Each cut point was test-joined and transcribed before being chosen (the ASR word times drift), so every join below
reads cleanly in a transcript of the joined audio.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E7",
    "chunks": [os.path.join(ROOT, "spotify", ".cache", "s4e7_source.mp4")],

    # The show opens straight on "Hello, hello, hello. Hello, welcome to Hope Chat Live."; the first 1.9 s of the
    # recording is digital silence.
    "start": 1.86,
    "start_fade": 0.008,
    # the last word ("time.") ends at about 3729.7 s; 0.5 s of room, then fade
    "end": 3730.25,
    "end_fade": 0.08,

    "cuts": [
        dict(a=67.03, b=81.89, xf=0.012, pad=0.20,
             note='Stream-only promo: drops "I\'m going to bring her to the stage. While I\'m doing that, I need you '
                  'to share this live with your besties and let them know. You can watch now. Live or in the replay, '
                  'but make sure they watch it. This is going to be a great conversation." so "...get comfortable, '
                  'and let\'s get into it. Hello, hello, hello. Hello, Andrea..."'),
        dict(a=101.33, b=118.41, xf=0.012, pad=0.20,
             note='Host stumble: drops "I\'ve got notes today because this is a topic that I feel is like so not just '
                  'important, but it\'s not one of those, you know. I don\'t know how to explain what I\'m thinking '
                  'in my head. I just don\'t want to get it wrong." so "...but I do have notes. You know, I want to '
                  'make sure that the questions that I have..."'),
        dict(a=3238.51, b=3246.55, xf=0.012, pad=0.15,
             note='On-screen aside: drops "I have your Instagram here. Okay. And we also have your website. Here." so '
                  '"...I wanted to find out how do you want people to connect with you?"'),
        dict(a=3705.03, b=3722.53, xf=0.012, pad=0.20,
             note='Sponsor read: drops "So you can find that book on Amazon, but we do have a link. For you here. So go '
                  'ahead, get your pen, get your pencil, write it down, and you can grab this book, Contend." (the '
                  'link was on screen) so "...live boldly. And thank you again for joining Hope Chat Live."'),
    ],

    # Pause tightening, same rule as the other episodes.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020,
                   tick_db=-40.0),   # a little more sensitive than the default -32: a soft lip smack was left at a join

    "filename": "HOPE-Chat-Live_S4E7_The-Art-of-Simplicity_Dr-Kudzai-Dombo.mp3",
    "cover": "S4E7_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "Episode 23: The Art of Simplicity with Dr. Kudzai Dombo | S04E07",
        "artist": "Andrea Harrison",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "7",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 7. Andrea Harrison talks with Dr. Kudzai Dombo about midlife wellness, menopause and making self-care simpler. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bDr\.? ?(?:Kudze|Kutze|Kudzi|Kutzi)\b", "Dr. Kudzai"),
        (r"\b(?:Kudze|Kutze|Kudzi|Kutzi)\b", "Kudzai"),
        (r"\bSwan [Ss]tudy\b", "SWAN study"),
        (r"\bGail King\b", "Gayle King"),
        (r"\bGPL\b", "GLP"),
        (r"\bGLP ?1s?\b", "GLP-1"),
        (r"\byou use a humidify\b", "you use a humidifier"),
        (r"\bit's Andre,", "it's Andrea,"),
        (r"\bentry into the monopoly\.", "entry into menopause."),
        (r"\bIntimenopause than\b", "Into menopause than"),
    ],
}
