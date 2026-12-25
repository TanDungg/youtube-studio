"""Build 9:16 30fps -15 LUFS Vietnamese survival commentary Short from yhB3BgJyGl8 (7 Days Stranded At Sea)."""

from __future__ import annotations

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

FINAL_MP4 = ROOT / "Survival-7Days-Ocean-Short-9x16.mp4"
PREVIEW_SHEET = ROOT / "preview-sheet.jpg"

FPS = 30
TARGET_W = 1080
TARGET_H = 1920
SR = 48000

CLIPS = [
    ("c1_raft_wide", 0.0, 3.0, 1.05, 0.25),
    ("c2_team_wave", 3.0, 2.7, 1.06, 0.22),
    ("c3_ocean_adrift", 15.2, 2.8, 1.05, 0.20),
    ("c4_storm_night", 640.0, 3.8, 1.06, 0.48),
    ("c5_tent_flood", 653.8, 4.2, 1.08, 0.55),
    ("c6_raft_gale", 699.5, 4.8, 1.06, 0.55),
    ("c7_shivering", 711.5, 3.6, 1.07, 0.35),
    ("c8_sun_heat", 898.0, 4.0, 1.05, 0.22),
    ("c9_jump_water", 905.5, 3.8, 1.07, 0.50),
    ("c10_jellyfish", 926.5, 4.0, 1.08, 0.35),
    ("c11_sunset_raft", 939.0, 3.8, 1.05, 0.25),
    ("c12_final_day", 971.6, 3.4, 1.07, 0.28),
]

NARRATION = [
    (
        0.15,
        "Bốn người bạn bị thả giữa đại dương mênh mông trên một chiếc bè gỗ chắp vá, sống sót bảy ngày không đất liền!",
        "4 NGƯỜI BỊ THẢ GIỮA ĐẠI DƯƠNG TRÊN CHIẾC BÈ GỖ CHẮP VÁ — SINH TỒN 7 NGÀY KHÔNG ĐẤT LIỀN!",
        "SubBig",
    ),
    (
        8.60,
        "Ban đầu tưởng chỉ là cắm trại ngoài khơi, cho tới khi cơn bão đêm ập xuống dữ dội...",
        "TƯỞNG NHƯ CẮM TRẠI NGOÀI KHƠI, CHO TỚI KHI CƠN BÃO ĐÊM ẬP XUỐNG DỮ DỘI...",
        "SubBig",
    ),
    (
        16.20,
        "Mái lều rách toạc, nước biển tạt xối xả, cả nhóm co ro rét run suốt đêm chỉ mong trời mau sáng!",
        "MÁI LỀU RÁCH TOẠC, SÓNG ĐÁNH XỐI XẢ, CẢ NHÓM CO RO RÉT RUN SUỐT ĐÊM DÀI!",
        "SubPunch",
    ),
    (
        24.80,
        "Thoát bão chưa kịp mừng, nắng như thiêu đốt khiến họ nhảy vội xuống biển, và bị sứa đốt đỏ rực cả người!",
        "THOÁT BÃO LẠI GẶP NẮNG THIÊU ĐỐT, NHẢY XUỐNG BIỂN GIẢI NHIỆT LẠI BỊ SỨA ĐỐT ĐỎ RỰC!",
        "SubBig",
    ),
    (
        34.80,
        "Bảy ngày vật lộn với bão giông và kiệt sức... liệu bạn có dám thử sức ngoài đại dương này không?",
        "7 NGÀY VẬT LỘN GIỮA BÃO GIÔNG VÀ KIỆT SỨC... BẠN CÓ DÁM THỬ THỬ THÁCH NÀY KHÔNG?",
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
    af = (
        "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,"
        "areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse,"
        "highpass=f=85,equalizer=f=230:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.5:g=3.0,"
        "acompressor=threshold=-16dB:ratio=3.2:attack=5:release=60,alimiter=limit=0.92"
    )
    run(["ffmpeg", "-y", "-i", str(raw_wav), "-af", af, "-ar", str(SR), "-ac", "1", str(clean_wav)])
    with wave.open(str(clean_wav), "rb") as w:
        return w.getnframes() / w.getframerate()


def extract_whisper_span(model: WhisperModel, wav_path: pathlib.Path, fallback_dur: float) -> tuple[float, float]:
    segs, _ = model.transcribe(str(wav_path), language="vi", word_timestamps=True, vad_filter=False)
    words_ts = []
    for s in segs:
        if s.words:
            for w in s.words:
                words_ts.append((float(w.start), float(w.end)))
    if not words_ts:
        return 0.02, max(0.25, fallback_dur - 0.03)
    t0 = max(0.0, words_ts[0][0] - 0.03)
    t1 = min(fallback_dur, max(words_ts[-1][1] + 0.04, t0 + 0.30))
    return t0, t1


def map_display_words(disp_text: str, t0: float, t1: float) -> list[tuple[float, float, str]]:
    tokens = disp_text.split()
    if not tokens:
        return []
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


def build_survival_beat(total_dur: float, bpm: float = 128.0, drop_windows: list[tuple[float, float]] | None = None) -> np.ndarray:
    """Cinematic tense survival pulse + heavy sub-bass & storm percussion."""
    n = int(total_dur * SR)
    rng = np.random.default_rng(888)
    step = 60.0 / bpm / 4.0
    audio = np.zeros((n, 2), dtype=np.float32)

    # Dark moody string/pad bed in D minor (D2-A2-F3 cadence)
    t_full = np.arange(n, dtype=np.float32) / SR
    bar_dur = 60.0 / bpm * 4.0
    roots = np.array([73.42, 65.41, 58.27, 65.41], dtype=np.float32)  # D2, C2, Bb1, C2
    bar_idx = (t_full / bar_dur).astype(np.int32) % len(roots)
    f_pad = roots[bar_idx]
    pad = (
        np.sin(2.0 * math.pi * f_pad * t_full) * 0.14
        + np.sin(2.0 * math.pi * (f_pad * 1.5) * t_full) * 0.08
        + np.sin(2.0 * math.pi * (f_pad * 2.99) * t_full) * 0.04
    )
    audio[:, 0] += pad
    audio[:, 1] += pad

    total_steps = int(total_dur / step)
    for idx in range(total_steps):
        t0 = idx * step
        pos = int(t0 * SR)
        bar_step = idx % 16

        # Heartbeat / cinematic kick on 0, 3, 8, 11
        if bar_step in (0, 3, 8, 11):
            dur_s = int(0.35 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            f0 = 120.0 if bar_step in (0, 8) else 95.0
            freq = 44.0 + (f0 - 44.0) * np.exp(-lt * 24.0)
            phase = 2.0 * math.pi * np.cumsum(freq) / SR
            env = np.exp(-lt * 7.0) * (1.0 - np.exp(-lt * 300.0))
            k = np.tanh(np.sin(phase) * 1.35) * env * 0.50
            audio[pos:end, 0] += k
            audio[pos:end, 1] += k

        # Snappy rim / cinematic impact snare on 4, 12
        if bar_step in (4, 12):
            dur_s = int(0.22 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            nz = rng.normal(0.0, 1.0, end - pos).astype(np.float32)
            body = np.sin(2 * math.pi * 175.0 * lt) * np.exp(-lt * 22.0)
            c = nz * np.exp(-lt * 18.0) * 0.34 + body * 0.28
            audio[pos:end, 0] += c * 0.94
            audio[pos:end, 1] += c * 1.06

        # Ticking survival hi-hat pulse
        if bar_step % 2 == 0:
            dur_s = int(0.045 * SR)
            end = min(n, pos + dur_s)
            lt = np.arange(end - pos, dtype=np.float32) / SR
            nz = rng.normal(0.0, 1.0, end - pos).astype(np.float32)
            hat = np.diff(nz, prepend=0.0) * np.exp(-lt * 60.0) * 0.11
            pan = 0.42 if (idx % 2 == 0) else 0.58
            audio[pos:end, 0] += hat * (1.0 - pan) * 1.3
            audio[pos:end, 1] += hat * pan * 1.3

    b, a = butter(2, 32.0 / (SR / 2.0), btype="highpass")
    audio[:, 0] = filtfilt(b, a, audio[:, 0])
    audio[:, 1] = filtfilt(b, a, audio[:, 1])

    if drop_windows:
        for ds, de in drop_windows:
            i0, i1 = max(0, int(ds * SR)), min(n, int(de * SR))
            audio[i0:i1] *= 0.05
    return audio


def main() -> None:
    print("1) Concatenating survival clips...")
    concat_vid = WORK / "concat_16x9.mp4"
    orig_wav = WORK / "orig_audio.wav"

    filter_parts = []
    audio_parts = []
    total_dur = 0.0
    inputs: list[str] = []

    for idx, (name, ss, dur, zoom, again) in enumerate(CLIPS):
        inputs.extend(["-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", str(SOURCE)])
        cw = int(round(1280 / zoom))
        ch = int(round(720 / zoom))
        cx = (1280 - cw) // 2
        cy = max(0, int((720 - ch) * 0.35))
        filter_parts.append(
            f"[{idx}:v]fps={FPS},crop={cw}:{ch}:{cx}:{cy},scale=1080:608:flags=lanczos,"
            f"setsar=1,eq=contrast=1.06:saturation=1.14,format=yuv420p[v{idx}]"
        )
        audio_parts.append(f"[{idx}:a]aresample={SR},volume={again:.2f}[a{idx}]")
        total_dur += dur

    v_in = "".join(f"[v{i}]" for i in range(len(CLIPS)))
    a_in = "".join(f"[a{i}]" for i in range(len(CLIPS)))
    fc = ";".join(filter_parts + audio_parts + [f"{v_in}concat=n={len(CLIPS)}:v=1:a=0[vout]", f"{a_in}concat=n={len(CLIPS)}:v=0:a=1[aout]"])

    run(
        [
            "ffmpeg", "-y", *inputs, "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "pcm_s16le", "-ar", str(SR), str(concat_vid),
        ]
    )
    run(["ffmpeg", "-y", "-i", str(concat_vid), "-vn", "-ar", str(SR), "-ac", "2", str(orig_wav)])
    print(f"   Base duration: {total_dur:.2f}s ({int(round(total_dur*FPS))} frames)")

    print("2) Synthesizing Piper Vietnamese narration + Whisper alignment...")
    voice = PiperVoice.load(str(VOICES_DIR / "minhquang.onnx"), config_path=str(VOICES_DIR / "config.json"))
    syn_cfg = SynthesisConfig(noise_scale=0.60, noise_w_scale=0.72, length_scale=0.86)
    whisper = WhisperModel("small", device="cpu", compute_type="int8")

    n_samples = int(math.ceil(total_dur * SR))
    narr_track = np.zeros((n_samples, 2), dtype=np.float32)
    duck_env = np.ones(n_samples, dtype=np.float32) * 0.44
    ass_dialogues: list[str] = []

    next_safe_t = 0.0
    for idx, (req_t, tts_txt, disp_txt, style) in enumerate(NARRATION):
        start_t = max(req_t, next_safe_t + 0.14)
        cwav = WORK / f"narr_{idx:02d}.wav"
        dur_wav = synth_piper_tts(voice, syn_cfg, tts_txt, cwav)
        t0, t1 = extract_whisper_span(whisper, cwav, dur_wav)
        w_items = map_display_words(disp_txt, t0, t1)
        chunks = chunk_words(w_items, max_words=3, max_chars=16)
        ass_dialogues.extend(emit_word_pop_events(chunks, start_t, style))

        sig = load_wav_48k_mono(cwav)
        p0 = int(start_t * SR)
        p1 = min(n_samples, p0 + len(sig))
        seg_len = p1 - p0
        if seg_len > 0:
            narr_track[p0:p1, 0] += sig[:seg_len] * 1.12
            narr_track[p0:p1, 1] += sig[:seg_len] * 1.12
            d0 = max(0, p0 - int(0.08 * SR))
            d1 = min(n_samples, p1 + int(0.12 * SR))
            duck_env[d0:d1] = np.minimum(duck_env[d0:d1], 0.13)
        end_t = start_t + dur_wav
        next_safe_t = end_t
        print(f"   Narr {idx}: {start_t:5.2f}s -> {end_t:5.2f}s (dur {dur_wav:.2f}s)")

    print("3) Mixing SFX, Cinematic Survival Pulse, and Original audio...")
    with wave.open(str(orig_wav), "rb") as w:
        orig_stereo = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
    if len(orig_stereo) < n_samples:
        orig_stereo = np.pad(orig_stereo, ((0, n_samples - len(orig_stereo)), (0, 0)))
    orig_stereo = orig_stereo[:n_samples]

    # Moment of calm silence drop right before storm explosion at ~8.5s
    beat_stop = [(8.05, 8.55)]
    beat = build_survival_beat(total_dur + 0.5, bpm=128.0, drop_windows=beat_stop)[:n_samples]

    win = int(0.12 * SR)
    duck_smooth = np.convolve(duck_env, np.ones(win, dtype=np.float32) / win, mode="same")

    sfx_track = np.zeros((n_samples, 2), dtype=np.float32)
    sfx_cues = [
        (0.05, SFX_DIR / "whoosh.wav", 0.42),
        (8.55, SFX_DIR / "boom.wav", 0.72),
        (24.50, SFX_DIR / "whoosh.wav", 0.38),
        (34.50, SFX_DIR / "boom.wav", 0.55),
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
    mix_raw = WORK / "mix_raw.wav"
    mix_norm = WORK / "mix_norm.wav"
    save_wav_stereo(mix_raw, mix)
    run(["ffmpeg", "-y", "-i", str(mix_raw), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000", "-ar", str(SR), "-ac", "2", str(mix_norm)])

    print("4) Rendering 1080x1920 Master MP4 + ASS captions...")
    ass_path = WORK / "captions.ass"
    end_str = fmt_ass_t(total_dur)

    header = f"""[Script Info]
Title: 7 Days Stranded At Sea Short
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
Dialogue: 1,0:00:00.00,{end_str},Badge,,0,0,0,,SINH TỒN CỰC HẠN
Dialogue: 1,0:00:00.00,{end_str},HookTop,,0,0,0,,7 NGÀY LÊNH ĐÊNH
Dialogue: 1,0:00:00.00,{end_str},HookGold,,0,0,0,,GIỮA ĐẠI DƯƠNG!
"""
    ass_path.write_text(header + "\n".join(ass_dialogues) + "\n", encoding="utf-8")

    fonts_esc = str(FONTS_DIR).replace("\\", "/").replace(":", "\\:")
    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
    comp_fc = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase,crop={TARGET_W}:{TARGET_H},"
        f"gblur=sigma=32,eq=brightness=-0.24:saturation=1.18[bgblur];"
        f"[fg]pad=1080:616:0:4:color=0x00D8FF[fgbox];"
        f"[bgblur][fgbox]overlay=0:652,"
        f"ass='{ass_esc}':fontsdir='{fonts_esc}',"
        f"format=yuv420p[vfinal]"
    )

    run(
        [
            "ffmpeg", "-y", "-i", str(concat_vid), "-i", str(mix_norm),
            "-filter_complex", comp_fc, "-map", "[vfinal]", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart", "-shortest", str(FINAL_MP4),
        ]
    )

    print("5) QA ffprobe + full decode + preview sheet...")
    print(
        run(
            [
                "ffprobe", "-v", "error", "-show_entries",
                "format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels",
                "-of", "json", str(FINAL_MP4),
            ]
        ).stdout
    )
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
