# -*- coding: utf-8 -*-
"""Rescue short clean slices for Tết Về Nhà Đi Con with condition_on_previous_text=False
so every single line (1..58) has exact word-level timestamps and zero Whisper hallucinations."""
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "Tết về nhà đi con.mp3"

SLICES = [
    ("v1", 12.5, 42.5,
     "Muộn lắm rồi còn ngồi tăng ca. Qua màn hình thấy gầy hơn tháng qua. "
     "Hỏi tới đâu cũng bảo không sao. Tắt máy rồi mẹ nhìn ba nghẹn ngào. "
     "Khoảng sân nhà chiều nay hửng nắng. Thiếu tiếng con nên góc nào cũng vắng. "
     "Tờ lịch tường mỏng dần từng ngày. Chưa năm nào mong Tết bằng năm nay."),
    ("v2", 99.0, 128.5,
     "Một năm trời trôi qua thật nhanh. Bao dự định dở dang nơi thị thành. "
     "Ngại họ hàng hỏi chuyện xa xôi. Nên chần chừ định ở lại vậy thôi. "
     "Tuổi đôi mươi bước đầu còn khó. Chuyện được thua ngoài đời ai chẳng có. "
     "Lời người dưng nghe rồi bỏ quên. Về nhà mình có ba mẹ kề bên."),
    ("pc2_c2a", 127.5, 155.5,
     "Đừng tự trách năm qua vất vả. Chưa để dành được nhiều tiền dư dả. "
     "Ngoài xã hội trăm thứ nặng vai. Về tới nhà chẳng cần gồng với ai. "
     "Con đi xa cốt để sống vững vàng. Ba mẹ đâu mong chờ chuyện giàu sang. "
     "Việc trong nhà sức ba mẹ vẫn còn. Đừng nghĩ nhiều, Tết về nhà đi con."),
    ("c2b", 154.5, 170.5,
     "Đâu cần mang quà cáp cho đủ đầy. Chỉ cần nghe tiếng cười lúc sum vầy. "
     "Nuôi con lớn đâu tính chuyện bạc tiền. Chỉ mong con trở về nhà bình yên."),
    ("br_fc1", 169.5, 201.5,
     "Tóc ba mẹ mỗi năm lại bạc màu. Chỉ sợ mai không còn kịp bên nhau. "
     "Đêm ba mươi cánh cổng vẫn khép hờ. Ánh đèn hiên ba mẹ vẫn đợi chờ. "
     "Con đi xa cốt để sống vững vàng. Ba mẹ đâu mong chờ chuyện giàu sang. "
     "Việc trong nhà sức ba mẹ vẫn còn. Đừng nghĩ nhiều, Tết về nhà đi con."),
    ("pc1_c1", 41.5, 85.0,
     "Đừng tự trách năm qua vất vả. Chưa để dành được nhiều tiền dư dả. "
     "Ngoài xã hội trăm thứ nặng vai. Về tới nhà chẳng cần gồng với ai. "
     "Con đi xa cốt để sống vững vàng. Ba mẹ đâu mong chờ chuyện giàu sang. "
     "Việc trong nhà sức ba mẹ vẫn còn. Đừng nghĩ nhiều, Tết về nhà đi con. "
     "Đâu cần mang quà cáp cho đủ đầy. Chỉ cần nghe tiếng cười lúc sum vầy. "
     "Nuôi con lớn đâu tính chuyện bạc tiền. Chỉ mong con trở về nhà bình yên."),
    ("fc2_out", 200.0, 252.0,
     "Đâu cần mang quà cáp cho đủ đầy. Chỉ cần nghe tiếng cười lúc sum vầy. "
     "Nuôi con lớn đâu tính chuyện bạc tiền. Chỉ mong con trở về nhà bình yên. "
     "Về sớm thu xếp lên đường. Về nghỉ ngơi giữa mái ấm yêu thương. "
     "Bữa cơm chiều mẹ nấu vẫn thơm ngon. Đừng nghĩ nhiều... Tết về nhà đi con. "
     "Tết về nhà... đi con."),
]

model = WhisperModel("medium", device="cpu", compute_type="int8")
res = {}
for tag, st, en, prompt in SLICES:
    wav = PROJ / f"_tmp_tr_{tag}.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{st:.2f}", "-to", f"{en:.2f}",
         "-i", str(SRC), "-ac", "1", "-ar", "16000", str(wav)],
        check=True,
    )
    segs, _ = model.transcribe(
        str(wav), language="vi", word_timestamps=True,
        initial_prompt=prompt, condition_on_previous_text=False, vad_filter=False,
    )
    ws = []
    print(f"\n=== {tag} ({st:.1f}-{en:.1f}) ===")
    for seg in segs:
        print(f"[{st + seg.start:6.2f} -> {st + seg.end:6.2f}] {seg.text.strip()}")
        for w in (seg.words or []):
            ws.append({"word": w.word.strip(), "start": round(st + w.start, 3), "end": round(st + w.end, 3)})
    res[tag] = ws
    wav.unlink(missing_ok=True)

out = PROJ / "_tet_rescued_whisper.json"
out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSaved {out.name}")
