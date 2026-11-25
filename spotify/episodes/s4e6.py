"""S4E6 · The Art of Owning Your Brilliance with Felicia Davis: edit plan for the Spotify cut.

The source is a single MP4 (downloaded from Drive into spotify/.cache/s4e6_source.mp4, git-ignored). This stream had
several connection drops on the guest's side, so most of the cuts are the freezes and the "we lost you / she's
reconnecting" talk around them. Each cut point was test-joined and transcribed before being chosen (the ASR word times
drift), so every join below reads cleanly in a transcript of the joined audio.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E6",
    "chunks": [os.path.join(ROOT, "spotify", ".cache", "s4e6_source.mp4")],

    # "Go live. Yes. We're live. Okay. It's always a hold-your-breath situation... we're all good to go." is the
    # stream start; the show starts at "Welcome back to Hope Chat Live". "Go" runs straight into "Welcome" with no
    # pause, so the cut is placed (18.82 s) by transcribing test joins until no stray "go" was left.
    "start": 18.82,
    "start_fade": 0.008,
    # the last word ("hope.") ends at 1928.1 s; 0.5 s of room, then fade
    "end": 1928.65,
    "end_fade": 0.08,

    "cuts": [
        dict(a=269.83, b=297.18, xf=0.012, pad=0.20,
             note='Guest froze mid-story: drops "And that, um, uh-oh... Did I go out? Just a little bit... Froze, '
                  'okay, yeah. So I ended up having two stress and two strokes." so it reads "...two stress-induced '
                  'strokes. And you know, what was actually kind of sad..."'),
        dict(a=892.19, b=934.53, xf=0.012, pad=0.15,
             note='Connection drop: drops "I think we lost you again, Felicia... she is reconnecting... what was the '
                  'last thing you heard?... Okay, the nervous system regulation" so "...at the heart of it. Yeah, '
                  'so the nervous system regulation piece..."'),
        dict(a=1051.43, b=1108.68, xf=0.012, pad=0.20,
             note='Second drop: drops the host filling ("she\'s having some tech issues... there she is, she\'s '
                  'back") and the guest\'s restated answer after reconnecting, so "...can you really be a powerful '
                  'leader. And so that\'s what the voice sovereignty framework is about: regulate, communicate, lead."'),
        dict(a=1472.34, b=1501.09, xf=0.012, pad=0.20,
             note='Third drop: drops "You just gotta love technology... we\'re coming to a close... I\'m gonna give '
                  'a little bit of time for Felicia to come back... There she is."'),
        dict(a=1572.13, b=1580.01, xf=0.012, pad=0.20,
             note='Drops "The tech gremlins that are coming. Yes, child. Yes, the tech gremlins are something else."'),
        dict(a=1728.65, b=1731.95, xf=0.012, pad=0.15,
             note='On-screen aside: drops "We have your website here up on the screen."'),
        dict(a=1795.90, b=1806.40, xf=0.012, pad=0.20,
             note='Drops "You are welcome. It certainly has. Hang on, and I\'ll be backstage with you in just a '
                  'second. Awesome."'),
        dict(a=1908.30, b=1917.57, xf=0.012, pad=0.15,
             note='Sponsor read: drops "You can find the book using the link in the chat or the bio, link in bio at '
                  'Hope Magazine."'),
    ],

    # Pause tightening, same rule as the other episodes.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020),

    "filename": "HOPE-Chat-Live_S4E6_The-Art-of-Owning-Your-Brilliance_Felicia-Davis.mp3",
    "cover": "S4E6_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "Episode 22: The Art of Owning Your Brilliance with Felicia Davis | S04E06",
        "artist": "Cheryl Pullins",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "6",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 6. Cheryl Pullins talks with Felicia Davis about voice, leadership and confidence. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bCheryl (?:Collins|Pullens|Tullins)\b", "Cheryl Pullins"),
        (r"\b(?:Alicia|Belica)\b", "Felicia"),
        (r"\bthe metal as a leader\b", "the mettle as a leader"),
        (r"\bgaining the metal\b", "gaining the mettle"),
        (r"\bbuild your metal\b", "build your mettle"),
        (r"\bCharles Swab\b", "Charles Schwab"),
    ],
}
