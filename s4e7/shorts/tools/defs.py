"""The eight S4E7 Shorts (The Art of Simplicity, host Andrea Harrison, guest Dr. Kudzai Dombo): sentence ranges (indices into the episode
transcript, see cuts.py), colours, slugs.

A Short is a list of "takes": (first_sentence, last_sentence, who) joined with hard cuts. Every Short is built the same way, from the three
parts of a retention curve: a HOOK (the first spoken second is a question or the most surprising line, plus a headline that is on screen from
frame 0), a BUILD-UP (short takes, no drag, the headline is swapped for a new line at every turn of the story: a re-hook) and a PAYOFF that is
the last thing you hear (no tail, no outro). `who` is "guest" Dr. Kudzai Dombo or "host" Andrea Harrison.

The takes were chosen on tools/freeze_scan.py's map of the guest's frozen picture: in every guest take her picture is live.
"""
SHORTS = [
    dict(id=1, slug="an-obgyn-missed-her-own-perimenopause", color="#B9378D", accent="#FFD9EA",
         takes=[(58, 58, "guest"), (59, 60, "guest"), (77, 79, "guest"), (82, 83, "guest")]),
    dict(id=2, slug="does-menopause-look-different-for-black-women", color="#4B5FA8", accent="#FFAE82",
         takes=[(136, 136, "host"), (138, 139, "guest"), (145, 146, "guest"), (167, 168, "guest")]),
    dict(id=3, slug="hysterectomy-and-menopause", color="#D4601E", accent="#FFE2B8",
         takes=[(109, 109, "host"), (110, 110, "guest"), (114, 115, "guest"), (124, 125, "guest")]),
    dict(id=4, slug="why-midlife-weight-goes-to-your-belly", color="#2F8FA8", accent="#D9F3FA",
         takes=[(212, 212, "host"), (221, 223, "guest"), (232, 233, "guest"), (254, 254, "guest")]),
    dict(id=5, slug="30-symptoms-is-it-menopause", color="#DE6384", accent="#FFE3EA",
         takes=[(295, 298, "host"), (309, 309, "host"), (311, 316, "guest")]),
    dict(id=6, slug="when-your-doctor-dismisses-your-symptoms", color="#8E2A6F", accent="#FFC9E8",
         takes=[(179, 179, "host"), (182, 182, "guest"), (187, 187, "guest"), (189, 190, "guest"), (205, 206, "guest")]),
    dict(id=7, slug="am-i-going-crazy-or-is-it-menopause", color="#3E7D6B", accent="#D6F0E4",
         takes=[(501, 502, "host"), (503, 503, "guest"), (506, 506, "guest"), (510, 511, "guest")]),
    dict(id=8, slug="menopause-the-best-time-of-your-life", color="#B58A2E", accent="#FFF1CC",
         takes=[(689, 689, "host"), (690, 692, "guest"), (694, 695, "guest")]),
]

# hand-set cut points where a take starts or ends inside a sentence (found with the audio envelope and by transcribing the cut):
OVERRIDES = {
    (58, 58): (None, 243.31),     # "...a lot of denial and shame. [and I just need to muscle through]": the cut kept the next clause's "and"
    (59, 60): (None, 249.75),     # "...there's the brain fog. [and, you know, it was like]"
    (82, 83): (None, 357.93),     # "...what works for us. [Because I think you said it]"
    (114, 115): (None, 516.29),   # "...than if you didn't have the hysterectomy. [And the reason why]"
    (221, 223): (None, 1160.34),  # "...that's one thing that happens. [And so, but the reason why]"
    (187, 187): (None, 940.30),   # "...go as prepared as you can. [a quiet 'yeah' before the next sentence]"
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
