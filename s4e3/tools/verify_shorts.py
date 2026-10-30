"""Check by voice that each Short range is spoken by the person whose tile fills the frame (see verify_speakers.py).

    SPEAKER_MODEL=/path/to/wespeaker_en_voxceleb_resnet34_LM.onnx python3 -I tools/verify_shorts.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shorts_defs import snapped  # noqa: E402
from verify_speakers import SR, audio, embed, ref  # noqa: E402


def windows(a, b, win=3.0):
    t = a
    while b - t >= 1.2:
        yield t, min(b, t + win)
        t += win


if __name__ == "__main__":
    host, guest = ref(3, 98), ref(343, 441)
    bad = 0
    for n, rs in snapped().items():
        for a, b, who in rs:
            votes = []
            for t0, t1 in windows(a, b):
                e = embed(audio(t0, t1))
                votes.append("host" if float(e @ host) > float(e @ guest) else "guest")
            ok = all(v == who for v in votes)
            bad += not ok
            print(f"short{n} {a:8.2f}-{b:8.2f} frame={who:5s} voice={votes} {'OK' if ok else '<-- CHECK'}")
    print("all ranges match" if not bad else f"{bad} range(s) to check")
