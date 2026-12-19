# -*- coding: utf-8 -*-
"""Inspect exact Whisper word timestamps and RMS beat boundaries for
Đoạn vàng 1 (00:47.5 .. 01:27.5) of 'Tết Về Nhà Đi Con'."""
import json
import math
import struct
import subprocess
import wave
from pathlib import Path
from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
MP3 = PROJ / "Tết về nhà đi con.mp3"


def main():
    start_sec, dur_sec = 46.5, 42.0
    wav = PROJ / "_tmp_tet_g1_16k.wav"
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

    # 1. RMS around entry (47.0..49.5) and exit (82.0..88.0)
    with wave.open(str(wav), "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    print("--- RMS ENTRY (47.0s..49.5s) ---")
    for t in [47.0 + k * 0.05 for k in range(50)]:
        idx = int((t - start_sec) * 16000)
        chunk = samples[idx : idx + 800]
        rms = math.sqrt(sum(x * x for x in chunk) / max(1, len(chunk))) / 32768.0
        print(f"  {t:6.2f}s {rms:.3f} {'#' * int(rms * 50)}")

    print("--- RMS EXIT (82.0s..87.5s) ---")
    for t in [82.0 + k * 0.10 for k in range(55)]:
        idx = int((t - start_sec) * 16000)
        chunk = samples[idx : idx + 1600]
        rms = math.sqrt(sum(x * x for x in chunk) / max(1, len(chunk))) / 32768.0
        print(f"  {t:6.2f}s {rms:.3f} {'#' * int(rms * 50)}")

    # 2. Whisper word-level timestamps
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(wav), language="vi", word_timestamps=True, vad_filter=False)
    words = []
    print("\n--- WHISPER WORDS ---")
    for s in segs:
        print(f"SEG [{s.start + start_sec:6.2f} -> {s.end + start_sec:6.2f}]: {s.text.strip()}")
        for w in (s.words or []):
            words.append({
                "w": w.word.strip(),
                "s": round(w.start + start_sec, 3),
                "e": round(w.end + start_sec, 3),
            })
            print(f"  {w.start + start_sec:6.2f}-{w.end + start_sec:6.2f}  {w.word.strip()}")
    (PROJ / "_whisper_tet_g1.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    wav.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
