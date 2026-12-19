# -*- coding: utf-8 -*-
"""Inspect exact Whisper word timestamps for Chorus 1 and Final Chorus of Mình Về Nhà Thôi."""
import json
import subprocess
from pathlib import Path
from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
MP3 = PROJ / "Minh_Ve_Nha_Thoi_Namm.mp3"


def transcribe_slice(model, name: str, start_sec: float, dur_sec: float):
    wav = PROJ / f"_tmp_{name}_16k.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start_sec:.3f}", "-t", f"{dur_sec:.3f}",
            "-i", str(MP3),
            "-ac", "1", "-ar", "16000",
            str(wav),
        ],
        check=True,
    )
    segs, _ = model.transcribe(str(wav), language="vi", word_timestamps=True, vad_filter=False)
    words = []
    print(f"\n=== {name} ({start_sec:.2f}s .. {start_sec+dur_sec:.2f}s) ===")
    for s in segs:
        print(f"SEG [{s.start + start_sec:6.2f} -> {s.end + start_sec:6.2f}]: {s.text.strip()}")
        for w in (s.words or []):
            words.append({
                "w": w.word.strip(),
                "s": round(w.start + start_sec, 3),
                "e": round(w.end + start_sec, 3),
            })
    out_json = PROJ / f"_whisper_{name}.json"
    out_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    for w in words:
        print(f"  {w['s']:6.2f}-{w['e']:6.2f}  {w['w']}")
    wav.unlink(missing_ok=True)


def main():
    model = WhisperModel("small", device="cpu", compute_type="int8")
    transcribe_slice(model, "chorus1", 62.5, 39.5)
    transcribe_slice(model, "final_chorus", 197.0, 41.0)


if __name__ == "__main__":
    main()
