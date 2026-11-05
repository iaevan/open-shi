"""Assemble the film's voice track and timeline from the Higgsfield narration beats and CeCe's sound bites.

    python3 -I iconic/tools/narr_build.py      ->  $ICONIC_WORK/out/{narration.wav, bites.wav, timeline.json}

* each beat (one Higgsfield text-to-speech request, MiniMax engine, "Angie's Voice (HOPE narrator)") is trimmed, its long internal pauses are
  tightened to 0.5 s, and its level matched;
* beats are placed with a rhythm: a short beat of its own gets a longer breath after it, a chapter gets a silent title card, a sound bite gets a
  beat of air either side;
* the three sound bites are CeCe's own voice from the interview clips in the team's sample video, with the sample's music bed taken out (Demucs
  vocal stem), cut on the words (sample-video transcript) with a short fade;
* eight beats were generated and then left out (see DROP), and the "presence" bite, to hold the film to ~14.5 minutes.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script  # noqa: E402

WORK = os.environ.get("ICONIC_WORK", "/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/iconic")
SR = 44100
DROP = {"d4", "b4", "s3", "r5", "g1", "t5", "w2", "t3"}
CARD_LEN = 2.7
TITLE_LEN = 7.0
BITES = {   # name: (vocal-stem window in the sample video, first and last word of the bite from the sample's transcript, seconds)
    "mom": ((82.6, 89.4), (82.7, 88.9)), "goodness": ((372.0, 384.6), (372.1, 384.2)), "mother": ((398.9, 413.6), (399.5, 413.3)),
}
SHORT_BEATS = {"o2", "o4", "o5", "o7", "r4", "g3", "c2"}   # beats that stand alone: a longer breath after them
TARGET_RMS_DB = -23.0


def load(path, sr=SR, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    return x.reshape(-1, ch) if ch > 1 else x


def tighten(x, thr_db=-46.0, keep=0.5, lead=0.12, tail=0.25):
    """Trim the beat to its speech (+ a little air) and shorten any pause longer than `keep` s to `keep` s."""
    h = int(0.01 * SR)
    n = len(x) // h
    db = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)
    act = np.where(db > thr_db)[0]
    a, b = max(0, act[0] - int(lead * 100)), min(n, act[-1] + 1 + int(tail * 100))
    out, i = [], a
    quiet = db < thr_db
    while i < b:
        if quiet[i]:
            j = i
            while j < b and quiet[j]:
                j += 1
            run = (j - i) * 0.01
            seg = x[i * h:j * h]
            if run > keep and i > a and j < b - 1:
                fade = int(0.02 * SR)
                half = int(keep / 2 * SR)
                seg = np.concatenate([seg[:half], seg[-half:]])
            out.append(seg)
            i = j
        else:
            j = i
            while j < b and not quiet[j]:
                j += 1
            out.append(x[i * h:j * h])
            i = j
    y = np.concatenate(out)
    f = int(0.015 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def level(x, target_db=TARGET_RMS_DB):
    act = np.abs(x) > 10 ** (-40 / 20)
    rms = np.sqrt(np.mean(x[act] ** 2)) if act.any() else 1e-3
    return x * 10 ** ((target_db - 20 * np.log10(rms)) / 20)


def main():
    out = os.path.join(WORK, "out")
    os.makedirs(out, exist_ok=True)
    beats = json.load(open(os.path.join(WORK, "beats.json")))
    idx = {bid: k for k, (bid, _) in enumerate(beats)}
    files = {bid: os.path.join(WORK, "narr", f"{k:02d}_{bid}.mp3") for bid, k in idx.items()}
    sample_words = json.load(open(os.path.join(WORK, "asr", "sample_video.json")))
    # --- bites: vocal stems cut on the words
    bite_audio, bite_info = {}, {}
    for name, ((t0, t1), (s0, s1)) in BITES.items():
        ws = [w for w in sample_words if s0 - 0.02 <= w["start"] < s1 - 0.02]
        a, b = max(t0, ws[0]["start"] - 0.22), min(t1, ws[-1]["end"] + 0.25)
        v = load(os.path.join(WORK, "bites", "sep", "htdemucs", f"{name}_src", "vocals.wav"), SR, 1)
        seg = v[int((a - t0) * SR):int((b - t0) * SR)].copy()
        f = int(0.04 * SR)
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f * 2:] *= np.linspace(1, 0, f * 2)
        bite_audio[name] = seg
        bite_info[name] = dict(src_a=round(a, 3), src_b=round(b, 3), dur=round(len(seg) / SR, 3), text=" ".join(w["text"] for w in ws),
                               words=[dict(text=w["text"], start=round(w["start"] - a, 3), end=round(w["end"] - a, 3)) for w in ws])
    # --- timeline
    events = []   # dict(kind, id, t0, dur)
    nar = np.zeros(int(1200 * SR), np.float32)
    bit = np.zeros(int(1200 * SR), np.float32)
    t = 1.2
    chapters = []
    for key, title, items in script.CHAPTERS:
        items = [(i, tx) for i, tx in items if i not in DROP]
        if title and key != "hope":
            t += 0.4
            chapters.append(dict(key=key, title=title, card_t0=round(t, 3), card_dur=CARD_LEN))
            t += CARD_LEN + 0.35
        elif key == "hope":
            t += 0.9
            chapters.append(dict(key=key, title=title, card_t0=round(t, 3), card_dur=CARD_LEN))
            t += CARD_LEN + 0.35
        for k, (bid, tx) in enumerate(items):
            if bid == "BITE":
                seg = bite_audio[tx]
                t += 0.05
                bit[int(t * SR):int(t * SR) + len(seg)] += seg
                events.append(dict(kind="bite", id=tx, t0=round(t, 3), dur=round(len(seg) / SR, 3)))
                t += len(seg) / SR + 0.6
                continue
            x = level(tighten(load(files[bid])))
            nar[int(t * SR):int(t * SR) + len(x)] += x
            dur = len(x) / SR
            events.append(dict(kind="beat", id=bid, t0=round(t, 3), dur=round(dur, 3), chapter=key))
            nxt = items[k + 1][0] if k + 1 < len(items) else None
            gap = 0.55
            if bid in SHORT_BEATS:
                gap = 1.05
            if nxt == "BITE":
                gap = 0.5
            if key == "open" and bid == "o7":
                gap = 1.0
            t += dur + gap
        if key == "open":
            events.append(dict(kind="title", t0=round(t, 3), dur=TITLE_LEN))
            t += TITLE_LEN
    t_end_voice = t
    nar = nar[:int((t + 1) * SR)]
    bit = bit[:int((t + 1) * SR)]
    import wave

    def wav(path, x):
        pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
    wav(os.path.join(out, "narration.wav"), nar)
    wav(os.path.join(out, "bites.wav"), bit)
    json.dump(dict(events=events, chapters=chapters, voice_end=round(t_end_voice, 3), bites=bite_info), open(os.path.join(out, "timeline.json"), "w"), indent=1)
    nb = sum(1 for e in events if e["kind"] == "beat")
    print(f"{nb} beats, 3 bites, chapters {len(chapters)}; voice timeline ends at {t_end_voice:.1f} s ({t_end_voice / 60:.2f} min)")


if __name__ == "__main__":
    main()
