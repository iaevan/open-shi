"""Cheryl's recordings -> the narration beats.
Two supplied files: the full read (every paragraph of the approved script, chapter titles spoken, about 7:41) and the earlier opening voiceover, which alone has the sign-off
("I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat.").  The full read is transcribed (Parakeet), the script's own words are aligned to it, and
it is cut at the quiet point before each line of the script file.  A line is a 'beat': one paragraph, or a whole chapter when the read's own pauses should stay as recorded.
Writes b00.wav.. (beats), ch0.wav..ch5.wav (spoken chapter titles), title.wav (the sign-off), beats.json and words.json (each script word's time inside its beat).
  PARAKEET_DIR=... python3 -I voice7.py <full_read> <opening_voiceover> <narration_script.txt> <narr_dir>"""
import difflib, json, os, re, subprocess, sys, wave
import numpy as np, sherpa_onnx
full, opening, script, nd = sys.argv[1:5]; SR = 44100; os.makedirs(nd, exist_ok=True)
M = os.environ["PARAKEET_DIR"]
TITLES = ["The Laugh That Opens the Door", "Finding a Place to Speak", "Learning What the Room Will Hear", "Bringing Her Story to the Screen", "Recognizing the Good in the Life We Have", "A Voice She Can Call Her Own"]
SIGNOFF = "I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat."

def load(path, sr):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768

def levels(x, sr):
    """level in dB every 10 ms, and the speech threshold"""
    hop = sr // 100; db = 20 * np.log10(np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)]) + 1e-9)
    return db, max(np.percentile(db, 8) + 14, -50)

def quietest(db, a, b):
    """centre (s) of the quietest 40 ms between a and b"""
    i0, i1 = int(max(0, a) * 100), int(min(len(db) / 100, b) * 100) - 4
    best = min(range(i0, max(i0 + 1, i1)), key=lambda i: db[i:i + 4].mean()); return (best + 2) / 100

def write(path, x, db, thr, a, b, pad=.14):
    """the speech between a and b, trimmed to a short pad, with 6 ms fades; returns its length"""
    sp = [i for i in range(int(a * 100), min(int(b * 100), len(db))) if db[i] > thr]
    if not sp: sys.exit(f"no speech found for {path} between {a:.2f} and {b:.2f} s")
    a, b = max(a, sp[0] / 100 - pad), min(b, sp[-1] / 100 + .06 + pad)
    seg = x[int(a * SR):int(b * SR)].copy(); n = int(.006 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    return round(len(seg) / SR, 3), a

def recognise(path):
    """[(word, start_seconds)] for a long file, recognised in chunks of 18-30 s cut at quiet points"""
    R = 16000; x = load(path, R); db, _ = levels(x, R); T = len(x) / R
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx", joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
    cuts = [0.0]
    while T - cuts[-1] > 30: cuts.append(quietest(db, cuts[-1] + 18, cuts[-1] + 30))
    words = []
    for a, b in zip(cuts, cuts[1:] + [T]):
        st = rec.create_stream(); st.accept_waveform(R, x[int(a * R):int(b * R)]); rec.decode_stream(st); r = st.result
        cur, ws = "", 0.0
        for tok, ts in zip(r.tokens, r.timestamps):
            if tok.startswith(" ") or cur == "":
                if cur: words.append((cur.strip(), ws))
                cur, ws = tok, a + ts
            else: cur += tok
        if cur: words.append((cur.strip(), ws))
    return words

# ------------------------------------------------------------------------------------------------ the script, as units in reading order
chap = -1; units = []                                                             # (kind, chapter, text)
for line in (l.strip() for l in open(script, encoding="utf-8").read().splitlines()):
    if not line: continue
    if line in TITLES: chap = TITLES.index(line); units.append(("title", chap, line))
    elif chap >= 0: units.append(("beat", chap, line))                            # anything before the first chapter title is not narrated

norm = lambda w: {"miss": "ms", "miz": "ms", "mizz": "ms"}.get(k := re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'")), k)
sw = [norm(w) for _, _, t in units for w in t.split()]; asr = recognise(full); aw = [norm(w) for w, _ in asr]
at = [None] * len(sw)
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sw, aw, autojunk=False).get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
        for k in range(i2 - i1): at[i1 + k] = asr[j1 + k][1]
matched = sum(t is not None for t in at) / len(at); print(f"aligned {matched:.1%} of {len(sw)} script words")
if matched < .95: sys.exit("the recording does not match the script closely enough; not cutting")

x = load(full, SR); db, thr = levels(x, SR); T = len(x) / SR
starts = []; k = 0
for _, _, t in units:
    n = len(t.split()); ws = [v for v in at[k:k + n] if v is not None]; k += n
    if not ws: sys.exit(f"no timing for: {t[:60]}")
    starts.append(ws[0])
cuts = [0.0] + [quietest(db, s - .9, s - .02) for s in starts[1:]] + [T]

beats, chapter_titles, timed = [], [], []; k = 0
for u, (kind, ch, text) in enumerate(units):
    name = f"ch{ch}.wav" if kind == "title" else f"b{len(beats):02d}.wav"
    dur, a0 = write(f"{nd}/{name}", x, db, thr, cuts[u], cuts[u + 1])
    w = text.split(); t = at[k:k + len(w)]; k += len(w)
    if kind == "title": chapter_titles.append(dict(chapter=ch, file=name, dur=dur, text=text))
    else:
        # word times inside the cut file; a word the recogniser heard differently is placed between its neighbours
        known = [(i, v - a0) for i, v in enumerate(t) if v is not None]; times = np.interp(range(len(w)), [i for i, _ in known], [v for _, v in known]).clip(0, dur)
        words = [[w[i], round(float(times[i]), 3), round(float(min(times[i + 1] if i + 1 < len(w) else dur - .05, times[i] + 1.2)), 3)] for i in range(len(w))]
        sents, j = [], 0
        for snt in re.split(r"(?<!Ms\.)(?<=[.?!])\s+", text):
            n = len(snt.split()); ws = words[j:j + n]; j += n
            sents.append(dict(text=snt, t0=ws[0][1], t1=round(min(ws[-1][2], ws[-1][1] + .35 + .06 * len(ws[-1][0]), dur), 3)))
        timed.append(dict(i=len(beats), chapter=ch, dur=dur, words=words))
        beats.append(dict(i=len(beats), chapter=ch, text=text, file=name, dur=dur, words=len(w), voice="cheryl", sentences=sents))

json.dump(dict(beats=timed), open(f"{nd}/words.json", "w"))

# the sign-off: the last paragraph of the opening voiceover (it starts 59.52 s in)
ox = load(opening, SR); odb, othr = levels(ox, SR)
sign, _ = write(f"{nd}/title.wav", ox, odb, othr, quietest(odb, 59.52 - .9, 59.5), len(ox) / SR)
json.dump(dict(voice="Cheryl's voice (supplied recordings): the full read, plus the sign-off from the opening voiceover.", sample_rate=SR, beats=beats, chapter_titles=chapter_titles,
               title_line=dict(file="title.wav", dur=sign, text=SIGNOFF)), open(f"{nd}/beats.json", "w"), indent=1)
print(f"beats {len(beats)}  chapter titles {len(chapter_titles)}  narration {sum(b['dur'] for b in beats):.1f} s  sign-off {sign:.1f} s")
