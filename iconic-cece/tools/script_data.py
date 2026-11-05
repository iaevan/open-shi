"""ICONIC: HER STORY · Episode One · CeCe Winans: narration script.

One source of truth for the narration. Every beat is written once, with
{written|spoken} markers wherever the TTS needs a spelled-out form
(years, abbreviations, roman numerals):
    text(beat)  -> what the viewer reads (subtitles, README)
    tts(beat)   -> what the voice is asked to say

Every factual claim is tagged in SOURCES at the bottom.
"""
import re

# chapter ids used by the builder for title cards
CHAPTERS = {
    "open": None,
    "c1": ("CHAPTER ONE", "Before the World Knew Her"),
    "c2": ("CHAPTER TWO", "Finding Her Voice"),
    "c3": ("CHAPTER THREE", "The Woman Behind the Music"),
    "c4": ("CHAPTER FOUR", "Life After Forty"),
    "hope": ("THE HOPE CONNECTION", "2006 → 2026"),
    "close": None,
}

# (id, chapter, text with {written|spoken} markers)
BEATS = [
    # ---- COLD OPEN ----
    ("b01", "open", "There are voices you recognize before you ever see the face. Voices that carry memory. A church pew. A kitchen radio. A long drive home. A season when you needed something steady to hold on to."),
    ("b02", "open", "For more than forty years, CeCe Winans has been one of those voices."),
    ("b03", "open", "In June of {2025|twenty twenty-five}, she stepped behind one of the smallest stages in music: NPR's Tiny Desk. No arena. No spectacle. Nowhere for a song to hide. Just CeCe, a band, a room full of people, and songs that stretched across four decades."),
    ("b04", "open", "The setting was intimate. But the story behind that voice has never been small."),
    ("b05", "open", "This is not simply the story of an award-winning singer. It is the story of a woman who kept her center while everything around her kept changing. This is CeCe Winans. This is her story."),

    # ---- CHAPTER ONE ----
    ("b06", "c1", "Before the awards. Before the sold-out shows. Before the world knew her name, there was Detroit."),
    ("b07", "c1", "Her name was Priscilla Marie Winans. She was born on {October 8, 1964|October eighth, nineteen sixty-four}, one of ten children of David and Delores Winans, known to a generation of gospel fans simply as Pop and Mom Winans."),
    ("b08", "c1", "Her parents were members of the Church of God in Christ, and in that house, gospel was the music. Not background music. The music. Church was where the week began and ended. Singing was how the family prayed, how it celebrated, and how it got through."),
    ("b09", "c1", "CeCe sang her first solo at the age of eight. Think about that. A little girl, standing in front of a congregation, learning what it means to open your mouth and sing what you believe."),
    ("b10", "c1", "She wasn't the only one. Her older brothers, Ronald, Marvin, Carvin and Michael, would go on to form the Grammy-winning quartet The Winans. And her brother BeBe, the seventh of the ten children, would become the partner she shared a microphone with. In that house, a gift was never something you kept for yourself. It was something you were expected to give away."),
    ("b11", "c1", "That Detroit foundation matters, because it explains the thread that runs through everything that came after. The stages got bigger. The audiences got bigger. But the foundation stayed the same. Faith. Family. Church. Service."),

    # ---- CHAPTER TWO ----
    ("b12", "c2", "In {1981|nineteen eighty-one}, still a teenager, CeCe headed to Charlotte, North Carolina, to sing on {The PTL Club|The P-T-L Club}, the Christian television program hosted by Jim and Tammy Faye Bakker."),
    ("b13", "c2", "There, she and BeBe sang a duet, Up Where We Belong, with the words changed for a Christian audience. The response was so strong that a duo was born. Two voices that were different, but that belonged together."),
    ("b14", "c2", "In {1984|nineteen eighty-four} came their first album, Lord Lift Us Up. Then, in {1987|nineteen eighty-seven}, a self-titled record and a song called {I.O.U. Me|I O U Me} that topped the {R&B|R and B} and inspirational charts. Heaven followed in {1988|nineteen eighty-eight}. And in {1991|nineteen ninety-one}, Different Lifestyles: an album that went platinum and won the Grammy."),
    ("b15", "c2", "Their sound reached far beyond the traditional church audience. They were among the first African American artists to get significant airplay on contemporary Christian radio, and {R&B|R and B} listeners claimed them too. They expanded the room without walking away from who they were."),
    ("b16", "c2", "Then, in {1995|nineteen ninety-five}, another turning point. The duo went their separate ways, and CeCe stepped to the center of the stage on her own."),
    ("b17", "c2", "Her solo debut was called Alone in His Presence. The title almost reads like a declaration. After years of being heard beside her brother, and surrounded by one of gospel's most recognizable families, this chapter placed CeCe at the center. It won a Grammy, and it went on to sell more than a million copies."),
    ("b18", "c2", "Soon after, she sang Count On Me with her dear friend Whitney Houston, a song that climbed into the pop Top Ten."),
    ("b19", "c2", "In {1999|nineteen ninety-nine}, she started her own label, PureSprings Gospel, and released Alabaster Box, a song that became part of her signature."),
    ("b20", "c2", "But what I find interesting about CeCe is that she never seemed to be trying to become whatever was popular at the moment. She stayed grounded in who she was. And there's something beautiful about that. Because sometimes we think becoming means turning ourselves into somebody completely different. It doesn't. Sometimes becoming is simply growing more fully into the woman you already are."),

    # ---- CHAPTER THREE ----
    ("b21", "c3", "The public knew the voice. But the woman behind it never defined herself only by her career."),
    ("b22", "c3", "In {1984|nineteen eighty-four}, she married {Alvin Love II|Alvin Love the Second}. Together they raised two children, {Alvin III|Alvin the Third} and Ashley. And in recent years, CeCe has spoken openly about the joy of becoming a grandmother."),
    ("b23", "c3", "Faith was never a chapter in her life. It was the thread. In {2012|twenty twelve}, she and Alvin became the founding pastors of Nashville Life Church. CeCe has spoken about stepping back from the pace of touring and recording to pour herself into that work. Today, their son serves as lead pastor."),
    ("b24", "c3", "Now, when someone has the kind of career CeCe had, you can imagine the questions. Is she coming back? What's next? But sometimes what's next isn't about doing more. Sometimes it's about knowing where you're supposed to be."),
    ("b25", "c3", "Especially as women, we can spend so much time thinking we have to keep going, keep producing, keep showing up. But there are seasons when becoming looks different. Sometimes becoming means being still long enough to know what matters."),

    # ---- CHAPTER FOUR ----
    ("b26", "c4", "HOPE speaks to women who understand that some of life's most important chapters happen after forty. CeCe turned forty in {2004|two thousand four}. What came next was not a victory lap. It was a harvest."),
    ("b27", "c4", "In {2009|two thousand nine}, she and BeBe reunited for Still, their first album together in more than fifteen years, and it won two Grammys. From {2012|twenty twelve} to {2014|twenty fourteen}, she sat beside BeBe as a judge on Sunday Best, helping a new generation of gospel singers find their voices."),
    ("b28", "c4", "In {2017|twenty seventeen}, Let Them Fall in Love earned two more Grammys. And in {2021|twenty twenty-one}, Believe for It, a live worship album, arrived in a world that needed exactly that message: keep hoping, keep pressing, believe for healing, for wholeness, for family, and for community."),
    ("b29", "c4", "Her live recording of Goodness of God introduced her to listeners who weren't there for the earliest BeBe and CeCe years. This was not nostalgia pretending to be a comeback. It was continuation."),
    ("b30", "c4", "Then, in {2024|twenty twenty-four}, More Than This. It went to number one on Billboard's gospel albums chart, and at the Grammys the next winter, it won Best Gospel Album, along with a second trophy for That's My King."),
    ("b31", "c4", "And on February first, {2026|twenty twenty-six}, at sixty-one years old, she took home her eighteenth Grammy, for Come Jesus Come, alongside gospel legend Shirley Caesar. More Grammys than any other woman in gospel music history."),
    ("b32", "c4", "Awards can measure achievement. They can't fully measure influence. Perhaps the more interesting story is consistency. CeCe has lived through an industry transformed by CDs, downloads, streaming, and viral video. Through all of it, she has evolved without making evolution look like abandonment. The presentation changed. The center held."),
    ("b33", "c4", "A daughter in a legendary family. A sister in a groundbreaking duo. A solo artist. A wife, a mother, a grandmother, a pastor, a mentor. And a woman still making new music. The world may know what she accomplished. We wanted to meet the woman she became along the way."),

    # ---- THE HOPE CONNECTION ----
    ("b34", "hope", "For HOPE, this story is personal."),
    ("b35", "hope", "In {2006|two thousand six}, when this magazine was just beginning, CeCe Winans was on our cover. Its promise was written right across the top: faith, love, and virtue for the modern Christian woman. The cover line read: Signs of Hope."),
    ("b36", "hope", "Twenty years later, HOPE turns twenty. And the woman on the cover of our anniversary issue is CeCe Winans. {2006|Two thousand six}. {2026|Twenty twenty-six}. Two journeys. Twenty years. A full-circle moment."),
    ("b37", "hope", "This time, the cover line reads: Faith. Wellness. Legacy. The legendary voice on faith, family, wellness, and the beauty of becoming."),

    # ---- CLOSING ----
    ("b38", "close", "So what is a legacy? We often talk about it as something we leave behind. CeCe's life suggests another possibility: that legacy is something we are still building. While we are here. Something we can hand forward without being finished."),
    ("b39", "close", "The little girl from Detroit who learned to sing in church could not have known every room her voice would enter. Every stage. Every recording. Every person who would carry one of those songs into a hard season of life. But all these years later, the voice is still here. Still singing. Still serving. Still believing. Still becoming."),
    ("b40", "close", "At HOPE, we have always believed that a woman's age doesn't make her story less relevant. It makes her story richer."),
    ("b41", "close", "Her life. Her impact. Her story."),
]

_MARK = re.compile(r"\{([^{}|]*)\|([^{}|]*)\}")

def text(beat_text):  # written form
    return _MARK.sub(lambda m: m.group(1), beat_text)

def tts(beat_text):   # spoken form
    return _MARK.sub(lambda m: m.group(2), beat_text)

def words(s):
    return len(re.findall(r"[A-Za-z0-9'’-]+", s))

# source tags for fact-checking (see README)
SOURCES = {
    "Born Oct 8 1964 Detroit; one of ten; parents COGIC, gospel only; first solo at eight": "Wikipedia 'CeCe Winans'",
    "PTL Club Charlotte 1981; Up Where We Belong duet; Lord Lift Us Up 1984": "Wikipedia 'CeCe Winans', 'BeBe & CeCe Winans'",
    "Brothers Ronald/Marvin/Carvin/Michael = The Winans; BeBe & CeCe 7th & 8th of ten": "Wikipedia 'The Winans', 'BeBe & CeCe Winans'",
    "I.O.U. Me; Heaven 1988; Different Lifestyles platinum + Grammy; early CCM radio airplay": "Wikipedia 'BeBe & CeCe Winans'",
    "Duo parted 1995; Alone in His Presence 1995, Grammy, >1M": "Wikipedia 'CeCe Winans', 'Alone in His Presence'",
    "Count On Me w/ Whitney Houston, Hot 100 #8": "Wikipedia 'CeCe Winans'",
    "PureSprings Gospel + Alabaster Box 1999": "Wikipedia 'CeCe Winans'",
    "Married Alvin Love II (1984); children Alvin III, Ashley; founding pastors Nashville Life Church 2012": "Wikipedia 'CeCe Winans'; Nashville Life Church leadership page (in sample footage)",
    "Still 2009 (2 Grammys); Sunday Best judge 2012-14; Let Them Fall in Love 2017 (2 Grammys); Believe for It 2021 (3 Grammys)": "Wikipedia 'CeCe Winans', 'BeBe & CeCe Winans'",
    "More Than This 2024, #1 Top Gospel Albums; 67th Grammys Best Gospel Album + That's My King": "Wikipedia 'CeCe Winans'",
    "NPR Tiny Desk June 13 2025, 30 yrs since solo debut": "NPR (npr.org/2025/06/13/g-s1-70052)",
    "18th Grammy Feb 1 2026, Come Jesus Come feat. Shirley Caesar, most for any female gospel singer": "grammy.com artist page; 68th Grammys coverage",
    "HOPE covers: 2006 'HOPE for women' / Signs of Hope; Fall 2026 Vol.22 No.31 'Faith. Wellness. Legacy.'": "the cover images supplied by HOPE",
}

if __name__ == "__main__":
    tot = sum(words(text(t)) for _, _, t in BEATS)
    print(len(BEATS), "beats,", tot, "words")
    for cid in ["open", "c1", "c2", "c3", "c4", "hope", "close"]:
        n = sum(words(text(t)) for _, c, t in BEATS if c == cid)
        print(f"  {cid:6s} {n:4d} words  ~{n/150*60:.0f}s at 150 wpm")
