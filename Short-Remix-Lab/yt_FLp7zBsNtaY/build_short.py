"""Build 9:16 30fps -15 LUFS Vietnamese commentary Short from FLp7zBsNtaY (AMP x MrBeast Obstacle Course)."""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import wave

import numpy as np
from faster_whisper import WhisperModel
from piper import PiperVoice, SynthesisConfig
from scipy.signal import butter, filtfilt

ROOT = pathlib.Path(__file__).resolve().parent
SOURCE = ROOT / "source.mp4"
WORK = ROOT / "work"
WORK.mkdir(parents=True, exist_ok=True)

VOICES_DIR = pathlib.Path(r"d:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\voices")
FONTS_DIR = pathlib.Path(r"d:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts")
SFX_DIR = pathlib.Path(r"d:\YouTube-Studio\Voxel-Studio\Snack-Trouble\sfx\stickman")

FINAL_MP4 = ROOT / "AMP-MrBeast-Obstacle-Short-9x16.mp4"
PREVIEW_SHEET = ROOT / "preview-sheet.jpg"

FPS = 30
TARGET_W = 1080
TARGET_H = 1920
SR = 48000

# Visual segments mapped strictly to inspected source moments
# (name, src_start, src_dur, zoom_factor, orig_audio_gain)
CLIPS = [
    ("c1_aerial", 3.8, 3.7, 1.04, 0.14),
    ("c2_squad", 1.6, 2.2, 1.06, 0.16),
    ("c3_scream", 14.9, 1.5, 1.08, 0.65),
    ("c4_logfall", 16.5, 1.6, 1.04, 0.35),
    ("c5_flipfail", 17.8, 1.8, 1.08, 0.35),
    ("c6_splash", 19.6, 1.8, 1.04, 0.35),
    ("c7_slide", 22.8, 2.2, 1.06, 0.30),
    ("c8_arena", 1320.0, 4.2, 1.04, 0.16),
    ("c9_faceoff", 1382.5, 4.2, 1.08, 0.22),
    ("c10_leap_wide", 1395.2, 3.8, 1.05, 0.50),
    ("c11_balls_closeup", 1408.5, 4.4, 1.08, 0.72),
    ("c12_celebrate", 1413.2, 2.5, 1.06, 0.55),
    ("c13_cash", 1428.0, 5.4, 1.06, 0.24),
    ("c14_victory", 1455.2, 3.5, 1.08, 0.35),
]

# Narration timeline aligned smoothly across the 42.6s cut
# Each item: (start_sec, tts_text, disp_text, style, punch_word_or_None)
NARRATION = [
    (
        0.15,
        "Mít tơ Bít vừa dựng nguyên đấu trường khổng lồ trên mặt nước, treo thưởng hơn hai tỷ rưỡi tiền mặt.",
        "MRBEAST VỪA DỰNG NGUYÊN ĐẤU TRƯỜNG KHỔNG LỒ TRÊN MẶT NƯỚC, TREO THƯỞNG HƠN 2,5 TỶ TIỀN MẶT!",
        "SubBig",
    ),
    (
        6.20,
        "Luật chơi cực gắt: ai ngã ít nhất sẽ ẵm trọn giải. Nhưng vừa bước lên, cả hội đã bay thẳng xuống hồ tơi tả!",
        "LUẬT CHƠI CỰC GẮT: AI NGÃ ÍT NHẤT SẼ ẴM TRỌN GIẢI. NHƯNG VỪA BƯỚC LÊN, CẢ HỘI ĐÃ BAY THẲNG XUỐNG HỒ TƠI TẢ!",
        "SubBig",
    ),
    (
        15.05,
        "Sau bốn vòng sinh tử, điểm số hòa nhau buộc hai người cuối cùng phải bước vào thử thách bóng đỏ tử thần, cấm dùng tay!",
        "SAU 4 VÒNG SINH TỬ, ĐIỂM HÒA BUỘC HAI NGƯỜI CUỐI BƯỚC VÀO THỬ THÁCH BÓNG ĐỎ TỬ THẦN — CẤM DÙNG TAY!",
        "SubBig",
    ),
    (
        23.95,
        "Không chút do dự, cả hai lao người qua từng quả bóng khổng lồ trước tiếng gào thét của cả phim trường!",
        "KHÔNG CHÚT DO DỰ, CẢ HAI LAO QUA TỪNG QUẢ BÓNG KHỔNG LỒ TRƯỚC TIẾNG GÀO THÉT CỦA CẢ PHIM TRƯỜNG!",
        "SubPunch",
    ),
    (
        33.85,
        "Va chạm sát nút từng phân, cái kết vỡ òa với hai va li đầy ắp một trăm nghìn đô! Nếu là bạn, bạn nhảy được mấy quả?",
        "SÁT NÚT TỪNG PHÂN, CÁI KẾT VỠ ÒA VỚI HAI VA LI $100,000 TIỀN MẶT! NẾU LÀ BẠN, BẠN NHẢY ĐƯỢC MẤY QUẢ?",
        "SubBig",
    ),
]


def run(cmd: list[str], quiet: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        check=True,
        stdout=subprocess.PIPE if quiet else None,
        stderr=subprocess.PIPE if quiet else None,
        text=True,
    )


def load_wav_48k_mono(path: pathlib.Path) -> np.ndarray:
    tmp = WORK / f"_tmp_{path.stem}.wav"
    run(["ffmpeg", "-y", "-i", str(path), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(tmp)])
    with wave.open(str(tmp), "rb") as w:
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    tmp.unlink(missing_ok=True)
    return raw


def save_wav_stereo(path: pathlib.Path, stereo: np.ndarray) -> None:
    clipped = np.clip(stereo, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def synth_piper_tts(voice: PiperVoice, syn_cfg: SynthesisConfig, text: str, clean_wav: pathlib.Path) -> float:
    raw_wav = WORK / f"{clean_wav.stem}_raw.wav"
    with wave.open(str(raw_wav), "wb") as w:
        voice.synthesize_wav(text, w, syn_config=syn_cfg)
    # Trim dead silence slightly & add broadcast EQ + warmth via ffmpeg
    af = (
        "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,"
        "areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse,"
        "highpass=f=85,equalizer=f=240:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.5:g=3.0,"
        "acompressor=threshold=-16dB:ratio=3.2:attack=5:release=60,alimiter=limit=0.92"
    )
    run(["ffmpeg", "-y", "-i", str(raw_wav), "-af", af, "-ar", str(SR), "-ac", "1", str(clean_wav)])
    with wave.open(str(clean_wav), "rb") as w:
        return w.getnframes() / w.getframerate()


def extract_whisper_span(model: WhisperModel, wav_path: pathlib.Path, fallback_dur: float) -> tuple[float, float, list[tuple[float, float]]]:
    segs, _ = model.transcribe(str(wav_path), language="vi", word_timestamps=True, vad_filter=False)
    words_ts = []
    for s in segs:
        if s.words:
            for w in s.words:
                words_ts.append((float(w.start), float(w.end)))
    if not words_ts:
        return 0.02, max(0.25, fallback_dur - 0.03), []
    t0 = max(0.0, words_ts[0][0] - 0.03)
    t1 = min(fallback_dur, max(words_ts[-1][1] + 0.04, t0 + 0.30))
    return t0, t1, words_ts


def map_display_words(disp_text: str, t0: float, t1: float, whisper_words: list[tuple[float, float]]) -> list[tuple[float, float, str]]:
    tokens = disp_text.split()
    if not tokens:
        return []
    # Map proportionally by character weight across actual active speech span (and preserve major gaps if detected)
    weights = [max(2, len(tok.strip(".,!?:;—-")) + (2 if tok[-1] in ".!?:;," else 0)) for tok in tokens]
    total_w = sum(weights)
    span = max(0.25, t1 - t0)
    out = []
    acc = 0.0
    for tok, w in zip(tokens, weights):
        ws = t0 + (acc / total_w) * span
        acc += w
        we = t0 + (acc / total_w) * span
        out.append((ws, max(ws + 0.06, we), tok))
    return out


def chunk_words(word_items: list[tuple[float, float, str]], max_words: int = 3, max_chars: int = 16) -> list[list[tuple[float, float, str]]]:
    chunks: list[list[tuple[float, float, str]]] = []
    cur: list[tuple[float, float, str]] = []
    for item in word_items:
        txt = item[2]
        cand_len = sum(len(x[2]) for x in cur) + len(cur) + len(txt)
        if cur and (len(cur) >= max_words or cand_len > max_chars):
            chunks.append(cur)
            cur = []
        cur.append(item)
        if txt[-1] in ".!?,;:":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    # Merge single-word orphan at end if short enough
    merged: list[list[tuple[float, float, str]]] = []
    for ch in chunks:
        if merged and len(ch) == 1 and len(merged[-1]) <= 2:
            prev_len = sum(len(x[2]) for x in merged[-1]) + len(merged[-1]) + len(ch[0][2])
            if prev_len <= 18 and merged[-1][-1][2][-1] not in ".!?":
                merged[-1].extend(ch)
                continue
        merged.append(ch)
    return merged


def fmt_ass_t(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def emit_word_pop_events(
    chunks: list[list[tuple[float, float, str]]],
    base_t: float,
    style: str,
    highlight_hex: str = "&H001AD2FF&",
    normal_hex: str = "&H00FFFFFF&",
) -> list[str]:
    lines: list[str] = []
    for c_idx, ch in enumerate(chunks):
        ch_end_limit = chunks[c_idx + 1][0][0] if c_idx + 1 < len(chunks) else ch[-1][1] + 0.14
        for w_idx, (ws, we, _) in enumerate(ch):
            ev_s = base_t + ws
            ev_e = base_t + (ch[w_idx + 1][0] if w_idx + 1 < len(ch) else min(we + 0.10, ch_end_limit))
            if ev_e <= ev_s + 0.02:
                ev_e = ev_s + 0.05
            parts = []
            for j, (_, _, wtxt) in enumerate(ch):
                up = wtxt.upper()
                if j == w_idx:
                    parts.append(f"{{\\c{highlight_hex}\\fscx112\\fscy112}}{up}{{\\r}}")
                else:
                    parts.append(f"{{\\c{normal_hex}\\fscx100\\fscy100}}{up}")
            lines.append(f"Dialogue: 2,{fmt_ass_t(ev_s)},{fmt_ass_t(ev_e)},{style},,0,0,0,,{' '.join(parts)}")
    return lines


def build_trap_beat(total_dur: float, bpm: float = 142.0, drop_windows: list[tuple[float, float]] | None = None) -> np.ndarray:
    n = int(total_dur * SR)
    rng = np.random.default_rng(2026)
    step = 60.0 / bpm / 4.0  # 16th note
    audio = np.zeros((n, 2), dtype=np.float32)

    total_steps = int(total_dur / step)
    for idx in range(total_steps):
        t0 = idx * step
        pos = int(t0 * SR)
        bar_step = idx % 16

        # Punchy 808 Kick on 0, 3, 6, 10
        if bar_step in (0, 6, 10) or (idx % 32 == 27):
            dur_s = int(0.32 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            f0 = 135.0 if bar_step == 0 else 110.0
            freq = 48.0 + (f0 - 48.0) * np.exp(-lt * 26.0)
            phase = 2.0 * math.pi * np.cumsum(freq) / SR
            env = np.exp(-lt * 7.5) * (1.0 - np.exp(-lt * 320.0))
            k = np.tanh(np.sin(phase) * 1.4) * env * 0.52
            audio[pos:end, 0] += k
            audio[pos:end, 1] += k

        # Snappy Clap / Snare on 4, 12
        if bar_step in (4, 12):
            dur_s = int(0.18 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            noise = rng.normal(0.0, 1.0, end - pos).astype(np.float32)
            body = np.sin(2 * math.pi * 195.0 * lt) * np.exp(-lt * 28.0)
            c = (noise * np.exp(-lt * 22.0) * 0.45 + body * 0.30)
            audio[pos:end, 0] += c * 0.95
            audio[pos:end, 1] += c * 1.05

        # Trap Hi-hats (with double rolls on bar step 14-15)
        if bar_step % 2 == 0 or bar_step in (11, 14, 15):
            dur_s = int(0.055 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            nz = rng.normal(0.0, 1.0, end - pos).astype(np.float32)
            hat = np.diff(nz, prepend=0.0) * np.exp(-lt * 55.0) * (0.14 if bar_step % 2 == 0 else 0.09)
            pan = 0.45 if (idx % 2 == 0) else 0.55
            audio[pos:end, 0] += hat * (1.0 - pan) * 1.4
            audio[pos:end, 1] += hat * pan * 1.4

        # Subtle dark brass/pluck pulse on beats 0, 6, 12
        if bar_step in (0, 6, 12):
            dur_s = int(0.24 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            base_f = 130.81 if (idx // 32) % 2 == 0 else 116.54
            pluck = (
                np.sin(2 * math.pi * base_f * lt) * 0.55
                + np.sin(2 * math.pi * (base_f * 2.0) * lt) * 0.25
            ) * np.exp(-lt * 11.0) * 0.22
            audio[pos:end, 0] += pluck
            audio[pos:end, 1] += pluck

    # Subtle high-pass to keep sub clean below 32Hz
    b, a = butter(2, 32.0 / (SR / 2.0), btype="highpass")
    audio[:, 0] = filtfilt(b, a, audio[:, 0])
    audio[:, 1] = filtfilt(b, a, audio[:, 1])

    # Apply beat stops (silence gaps right before climax drop)
    if drop_windows:
        for ds, de in drop_windows:
            i0, i1 = max(0, int(ds * SR)), min(n, int(de * SR))
            audio[i0:i1] *= 0.05
    return audio


def main() -> None:
    print("1) Concatenating visual & original audio clips...")
    concat_vid = WORK / "concat_16x9.mp4"
    orig_wav = WORK / "orig_audio.wav"

    filter_parts = []
    audio_parts = []
    total_dur = 0.0
    clip_timings: list[tuple[str, float, float, float]] = []

    inputs: list[str] = []
    for idx, (name, ss, dur, zoom, again) in enumerate(CLIPS):
        inputs.extend(["-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", str(SOURCE)])
        cw = int(round(1280 / zoom))
        ch = int(round(720 / zoom))
        cx = (1280 - cw) // 2
        cy = (720 - ch) // 2
        filter_parts.append(
            f"[{idx}:v]fps={FPS},crop={cw}:{ch}:{cx}:{cy},scale=1080:608:flags=lanczos,"
            f"setsar=1,eq=contrast=1.05:saturation=1.12,format=yuv420p[v{idx}]"
        )
        audio_parts.append(f"[{idx}:a]aresample={SR},volume={again:.2f}[a{idx}]")
        clip_timings.append((name, total_dur, total_dur + dur, again))
        total_dur += dur

    v_inputs = "".join(f"[v{i}]" for i in range(len(CLIPS)))
    a_inputs = "".join(f"[a{i}]" for i in range(len(CLIPS)))
    fc = ";".join(filter_parts + audio_parts + [f"{v_inputs}concat=n={len(CLIPS)}:v=1:a=0[vout]", f"{a_inputs}concat=n={len(CLIPS)}:v=0:a=1[aout]"])

    run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "pcm_s16le", "-ar", str(SR),
            str(concat_vid),
        ]
    )
    run(["ffmpeg", "-y", "-i", str(concat_vid), "-vn", "-ar", str(SR), "-ac", "2", str(orig_wav)])
    print(f"   Base concatenated video duration: {total_dur:.2f}s ({int(round(total_dur*FPS))} frames)")

    print("2) Synthesizing Piper Vietnamese narration + Whisper word timestamps...")
    voice = PiperVoice.load(str(VOICES_DIR / "minhquang.onnx"), config_path=str(VOICES_DIR / "config.json"))
    syn_cfg = SynthesisConfig(noise_scale=0.60, noise_w_scale=0.72, length_scale=0.86)
    whisper = WhisperModel("small", device="cpu", compute_type="int8")

    n_samples = int(math.ceil(total_dur * SR))
    narr_track = np.zeros((n_samples, 2), dtype=np.float32)
    duck_env = np.ones(n_samples, dtype=np.float32) * 0.42
    ass_dialogues: list[str] = []

    next_safe_t = 0.0
    for idx, (req_t, tts_txt, disp_txt, style) in enumerate(NARRATION):
        start_t = max(req_t, next_safe_t + 0.12)
        cwav = WORK / f"narr_{idx:02d}.wav"
        dur_wav = synth_piper_tts(voice, syn_cfg, tts_txt, cwav)
        t0, t1, w_ts = extract_whisper_span(whisper, cwav, dur_wav)
        w_items = map_display_words(disp_txt, t0, t1, w_ts)
        chunks = chunk_words(w_items, max_words=3, max_chars=16)
        ass_dialogues.extend(emit_word_pop_events(chunks, start_t, style))

        sig = load_wav_48k_mono(cwav)
        p0 = int(start_t * SR)
        p1 = min(n_samples, p0 + len(sig))
        seg_len = p1 - p0
        if seg_len > 0:
            narr_track[p0:p1, 0] += sig[:seg_len] * 1.12
            narr_track[p0:p1, 1] += sig[:seg_len] * 1.12
            # Duck music strongly under narration
            d0 = max(0, p0 - int(0.08 * SR))
            d1 = min(n_samples, p1 + int(0.12 * SR))
            duck_env[d0:d1] = np.minimum(duck_env[d0:d1], 0.13)

        end_t = start_t + dur_wav
        next_safe_t = end_t
        print(f"   Narr {idx}: {start_t:5.2f}s -> {end_t:5.2f}s (dur {dur_wav:.2f}s)")

    # Check if we need to expand/pad video slightly or if everything fits cleanly before total_dur
    print(f"   Narration ends at {next_safe_t:.2f}s vs video {total_dur:.2f}s")

    print("3) Mixing SFX, Trap beat with Beat-Drop, and Original audio...")
    with wave.open(str(orig_wav), "rb") as w:
        orig_stereo = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
    if len(orig_stereo) < n_samples:
        orig_stereo = np.pad(orig_stereo, ((0, n_samples - len(orig_stereo)), (0, 0)))
    orig_stereo = orig_stereo[:n_samples]

    # Beat stops right before climax leap (around c10_leap_wide at ~23.5-23.95s)
    beat_stop = [(23.35, 23.95)]
    beat = build_trap_beat(total_dur + 0.5, bpm=142.0, drop_windows=beat_stop)[:n_samples]

    # Smooth duck envelope (simple box blur)
    win = int(0.12 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    duck_smooth = np.convolve(duck_env, kernel, mode="same")
    # Boost music slightly on climax action (24.0..33.5s)
    c_i0, c_i1 = int(24.0 * SR), min(n_samples, int(33.5 * SR))
    duck_smooth[c_i0:c_i1] = np.maximum(duck_smooth[c_i0:c_i1], 0.24)

    sfx_track = np.zeros((n_samples, 2), dtype=np.float32)
    sfx_cues = [
        (0.05, SFX_DIR / "whoosh.wav", 0.42),
        (5.90, SFX_DIR / "whoosh.wav", 0.40),
        (14.80, SFX_DIR / "whoosh.wav", 0.38),
        (23.95, SFX_DIR / "boom.wav", 0.75),
        (33.50, SFX_DIR / "ding.wav", 0.38),
    ]
    for st, spath, sg in sfx_cues:
        if spath.exists():
            ssig = load_wav_48k_mono(spath)
            p0 = int(st * SR)
            p1 = min(n_samples, p0 + len(ssig))
            if p1 > p0:
                sfx_track[p0:p1, 0] += ssig[: p1 - p0] * sg
                sfx_track[p0:p1, 1] += ssig[: p1 - p0] * sg

    mix = orig_stereo + narr_track + beat * duck_smooth[:, None] + sfx_track
    mix_raw_wav = WORK / "mix_raw.wav"
    mix_norm_wav = WORK / "mix_norm.wav"
    save_wav_stereo(mix_raw_wav, mix)

    run(
        [
            "ffmpeg", "-y", "-i", str(mix_raw_wav),
            "-af", "loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000",
            "-ar", str(SR), "-ac", "2", str(mix_norm_wav),
        ]
    )

    print("4) Building ASS subtitles + Hook Banner and compositing 1080x1920 Master...")
    ass_path = WORK / "captions.ass"
    end_str = fmt_ass_t(total_dur)

    header = f"""[Script Info]
Title: AMP x MrBeast Obstacle Challenge Short
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Badge,Anton,36,&H00121212&,&H00121212&,&H001AD2FF&,&H001AD2FF&,0,0,0,0,100,100,2,0,3,14,0,8,40,40,145,1
Style: HookTop,Paytone One,70,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H88000000&,-1,0,0,0,100,100,0,0,1,6,4,8,40,40,225,1
Style: HookGold,Paytone One,76,&H001AD2FF&,&H001AD2FF&,&H00000000&,&H88000000&,-1,0,0,0,100,100,0,0,1,6,4,8,40,40,315,1
Style: SubBig,Anton,88,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H99000000&,0,0,0,0,100,100,1,0,1,7,4,2,50,50,480,1
Style: SubPunch,Anton,94,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H99000000&,0,0,0,0,100,100,1,0,1,7,4,2,50,50,475,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,0:00:00.00,{end_str},Badge,,0,0,0,,THỬ THÁCH TIỀN TỶ
Dialogue: 1,0:00:00.00,{end_str},HookTop,,0,0,0,,ĐẤU TRƯỜNG BÓNG ĐỎ
Dialogue: 1,0:00:00.00,{end_str},HookGold,,0,0,0,,GIẢI THƯỞNG 2,5 TỶ!
"""
    ass_path.write_text(header + "\n".join(ass_dialogues) + "\n", encoding="utf-8")

    # Composite 9:16 blurred backdrop + centered 16:9 action + gold accent border bars + ASS captions
    fonts_esc = str(FONTS_DIR).replace("\\", "/").replace(":", "\\:")
    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
    comp_fc = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase,crop={TARGET_W}:{TARGET_H},"
        f"gblur=sigma=32,eq=brightness=-0.24:saturation=1.18[bgblur];"
        f"[fg]pad=1080:616:0:4:color=0xFFD21A[fgbox];"
        f"[bgblur][fgbox]overlay=0:652,"
        f"ass='{ass_esc}':fontsdir='{fonts_esc}',"
        f"format=yuv420p[vfinal]"
    )

    run(
        [
            "ffmpeg", "-y", "-i", str(concat_vid), "-i", str(mix_norm_wav),
            "-filter_complex", comp_fc,
            "-map", "[vfinal]", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart", "-shortest",
            str(FINAL_MP4),
        ]
    )

    print("5) Running QA checks (ffprobe, full decode, preview-sheet)...")
    probe = run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels",
            "-of", "json", str(FINAL_MP4),
        ]
    ).stdout
    print(probe)
    run(["ffmpeg", "-v", "error", "-xerror", "-i", str(FINAL_MP4), "-f", "null", "-"])
    print("   Full decode check: 0 ERRORS")

    vf_sheet = (
        "fps=0.4,scale=270:480,"
        "drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%{pts\\:hms}':"
        "x=8:y=8:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.75,tile=6x3"
    )
    run(["ffmpeg", "-y", "-i", str(FINAL_MP4), "-vf", vf_sheet, "-frames:v", "1", "-q:v", "3", str(PREVIEW_SHEET)])
    print(f"DONE: {FINAL_MP4}")


if __name__ == "__main__":
    main()
