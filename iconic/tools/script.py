"""ICONIC: Her Story · CeCe Winans: the narration beats (text as sent to the voice, numbers and names spelled the way they are spoken).

Source: the pilot script PDF ("Markdown Live Preview.pdf") with the director's notes removed and the repeats trimmed to fit 12-15 minutes, plus
the team's own first-person Hope paragraph and closing line from their narration samples (ElevenLabs_2026-10-03T03_16_*.mp3), moved to the end
as the brief asks ("near the end ... we bring the story home"). Chapter order: the PDF's, except that "A CAREER THAT KEPT OPENING THE DOOR" and
"THE POWER OF A SONG" come before the Hope reveal. Each beat is one Higgsfield text-to-speech request (MiniMax engine, the "Angie's Voice (HOPE
narrator)" element). Sound bites are marked BITE: they are CeCe's own voice, taken from the interview clips in the team's sample video.
"""
CHAPTERS = [
    ("open", "", [
        ("o1", "There are voices you recognize before you ever see the face. Voices that carry memory. Voices that can take you back to a church pew, a family living room, a long drive home, or a season when you needed something steady to hold on to."),
        ("o2", "For more than four decades, CeCe Winans has been one of those voices."),
        ("o3", "And then, in twenty twenty-five, she stepped behind one of music's smallest stages: NPR's Tiny Desk. There was no arena, no elaborate production, and nowhere for the music to hide. Just CeCe, a band, a room full of people, and songs that stretched across decades."),
        ("o4", "The set moved from \"Well, Alright\" and \"Pray\" to \"Alabaster Box,\" \"Believe For It,\" \"Goodness of God,\" and \"That's My King.\""),
        ("o5", "The setting was intimate, but the story behind that voice was anything but small."),
        ("o6", "This is not simply the story of an award-winning singer. It is the story of a woman whose public life has been shaped by faith, family, longevity, and a willingness to keep moving forward without surrendering the center of who she is."),
        ("o7", "This is CeCe Winans. And this is her story."),
    ]),
    ("detroit", "Before the world knew her name", [
        ("d1", "Before CeCe Winans, there was Priscilla Marie Winans, growing up in Detroit in a household where music and faith were part of everyday life. She was one of ten children born to David and Delores Winans."),
        ("BITE", "mom"),
        ("d2", "The Winans family would eventually become synonymous with gospel music, but inside the family, singing was not initially a brand or a business strategy. It was part of church, home, and community."),
        ("d3", "CeCe has said that she sang her first solo as a child. Long before Grammy stages, television appearances, and sold-out concerts, there was a little girl learning what it meant to stand up and sing what she believed."),
        ("d4", "That Detroit foundation matters, because it helps explain the through-line in the woman audiences know today. The stages became larger. The audiences became global. The awards accumulated. But the language of her life, church, family, faith, service, remained remarkably consistent."),
        ("d5", "One by one, branches of the family moved into professional gospel music. And eventually, Priscilla would become known to millions by the name the world now knows: CeCe."),
    ]),
    ("bebece", "A new door opens", [
        ("b1", "In the early nineteen eighties, CeCe and her brother BeBe Winans became singers on the Christian television program The PTL Club. What developed there would become one of gospel music's defining partnerships."),
        ("b2", "BeBe and CeCe had something audiences immediately understood: two distinct voices that sounded as though they belonged together. Their music carried gospel at its core, while reaching listeners across traditional boundaries."),
        ("b3", "But the crossover never required CeCe to abandon the foundation that shaped her. That tension, expanding the room without losing the message, became part of what made the partnership important."),
        ("b4", "The success brought records, touring, television, and recognition. Yet even in a family filled with gifted singers, her voice developed an identity of its own: warm, precise, powerful, and deeply connected to the message she was singing."),
        ("b5", "Eventually, another transition came. The celebrated duo would no longer be the only way the public knew CeCe Winans. She was ready to stand on her own."),
    ]),
    ("solo", "Alone in His presence", [
        ("s1", "In nineteen ninety-five, CeCe Winans released her solo debut, \"Alone in His Presence.\" The title almost reads like a declaration. After years of being heard beside her brother, and surrounded by one of gospel music's most recognizable families, this chapter placed CeCe at the center."),
        ("s2", "The solo career did not erase what came before it. It expanded it. Over the years, songs such as \"Alabaster Box\" became closely associated with her voice and ministry."),
        ("s3", "Her work continued to move between gospel and contemporary Christian audiences, while her public identity remained rooted in something deeper than celebrity."),
        ("s4", "Longevity did not come from constantly reinventing herself into whatever the culture demanded. Instead, her evolution often looked quieter. New music. New generations. New responsibilities. New ways of serving. The presentation changed, but the center held."),
        ("s5", "Three decades after that solo debut, she could stand at Tiny Desk and revisit music from across her career, placing songs separated by years into one continuous story. The moment was nostalgic, but it did not feel like a farewell. It felt like evidence that the music was still alive, and so was the calling behind it."),
        ("BITE", "goodness"),
    ]),
    ("beyond", "The woman beyond the stage", [
        ("w1", "The public knows the voice. CeCe's own interviews make clear that the woman behind it has never defined herself only by a career. She and her husband, Alvin Love the Second, built a family with two children, Alvin Love the Third and Ashley."),
        ("BITE", "mother"),
        ("w2", "In recent years, CeCe has spoken openly about the joy of becoming a grandmother, and about the priority she places on being a wife, mother, and grandmother."),
        ("w3", "That emphasis is important, because at one point she made a decision that, in entertainment, can look almost radical. She stepped back."),
        ("w4", "CeCe has explained that when she and her husband began Nashville Life Church, she stopped traveling and recording for a period while they served as pastors. In a twenty twenty-six interview, she recalled people asking whether she feared losing her career. Her answer reflected the priorities that have guided her public life: she believed she was where she was supposed to be."),
        ("w5", "Nashville Life Church grew from a home Bible study connected to their son and his friends. Today, the family remains involved in the church, with their son serving as lead pastor. For CeCe, legacy is not simply a catalog of songs. It is also what is built in people, in family, and in the next generation."),
    ]),
    ("return", "Believe for it", [
        ("r1", "When CeCe returned more fully to recording, she did not return as a woman trying to recreate an earlier version of herself. She returned from where life had taken her."),
        ("r2", "The live project \"Believe For It\" arrived after plans had been disrupted by the pandemic. CeCe has described the title song as the final piece added to the project, the anthem the record still needed. The message reached beyond a single album: keep hope alive, keep pressing, believe for healing, wholeness, family, and community."),
        ("r3", "The timing made that message resonate in a world that had been shaken. And something else happened. A career that already had decades behind it found fresh momentum. \"Believe For It,\" \"Goodness of God,\" and newer worship music introduced CeCe to listeners who may not have been there for the earliest BeBe and CeCe years, or her nineteen ninety-five solo debut."),
        ("r4", "This was not nostalgia pretending to be a comeback. It was continuation."),
        ("r5", "Her current work sits comfortably beside the music that made her famous, because the connective tissue was never a trend. It was conviction."),
    ]),
    ("still", "Still singing. Still serving. Still becoming.", [
        ("t1", "Awards can measure achievement, but they cannot fully measure influence. CeCe Winans' official site identifies her as the best-selling and most-awarded female gospel artist of all time. The numbers are extraordinary. But numbers alone do not explain why multiple generations still know her songs, why younger artists speak her name with reverence, or why an intimate performance can feel like both a retrospective and a beginning."),
        ("t2", "Perhaps the more interesting story is consistency. CeCe has lived through an industry transformed by CDs, downloads, streaming, social media, and viral video. Through all of that, she has managed to evolve without making evolution look like abandonment."),
        ("t3", "She has been a daughter in a legendary family, a sister in a groundbreaking duo, a solo artist, a wife, a mother, a grandmother, a pastor, a mentor, and a woman still making new music."),
        ("t4", "And that may be the heart of her story. Becoming does not always mean leaving the old version of yourself behind. Sometimes it means growing more fully into what was there from the beginning."),
        ("t5", "The little girl from Detroit who learned to sing in church could not have known every room her voice would enter. She could not have seen every stage, every recording, every person who would carry one of those songs into a hard season of life. But decades later, the voice is still here. Still singing. Still serving. Still reaching another generation. Still believing. And still becoming."),
    ]),
    ("generation", "A song finds a new generation", [
        ("g1", "There is another reason CeCe's story matters. Her career sits at the intersection of tradition and expansion. Gospel music has always carried enormous cultural influence, but artists in the genre have often had to navigate an industry that likes categories. CeCe's work with BeBe showed that music rooted unapologetically in faith could still travel. And as a solo artist, she continued that movement without chasing mainstream approval."),
        ("g2", "Longevity becomes especially visible when an artist's music can live in more than one generation at the same time. For longtime listeners, a CeCe Winans performance may carry memories of BeBe and CeCe, \"Alone in His Presence,\" or \"Alabaster Box.\" For someone younger, the entry point may be \"Believe For It,\" \"Goodness of God,\" a social-media clip, a worship playlist, or that Tiny Desk performance. Those audiences do not have to arrive through the same door."),
        ("g3", "CeCe does not have to erase the history to speak to the present. She can bring the history with her."),
        ("g4", "Legacy is often discussed as something we leave behind. CeCe's career suggests another possibility. Legacy can also be something we are still building while we are here, something that can be handed forward without being finished."),
        ("g5", "For women over forty, over fifty, and beyond, there is something powerful in that image. A new chapter does not have to mean proving that the earlier chapters did not matter. It can mean bringing everything you have learned into the room with you, and allowing it to serve what comes next."),
    ]),
    ("hope", "Twenty years of Hope", [
        ("h1", "For Hope, that story carries special meaning. Twenty years ago, CeCe Winans appeared on the cover of Hope Magazine. It was two thousand six. Hope was just beginning its journey, and in a lot of ways, so was I. I was building, learning, trying to figure things out, and becoming."),
        ("h2", "I couldn't see twenty years ahead. I didn't know everything Hope would have to go through to get here. But we kept going. And now, twenty years later, CeCe Winans is back on the cover of Hope."),
        ("h3", "There's something about that full-circle moment that gets me. Because neither one of our stories stayed frozen in two thousand six. Life happened. Things changed. There were new chapters. There were hard chapters. There was growth. There were moments when you simply had to believe, without knowing exactly how everything was going to work out."),
        ("h4", "Two stories of endurance, meeting again at a different point in the journey. Not because nothing changed. Because so much did. And through it all, there was still purpose. Still faith. Still family. Still music. Still Hope."),
    ]),
    ("close", "", [
        ("c1", "Before the awards, before the sold-out shows, before the world knew the name CeCe Winans, she was Priscilla Marie Winans, a little girl from Detroit, surrounded by family, grounded in faith, and given a voice. All these years later, that voice is still here. Still singing. Still serving. Still believing. And still becoming."),
        ("c2", "I'm Angelia Stone, founder of Hope Media Group, and this is Iconic: Her Story. Bold. Brilliant. Beautiful."),
    ]),
]

if __name__ == "__main__":
    n = 0
    beats = 0
    for key, title, items in CHAPTERS:
        w = sum(len(t.split()) for i, t in items if i != "BITE")
        n += w
        beats += sum(1 for i, t in items if i != "BITE")
        print(f"{key:11s} {w:4d} words")
    print("total", n, "words,", beats, "beats; ~%.1f min at 146 wpm" % (n / 146))
    print("chars", sum(len(t) for _, _, items in CHAPTERS for i, t in items if i != "BITE"))
