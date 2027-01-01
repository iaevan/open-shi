#!/usr/bin/env python3
"""The trailer's SRT and WebVTT, from the same lines the picture and the mix are cut from (trailer_spec.py).
  python3 trailer_captions.py        writes ../trailer/ICONIC-E07-trailer-30s.en.srt and .vtt"""
from pathlib import Path
import trailer_spec as S

OUT = Path(__file__).resolve().parents[1] / "trailer/ICONIC-E07-trailer-30s.en"


def rows(text, width=42):
    """one row, or two of nearly equal length"""
    if len(text) <= width: return text
    words = text.split()
    k = min(range(1, len(words)), key=lambda k: max(len(" ".join(words[:k])), len(" ".join(words[k:]))))
    return " ".join(words[:k]) + "\n" + " ".join(words[k:])


def stamp(t, dot=","):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{dot}{ms % 1000:03d}"


lines = S.data()["lines"]
OUT.parent.mkdir(exist_ok=True)
Path(f"{OUT}.srt").write_text("\n".join(f"{n}\n{stamp(l['at'])} --> {stamp(l['end'])}\n{rows(l['text'])}\n" for n, l in enumerate(lines, 1)), encoding="utf-8")
Path(f"{OUT}.vtt").write_text("WEBVTT\n\n" + "\n".join(f"{stamp(l['at'], '.')} --> {stamp(l['end'], '.')}\n{rows(l['text'])}\n" for l in lines), encoding="utf-8")
print("wrote", f"{OUT}.srt/.vtt", len(lines), "cues")
