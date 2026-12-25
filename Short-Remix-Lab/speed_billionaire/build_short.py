import json
import subprocess as sp
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from piper import PiperVoice, SynthesisConfig

OUT_DIR = Path(__file__).resolve().parent
WORK_DIR = OUT_DIR / "work"
SRC_VIDEO = Path(
    r"C:\Users\admin\.gemini\antigravity\brain\ee167c08-209f-401b-93ce-c73cd371da32\.user_uploaded\media_1797998060207_56636b82.mp4"
)
FONTS_DIR = Path(r"d:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts")
VOICES_DIR = Path(r"d:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\voices")
SFX_BOOM = Path(r"d:\YouTube-Studio\Voxel-Studio\Snack-Trouble\sfx\stickman\boom.wav")
SFX_WHOOSH = Path(r"d:\YouTube-Studio\Voxel-Studio\Snack-Trouble\sfx\stickman\whoosh.wav")

SR = 48000
FPS = 30


def wav_dur(p: Path) -> float:
    out = sp.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
        text=True,
    ).strip()
    return float(out)


def read_wav_stereo(p: Path) -> np.ndarray:
    with wave.open(str(p), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    if sr != SR or ch != 2:
        conv = WORK_DIR / f"_conv_{p.stem}.wav"
        sp.run(["ffmpeg", "-y", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), str(conv)], check=True)
        with wave.open(str(conv), "rb") as wf:
            ch = wf.getnchannels()
            raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return arr.reshape(-1, ch)[:, :2]


def write_wav_stereo(p: Path, arr: np.ndarray):
    clipped = np.clip(arr, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(p), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def synth_piper_tts(voice: PiperVoice, syn_cfg: SynthesisConfig, text: str, raw_wav: Path, clean_wav: Path):
    with wave.open(str(raw_wav), "wb") as wf:
        voice.synthesize_wav(text, wf, syn_config=syn_cfg)
    sp.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af",
            "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,"
            "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
            "highpass=f=75,equalizer=f=185:width_type=o:width=1.2:g=2.5,"
            "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
            "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,aresample=48000",
            "-ac", "2", "-c:a", "pcm_s16le", str(clean_wav),
        ],
        check=True,
    )


def align_clean_words(whisper_model: WhisperModel, wav_path: Path, clean_display_words: list[str]) -> list[tuple[float, float, str]]:
    """Use faster-whisper word timestamps and align them cleanly onto display words."""
    segs, _ = whisper_model.transcribe(str(wav_path), language="vi", word_timestamps=True)
    w_words = []
    for s in segs:
        for w in (s.words or []):
            w_words.append((float(w.start), float(w.end)))
    n_clean = len(clean_display_words)
    if len(w_words) == n_clean and n_clean > 0:
        return [(w_words[i][0], w_words[i][1], clean_display_words[i]) for i in range(n_clean)]

    # Fallback proportional mapping inside total spoken span
    t0 = w_words[0][0] if w_words else 0.0
    t1 = w_words[-1][1] if w_words else wav_dur(wav_path)
    weights = [max(2, len(w)) for w in clean_display_words]
    wsum = sum(weights)
    cur = t0
    out = []
    for word, wt in zip(clean_display_words, weights):
        dur = (t1 - t0) * (wt / wsum)
        out.append((cur, cur + dur, word))
        cur += dur
    return out


def chunk_words(word_items: list[tuple[float, float, str]], max_words: int = 3, max_chars: int = 19) -> list[list[tuple[float, float, str]]]:
    """Group timed words into punchy short phrases that fit cleanly on 1 giant line."""
    chunks: list[list[tuple[float, float, str]]] = []
    cur: list[tuple[float, float, str]] = []
    for item in word_items:
        cur_txt = " ".join(x[2] for x in cur)
        cand_txt = (cur_txt + " " + item[2]).strip()
        if cur and (len(cur) >= max_words or len(cand_txt) > max_chars):
            chunks.append(cur)
            cur = [item]
        else:
            cur.append(item)
            # Break immediately after sentence punctuation for crisp rhythm
            if item[2][-1] in ".?!," and len(cur) >= 2:
                chunks.append(cur)
                cur = []
    if cur:
        chunks.append(cur)
    return chunks


def emit_word_pop_events(
    chunks: list[list[tuple[float, float, str]]],
    base_t: float,
    style: str,
    highlight_hex: str = "&H001AD2FF&",
    normal_hex: str = "&H00FFFFFF&",
) -> list[tuple[float, float, str, str]]:
    """Emit ASS events where each word pops and highlights yellow as it is spoken."""
    events: list[tuple[float, float, str, str]] = []
    for ci, ch in enumerate(chunks):
        chunk_end = ch[-1][1] + 0.08
        if ci + 1 < len(chunks):
            next_start = chunks[ci + 1][0][0]
            if next_start - ch[-1][1] < 0.25:
                chunk_end = next_start
        for wi, (ws, we, _) in enumerate(ch):
            ev_start = base_t + ws
            ev_end = base_t + (ch[wi + 1][0] if wi + 1 < len(ch) else chunk_end)
            if ev_end <= ev_start:
                ev_end = ev_start + 0.06
            parts = []
            for idx, (_, _, word) in enumerate(ch):
                up_word = word.upper()
                if idx == wi:
                    parts.append(f"{{\\c{highlight_hex}\\fscx114\\fscy114}}{up_word}{{\\c{normal_hex}\\fscx100\\fscy100}}")
                else:
                    parts.append(up_word)
            events.append((ev_start, ev_end, style, " ".join(parts)))
    return events


def build_trap_beat(total_sec: float, drop_at: float) -> np.ndarray:
    """Synthesize a clean, punchy 128 BPM Trap/Hip-Hop commentary beat with a pre-punchline stop & drop."""
    n = int(total_sec * SR)
    bpm = 128.0
    spb = 60.0 / bpm
    step_dur = spb / 4.0
    n_steps = int(total_sec / step_dur) + 2

    bass_freqs = [69.30, 55.00, 82.41, 61.74]
    melody_notes = [
        (0, 554.37), (3, 659.25), (6, 830.61), (10, 659.25), (12, 622.25),
        (16, 440.00), (19, 554.37), (22, 659.25), (26, 554.37), (28, 493.88),
        (32, 659.25), (35, 830.61), (38, 987.77), (42, 830.61), (44, 739.99),
        (48, 493.88), (51, 622.25), (54, 739.99), (58, 622.25), (60, 554.37),
    ]
    mel_map = {step: freq for step, freq in melody_notes}

    kick_steps = {0, 6, 10, 16, 22, 26, 32, 38, 42, 48, 54, 58, 62}
    snare_steps = {4, 12, 20, 28, 36, 44, 52, 60}
    roll_steps = {29, 30, 31, 61, 62, 63}

    rng = np.random.default_rng(2026)
    noise_full = rng.standard_normal(n).astype(np.float32)

    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)

    cut_start = drop_at - 0.55
    cut_end = drop_at

    for s_idx in range(n_steps):
        st = s_idx * step_dur
        if st >= total_sec:
            break
        if cut_start <= st < cut_end:
            continue

        bar_step = s_idx % 64
        chord_idx = bar_step // 16
        i0 = int(st * SR)
        is_post_drop = st >= drop_at

        if bar_step in kick_steps:
            k_len = min(int(0.42 * SR), n - i0)
            kt = np.arange(k_len, dtype=np.float32) / SR
            f0 = bass_freqs[chord_idx]
            freq_curve = f0 + 95.0 * np.exp(-kt * 48.0)
            phase = 2.0 * np.pi * np.cumsum(freq_curve) / SR
            env = np.exp(-kt * 6.2) * (1.0 - np.exp(-kt * 320.0))
            gain = 0.34 if is_post_drop else 0.25
            kick = np.tanh(np.sin(phase) * 1.4) * env * gain
            left[i0 : i0 + k_len] += kick
            right[i0 : i0 + k_len] += kick

        if bar_step in snare_steps:
            sn_len = min(int(0.18 * SR), n - i0)
            snt = np.arange(sn_len, dtype=np.float32) / SR
            body = np.sin(2.0 * np.pi * 195.0 * snt * np.exp(-snt * 12.0)) * np.exp(-snt * 28.0)
            nz = noise_full[i0 : i0 + sn_len] * np.exp(-snt * 22.0)
            nz_hi = np.diff(nz, prepend=0.0)
            gain = 0.22 if is_post_drop else 0.16
            snare = (body * 0.55 + nz_hi * 0.85) * gain
            left[i0 : i0 + sn_len] += snare
            right[i0 : i0 + sn_len] += snare * 0.95

        if (s_idx % 2 == 0) or (bar_step in roll_steps):
            hh_len = min(int(0.055 * SR), n - i0)
            hht = np.arange(hh_len, dtype=np.float32) / SR
            hz = noise_full[i0 : i0 + hh_len]
            hz_hp = np.diff(np.diff(hz, prepend=0.0), prepend=0.0)
            decay = 55.0 if bar_step in roll_steps else 42.0
            hh = hz_hp * np.exp(-hht * decay) * (0.055 if is_post_drop else 0.038)
            pan = 0.85 if (s_idx % 4 == 0) else 1.15
            left[i0 : i0 + hh_len] += hh * pan
            right[i0 : i0 + hh_len] += hh * (2.0 - pan)

        if bar_step in mel_map:
            m_len = min(int(0.36 * SR), n - i0)
            mt = np.arange(m_len, dtype=np.float32) / SR
            mf = mel_map[bar_step]
            tone = (
                0.65 * np.sin(2.0 * np.pi * mf * mt)
                + 0.25 * np.sin(2.0 * np.pi * (mf * 2.0) * mt) * np.exp(-mt * 14.0)
                + 0.10 * np.sin(2.0 * np.pi * (mf * 0.5) * mt)
            )
            env = np.exp(-mt * 8.5) * (1.0 - np.exp(-mt * 400.0))
            gain = 0.11 if is_post_drop else 0.075
            plk = tone * env * gain
            left[i0 : i0 + m_len] += plk * 1.08
            right[i0 : i0 + m_len] += plk * 0.92

    return np.stack([left, right], axis=1)


def compute_bgm_ducking(master_vo: np.ndarray, master_orig: np.ndarray, total_samples: int, drop_at: float) -> np.ndarray:
    speech_energy = np.abs(master_vo[:total_samples, 0]) + np.abs(master_orig[:total_samples, 0]) * 0.55
    win = int(0.18 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.convolve(speech_energy, kernel, mode="same")
    active = np.clip((env - 0.015) / 0.06, 0.0, 1.0)
    duck = 1.0 - 0.58 * active
    t = np.arange(total_samples, dtype=np.float32) / SR
    pre_cut = (t >= (drop_at - 0.60)) & (t < drop_at)
    duck[pre_cut] = 0.0
    return duck[:, None]


def to_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass(sub_events: list[tuple[float, float, str, str]], end_all: float, out_ass: Path):
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookTop,Paytone One,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,6,3,8,60,60,185,1
Style: HookGold,Paytone One,78,&H001AD2FF,&H001AD2FF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,6,3,8,60,60,280,1
Style: Badge,Anton,34,&H00E8E8E8,&H00FFFFFF,&H00181818,&H90000000,0,0,0,0,100,100,1.5,0,3,2,0,8,60,60,455,1
Style: SubBig,Anton,90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H95000000,0,0,0,0,100,100,1,0,1,7,4,2,50,50,515,1
Style: SubPunch,Anton,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H95000000,0,0,0,0,100,100,1,0,1,8,5,2,50,50,510,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,0:00:00.00,{to_ass_time(end_all)},HookTop,,0,0,0,,ISHOWSPEED NGỒI CẠNH TỶ PHÚ
Dialogue: 2,0:00:00.00,{to_ass_time(end_all)},HookGold,,0,0,0,,MÀ KHÔNG HỀ HAY BIẾT!
Dialogue: 2,0:00:00.00,{to_ass_time(end_all)},Badge,,0,0,0,,  TRỰC THĂNG HONG KONG  •  BÌNH LUẬN NHANH  
"""
    lines = [header]
    for st, en, style, text in sub_events:
        lines.append(f"Dialogue: 3,{to_ass_time(st)},{to_ass_time(en)},{style},,0,0,0,,{text}")
    out_ass.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    voice = PiperVoice.load(str(VOICES_DIR / "minhquang.onnx"), config_path=str(VOICES_DIR / "config.json"))
    syn_cfg = SynthesisConfig(noise_scale=0.60, noise_w_scale=0.72, length_scale=0.86)
    whisper = WhisperModel("base", device="cpu", compute_type="int8")

    vo_specs = [
        (
            "vo1",
            "Đang ngồi trên trực thăng, anh chàng này bất ngờ quay sang hỏi thẳng người ngồi cạnh.",
            "Đang ngồi trên trực thăng, anh chàng này bất ngờ quay sang hỏi thẳng người ngồi cạnh.",
        ),
        (
            "vo2",
            "Chàng trai áo trắng cực giản dị này chính là Hà Du Quân, thiếu gia sòng bạc Ma Cao. Nhưng cậu bạn vẫn chưa biết tầm cỡ thật sự.",
            "Chàng trai áo trắng cực giản dị này chính là Hà Du Quân, thiếu gia sòng bạc Macau. Nhưng cậu bạn vẫn chưa biết tầm cỡ thật sự!",
        ),
        (
            "vo3",
            "Hà Du Quân liền hỏi ngược xem cậu có thích bóng rổ và biết ngôi sao đội Bót-xtơn Xeo-tích không.",
            "Hà Du Quân liền hỏi ngược xem cậu có thích bóng rổ và biết ngôi sao đội Boston Celtics không...",
        ),
        (
            "vo4",
            "Chưa hết, anh còn tiết lộ bố mình chính là người xây dựng đế chế sòng bạc ở Ma Cao, và nhiệt tình mời cả nhóm ghé chơi.",
            "Chưa hết, anh còn tiết lộ bố mình chính là người xây dựng đế chế sòng bạc ở Macau, và nhiệt tình mời cả nhóm ghé chơi!",
        ),
        (
            "vo5",
            "Đúng là người giàu thật sự nói chuyện lúc nào cũng nhẹ như không. Bạn thấy pha gặp gỡ này đỉnh cỡ nào?",
            "Đúng là người giàu thật sự nói chuyện lúc nào cũng nhẹ như không. Bạn thấy pha gặp gỡ này đỉnh cỡ nào?",
        ),
    ]

    vo_durs = {}
    vo_timed_words = {}
    for k, tts_txt, disp_txt in vo_specs:
        raw_wav = WORK_DIR / f"{k}_raw.wav"
        clean_wav = WORK_DIR / f"{k}.wav"
        synth_piper_tts(voice, syn_cfg, tts_txt, raw_wav, clean_wav)
        vo_durs[k] = wav_dur(clean_wav)
        vo_timed_words[k] = align_clean_words(whisper, clean_wav, disp_txt.split())
        print(f"TTS {k}: {vo_durs[k]:.2f}s ({len(vo_timed_words[k])} words)")

    seg1_dur = max(4.2, vo_durs["vo1"] + 0.35)
    seg2_dur = max(7.5, vo_durs["vo2"] + 0.45)
    seg3a_dur = max(4.8, vo_durs["vo3"] + 0.35)
    seg4_dur = max(7.0, vo_durs["vo4"] + 0.45)
    seg5_dur = max(5.8, vo_durs["vo5"] + 0.45)

    # Exact timed words for English original dialogue segments s1b & s3b
    s1b_chunks = [
        [(0.40, 0.56, "ÔNG"), (0.56, 0.72, "LÀ"), (0.72, 1.15, "TỶ PHÚ À?")],
        [(4.05, 4.42, "TÔI"), (4.42, 5.15, "ĐOÁN VẬY.")],
    ]
    s3b_chunks = [
        [(0.05, 0.35, "JAYLEN BROWN"), (0.35, 0.70, "CHƠI ĐỘI"), (0.70, 1.35, "NÀO?")],
        [(1.95, 2.85, "76ERS..."), (4.00, 4.65, "TRƯỚC ĐÓ?"), (5.45, 6.20, "CELTICS!")],
        [(6.75, 6.98, "TÔI LÀ"), (6.98, 7.45, "CHỦ SỞ HỮU"), (7.45, 8.20, "ĐỘI CELTICS!")],
        [(9.20, 9.85, "SPEED"), (9.85, 10.70, "ĐỨNG HÌNH"), (10.70, 12.60, "BẮT TAY NGAY!")],
    ]

    timeline = [
        {
            "id": "s1a",
            "src_start": max(0.5, 12.8 - seg1_dur),
            "dur": seg1_dur,
            "zoom": False,
            "vo": "vo1",
            "orig_gain": 0.16,
            "whoosh": False,
            "boom_at": None,
        },
        {
            "id": "s1b",
            "src_start": 12.8,
            "dur": 5.6,
            "zoom": False,
            "vo": None,
            "orig_gain": 1.0,
            "whoosh": False,
            "boom_at": None,
            "custom_chunks": s1b_chunks,
        },
        {
            "id": "s2",
            "src_start": 20.6,
            "dur": seg2_dur,
            "zoom": False,
            "vo": "vo2",
            "orig_gain": 0.15,
            "whoosh": True,
            "boom_at": None,
        },
        {
            "id": "s3a",
            "src_start": 36.2,
            "dur": seg3a_dur,
            "zoom": False,
            "vo": "vo3",
            "orig_gain": 0.16,
            "whoosh": True,
            "boom_at": None,
        },
        {
            "id": "s3b",
            "src_start": 42.3,
            "dur": 13.3,
            "zoom": True,
            "vo": None,
            "orig_gain": 1.0,
            "whoosh": False,
            "boom_at": 6.80,
            "custom_chunks": s3b_chunks,
        },
        {
            "id": "s4",
            "src_start": 56.2,
            "dur": seg4_dur,
            "zoom": False,
            "vo": "vo4",
            "orig_gain": 0.15,
            "whoosh": True,
            "boom_at": None,
        },
        {
            "id": "s5",
            "src_start": 74.5,
            "dur": seg5_dur,
            "zoom": False,
            "vo": "vo5",
            "orig_gain": 0.15,
            "whoosh": True,
            "boom_at": None,
        },
    ]

    clip_paths = []
    sub_events: list[tuple[float, float, str, str]] = []
    cur_t = 0.0
    total_dur = sum(s["dur"] for s in timeline)
    print(f"\nTotal planned duration: {total_dur:.2f}s")

    master_orig = np.zeros((int(total_dur * SR) + SR, 2), dtype=np.float32)
    master_vo = np.zeros_like(master_orig)
    master_sfx = np.zeros_like(master_orig)

    boom_arr = read_wav_stereo(SFX_BOOM) if SFX_BOOM.exists() else None
    whoosh_arr = read_wav_stereo(SFX_WHOOSH) if SFX_WHOOSH.exists() else None

    for seg in timeline:
        clip_mp4 = WORK_DIR / f"{seg['id']}.mp4"
        clip_wav = WORK_DIR / f"{seg['id']}_orig.wav"
        dur = seg["dur"]
        if seg["zoom"]:
            fg_filter = (
                "crop=852:385:0:0,"
                "hqdn3d=1.5:1.5:6:6,unsharp=5:5:0.7,"
                "scale=w='if(gte(t,6.75),1320,1200)':h='if(gte(t,6.75),596,542)':eval=frame:flags=lanczos,"
                "crop=1080:542:(iw-1080)/2:(ih-542)/2"
            )
        else:
            fg_filter = (
                "crop=852:385:0:0,"
                "hqdn3d=1.5:1.5:6:6,unsharp=5:5:0.7,"
                "scale=1198:542:flags=lanczos,crop=1080:542:59:0"
            )

        fc = (
            "[0:v]split=2[bg][fg];"
            "[bg]crop=852:385:0:0,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            "gblur=sigma=32,eq=brightness=-0.24:saturation=1.15[bg_out];"
            f"[fg]{fg_filter}[fg_out];"
            "[bg_out][fg_out]overlay=0:(1920-h)/2-90[out]"
        )

        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{seg['src_start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_VIDEO),
                "-filter_complex", fc, "-map", "[out]",
                "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-pix_fmt", "yuv420p", str(clip_mp4),
            ],
            check=True,
        )
        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{seg['src_start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_VIDEO),
                "-vn", "-af", "highpass=f=125,acompressor=threshold=-20dB:ratio=2:attack=10:release=100",
                "-ac", "2", "-ar", str(SR), str(clip_wav),
            ],
            check=True,
        )
        clip_paths.append(clip_mp4)

        idx0 = int(cur_t * SR)
        orig_arr = read_wav_stereo(clip_wav)
        fade_n = min(int(0.03 * SR), len(orig_arr) // 4)
        if fade_n > 0:
            orig_arr[:fade_n] *= np.linspace(0, 1, fade_n)[:, None]
            orig_arr[-fade_n:] *= np.linspace(1, 0, fade_n)[:, None]
        end_idx = min(len(master_orig), idx0 + len(orig_arr))
        master_orig[idx0:end_idx] += orig_arr[: end_idx - idx0] * seg["orig_gain"]

        vo_offset = 0.12
        if seg["vo"]:
            vo_arr = read_wav_stereo(WORK_DIR / f"{seg['vo']}.wav")
            vo_start = idx0 + int(vo_offset * SR)
            vo_end = min(len(master_vo), vo_start + len(vo_arr))
            master_vo[vo_start:vo_end] += vo_arr[: vo_end - vo_start] * 1.15
            chunks = chunk_words(vo_timed_words[seg["vo"]], max_words=3, max_chars=16)
            sub_events.extend(emit_word_pop_events(chunks, cur_t + vo_offset, "SubBig"))
        elif "custom_chunks" in seg:
            sub_events.extend(
                emit_word_pop_events(
                    seg["custom_chunks"],
                    cur_t,
                    "SubPunch",
                    highlight_hex="&H001AD2FF&",
                    normal_hex="&H00FFFFFF&",
                )
            )

        if seg["whoosh"] and whoosh_arr is not None:
            ws = idx0
            we = min(len(master_sfx), ws + len(whoosh_arr))
            master_sfx[ws:we] += whoosh_arr[: we - ws] * 0.25

        if seg["boom_at"] is not None and boom_arr is not None:
            bs = idx0 + int(seg["boom_at"] * SR)
            be = min(len(master_sfx), bs + len(boom_arr))
            master_sfx[bs:be] += boom_arr[: be - bs] * 0.42

        cur_t += dur

    concat_txt = WORK_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths) + "\n", encoding="utf-8")
    raw_concat_mp4 = WORK_DIR / "raw_concat.mp4"
    sp.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_concat_mp4)],
        check=True,
    )

    drop_at = 0.0
    t_acc = 0.0
    for seg in timeline:
        if seg["boom_at"] is not None:
            drop_at = t_acc + seg["boom_at"]
            break
        t_acc += seg["dur"]

    n_tot = int(cur_t * SR)
    bgm_raw = build_trap_beat(cur_t + 0.5, drop_at)[:n_tot]
    duck_env = compute_bgm_ducking(master_vo, master_orig, n_tot, drop_at)
    bgm_arr = bgm_raw * duck_env * 1.15
    mix = master_orig[:n_tot] + master_vo[:n_tot] + master_sfx[:n_tot] + bgm_arr
    fo = int(0.5 * SR)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    mix_wav = WORK_DIR / "mix.wav"
    write_wav_stereo(mix_wav, mix)

    ass_path = WORK_DIR / "subtitles.ass"
    build_ass(sub_events, cur_t, ass_path)

    final_mp4 = OUT_DIR / "Speed-Billionaire-Short-9x16.mp4"
    fonts_esc = FONTS_DIR.as_posix().replace(":", r"\:")
    ass_esc = ass_path.as_posix().replace(":", r"\:")
    sp.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_concat_mp4),
            "-i", str(mix_wav),
            "-vf", f"ass='{ass_esc}':fontsdir='{fonts_esc}',format=yuv420p",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-af", "loudnorm=I=-15:TP=-1.5:LRA=8,aresample=48000",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(final_mp4),
        ],
        check=True,
    )

    sp.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(final_mp4), "-f", "null", "-"], check=True)
    probe = sp.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height,nb_frames,r_frame_rate:format=duration", "-of", "json", str(final_mp4)],
        text=True,
    )
    print("QA FFPROBE:", probe.strip())

    sheet = OUT_DIR / "preview-sheet.jpg"
    sp.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(final_mp4),
            "-vf", "fps=1/8,scale=360:-1,tile=3x2", "-frames:v", "1", str(sheet),
        ],
        check=True,
    )
    print(f"DONE: {final_mp4} ({final_mp4.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
