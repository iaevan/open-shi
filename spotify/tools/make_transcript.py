"""Readable transcript (.txt with timestamps) and captions (.srt) from the word-level ASR of the finished MP3.

    PARAKEET_DIR=<model dir> python3 -I spotify/tools/transcribe.py spotify/S4E1/<episode>.mp3 spotify/.cache/s4e1_asr.json
    python3 -I spotify/tools/make_transcript.py s4e1 spotify/.cache/s4e1_asr.json

Reads the plan in spotify/episodes/<slug>.py for the spelling fixes (names and terms the recogniser gets wrong) and
writes spotify/<SLUG>/<SLUG>_transcript.txt and <SLUG>_transcript.srt. The text is automatic transcription with those
fixes only: skim it before publishing it anywhere.
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)


def load_plan(slug):
    spec = importlib.util.spec_from_file_location(slug, os.path.join(SP, "episodes", f"{slug}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.EPISODE


def ts(x, srt=False):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}" if srt else (f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}")


def fix(text, fixes):
    for pat, rep in fixes:
        text = re.sub(pat, rep, text)
    return text


def main(slug, asr_json):
    plan = load_plan(slug)
    fixes = plan.get("transcript_fixes", [])
    words = json.load(open(asr_json))
    # sentences = runs of words ending in . ? !
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if w["text"][-1] in ".?!" and not re.fullmatch(r"(Dr|Mr|Mrs|Ms|St)\.", w["text"]):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    # paragraphs: break on a pause of 2 s or more, after ~90 words, and where the intro / outro bumpers hand over
    edl = json.load(open(os.path.join(SP, plan["slug"], "edit_list.json")))
    edges = [edl["body_offset_in_final"] - 0.5, edl["outro_start_in_final"] + 1.0]
    paras, p = [], []
    for s in sents:
        if p and (s[0]["start"] - p[-1][-1]["end"] >= 2.0 or sum(len(x) for x in p) >= 90
                  or any(p[-1][-1]["start"] <= e <= s[0]["start"] for e in edges)):
            paras.append(p)
            p = []
        p.append(s)
    if p:
        paras.append(p)
    out = [f"{plan['tags']['title']}  |  {plan['tags']['album']}",
           "Automatic transcript, with spelling fixes for names and terms. Times are minutes:seconds into the MP3.",
           ""]
    for p in paras:
        text = " ".join(w["text"] for s in p for w in s)
        out.append(f"[{ts(p[0][0]['start'])}] {fix(text, fixes)}")
        out.append("")
    open(os.path.join(SP, plan["slug"], f"{plan['slug']}_transcript.txt"), "w").write("\n".join(out))
    # captions: split sentences into cues of at most ~6 s / 84 characters
    cues = []
    for s in sents:
        chunk = []
        for w in s:
            chunk.append(w)
            dur = chunk[-1]["end"] - chunk[0]["start"]
            chars = sum(len(x["text"]) + 1 for x in chunk)
            if dur >= 5.5 or chars >= 80:
                cues.append(chunk)
                chunk = []
        if chunk:
            if cues and len(chunk) < 3 and chunk[0]["start"] - cues[-1][-1]["end"] < 1:
                cues[-1].extend(chunk)
            else:
                cues.append(chunk)
    srt = []
    for i, c in enumerate(cues, 1):
        end = c[-1]["end"]
        if i < len(cues):
            end = min(end, cues[i][0]["start"] - 0.02) if cues[i][0]["start"] > c[0]["start"] else end
        end = max(end, c[0]["start"] + 0.4)
        srt.append(f"{i}\n{ts(c[0]['start'], True)} --> {ts(end, True)}\n{fix(' '.join(w['text'] for w in c), fixes)}\n")
    open(os.path.join(SP, plan["slug"], f"{plan['slug']}_transcript.srt"), "w").write("\n".join(srt))
    print(f"{len(paras)} paragraphs, {len(cues)} caption cues")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
