"""S4E1 · The Art of Healing: edit plan for the Spotify cut.

All times are seconds on the continuous episode timeline (the six chunks in "S4E1-main vid/chunks/" joined,
the same timeline as "S4E1-main vid/transcripts/").

The ASR word times in the transcripts drift by up to ~0.3 s, so every cut point below was placed from the
audio energy instead: inside a gated pause (the mics are noise-gated, pauses sit at -60..-90 dBFS) or, where
the speech runs on with no pause, in the closure dip between two words.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E1",
    "chunks": [os.path.join(ROOT, "S4E1-main vid", "chunks", f"chunk{i}.mp4") for i in range(6)],

    # Where the episode really begins/ends. Before 190.4 s: ~150 s of digital silence (stream not started),
    # then the host talking with her mic muted and the "Okay, here we go" retake cue.
    "start": 190.42,
    "start_fade": 0.012,
    # last word ("hope.") ends at 3331.2 s; 0.5 s of room, then fade
    "end": 3331.75,
    "end_fade": 0.08,

    # Retakes / stream-only asides. Keep source up to `a`, resume at `b`; `pad` inserts that many seconds of
    # silence at the join (used where one side of the join has no natural pause); `xf` is the crossfade.
    "cuts": [
        dict(a=198.36, b=207.08, xf=0.020,
             note='Intro retake: drops the repeated "where we celebrate stories" and '
                  '"Hold on, one second, I\'m giving a little bit of feedback."'),
        dict(a=303.545, b=306.684, xf=0.012, pad=0.30,
             note='Drops "All right, let\'s try this again. Welcome," so the guest welcome reads '
                  '"...self-trust. welcome, Dr. Linjo."'),
        dict(a=3203.93, b=3220.32, xf=0.020,
             note='Stream hiccup: drops "Oops, I hit the button before she was able to finish... '
                  'I\'m gonna bring her back... But before I do that,"'),
        dict(a=3253.50, b=3263.82, xf=0.020,
             note='Drops "So, before I totally close this, I do want to bring Dr. Linjo. Oh, she popped off. '
                  "That's totally okay. So I'll just keep it going with our closing.\""),
        dict(a=3277.94, b=3288.50, xf=0.010, pad=0.20,
             note='Drops the on-screen aside "So I\'m going to, I thought I. Gonna put our website. Yep, '
                  'I\'m gonna put our website up here as we close out."'),
    ],

    # Pause tightening. A pause is a run of frames below `thr` dBFS (50 ms-averaged level, blips under 30 ms
    # merged). Pauses of at least `min_len` are shortened to `base` + `slope` x (the extra length over min_len),
    # never more than `max`: a 0.9 s gap becomes 0.55 s, 1.5 s becomes 0.62 s, 4 s becomes 0.92 s. `head` seconds
    # are kept after the last word and the rest before the next one. Anything shorter than `min_len` is left
    # alone: that is normal turn-taking.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020),

    # Deliberate silence: the guided breath ("take a big breath... I am safe... I am getting help now...").
    # Pauses in this window are only trimmed down to `cap` seconds, so the listener still gets the beat.
    "keep_breath": dict(start=2484.0, end=2562.0, cap=2.5),

    # File name and ID3 tags (Spotify takes title/description/number from its own form; other apps read these).
    "filename": "HOPE-Chat-Live_S4E1_The-Art-of-Healing_Dr-Linjo.mp3",
    "cover": "S4E1_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "The Art of Healing with Dr. Linjo",
        "artist": "Cheryl Pullins",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "1",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 1. Cheryl Pullins talks with Dr. Linjo about listening to your body. myhopemag.com",
    },

    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bDr\. (?:Lin Joe|Lin Jo|Lynn Joe|Lynn Jo|Lan Joe|Linda|Lindjo|Ninjo)\b", "Dr. Linjo"),
        (r"\bLin(?:d)?jo\b", "Linjo"),
        (r"\bdefault was phone\b", "default was fawn"),
        (r"\bpara?mani?(?:pause|pose|puse)\b|\bparamanopa?use\b", "perimenopause"),
        (r"\bpamphles\b", "Pampers"),
        (r"\bmake curbs\b", "mix herbs"),
        (r"\bby a holist\b", "by a herbalist"),
        (r"\bgastric gastric surprise or reflux disease\b", "gastroesophageal reflux disease"),
        (r"\bspotline\b", "hotline"),
        (r"\benergy healing, Ricky\b", "energy healing, Reiki"),
        (r"\bmyhopmag\.com\b", "myhopemag.com"),
    ],
}
