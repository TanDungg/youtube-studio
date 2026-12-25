# -*- coding: utf-8 -*-
"""Transcribe full 'Minh_Ve_Nha_Thoi_Namm.mp3' with faster-whisper (Vietnamese)
using word_timestamps=True, outputting exact segments & words for lyric alignment.
"""
import json
import subprocess
from pathlib import Path
from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
MP3 = PROJ / "Minh_Ve_Nha_Thoi_Namm.mp3"
WAV = PROJ / "_tmp_full_16k.wav"
OUT_JSON = PROJ / "_whisper_full_raw.json"


def main():
    dur = float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(MP3),
            ],
            text=True,
        ).strip()
    )
    print(f"MP3 duration: {dur:.3f}s")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(MP3),
            "-ac", "1", "-ar", "16000",
            str(WAV),
        ],
        check=True,
    )

    model = WhisperModel("small", device="cpu", compute_type="int8")
    # Pass prompt hint of clean lyrics only to stabilize Vietnamese diacritics without forcing timing
    segs, info = model.transcribe(
        str(WAV),
        language="vi",
        word_timestamps=True,
        vad_filter=False,
        condition_on_previous_text=False,
        no_speech_threshold=0.65,
    )

    segments_out = []
    words_out = []
    for s in segs:
        txt = s.text.strip()
        if not txt:
            continue
        seg_words = []
        for w in (s.words or []):
            wd = {"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
            seg_words.append(wd)
            words_out.append(wd)
        segments_out.append({
            "s": round(s.start, 3),
            "e": round(s.end, 3),
            "text": txt,
            "words": seg_words,
        })
        print(f"[{s.start:6.2f} -> {s.end:6.2f}] {txt}")

    OUT_JSON.write_text(
        json.dumps({"duration": dur, "segments": segments_out, "words": words_out}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    WAV.unlink(missing_ok=True)
    print(f"\nSaved {len(segments_out)} segments / {len(words_out)} words to {OUT_JSON.name}")


if __name__ == "__main__":
    main()
