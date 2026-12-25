import subprocess as sp
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from piper import PiperVoice, SynthesisConfig

OUT_DIR = Path(__file__).resolve().parent
WORK_DIR = OUT_DIR / "work"
SRC_VIDEO = OUT_DIR / "source.mp4"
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
    segs, _ = whisper_model.transcribe(str(wav_path), language="vi", word_timestamps=True)
    w_words = []
    for s in segs:
        for w in (s.words or []):
            w_words.append((float(w.start), float(w.end)))
    n_clean = len(clean_display_words)
    if len(w_words) == n_clean and n_clean > 0:
        return [(w_words[i][0], w_words[i][1], clean_display_words[i]) for i in range(n_clean)]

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


def chunk_words(word_items: list[tuple[float, float, str]], max_words: int = 3, max_chars: int = 16) -> list[list[tuple[float, float, str]]]:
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


def build_trap_beat(total_sec: float, mute_start: float, mute_end: float) -> np.ndarray:
    """124 BPM punchy background beat that stays muted during trailer dialogue/fanfare."""
    n = int(total_sec * SR)
    bpm = 124.0
    spb = 60.0 / bpm
    step_dur = spb / 4.0
    n_steps = int(total_sec / step_dur) + 2

    bass_freqs = [65.41, 51.91, 77.78, 58.27]  # Cm - G# - Eb - Bb
    melody_notes = [
        (0, 523.25), (3, 622.25), (6, 783.99), (10, 622.25),
        (16, 415.30), (19, 523.25), (22, 622.25), (26, 523.25),
        (32, 622.25), (35, 783.99), (38, 932.33), (42, 783.99),
        (48, 466.16), (51, 587.33), (54, 698.46), (58, 587.33),
    ]
    mel_map = {step: freq for step, freq in melody_notes}

    kick_steps = {0, 6, 10, 16, 22, 26, 32, 38, 42, 48, 54, 58, 62}
    snare_steps = {4, 12, 20, 28, 36, 44, 52, 60}

    rng = np.random.default_rng(777)
    noise_full = rng.standard_normal(n).astype(np.float32)
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)

    for s_idx in range(n_steps):
        st = s_idx * step_dur
        if st >= total_sec:
            break
        if mute_start <= st < mute_end:
            continue

        bar_step = s_idx % 64
        chord_idx = bar_step // 16
        i0 = int(st * SR)
        is_outro = st >= mute_end

        if bar_step in kick_steps:
            k_len = min(int(0.40 * SR), n - i0)
            kt = np.arange(k_len, dtype=np.float32) / SR
            f0 = bass_freqs[chord_idx]
            freq_curve = f0 + 90.0 * np.exp(-kt * 45.0)
            phase = 2.0 * np.pi * np.cumsum(freq_curve) / SR
            env = np.exp(-kt * 6.5) * (1.0 - np.exp(-kt * 320.0))
            gain = 0.24 if is_outro else 0.19
            kick = np.tanh(np.sin(phase) * 1.35) * env * gain
            left[i0 : i0 + k_len] += kick
            right[i0 : i0 + k_len] += kick

        if bar_step in snare_steps:
            sn_len = min(int(0.17 * SR), n - i0)
            snt = np.arange(sn_len, dtype=np.float32) / SR
            body = np.sin(2.0 * np.pi * 190.0 * snt * np.exp(-snt * 12.0)) * np.exp(-snt * 28.0)
            nz = np.diff(noise_full[i0 : i0 + sn_len] * np.exp(-snt * 22.0), prepend=0.0)
            snare = (body * 0.5 + nz * 0.8) * (0.16 if is_outro else 0.12)
            left[i0 : i0 + sn_len] += snare
            right[i0 : i0 + sn_len] += snare * 0.95

        if s_idx % 2 == 0:
            hh_len = min(int(0.05 * SR), n - i0)
            hht = np.arange(hh_len, dtype=np.float32) / SR
            hz = np.diff(np.diff(noise_full[i0 : i0 + hh_len], prepend=0.0), prepend=0.0)
            hh = hz * np.exp(-hht * 45.0) * (0.042 if is_outro else 0.030)
            left[i0 : i0 + hh_len] += hh
            right[i0 : i0 + hh_len] += hh

        if bar_step in mel_map:
            m_len = min(int(0.34 * SR), n - i0)
            mt = np.arange(m_len, dtype=np.float32) / SR
            mf = mel_map[bar_step]
            tone = 0.65 * np.sin(2.0 * np.pi * mf * mt) + 0.25 * np.sin(2.0 * np.pi * mf * 2.0 * mt) * np.exp(-mt * 14.0)
            env = np.exp(-mt * 8.5) * (1.0 - np.exp(-mt * 400.0))
            plk = tone * env * (0.09 if is_outro else 0.065)
            left[i0 : i0 + m_len] += plk * 1.06
            right[i0 : i0 + m_len] += plk * 0.94

    return np.stack([left, right], axis=1)


def compute_bgm_ducking(master_vo: np.ndarray, total_samples: int, mute_start: float, mute_end: float) -> np.ndarray:
    speech_energy = np.abs(master_vo[:total_samples, 0])
    win = int(0.18 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.convolve(speech_energy, kernel, mode="same")
    active = np.clip((env - 0.012) / 0.055, 0.0, 1.0)
    duck = 1.0 - 0.55 * active
    t = np.arange(total_samples, dtype=np.float32) / SR
    duck[(t >= mute_start - 0.2) & (t < mute_end)] = 0.0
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
Style: HookTop,Paytone One,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,6,3,8,50,50,185,1
Style: HookGold,Paytone One,86,&H001AD2FF,&H001AD2FF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,6,3,8,50,50,280,1
Style: Badge,Anton,34,&H00E8E8E8,&H00FFFFFF,&H00181818,&H90000000,0,0,0,0,100,100,1.5,0,3,2,0,8,50,50,435,1
Style: SubBig,Anton,90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H95000000,0,0,0,0,100,100,1,0,1,7,4,2,50,50,485,1
Style: SubPunch,Anton,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H95000000,0,0,0,0,100,100,1,0,1,8,5,2,50,50,480,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,0:00:00.00,{to_ass_time(end_all)},HookTop,,0,0,0,,ISHOWSPEED CHỐT TOUR CHÂU Á
Dialogue: 2,0:00:00.00,{to_ass_time(end_all)},HookGold,,0,0,0,,CÓ TÊN VIỆT NAM!
Dialogue: 2,0:00:00.00,{to_ass_time(end_all)},Badge,,0,0,0,,  THE ASIA TOUR PART II  •  CHÍNH THỨC  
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
            "Cầm hộ chiếu bước ra sân bay, anh chàng này vừa ngơ ngác liền chạm mặt loạt nhân vật từng gây bão.",
            "Cầm hộ chiếu bước ra sân bay, anh chàng này vừa ngơ ngác liền chạm mặt loạt nhân vật từng gây bão!",
        ),
        (
            "vo2",
            "Từ sư thầy Thiếu Lâm đến võ sĩ cơ bắp cuồn cuộn, ai đi ngang qua cũng ra hiệu cực kỳ bí ẩn.",
            "Từ sư thầy Thiếu Lâm đến võ sĩ cơ bắp cuồn cuộn, ai đi ngang qua cũng ra hiệu cực kỳ bí ẩn.",
        ),
        (
            "vo3",
            "Bất ngờ nhất là bà ngoại mặc áo giống y hệt bước tới, khiến cậu bạn đứng hình toàn tập.",
            "Bất ngờ nhất là bà ngoại mặc áo giống y hệt bước tới, khiến cậu bạn đứng hình toàn tập!",
        ),
        (
            "vo4",
            "Và rồi cú chốt chính thức đã lộ diện!",
            "Và rồi cú chốt chính thức đã lộ diện!",
        ),
        (
            "vo5",
            "Chuyến lưu diễn Châu Á phần hai đã chốt lịch, và trong danh sách có cả Việt Nam! Bạn muốn anh ghé tỉnh nào?",
            "Chuyến lưu diễn Châu Á phần 2 đã chốt lịch, và trong danh sách có cả Việt Nam! Bạn muốn anh ghé tỉnh nào?",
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

    # Timed chunks for the original bilingual reveal in s4 (src 42.2s -> 55.6s, dur=13.4s)
    # 46.2s -> 47.7s (offset 4.0..5.5): "Hello! Mr Speed!"
    # 48.7s -> 51.0s (offset 6.5..8.8): "Ni hao! Wo lai le!"
    # 52.5s -> 55.6s (offset 10.3..13.4): HK fanfare + THE ASIA TOUR PART II
    s4_chunks = [
        [(3.95, 4.55, "XIN CHÀO,"), (4.55, 5.45, "NGÀI SPEED!")],
        [(6.45, 7.15, "XIN CHÀO!"), (7.45, 8.85, "TÔI ĐÃ TRỞ LẠI!")],
        [(10.25, 11.15, "ASIA TOUR"), (11.15, 13.20, "PHẦN HAI!")],
    ]

    timeline = [
        {
            "id": "s1",
            "src_start": 3.0,
            "dur": 8.8,  # 3.0 -> 11.8 (includes monk tapping shoulder at 9.2..11.5)
            "mode": "normal",
            "vo": "vo1",
            "orig_gain": 0.25,
            "whoosh": False,
            "boom_at": None,
        },
        {
            "id": "s2",
            "src_start": 16.4,
            "dur": 8.0,  # 16.4 -> 24.4 (Muay Thai fighter bow)
            "mode": "normal",
            "vo": "vo2",
            "orig_gain": 0.25,
            "whoosh": True,
            "boom_at": None,
        },
        {
            "id": "s3",
            "src_start": 32.3,
            "dur": 8.2,  # 32.3 -> 40.5 (Hoodie grandma yells around 37.5 = +5.2s)
            "mode": "normal",
            "vo": "vo3",
            "orig_gain": 0.25,
            "whoosh": True,
            "boom_at": None,
        },
        {
            "id": "s4",
            "src_start": 42.2,
            "dur": 13.4,  # 42.2 -> 55.6 (Uncle + Ni hao Wo lai le + Brass fanfare logo)
            "mode": "zoom_logo",
            "vo": "vo4",  # short 2.3s VO finishes right at 2.5s before Uncle speaks at 4.0s!
            "orig_gain": 1.0,
            "whoosh": True,
            "boom_at": 10.30,
            "extra_chunks": s4_chunks,
        },
        {
            "id": "s5",
            "src_start": 55.7,
            "dur": max(6.8, vo_durs["vo5"] + 0.6),  # Country list + VIETNAM zoom-hold!
            "mode": "hold_vietnam",
            "vo": "vo5",
            "orig_gain": 0.25,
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

        # Full 1080p source -> compose 1080x1920 cleanly (608px tall center 16:9 frame + blurred motion backdrop)
        if seg["mode"] == "zoom_logo":
            fg_filter = (
                "scale=w='if(gte(t,10.2),1210,1080)':h='if(gte(t,10.2),680,608)':eval=frame:flags=lanczos,"
                "crop=1080:608:(iw-1080)/2:(ih-608)/2"
            )
            fc = (
                "[0:v]split=2[bg][fg];"
                "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                "gblur=sigma=32,eq=brightness=-0.24:saturation=1.15[bg_out];"
                f"[fg]{fg_filter}[fg_out];"
                "[bg_out][fg_out]overlay=0:(1920-h)/2-90[out]"
            )
            in_args = ["-ss", f"{seg['src_start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_VIDEO)]
        elif seg["mode"] == "hold_vietnam":
            # Play 55.7 -> 58.3 then tpad clone last frame, plus highlight box around VIETNAM on bottom-right!
            # Inside 1080x608 frame (top-left of overlay is y = (1920-608)/2 - 90 = 566):
            # VIETNAM text in 1920x1080 sits around x=1420..1690, y=675..735 -> scaled by 1080/1920 (0.5625):
            # x=800..955, y=380..418 inside the 1080x608 center frame!
            fc = (
                "[0:v]split=2[bg][fg];"
                "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                "gblur=sigma=32,eq=brightness=-0.24:saturation=1.15,"
                f"tpad=stop_mode=clone:stop_duration={dur:.3f}[bg_out];"
                "[fg]scale=1080:608:flags=lanczos,"
                "drawbox=x=888:y=370:w=138:h=40:color=0xFF3B30@0.95:t=4:enable='gte(t,1.3)',"
                f"tpad=stop_mode=clone:stop_duration={dur:.3f}[fg_out];"
                f"[bg_out][fg_out]overlay=0:(1920-h)/2-90,trim=duration={dur:.3f},setpts=PTS-STARTPTS[out]"
            )
            in_args = ["-ss", f"{seg['src_start']:.3f}", "-t", "2.600", "-i", str(SRC_VIDEO)]
        else:
            fc = (
                "[0:v]split=2[bg][fg];"
                "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                "gblur=sigma=32,eq=brightness=-0.24:saturation=1.15[bg_out];"
                "[fg]scale=1080:608:flags=lanczos[fg_out];"
                "[bg_out][fg_out]overlay=0:(1920-h)/2-90[out]"
            )
            in_args = ["-ss", f"{seg['src_start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_VIDEO)]

        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                *in_args,
                "-filter_complex", fc, "-map", "[out]",
                "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-pix_fmt", "yuv420p", str(clip_mp4),
            ],
            check=True,
        )

        # Extract original audio (or silence-padded for hold_vietnam)
        if seg["mode"] == "hold_vietnam":
            sp.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{seg['src_start']:.3f}", "-t", "2.600", "-i", str(SRC_VIDEO),
                    "-vn", "-af", f"apad=whole_dur={dur:.3f}",
                    "-ac", "2", "-ar", str(SR), str(clip_wav),
                ],
                check=True,
            )
        else:
            sp.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{seg['src_start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_VIDEO),
                    "-vn", "-ac", "2", "-ar", str(SR), str(clip_wav),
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

        # Dynamic ducking inside s4: lower orig during vo4 (0..2.7s), raise to 100% after 3.2s!
        gain_curve = np.full(len(orig_arr), seg["orig_gain"], dtype=np.float32)
        if seg["id"] == "s4":
            t_local = np.arange(len(orig_arr), dtype=np.float32) / SR
            gain_curve = np.where(t_local < 2.6, 0.18, np.where(t_local < 3.4, 0.18 + 0.82 * (t_local - 2.6) / 0.8, 1.0))

        end_idx = min(len(master_orig), idx0 + len(orig_arr))
        n_copy = end_idx - idx0
        master_orig[idx0:end_idx] += orig_arr[:n_copy] * gain_curve[:n_copy, None]

        vo_offset = 0.15
        if seg["vo"]:
            vo_arr = read_wav_stereo(WORK_DIR / f"{seg['vo']}.wav")
            vo_start = idx0 + int(vo_offset * SR)
            vo_end = min(len(master_vo), vo_start + len(vo_arr))
            master_vo[vo_start:vo_end] += vo_arr[: vo_end - vo_start] * 1.15
            chunks = chunk_words(vo_timed_words[seg["vo"]], max_words=3, max_chars=16)
            sub_events.extend(emit_word_pop_events(chunks, cur_t + vo_offset, "SubBig"))

        if "extra_chunks" in seg:
            sub_events.extend(emit_word_pop_events(seg["extra_chunks"], cur_t, "SubPunch"))

        if seg["whoosh"] and whoosh_arr is not None:
            ws = idx0
            we = min(len(master_sfx), ws + len(whoosh_arr))
            master_sfx[ws:we] += whoosh_arr[: we - ws] * 0.24

        if seg["boom_at"] is not None and boom_arr is not None:
            bs = idx0 + int(seg["boom_at"] * SR)
            be = min(len(master_sfx), bs + len(boom_arr))
            master_sfx[bs:be] += boom_arr[: be - bs] * 0.40

        cur_t += dur

    concat_txt = WORK_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths) + "\n", encoding="utf-8")
    raw_concat_mp4 = WORK_DIR / "raw_concat.mp4"
    sp.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_concat_mp4)],
        check=True,
    )

    # Find s4 window to keep beat muted during Uncle/Speed Chinese & HK Brass fanfare
    s4_start = sum(s["dur"] for s in timeline[:3]) + 3.2
    s4_end = sum(s["dur"] for s in timeline[:4])

    n_tot = int(cur_t * SR)
    bgm_raw = build_trap_beat(cur_t + 0.5, s4_start, s4_end)[:n_tot]
    duck_env = compute_bgm_ducking(master_vo, n_tot, s4_start, s4_end)
    bgm_arr = bgm_raw * duck_env * 1.10
    mix = master_orig[:n_tot] + master_vo[:n_tot] + master_sfx[:n_tot] + bgm_arr
    fo = int(0.5 * SR)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    mix_wav = WORK_DIR / "mix.wav"
    write_wav_stereo(mix_wav, mix)

    ass_path = WORK_DIR / "subtitles.ass"
    build_ass(sub_events, cur_t, ass_path)

    final_mp4 = OUT_DIR / "Speed-Asia-Tour-Vietnam-9x16.mp4"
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
            "-vf", "fps=1/7.5,scale=360:-1,tile=3x2", "-frames:v", "1", str(sheet),
        ],
        check=True,
    )
    print(f"DONE: {final_mp4} ({final_mp4.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
