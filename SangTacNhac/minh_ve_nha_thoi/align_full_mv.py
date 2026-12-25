# -*- coding: utf-8 -*-
"""Align all sung lines & exact word timestamps of 'Minh_Ve_Nha_Thoi_Namm.mp3'
using faster-whisper + targeted Verse 1 rescue + monotonic DP syllable alignment.
"""
import json
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
MP3 = PROJ / "Minh_Ve_Nha_Thoi_Namm.mp3"
RAW_JSON = PROJ / "_whisper_full_raw.json"
OUT_ALIGNED = PROJ / "_aligned_full_mv.json"

# Exact verified lyrics matching the real sung performance (is_hook, text)
# Grouped with section boundaries so DP alignment can stay razor-accurate inside each window.
SECTIONS = [
    ("verse1_a", 15.0, 33.2, [
        (False, "Này em ơi, sao hôm nay xinh thế"),
        (False, "Làm tim anh cứ lỡ nhịp say mê"),
        (False, "Từ xa kia, em dịu dàng bước tới"),
        (False, "Lặng nhìn em... anh chẳng nói nên lời"),
    ]),
    ("verse1_b_pre", 32.5, 64.9, [
        (False, "Nhớ khi xưa anh thường hay ngẩn ngơ"),
        (False, "Chờ một tin nhắn đến tận khuya cơ"),
        (False, "Ai ngờ đâu cô bé hay hờn dỗi"),
        (False, "Nay đã là... cô dâu của anh rồi"),
        (False, "Vậy là hết những chiều đưa đón"),
        (False, "Chẳng còn đứng ngóng theo lối em về"),
        (False, "Bao nhiêu mong chờ tháng năm qua"),
        (True,  "Chỉ để hôm nay... đón em về nhà"),
    ]),
    ("chorus1", 64.5, 99.5, [
        (False, "Mình chung lối, mình chung đôi"),
        (True,  "Từ hôm nay về chung một nhà"),
        (False, "Nghe tim đập, cứ bồi hồi"),
        (False, "Như lần đầu gặp em đó mà"),
        (False, "Chẳng cần nói lời hoa mỹ"),
        (False, "Chỉ thương em từng chút thôi"),
        (False, "Chỉ cần thấy em cười mỗi ngày"),
        (True,  "Là anh hạnh phúc lắm rồi"),
        (False, "Mình chung bước, mình chung hướng"),
        (False, "Từ hôm nay hết rồi đợi chờ"),
        (False, "Sớm thức giấc, tối quay về"),
        (False, "Thấy lòng này vui đến không ngờ"),
        (False, "Dẫu mai sau dòng đời vội vã"),
        (False, "Vẫn có nơi thuộc về đôi ta"),
        (False, "Gọi tên em giữa bao tiếng cười..."),
        (True,  "Này em ơi, mình về nhà thôi"),
    ]),
    ("verse2", 112.5, 145.0, [
        (False, "Kìa bao nhiêu ánh mắt đang nhìn theo"),
        (False, "Tiếng vỗ tay rộn ràng khắp mọi nơi"),
        (False, "Nghe trong tim bao cảm xúc dâng trào"),
        (False, "Giây phút này thật đẹp biết bao"),
        (False, "Có lẽ anh là người may mắn nhất"),
        (False, "Khi gặp được em giữa cuộc đời chơi vơi"),
        (False, "Gửi hết yêu thương vào khoảnh khắc này"),
        (True,  "Lại gần anh... mình đan chặt bàn tay"),
    ]),
    ("chorus2", 144.6, 179.5, [
        (False, "Mình chung lối, mình chung đôi"),
        (True,  "Từ hôm nay về chung một nhà"),
        (False, "Nghe tim đập, cứ bồi hồi"),
        (False, "Như lần đầu gặp em đó mà"),
        (False, "Chẳng cần nói lời hoa mỹ"),
        (False, "Chỉ thương em từng chút thôi"),
        (False, "Chỉ cần thấy em cười mỗi ngày"),
        (True,  "Là anh hạnh phúc lắm rồi"),
        (False, "Mình chung bước, mình chung hướng"),
        (False, "Từ hôm nay hết rồi đợi chờ"),
        (False, "Sớm thức giấc, tối quay về"),
        (False, "Thấy lòng này vui đến không ngờ"),
        (False, "Dẫu mai sau dòng đời vội vã"),
        (False, "Vẫn có nơi thuộc về đôi ta"),
        (False, "Gọi tên em giữa bao tiếng cười..."),
        (True,  "Này em ơi, mình về nhà thôi"),
    ]),
    ("bridge", 179.8, 198.0, [
        (False, "Nếu có một điều ước cho mai sau"),
        (False, "Chỉ mong mình mãi ở bên nhau"),
        (False, "Dẫu cho năm tháng có qua mau"),
        (True,  "Vẫn yêu em... như phút ban đầu"),
    ]),
    ("final_chorus", 198.8, 236.0, [
        (False, "Mình chung lối, mình chung đôi"),
        (True,  "Từ hôm nay về chung một nhà"),
        (False, "Nghe tim đập, cứ bồi hồi"),
        (False, "Như lần đầu gặp em đó mà"),
        (False, "Chẳng cần nói lời hoa mỹ"),
        (False, "Chỉ thương em từng chút thôi"),
        (False, "Chỉ cần thấy em cười mỗi ngày"),
        (True,  "Là anh hạnh phúc lắm rồi"),
        (False, "Mình chung bước, mình chung hướng"),
        (False, "Từ hôm nay hết rồi đợi chờ"),
        (False, "Sớm thức giấc, tối quay về"),
        (False, "Thấy lòng này vui đến không ngờ"),
        (False, "Dẫu mai sau dòng đời vội vã"),
        (False, "Vẫn có nơi thuộc về đôi ta"),
        (False, "Gọi tên em giữa bao tiếng cười..."),
        (True,  "Này em ơi, mình về nhà thôi"),
    ]),
    ("outro_vocal", 246.0, 252.0, [
        (True,  "Này em ơi... mình về nhà thôi"),
    ]),
]


def strip_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def tokenize(text: str):
    return re.findall(r"[a-z0-9]+", strip_accents(text).lower())


def word_sim(a: str, b: str) -> float:
    return 1.0 if a == b else SequenceMatcher(None, a, b).ratio()


def align_section(lines, hyp_words, sec_start, sec_end):
    # Flatten display words & normalized tokens
    ref_display = []  # (line_idx, display_word, norm_tok)
    line_ranges = []
    for li, (is_hook, text) in enumerate(lines):
        st_i = len(ref_display)
        for dw in text.split():
            toks = tokenize(dw)
            nt = toks[0] if toks else ""
            ref_display.append((li, dw, nt))
        line_ranges.append((st_i, len(ref_display)))

    # Filter whisper words inside window
    hw = [w for w in hyp_words if w["e"] >= sec_start and w["s"] <= sec_end]
    N = len(ref_display)
    M = len(hw)
    if M < 2:
        step = (sec_end - sec_start) / max(1, len(lines))
        out = []
        for li, (is_hook, text) in enumerate(lines):
            dws = text.split()
            ls = sec_start + li * step
            le = ls + step * 0.92
            ws = []
            ws_step = (le - ls) / max(1, len(dws))
            for k, dw in enumerate(dws):
                ws.append({"w": dw, "s": round(ls + k * ws_step, 3), "e": round(ls + (k + 1) * ws_step, 3)})
            out.append({"is_hook": is_hook, "text": text, "words": ws})
        return out

    ref_norm = [x[2] for x in ref_display]
    hyp_norm = [tokenize(w["w"])[0] if tokenize(w["w"]) else "" for w in hw]

    # Needleman-Wunsch DP
    dp = [[0.0] * (M + 1) for _ in range(N + 1)]
    bt = [[0] * (M + 1) for _ in range(N + 1)]
    gap_r, gap_h = -0.35, -0.22
    for i in range(1, N + 1):
        dp[i][0] = i * gap_r
        bt[i][0] = 2
    for j in range(1, M + 1):
        dp[0][j] = j * gap_h
        bt[0][j] = 3

    for i in range(1, N + 1):
        rw = ref_norm[i - 1]
        for j in range(1, M + 1):
            hh = hyp_norm[j - 1]
            if rw and hh and rw == hh:
                sc = 1.8
            elif rw and hh and rw[0] == hh[0]:
                sim = word_sim(rw, hh)
                sc = 1.3 * sim if sim >= 0.45 else -0.2
            else:
                sim = word_sim(rw, hh)
                sc = 1.1 * sim if sim >= 0.6 else -0.45
            vd = dp[i - 1][j - 1] + sc
            vu = dp[i - 1][j] + gap_r
            vl = dp[i][j - 1] + gap_h
            if vd >= vu and vd >= vl:
                dp[i][j] = vd; bt[i][j] = 1
            elif vu >= vl:
                dp[i][j] = vu; bt[i][j] = 2
            else:
                dp[i][j] = vl; bt[i][j] = 3

    # Backtrack mapping ref_idx -> hyp_idx
    mapping = [None] * N
    i, j = N, M
    while i > 0 and j > 0:
        mv = bt[i][j]
        if mv == 1:
            mapping[i - 1] = j - 1
            i -= 1; j -= 1
        elif mv == 2:
            i -= 1
        else:
            j -= 1

    # Assign raw word times from matched anchors, then interpolate smoothly for unmatched words
    word_s = [None] * N
    word_e = [None] * N
    for idx in range(N):
        hj = mapping[idx]
        if hj is not None:
            word_s[idx] = float(hw[hj]["s"])
            word_e[idx] = max(word_s[idx] + 0.08, float(hw[hj]["e"]))

    # Interpolate any missing words linearly between anchored neighbors
    for idx in range(N):
        if word_s[idx] is not None:
            continue
        p = idx - 1
        while p >= 0 and word_s[p] is None:
            p -= 1
        q = idx + 1
        while q < N and word_s[q] is None:
            q += 1
        if p >= 0 and q < N:
            t0, t1 = word_e[p], word_s[q]
            if t1 <= t0:
                t1 = t0 + 0.25 * (q - p)
            step = (t1 - t0) / (q - p)
            word_s[idx] = t0 + (idx - p - 1) * step
            word_e[idx] = word_s[idx] + max(0.10, step)
        elif p >= 0:
            word_s[idx] = word_e[p] + (idx - p - 1) * 0.28
            word_e[idx] = word_s[idx] + 0.26
        elif q < N:
            word_e[idx] = word_s[q] - (q - idx - 1) * 0.28
            word_s[idx] = max(sec_start, word_e[idx] - 0.26)
        else:
            word_s[idx] = sec_start + idx * 0.30
            word_e[idx] = word_s[idx] + 0.28

    # Enforce strict monotonic non-decreasing starts and sensible min/max durations
    for idx in range(N):
        if idx > 0 and word_s[idx] < word_s[idx - 1] + 0.06:
            word_s[idx] = word_s[idx - 1] + 0.06
        if word_e[idx] < word_s[idx] + 0.08:
            word_e[idx] = word_s[idx] + 0.08
        if word_e[idx] - word_s[idx] > 1.8:
            word_e[idx] = word_s[idx] + 0.85

    out = []
    for li, (is_hook, text) in enumerate(lines):
        st_i, en_i = line_ranges[li]
        ws = []
        for idx in range(st_i, en_i):
            ws.append({
                "w": ref_display[idx][1],
                "s": round(word_s[idx], 3),
                "e": round(word_e[idx], 3),
            })
        out.append({"is_hook": is_hook, "text": text, "words": ws})
    return out


def main():
    raw_data = json.loads(RAW_JSON.read_text(encoding="utf-8"))
    duration = float(raw_data["duration"])
    all_words = [w for w in raw_data["words"] if w["s"] >= 29.8 and w["s"] < 252.0]

    # Rescue Verse 1 lines 1-4 (15.0s -> 33.0s) with targeted Whisper prompt
    wav_v1 = PROJ / "_tmp_v1_16k.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", "15.0", "-t", "18.0", "-i", str(MP3), "-ac", "1", "-ar", "16000", str(wav_v1)],
        check=True,
    )
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(
        str(wav_v1), language="vi", word_timestamps=True, vad_filter=False,
        initial_prompt="Này em ơi sao hôm nay xinh thế. Làm tim anh cứ lỡ nhịp say mê. Từ xa kia em dịu dàng bước tới. Lặng nhìn em anh chẳng nói nên lời."
    )
    v1_words = []
    print("=== VERSE 1 RESCUE ===")
    for s in segs:
        print(f"  [{s.start + 15:5.2f} -> {s.end + 15:5.2f}] {s.text.strip()}")
        for w in (s.words or []):
            v1_words.append({"w": w.word.strip(), "s": round(w.start + 15.0, 3), "e": round(w.end + 15.0, 3)})
    wav_v1.unlink(missing_ok=True)

    # Combine words by section
    aligned_lines = []
    for name, s0, s1, lines in SECTIONS:
        src_words = v1_words if name == "verse1_a" else all_words
        sec_out = align_section(lines, src_words, s0, s1)
        print(f"\n=== SECTION: {name} ===")
        for item in sec_out:
            ws = item["words"]
            print(f"  [{ws[0]['s']:6.2f} -> {ws[-1]['e']:6.2f}] {'*' if item['is_hook'] else ' '} {item['text']}")
            item["section"] = name
            aligned_lines.append(item)

    OUT_ALIGNED.write_text(
        json.dumps({"duration": duration, "lines": aligned_lines}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\nSaved {len(aligned_lines)} aligned lines to {OUT_ALIGNED.name}")


if __name__ == "__main__":
    main()
