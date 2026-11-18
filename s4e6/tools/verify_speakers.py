"""Check who is speaking in each planned segment by voice (speaker embeddings).

References are stretches where only one person talks: the host introducing the guest (3-98 s) and the guest's
first long answer (343-441 s). Model: wespeaker_en_voxceleb_resnet34_LM.onnx from
https://github.com/k2-fsa/sherpa-onnx/releases/tag/speaker-recongition-models  (set SPEAKER_MODEL).
Used only as a sanity check on the framing choices in build_recap.py, not to drive them.
"""
import os
import subprocess
import sys

import numpy as np
import sherpa_onnx

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(HERE, "..", ".cache", "episode.mp4")
SR = 16000
MODEL = os.environ.get("SPEAKER_MODEL", "wespeaker_en_voxceleb_resnet34_LM.onnx")


def audio(t0, t1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", EP, "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


ex = sherpa_onnx.SpeakerEmbeddingExtractor(
    sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=4, debug=False, provider="cpu"))


def embed(x):
    s = ex.create_stream()
    s.accept_waveform(SR, x)
    s.input_finished()
    e = np.array(ex.compute(s))
    return e / np.linalg.norm(e)


def ref(a, b):
    x = audio(a, b)
    m = np.mean([embed(x[i:i + 4 * SR]) for i in range(0, len(x) - 4 * SR, 2 * SR)], 0)
    return m / np.linalg.norm(m)


def classify(host, guest, g0, g1, step=4):
    """Per 4-second window: which reference is the voice closer to."""
    x = audio(g0, g1)
    out = []
    for i in range(0, max(1, len(x) - SR * 2), step * SR):
        e = embed(x[i:i + step * SR])
        out.append("host" if float(e @ host) > float(e @ guest) else "guest")
    return out


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    from build_recap import SEGMENTS
    host, guest = ref(3, 98), ref(343, 441)
    for g0, g1, frame, ch in SEGMENTS:
        votes = classify(host, guest, g0, g1)
        want = {"solo": "host", "host": "host", "guest": "guest"}[frame]
        ok = all(v == want for v in votes)
        print(f"{g0:8.2f}-{g1:8.2f} framing={frame:5s} voice windows={votes} {'OK' if ok else '<-- CHECK'}")
