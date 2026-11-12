"""The six S4E5 Shorts: sentence ranges (indices into the episode transcript, see cuts.py), colours, slugs.

A Short is a list of "takes": (first_sentence, last_sentence, who) joined with hard cuts, in the order they play (not always
the order they were said: the strongest line goes first). `who` is the person talking: "guest" Erica McLain, "host" Andrea Harrison.
"""
SHORTS = [
    dict(id=1, slug="design-is-not-decor", color="#4B5FA8", accent="#FFAE82",
         takes=[(443, 447, "guest"), (437, 440, "guest")]),
    dict(id=2, slug="why-some-rooms-stress-you-out", color="#B9378D", accent="#FFD9EA",
         takes=[(451, 452, "guest"), (459, 459, "guest"), (469, 471, "guest")]),
    dict(id=3, slug="overstimulated-at-the-family-table", color="#D4601E", accent="#FFE2B8",
         takes=[(530, 533, "guest"), (554, 556, "guest"), (568, 568, "guest"), (604, 605, "host")]),
    dict(id=4, slug="make-a-loud-house-quieter", color="#2F8FA8", accent="#D9F3FA",
         takes=[(542, 544, "guest"), (546, 548, "guest"), (574, 576, "guest")]),
    dict(id=5, slug="more-than-five-senses", color="#DE6384", accent="#FFE3EA",
         takes=[(418, 420, "guest"), (423, 423, "guest"), (425, 425, "guest"), (426, 430, "guest")]),
    dict(id=6, slug="auntie-joni-vs-cousin-larry", color="#8E2A6F", accent="#FFC9E8",
         takes=[(620, 622, "guest"), (611, 615, "host"), (619, 619, "guest")]),
]

# hand-set cut points where the automatic pause search leaks or clips a syllable (found with `segdefs.py strip` and by transcribing the cut):
OVERRIDES = {
    (443, 447): (2129.08, 2150.76),   # in: after "...that's the main thing." (no pause, a dip before "and that's why"); out: keeps the "k" of "spike"
    (530, 533): (2452.80, 2464.60),   # out: before the next "So" (it leaked)
    (568, 568): (2630.70, 2638.25),   # in: after "...how do you control for that?" and "someone else's home," (the pause after "home,")
}

# words at the start of a take's first sentence that are not in the cut (the cut starts mid-sentence): (first_sentence, last_sentence) -> how many
SKIP_LEAD = {(443, 447): 1, (568, 568): 11}
