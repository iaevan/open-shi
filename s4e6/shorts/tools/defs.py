"""The six S4E6 Shorts (The Art of Owning Your Brilliance, host Cheryl Pullins, guest Felicia Davis): sentence ranges (indices into the episode
transcript, see cuts.py), colours, slugs.

A Short is a list of "takes": (first_sentence, last_sentence, who) joined with hard cuts. Every Short is built the same way, from the three
parts of a retention curve: a HOOK (the first spoken second is a question or the most surprising line, plus a headline that is on screen from
frame 0), a BUILD-UP (short takes, no drag, the headline is swapped for a new line at every turn of the story: a re-hook) and a PAYOFF that is
the last thing you hear (no tail, no outro). `who` is "guest" Felicia Davis or "host" Cheryl Pullins.
"""
SHORTS = [
    dict(id=1, slug="one-more-year-two-strokes", color="#B9378D", accent="#FFD9EA",
         takes=[(41, 45, "guest"), (55, 58, "guest"), (89, 90, "guest")]),
    dict(id=2, slug="who-is-that-my-own-voice", color="#4B5FA8", accent="#FFAE82",
         takes=[(59, 59, "guest"), (63, 64, "guest"), (72, 73, "guest")]),
    dict(id=3, slug="why-prepared-women-still-freeze", color="#D4601E", accent="#FFE2B8",
         takes=[(183, 184, "guest"), (188, 189, "guest"), (214, 214, "guest")]),
    dict(id=4, slug="are-you-enforcing-your-boundaries", color="#2F8FA8", accent="#D9F3FA",
         takes=[(134, 135, "guest"), (128, 130, "guest"), (131, 132, "guest"), (136, 137, "guest")]),
    dict(id=5, slug="stop-over-explaining-yourself", color="#DE6384", accent="#FFE3EA",
         takes=[(243, 244, "host"), (248, 250, "guest"), (260, 260, "guest"), (264, 265, "guest")]),
    dict(id=6, slug="stop-putting-it-on-pause", color="#8E2A6F", accent="#FFC9E8",
         takes=[(321, 321, "host"), (324, 325, "guest"), (327, 328, "guest"), (343, 345, "guest")]),
]

# hand-set cut points where a take starts or ends inside a sentence (found with the audio envelope and by transcribing the cut):
OVERRIDES = {
    (59, 59): (324.65, None),     # "...where [I realized the importance and the power of our voice because I had literally lost my voice.]"
    (183, 184): (947.00, None),   # "...nuances that happen, [which is a part of why some women ... can be very successful ... when we need to speak up, right?]"
}


def span_words(a, b, words, sents):
    """The transcript words of sentences a..b that are in the cut (a take that starts or ends inside a sentence drops the words outside it)."""
    w = words[sents[a][0]:sents[b][1] + 1]
    ov = OVERRIDES.get((a, b))
    if ov:
        cin, cout = ov
        if cin is not None:
            w = [x for x in w if x["start"] >= cin - 0.08]
        if cout is not None:
            w = [x for x in w if x["start"] < cout - 0.12]
    return w
