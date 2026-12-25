# -*- coding: utf-8 -*-
"""Assemble verified monotonic _aligned_full_tet.json (58 clean lines) for 'Tết Về Nhà Đi Con'.
Fixes the old 03:35 lyric typo: 'Về sớm thu xếp lên đường' (was 'Đặt vé sớm...')."""
import json
from pathlib import Path

PROJ = Path(__file__).resolve().parent
d = json.loads((PROJ / "_tet_rescued_whisper.json").read_text(encoding="utf-8"))

def mk(key, i0, i1, text, is_hook=False):
    ws = d[key][i0:i1]
    tokens = text.split()
    assert len(tokens) == len(ws), f"{key}[{i0}:{i1}] len mismatch: {len(tokens)} vs {len(ws)} ({[w['word'] for w in ws]})"
    return {
        "text": text,
        "is_hook": is_hook,
        "words": [{"w": t, "s": float(w["start"]), "e": float(w["end"])} for t, w in zip(tokens, ws)],
    }

lines = [
    # Verse 1 (8 lines)
    mk("v1a", 0, 7, "Muộn lắm rồi còn ngồi tăng ca"),
    mk("v1a", 7, 15, "Qua màn hình thấy gầy hơn tháng qua"),
    mk("v1a", 15, 22, "Hỏi tới đâu cũng bảo không sao"),
    mk("v1a", 22, 30, "Tắt máy rồi mẹ nhìn ba nghẹn ngào"),
    mk("v1b", 0, 7, "Khoảng sân nhà chiều nay hửng nắng"),
    mk("v1b", 7, 15, "Thiếu tiếng con nên góc nào cũng vắng"),
    mk("v1b", 15, 22, "Tờ lịch tường mỏng dần từng ngày"),
    mk("v1b", 22, 30, "Chưa năm nào mong Tết bằng năm nay"),

    # Pre-Chorus 1 (4 lines)
    mk("pc1_c1", 0, 7, "Đừng tự trách năm qua vất vả"),
    mk("pc1_c1", 7, 15, "Chưa để dành được nhiều tiền dư dả"),
    mk("pc1_c1", 15, 22, "Ngoài xã hội trăm thứ nặng vai"),
    mk("pc1_c1", 22, 30, "Về tới nhà chẳng cần gồng với ai", is_hook=True),

    # Chorus 1 (8 lines)
    mk("pc1_c1", 30, 38, "Con đi xa cốt để sống vững vàng"),
    mk("pc1_c1", 38, 46, "Ba mẹ đâu mong chờ chuyện giàu sang"),
    mk("pc1_c1", 46, 54, "Việc trong nhà sức ba mẹ vẫn còn"),
    mk("pc1_c1", 54, 62, "Đừng nghĩ nhiều, Tết về nhà đi con", is_hook=True),
    mk("pc1_c1", 62, 70, "Đâu cần mang quà cáp cho đủ đầy"),
    mk("pc1_c1", 70, 78, "Chỉ cần nghe tiếng cười lúc sum vầy"),
    mk("pc1_c1", 78, 86, "Nuôi con lớn đâu tính chuyện bạc tiền"),
    mk("pc1_c1", 86, 94, "Chỉ mong con trở về nhà bình yên", is_hook=True),

    # Verse 2 (8 lines)
    mk("v2", 0, 7, "Một năm trời trôi qua thật nhanh"),
    mk("v2", 7, 15, "Bao dự định dở dang nơi thị thành"),
    mk("v2", 15, 22, "Ngại họ hàng hỏi chuyện xa xôi"),
    mk("v2", 22, 30, "Nên chần chừ định ở lại vậy thôi"),
    mk("v2", 30, 37, "Tuổi đôi mươi bước đầu còn khó"),
    mk("v2", 37, 45, "Chuyện được thua ngoài đời ai chẳng có"),
    mk("v2", 45, 52, "Lời người dưng nghe rồi bỏ quên"),
    mk("v2", 52, 60, "Về nhà mình có ba mẹ kề bên"),

    # Pre-Chorus 2 (4 lines)
    mk("pc2_c2a", 0, 7, "Đừng tự trách năm qua vất vả"),
    mk("pc2_c2a", 7, 15, "Chưa để dành được nhiều tiền dư dả"),
    mk("pc2_c2a", 15, 22, "Ngoài xã hội trăm thứ nặng vai"),
    mk("pc2_c2a", 22, 30, "Về tới nhà chẳng cần gồng với ai", is_hook=True),

    # Chorus 2 (8 lines)
    mk("pc2_c2a", 30, 38, "Con đi xa cốt để sống vững vàng"),
    mk("pc2_c2a", 38, 46, "Ba mẹ đâu mong chờ chuyện giàu sang"),
    mk("pc2_c2a", 46, 54, "Việc trong nhà sức ba mẹ vẫn còn"),
    mk("pc2_c2a", 54, 62, "Đừng nghĩ nhiều, Tết về nhà đi con", is_hook=True),
    mk("c2b", 0, 8, "Đâu cần mang quà cáp cho đủ đầy"),
    mk("c2b", 8, 16, "Chỉ cần nghe tiếng cười lúc sum vầy"),
    mk("c2b", 16, 24, "Nuôi con lớn đâu tính chuyện bạc tiền"),
    mk("c2b", 24, 32, "Chỉ mong con trở về nhà bình yên", is_hook=True),

    # Bridge (4 lines)
    mk("br_fc1", 0, 8, "Tóc ba mẹ mỗi năm lại bạc màu"),
    mk("br_fc1", 8, 16, "Chỉ sợ mai không còn kịp bên nhau"),
    mk("br_fc1", 16, 24, "Đêm ba mươi cánh cổng vẫn khép hờ"),
    mk("br_fc1", 24, 32, "Ánh đèn hiên ba mẹ vẫn đợi chờ"),

    # Final Chorus (8 lines)
    mk("br_fc1", 32, 40, "Con đi xa cốt để sống vững vàng"),
    mk("br_fc1", 40, 48, "Ba mẹ đâu mong chờ chuyện giàu sang"),
    mk("br_fc1", 48, 56, "Việc trong nhà sức ba mẹ vẫn còn"),
    mk("br_fc1", 56, 64, "Đừng nghĩ nhiều, Tết về nhà đi con", is_hook=True),
    mk("fc2_out", 0, 8, "Đâu cần mang quà cáp cho đủ đầy"),
    mk("fc2_out", 8, 16, "Chỉ cần nghe tiếng cười lúc sum vầy"),
    mk("fc2_out", 16, 24, "Nuôi con lớn đâu tính chuyện bạc tiền"),
    mk("fc2_out", 24, 32, "Chỉ mong con trở về nhà bình yên", is_hook=True),

    # Coda / Outro (6 lines — Line 53 FIXED to 'Về sớm thu xếp lên đường'!)
    mk("fc2_out", 32, 38, "Về sớm thu xếp lên đường"),
    mk("fc2_out", 38, 46, "Về nghỉ ngơi giữa mái ấm yêu thương"),
    mk("fc2_out", 46, 54, "Bữa cơm chiều mẹ nấu vẫn thơm ngon"),
    mk("fc2_out", 54, 57, "Đừng nghĩ nhiều...", is_hook=True),
    mk("fc2_out", 57, 62, "Tết về nhà đi con", is_hook=True),
    mk("fc2_out", 62, 67, "Tết về nhà... đi con.", is_hook=True),
]

out = {"duration": 264.40, "lines": lines}
(PROJ / "_aligned_full_tet.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

for i, ln in enumerate(lines):
    s, e = ln["words"][0]["s"], ln["words"][-1]["e"]
    assert e > s, f"Bad line {i}: {ln}"
    if i > 0:
        ps = lines[i - 1]["words"][0]["s"]
        assert s > ps, f"Non-monotonic line {i}: {s} <= {ps}"

print(f"OK! Wrote _aligned_full_tet.json with {len(lines)} clean monotonic lines.")
for idx in (0, 4, 8, 15, 20, 40, 52, 56, 57):
    print(f"  L{idx+1:02d} [{lines[idx]['words'][0]['s']:6.2f} -> {lines[idx]['words'][-1]['e']:6.2f}] {lines[idx]['text']}")
