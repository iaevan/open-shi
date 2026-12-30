"""Builds the ICONIC: HER STORY transcript library (iconic-cece/transcripts/) from the episodes' caption files.

  python3 make_transcripts.py                    # rebuild every transcript from the caption copies already in this folder
  python3 make_transcripts.py --src <repo root>  # first copy the captions in from the episode folders, then rebuild

Each episode folder gets
  transcript.md   timestamped, in chapters, interview clips labelled with the speaker
  transcript.txt  the same words as plain text (no times), for searching and quoting
  captions/       the finished film's SRT and WebVTT, with its chapter list (Episode 1: its narration script)
  trailer/        the 30-second trailer's SRT and WebVTT (Episodes 2-5; Episode 7's is not made yet)

Where the words come from.  Episodes 2-5: the finished film's captions (machine-transcribed from the recordings, names and numbers corrected by
rule, not proof-read).  Episode 7: its captions, which are the approved narration script itself (the recorded opening, then a stand-in voice; no interview audio).  Episode 1: its narration script, the single source its captions were made from, which already marks the four interview
lines.  The only hand-entered data are the speaker windows below, which say where each interview clip sits on the film."""
import argparse, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))

# n, folder, guest, film title, runtime (from the episode README); cap / trailer = caption file stems relative to the repo root; chap = YouTube chapter list
EPISODES = [
    dict(n=1, slug="episode-01-cece-winans", guest="CeCe Winans", title="Before the World Knew Her", runtime="12:27", word="One",
         cap="iconic-cece/renders/ICONIC-Her-Story-E01-CeCe-Winans", script="iconic-cece/script/script.md", trailer=None),
    dict(n=2, slug="episode-02-viola-davis", guest="Viola Davis", title="The Power of Being Seen", runtime="21:42", word="Two",
         cap="iconic-cece/episode2/captions/ICONIC-Her-Story-E02-Viola-Davis.en", chap="iconic-cece/episode2/captions/chapters.txt",
         trailer="iconic-cece/episode2/trailer/ICONIC-E02-trailer-30s.en"),
    dict(n=3, slug="episode-03-marla-gibbs", guest="Marla Gibbs", title="It's Never Too Late", runtime="26:05", word="Three",
         cap="iconic-cece/episode3/captions/ICONIC-Her-Story-E03-Marla-Gibbs.en", chap="iconic-cece/episode3/captions/chapters.txt",
         trailer="iconic-cece/episode3/trailer/ICONIC-E03-trailer-30s.en"),
    dict(n=4, slug="episode-04-b-smith", guest="B. Smith", title="A Place at the Table (the holiday episode)", runtime="12:27", word="Four",
         cap="iconic-cece/episode4/captions/ICONIC-Her-Story-E04-B-Smith.en", chap="iconic-cece/episode4/captions/chapters.txt",
         trailer="iconic-cece/episode4/trailer/ICONIC-E04-trailer-30s.en"),
    dict(n=5, slug="episode-05-tina-knowles", guest="Tina Knowles", title="The Woman Behind the Matriarch", runtime="17:53", word="Five",
         cap="iconic-cece/episode5/captions/ICONIC-Her-Story-E05-Tina-Knowles.en", chap="iconic-cece/episode5/captions/chapters.txt",
         trailer="iconic-cece/episode5/trailer/ICONIC-E05-trailer-30s.en"),
    dict(n=7, slug="episode-07-ms-pat", guest="Ms. Pat", title="Finding Joy in the Life She Built", runtime="8:13", word="Seven",
         cap="iconic-cece/episode7/captions/ICONIC-Her-Story-E07-Ms-Pat.en", chap="iconic-cece/episode7/captions/chapters.txt", trailer=None),
]

# Where each guest's own voice is on the film: (from s, to s, speaker).  The captions do not mark these (Episodes 4 and 5 label only the first cue of a clip,
# Episodes 2 and 3 none), so the windows come from the episodes' own records:
#   Episode 2: README / MEDIA_USED.md (inserts at 3:15, 13.5 s, and 20:07, 12.1 s), matched to the caption cues
#   Episode 3: README / MEDIA_USED.md (inserts at 2:04, 9:55, 13:31 and 19:18), matched to the caption cues
#   Episode 4: the "B. SMITH:" cue labels, up to the cue where the narration resumes ("She described...", "The invitation is...", "We can remember...")
#   Episode 5: the build timeline's audio inserts (start and length on the film)
SPEAKERS = {
    2: [(196.4, 209.8, "Viola Davis"), (1207.8, 1219.3, "Viola Davis")],
    3: [(124.7, 133.7, "Marla Gibbs"), (595.9, 606.9, "Marla Gibbs"), (811.8, 824.0, "Marla Gibbs"), (1159.0, 1173.0, "Marla Gibbs")],
    4: [(494.2, 511.2, "B. Smith"), (516.6, 525.0, "B. Smith"), (575.9, 584.2, "B. Smith"), (626.7, 640.2, "B. Smith")],
    5: [(212.8, 223.7, "Tina Knowles"), (301.2, 311.5, "Tina Knowles"), (401.5, 411.5, "Tina Knowles"), (531.2, 542.4, "Tina Knowles"),
        (564.7, 573.0, "Tina Knowles"), (784.6, 789.6, "Tina Knowles"), (805.5, 816.2, "Tina Knowles"), (962.6, 973.1, "Tina Knowles")],
    7: [],                                      # Episode 7 has no interview audio: narration only (the recorded opening, then a stand-in voice), plus a few seconds of television excerpt sound that is not captioned
}
# The few places where the captions carry an obvious artifact, corrected here and listed in the README (episode, exact text, replacement)
CORRECTIONS = [(4, "CRETING In 1986", "In 1986")]            # the spoken chapter title "Creating Her Own Table" left a garbled fragment in front of the first line of its chapter

# Episode 1's script has chapter headings but times only on beats; the chapter cards are at these times (episode README)
E1_CHAPTER_TIMES = {"Cold open": 0, "Chapter One": 73, "Chapter Two": 184, "Chapter Three": 358, "Chapter Four": 454, "The HOPE Connection": 621, "Closing": 673}

def mmss(t): t = int(t); return f"{t // 60}:{t % 60:02d}"
def secs(s): m, r = s.split(":"); return int(m) * 60 + int(r)
def norm(s): return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def ends_sentence(t): return t.rstrip("”\"’'").endswith((".", "?", "!"))

def read_srt(path):
    cues = []
    for block in open(path, encoding="utf-8").read().strip().split("\n\n"):
        lines = block.split("\n"); a, b = lines[1].split(" --> ")
        f = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:8]) + int(s[9:]) / 1000
        cues.append((f(a), f(b), " ".join(lines[2:]).strip()))
    return cues

def read_chapters(path):
    return [(secs(m.group(1)), m.group(2).strip()) for m in (re.match(r"(\d+:\d\d) (.*)", l) for l in open(path, encoding="utf-8").read().split("\n")) if m]

def from_captions(ep, cues, chapters):
    """Caption cues -> [("chapter", t, title) | ("para", t, speaker or None, text)].  A cue that shows a chapter's title as the chapter begins is a title card:
    it becomes the heading.  The same words later on are spoken narration and stay."""
    chapters = sorted(chapters); spans = SPEAKERS[ep["n"]]; items = []; dropped = []
    def is_card(a, text): return any(norm(text) == norm(t) and ct - 0.5 <= a <= ct + 1.6 for ct, t in chapters)
    for a, b, text in cues:
        text = re.sub(r"^(B\. SMITH|TINA KNOWLES): ", "", text)
        for n, bad, good in CORRECTIONS: text = text.replace(bad, good) if n == ep["n"] else text
        if is_card(a, text): dropped.append(text); continue
        if items and norm(items[-1][2]) == norm(text) and a - items[-1][1] < 5: continue          # a title shown and spoken back to back
        k = next((i for i, (lo, hi, _) in enumerate(spans) if lo <= a <= hi), None); items.append((a, b, text, k))
    out = []; cur = None; prev_end = 0; ci = 0
    def flush():
        nonlocal cur
        if cur: out.append(("para", cur[0], spans[cur[1]][2] if cur[1] is not None else None, " ".join(cur[2]))); cur = None
    for a, b, text, k in items:
        while ci < len(chapters) and a >= chapters[ci][0] - 0.5: flush(); out.append(("chapter",) + chapters[ci]); ci += 1
        if cur and (k != cur[1] or (k is None and ((a - prev_end > 1.0 and ends_sentence(cur[2][-1])) or (sum(map(len, cur[2])) > 520 and ends_sentence(cur[2][-1]))))): flush()
        if cur is None: cur = [a, k, []]
        cur[2].append(text); prev_end = b
    flush()
    return out, dropped

def from_script(path):
    """Episode 1: the narration script ('**m:ss**  text' beats; the interview lines start with a microphone and the speaker)."""
    out = []
    for line in open(path, encoding="utf-8").read().split("\n"):
        if line.startswith("## Fact sources"): break
        if line.startswith("## "):
            title = line[3:].strip(); out.append(("chapter", next(t for k, t in E1_CHAPTER_TIMES.items() if title.startswith(k)), title)); continue
        m = re.match(r"\*\*(\d+:\d\d)\*\*\s+(.*)", line)
        if not m: continue
        text, who = m.group(2).strip(), None
        iv = re.match(r"🎙 \*(.+?) \(interview footage\):\*\s*[“\"](.*)[”\"]$", text)
        if iv: who, text = iv.group(1), iv.group(2)
        out.append(("para", secs(m.group(1)), who, text))
    return out, []

def render(ep, items):
    source = ("the narration script (`captions/narration-script.md`), from which this episode's captions were made; times are the start of each line." if ep["n"] == 1 else
              "the finished film's caption file (`captions/`): the approved narration script itself, timed from the narration as it stands: the recorded opening and sign-off, then the stand-in voice (re-time when recordings replace it). Chapter titles are the YouTube chapters." if ep["n"] == 7 else
              "the finished film's caption file (`captions/`): machine-transcribed from the recordings, names and numbers corrected by rule, **not proof-read**. Chapter titles are the YouTube chapters.")
    md = [f"""# ICONIC: HER STORY · Episode {ep['word']} · {ep['guest']}: transcript

**{ep['title']}** · {ep['runtime']} · an original series from HOPE Media Group (Executive Producers Angelia Stone and Cheryl Pullins)

- Times are on the finished film, as `m:ss`. Unlabelled paragraphs are the episode's narration; interview clips carry the speaker's name.
- Source: {source}
- Interview words are the speakers' own, from the sources credited in the episode's YouTube text; shown for commentary, all rights belong to their owners.
"""]
    txt = [f"ICONIC: HER STORY · Episode {ep['word']} · {ep['guest']}: {ep['title']}\n"]
    for it in items:
        if it[0] == "chapter": md.append(f"\n## {mmss(it[1])} · {it[2]}\n"); txt.append(f"\n{it[2].upper()}\n")
        else:
            _, t, who, text = it
            md.append(f"**[{mmss(t)}]{' ' + who + ' (interview):' if who else ''}** {text}\n"); txt.append(f"{who + ' (interview): ' if who else ''}{text}\n")
    return "\n".join(md).rstrip() + "\n", "\n".join(txt).rstrip() + "\n"

def collect(root):
    """copy the caption files in from the episode folders of a repo checkout"""
    for ep in EPISODES:
        d = f"{HERE}/{ep['slug']}"
        for stem, sub in ((ep["cap"], "captions"), (ep["trailer"], "trailer")):
            if not stem: continue
            os.makedirs(f"{d}/{sub}", exist_ok=True)
            for ext in (".srt", ".vtt"): shutil.copyfile(f"{root}/{stem}{ext}", f"{d}/{sub}/{os.path.basename(stem)}{ext}")
        shutil.copyfile(f"{root}/{ep.get('chap') or ep['script']}", f"{d}/captions/{'chapters.txt' if ep.get('chap') else 'narration-script.md'}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src", help="repo root to copy the caption files from first"); args = ap.parse_args()
    if args.src: collect(args.src)
    for ep in EPISODES:
        d = f"{HERE}/{ep['slug']}"
        if ep["n"] == 1: items, dropped = from_script(f"{d}/captions/narration-script.md")
        else: items, dropped = from_captions(ep, read_srt(f"{d}/captions/{os.path.basename(ep['cap'])}.srt"), read_chapters(f"{d}/captions/chapters.txt"))
        md, txt = render(ep, items)
        open(f"{d}/transcript.md", "w", encoding="utf-8").write(md); open(f"{d}/transcript.txt", "w", encoding="utf-8").write(txt)
        paras = [i for i in items if i[0] == "para"]
        print(f"E{ep['n']} {ep['guest']:13s} {len(paras):3d} paragraphs ({sum(1 for p in paras if p[2]):2d} interview), {len(txt.split()):5d} words, {sum(1 for i in items if i[0] == 'chapter')} chapters"
              + (f"; title cards turned into headings: {dropped}" if dropped else ""))

if __name__ == "__main__": main()
