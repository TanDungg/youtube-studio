# -*- coding: utf-8 -*-
"""Build clean monotonic _aligned_full_mv.json (49 balanced rolling lines)
from verified faster-whisper outputs."""
import json
from pathlib import Path

PROJ = Path(__file__).resolve().parent
sec = json.loads((PROJ / "_full_sections_whisper.json").read_text(encoding="utf-8"))

def slice_words(key, i0, i1):
    return sec[key][i0:i1]

def mk_line(key, i0, i1, text_override=None, is_hook=False, word_override=None):
    ws = word_override if word_override is not None else slice_words(key, i0, i1)
    tokens = text_override.split() if text_override else [w["word"].strip(".,?!") for w in ws]
    assert len(tokens) == len(ws), f"Token mismatch {tokens} vs {[w['word'] for w in ws]}"
    words = [{"w": t, "s": float(w["start"]), "e": float(w["end"])} for t, w in zip(tokens, ws)]
    return {"text": " ".join(tokens), "is_hook": is_hook, "words": words}

# Exact verified index slices
# v1_pc1 (38 words):
#  0..4  Chiếc áo khoác em quên (5)
#  5..9  vẫn treo bên góc cửa (5)
# 10..14 Bài hát em hay nghe (5)
# 15..19 anh chẳng dám mở nữa (5)
# 20..23 Trời xanh đến thế (4)
# 24..28 mà lòng chẳng yên đâu (5)
# 29..32 Người vừa quay đi (4)
# 33..37 sao anh nhớ thật lâu (5)
#
# c1 / c2 (48 words):
#  0..4  Hóa ra mình lạc nhau (5)
#  5..11 chẳng cần ai nói câu chia tay (7)
# 12..16 Chỉ cần thôi hỏi thăm (5)
# 17..23 là đủ xa nhau cả tháng ngày (7)
# 24..28 Cứ ngỡ rồi sẽ quên (5)
# 29..35 như một chiều nắng trôi qua mau (7)
# 36..40 Ai ngờ khi đêm về (5)
# 41..47 vẫn nhớ nguyên nụ cười hôm nào (7)
#
# v2_pc2 (first 38 valid words, ignore trailing hallucination after idx 37):
#  0..4  Ảnh cũ vẫn trong máy (5)
#  5..9  anh chưa nỡ xóa đâu (5)
# 10..14 Thấy em vui nơi khác (5)
# 15..19 lòng mừng mà hơi đau (5)
# 20..23 Màn hình vẫn sáng (4)
# 24..28 chẳng còn thấy tin ai (5)
# 29..32 Viết rồi lại xóa (4)
# 33..37 gửi hết cho ngày mai (5)
#
# bridge_fc (86 words: 0..37 Bridge, 38..85 Final Chorus)

lines = [
    # Verse 1 + Pre-Chorus 1
    mk_line("v1_pc1", 0, 5, "Chiếc áo khoác em quên"),
    mk_line("v1_pc1", 5, 10, "Vẫn treo bên góc cửa"),
    mk_line("v1_pc1", 10, 15, "Bài hát em hay nghe"),
    mk_line("v1_pc1", 15, 20, "Anh chẳng dám mở nữa"),
    mk_line("v1_pc1", 20, 24, "Trời xanh đến thế..."),
    mk_line("v1_pc1", 24, 29, "Mà lòng chẳng yên đâu"),
    mk_line("v1_pc1", 29, 33, "Người vừa quay đi..."),
    mk_line("v1_pc1", 33, 38, "Sao anh nhớ thật lâu"),

    # Chorus 1
    mk_line("c1", 0, 5, "Hóa ra mình lạc nhau", is_hook=True),
    mk_line("c1", 5, 12, "Chẳng cần ai nói câu chia tay", is_hook=True),
    mk_line("c1", 12, 17, "Chỉ cần thôi hỏi thăm"),
    mk_line("c1", 17, 24, "Là đủ xa nhau cả tháng ngày"),
    mk_line("c1", 24, 29, "Cứ ngỡ rồi sẽ quên"),
    mk_line("c1", 29, 36, "Như một chiều nắng trôi qua mau"),
    mk_line("c1", 36, 41, "Ai ngờ khi đêm về"),
    mk_line("c1", 41, 48, "Vẫn nhớ nguyên nụ cười hôm nào", is_hook=True),

    # Verse 2 + Pre-Chorus 2
    mk_line("v2_pc2", 0, 5, "Ảnh cũ vẫn trong máy"),
    mk_line("v2_pc2", 5, 10, "Anh chưa nỡ xóa đâu"),
    mk_line("v2_pc2", 10, 15, "Thấy em vui nơi khác"),
    mk_line("v2_pc2", 15, 20, "Lòng mừng... mà hơi đau"),
    mk_line("v2_pc2", 20, 24, "Màn hình vẫn sáng..."),
    mk_line("v2_pc2", 24, 29, "Chẳng còn thấy tin ai"),
    mk_line("v2_pc2", 29, 33, "Viết rồi lại xóa..."),
    mk_line("v2_pc2", 33, 38, "Gửi hết cho ngày mai"),

    # Chorus 2
    mk_line("c2", 0, 5, "Hóa ra mình lạc nhau", is_hook=True),
    mk_line("c2", 5, 12, "Chẳng cần ai nói câu chia tay", is_hook=True),
    mk_line("c2", 12, 17, "Chỉ cần thôi hỏi thăm"),
    mk_line("c2", 17, 24, "Là đủ xa nhau cả tháng ngày"),
    mk_line("c2", 24, 29, "Cứ ngỡ rồi sẽ quên"),
    mk_line("c2", 29, 36, "Như một chiều nắng trôi qua mau"),
    mk_line("c2", 36, 41, "Ai ngờ khi đêm về"),
    mk_line("c2", 41, 48, "Vẫn nhớ nguyên nụ cười hôm nào", is_hook=True),

    # Bridge + Woah peak
    mk_line("bridge_fc", 0, 5, "Nếu sau này gặp lại"),
    mk_line("bridge_fc", 5, 9, "Giữa trăm người qua"),
    mk_line("bridge_fc", 9, 14, "Mình chẳng cần gọi tên"),
    mk_line("bridge_fc", 14, 19, "Chỉ khẽ chào rồi xa"),
    mk_line("bridge_fc", 19, 24, "Dẫu tim anh còn nhớ"),
    mk_line("bridge_fc", 24, 29, "Một người từng rất thương"),
    mk_line("bridge_fc", 29, 34, "Chúc em luôn bình yên"),
    mk_line("bridge_fc", 34, 38, "Trên những chặng đường...", is_hook=True),
    {"text": "Woah...", "is_hook": True, "words": [{"w": "Woah...", "s": 175.60, "e": 178.48}]},

    # Final Chorus
    mk_line("bridge_fc", 38, 43, "Hóa ra mình lạc nhau", is_hook=True),
    mk_line("bridge_fc", 43, 50, "Chẳng cần ai nói câu chia tay", is_hook=True),
    mk_line("bridge_fc", 50, 55, "Chỉ cần thôi hỏi thăm"),
    mk_line("bridge_fc", 55, 62, "Là đủ xa nhau cả tháng ngày"),
    mk_line("bridge_fc", 62, 67, "Cứ ngỡ rồi sẽ quên"),
    mk_line("bridge_fc", 67, 74, "Như một chiều nắng trôi qua mau"),
    mk_line("bridge_fc", 74, 79, "Ai ngờ khi đêm về"),
    mk_line("bridge_fc", 79, 86, "Vẫn nhớ nguyên nụ cười hôm nào", is_hook=True),
]

out = {"duration": 233.20, "lines": lines}
(PROJ / "_aligned_full_mv.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

# Sanity check monotonic ordering
for i, ln in enumerate(lines):
    s, e = ln["words"][0]["s"], ln["words"][-1]["e"]
    assert e > s, f"Bad line {i}: {ln}"
    if i > 0:
        ps = lines[i - 1]["words"][0]["s"]
        assert s > ps, f"Non-monotonic line {i}: {s} <= {ps}"
print(f"OK! Wrote _aligned_full_mv.json with {len(lines)} clean monotonic lines.")
for i in [0, 7, 8, 15, 16, 24, 32, 40, 41, 48]:
    print(f"  L{i+1:02d} [{lines[i]['words'][0]['s']:6.2f} -> {lines[i]['words'][-1]['e']:6.2f}] {lines[i]['text']}")
