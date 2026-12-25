# -*- coding: utf-8 -*-
"""Extract Bridge -> woah -> Final Chorus slice and align word-level timestamps via faster-whisper."""
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "Chang_Can_Noi_Chia_Tay_Namm.mp3"
PROBE_WAV = PROJ / "_tmp_bridge_probe.wav"

START = 148.0
END = 212.0

subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{START:.2f}", "-to", f"{END:.2f}",
        "-i", str(SRC),
        "-ac", "1", "-ar", "16000",
        str(PROBE_WAV),
    ],
    check=True,
)

prompt = (
    "Nếu sau này gặp lại giữa trăm người qua. "
    "Mình chẳng cần gọi tên, chỉ khẽ chào rồi xa. "
    "Dẫu tim anh còn nhớ một người từng rất thương. "
    "Chúc em luôn bình yên trên những chặng đường. "
    "Hóa ra mình lạc nhau, chẳng cần ai nói câu chia tay. "
    "Chỉ cần thôi hỏi thăm, là đủ xa nhau cả tháng ngày. "
    "Cứ ngỡ rồi sẽ quên, như một chiều nắng trôi qua mau. "
    "Ai ngờ khi đêm về, vẫn nhớ nguyên nụ cười hôm nào."
)

model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    str(PROBE_WAV),
    language="vi",
    word_timestamps=True,
    initial_prompt=prompt,
    vad_filter=False,
)

words_out = []
for seg in segments:
    seg_words = []
    for w in (seg.words or []):
        item = {
            "word": w.word.strip(),
            "start": round(START + w.start, 3),
            "end": round(START + w.end, 3),
        }
        seg_words.append(item)
        words_out.append(item)
    print(f"[{START + seg.start:6.2f} -> {START + seg.end:6.2f}] {seg.text.strip()}")
    if seg_words:
        print("   ", " | ".join(f"{x['word']}({x['start']:.2f}-{x['end']:.2f})" for x in seg_words))

out_json = PROJ / "_bridge_whisper.json"
out_json.write_text(json.dumps(words_out, ensure_ascii=False, indent=2), encoding="utf-8")
PROBE_WAV.unlink(missing_ok=True)
print(f"Saved {len(words_out)} words to {out_json.name}")
