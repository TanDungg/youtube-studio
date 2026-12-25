# -*- coding: utf-8 -*-
"""Transcribe vocal sections of 'Chẳng Cần Nói Chia Tay' (03:53.20) with faster-whisper
using targeted section slices to avoid intro/interlude/outro hallucinations."""
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "Chang_Can_Noi_Chia_Tay_Namm.mp3"

SLICES = [
    ("v1_pc1", 25.5, 52.0,
     "Chiếc áo khoác em quên vẫn treo bên góc cửa. Bài hát em hay nghe anh chẳng dám mở nữa. "
     "Trời xanh đến thế mà lòng chẳng yên đâu. Người vừa quay đi sao anh nhớ thật lâu."),
    ("c1", 50.0, 79.0,
     "Hóa ra mình lạc nhau chẳng cần ai nói câu chia tay. Chỉ cần thôi hỏi thăm là đủ xa nhau cả tháng ngày. "
     "Cứ ngỡ rồi sẽ quên như một chiều nắng trôi qua mau. Ai ngờ khi đêm về vẫn nhớ nguyên nụ cười hôm nào."),
    ("v2_pc2", 100.5, 127.5,
     "Ảnh cũ vẫn trong máy anh chưa nỡ xóa đâu. Thấy em vui nơi khác lòng mừng mà hơi đau. "
     "Màn hình vẫn sáng chẳng còn thấy tin ai. Viết rồi lại xóa gửi hết cho ngày mai."),
    ("c2", 125.0, 152.5,
     "Hóa ra mình lạc nhau chẳng cần ai nói câu chia tay. Chỉ cần thôi hỏi thăm là đủ xa nhau cả tháng ngày. "
     "Cứ ngỡ rồi sẽ quên như một chiều nắng trôi qua mau. Ai ngờ khi đêm về vẫn nhớ nguyên nụ cười hôm nào."),
]

model = WhisperModel("medium", device="cpu", compute_type="int8")
all_sections = {}

for tag, st, en, prompt in SLICES:
    wav = PROJ / f"_tmp_slice_{tag}.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{st:.2f}", "-to", f"{en:.2f}",
            "-i", str(SRC),
            "-ac", "1", "-ar", "16000",
            str(wav),
        ],
        check=True,
    )
    segs, _ = model.transcribe(
        str(wav),
        language="vi",
        word_timestamps=True,
        initial_prompt=prompt,
        vad_filter=False,
    )
    words = []
    print(f"\n=== {tag} ({st:.1f}-{en:.1f}) ===")
    for seg in segs:
        sw = []
        for w in (seg.words or []):
            item = {"word": w.word.strip(), "start": round(st + w.start, 3), "end": round(st + w.end, 3)}
            words.append(item)
            sw.append(item)
        print(f"[{st + seg.start:6.2f} -> {st + seg.end:6.2f}] {seg.text.strip()}")
        if sw:
            print("  ", " | ".join(f"{x['word']}({x['start']:.2f}-{x['end']:.2f})" for x in sw))
    all_sections[tag] = words
    wav.unlink(missing_ok=True)

# Merge existing verified Bridge + Final Chorus slice
bridge_words = json.loads((PROJ / "_bridge_whisper.json").read_text(encoding="utf-8"))
all_sections["bridge_fc"] = [w for w in bridge_words if w["start"] < 204.5]

out = PROJ / "_full_sections_whisper.json"
out.write_text(json.dumps(all_sections, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSaved all sections to {out.name}")
