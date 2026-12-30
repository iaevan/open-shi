"""Scratch narration for Episode Seven (Ms. Pat), made OFFLINE with the open-source Kokoro-82M voice (Apache-2.0) through sherpa-onnx.
No recording of the narrator was supplied with the Drive folder, and the paid voice routes had no credit left, so this is a PLACEHOLDER read for timing and review.
It is not a clone of anyone and it does not say "I'm Cheryl Pullins": that closing line of the opening voiceover needs Cheryl's own take (see README).
One WAV per paragraph (a "beat") so real takes can replace them one by one; beats.json lists text, display text, file and duration.
  KOKORO_EXTRA_LEXICON=<lexfix7 output> python3 -I tts7.py <narration_script.txt> <kokoro_dir> <out_dir> [speaker_id=3] [speed=0.9]"""
import json, os, re, sys, wave
import numpy as np, sherpa_onnx
src, kdir, out = sys.argv[1:4]; sid = int(sys.argv[4]) if len(sys.argv) > 4 else 3; speed = float(sys.argv[5]) if len(sys.argv) > 5 else 0.9
os.makedirs(out, exist_ok=True)
TITLES = ["The Laugh That Opens the Door", "Finding a Place to Speak", "Learning What the Room Will Hear", "Bringing Her Story to the Screen", "Recognizing the Good in the Life We Have", "A Voice She Can Call Her Own"]
lines = [l.strip() for l in open(src, encoding="utf-8").read().splitlines()]
chap = -1; beats = []
for l in lines:
    if not l: continue
    if l in TITLES: chap = TITLES.index(l); continue
    if chap < 0: continue                                  # title, recording notes, working-draft note: not narrated
    beats.append(dict(chapter=chap, text=l))
# spoken forms only where the engine would misread the written one; the display text (captions) keeps the original
SAY = [("Ms. American Dream", "Miz American Dream"), ("Ms. Pat's", "Miz Pat's"), ("Ms. Pat", "Miz Pat"), ("In 2017,", "In twenty seventeen,"), ("Rabbit,", "Rabbit,")]
def spoken(t):
    for a, b in SAY: t = t.replace(a, b)
    return t
kd = sherpa_onnx.OfflineTtsKokoroModelConfig(model=f"{kdir}/model.onnx", voices=f"{kdir}/voices.bin", tokens=f"{kdir}/tokens.txt", data_dir=f"{kdir}/espeak-ng-data", dict_dir=f"{kdir}/dict",
                                             lexicon=",".join([f"{kdir}/lexicon-us-en.txt", f"{kdir}/lexicon-zh.txt"] + ([os.environ["KOKORO_EXTRA_LEXICON"]] if os.environ.get("KOKORO_EXTRA_LEXICON") else [])))
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=kd, num_threads=4, provider="cpu"))
tts = sherpa_onnx.OfflineTts(cfg)
GAP = {".": .46, "?": .62, "!": .5, ",": .3}                                       # silence after a sentence, by its closing mark; the engine runs sentences together otherwise
def sentences(t):
    return [x.strip() for x in re.split(r"(?<=[.?!])\s+", t) if x.strip()]
for i, b in enumerate(beats):
    parts = []; sr = 24000; sents = []; pos = 0.0
    for k, sen in enumerate(sentences(spoken(b["text"]))):
        a = tts.generate(sen, sid=sid, speed=speed); x = np.asarray(a.samples, np.float32); sr = a.sample_rate
        x = x[:len(x) - int(.06 * sr)] if len(x) > int(.5 * sr) else x                 # the engine leaves a short silent tail; the gap below replaces it
        gap = np.zeros(int(GAP.get(sen[-1], .4) * sr), np.float32) if k < len(sentences(spoken(b["text"]))) - 1 else np.zeros(0, np.float32)
        sents.append(dict(text=sen, t0=round(pos, 3), t1=round(pos + len(x) / sr, 3))); parts += [x, gap]; pos += (len(x) + len(gap)) / sr
    x = np.concatenate([np.zeros(int(.05 * sr), np.float32)] + parts + [np.zeros(int(.05 * sr), np.float32)])
    for sd in sents: sd["t0"] = round(sd["t0"] + .05, 3); sd["t1"] = round(sd["t1"] + .05, 3)
    f = f"{out}/b{i:02d}.wav"; pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    b.update(i=i, file=f"b{i:02d}.wav", say=spoken(b["text"]), dur=round(len(x) / sr, 3), words=len(b["text"].split()), sentences=sents); print(i, b["chapter"], b["words"], b["dur"], flush=True)
json.dump(dict(voice="Kokoro-82M (open source, Apache-2.0) via sherpa-onnx", speaker_id=sid, speed=speed, sample_rate=sr, beats=beats), open(f"{out}/beats.json", "w"), indent=1)
print("beats", len(beats), "words", sum(b["words"] for b in beats), "seconds", round(sum(b["dur"] for b in beats), 1))
