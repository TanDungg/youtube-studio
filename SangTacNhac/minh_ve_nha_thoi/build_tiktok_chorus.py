# -*- coding: utf-8 -*-
"""Build TikTok 9:16 (1080x1920 @ 30fps) Lyric Video for the Chorus of
'Mình Về Nhà Thôi' — Nấmm Music.

Refined Studio Version:
1. Title ('Mình Về Nhà Thôi') in romantic Vietnamese calligraphy (SVN-Dancing Script)
   and artist ('NẤMM') in sleek VNF Quicksand Bold (zero boxes, no 'Ngày 1/30' banner).
   Anton is reserved exclusively for the rolling karaoke lyrics.
2. True studio-grade 56-bar symmetrical FFT audio spectrum visualizer with soft golden glow,
   smooth attack/decay physics, and 2x supersampled rounded pill bars.
3. True continuous 3-stage conveyor-belt rolling lyrics (Apple Music / pro MV style):
   - Stage 1 (Preview): new line glides smoothly up from below into the waiting slot.
   - Stage 2 (Active): waiting line glides seamlessly up into center, scales up to 100%,
     brightens, and runs Whisper word-by-word golden karaoke sweep (\kf) with ZERO blink.
   - Stage 3 (Exit): finished golden line glides smoothly up and fades out as the next
     line rises into its place.
"""
import math
import random
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PROJ = Path(__file__).resolve().parent
LOCAL_FONTS = PROJ / "_fonts"
FONT_SOURCES = [
    Path(r"C:\Windows\Fonts\SVN-Dancing script.ttf"),
    Path(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf"),
    Path(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf"),
]

BG_IMG = PROJ / "bg_wedding_9x16.jpg"
AUDIO_SRC = PROJ / "Minh_Ve_Nha_Thoi_Chorus_TikTok.mp3"
ASS_OUT = PROJ / "Minh_Ve_Nha_Thoi_Chorus_TikTok.ass"
SRT_OUT = PROJ / "Minh_Ve_Nha_Thoi_Chorus_TikTok.srt"
MP4_OUT = PROJ / "Minh_Ve_Nha_Thoi_Chorus_TikTok_1080x1920.mp4"
QA_GRID = PROJ / "_qa_tiktok_preview.jpg"
QA_ROLL = PROJ / "_qa_rolling_transition.jpg"

W, H = 1080, 1920
FPS = 30
OFFSET = 64.96
DUR = 36.20

# Exact Whisper word-level aligned Chorus 1 lyrics (absolute timestamps in full MP3)
CHORUS_LINES = [
    (False, [("Mình", 64.96, 65.38), ("chung", 65.38, 65.62), ("lối,", 65.62, 66.14), ("mình", 66.14, 66.36), ("chung", 66.36, 66.68), ("đôi", 66.68, 67.06)]),
    (True,  [("Từ", 67.06, 67.44), ("hôm", 67.44, 67.64), ("nay", 67.64, 67.94), ("về", 67.94, 68.08), ("chung", 68.08, 68.42), ("một", 68.42, 68.64), ("nhà", 68.64, 69.02)]),
    (False, [("Nghe", 69.02, 69.44), ("tim", 69.44, 69.70), ("đập,", 69.70, 70.14), ("cứ", 70.14, 70.44), ("bồi", 70.44, 70.70), ("hồi", 70.70, 71.06)]),
    (False, [("Như", 71.06, 71.46), ("lần", 71.46, 71.68), ("đầu", 71.68, 71.94), ("gặp", 71.94, 72.20), ("em", 72.20, 72.44), ("đó", 72.44, 72.72), ("mà", 72.72, 72.98)]),
    (False, [("Chẳng", 72.98, 73.44), ("cần", 73.44, 73.64), ("nói", 73.64, 74.08), ("lời", 74.08, 74.40), ("hoa", 74.40, 74.72), ("mỹ", 74.72, 75.02)]),
    (False, [("Chỉ", 75.02, 75.48), ("thương", 75.48, 75.72), ("em", 75.72, 76.18), ("từng", 76.18, 76.44), ("chút", 76.44, 76.74), ("thôi", 76.74, 77.26)]),
    (False, [("Chỉ", 77.26, 77.62), ("cần", 77.62, 77.72), ("thấy", 77.72, 77.96), ("em", 77.96, 78.20), ("cười", 78.20, 78.44), ("mỗi", 78.44, 78.72), ("ngày", 78.72, 79.02)]),
    (True,  [("Là", 79.02, 79.62), ("anh", 79.62, 80.00), ("hạnh", 80.00, 80.14), ("phúc", 80.14, 80.44), ("lắm", 80.44, 80.92), ("rồi", 80.92, 81.20)]),
    (False, [("Mình", 81.20, 81.46), ("chung", 81.46, 81.72), ("bước,", 81.72, 82.20), ("mình", 82.20, 82.42), ("chung", 82.42, 82.74), ("hướng", 82.74, 83.18)]),
    (False, [("Từ", 83.18, 83.50), ("hôm", 83.50, 83.72), ("nay", 83.72, 84.00), ("hết", 84.00, 84.18), ("rồi", 84.18, 84.52), ("đợi", 84.52, 84.72), ("chờ", 84.72, 85.10)]),
    (False, [("Sớm", 85.10, 85.56), ("thức", 85.56, 85.68), ("giấc,", 85.68, 86.24), ("tối", 86.24, 86.50), ("quay", 86.50, 86.74), ("về", 86.74, 87.06)]),
    (False, [("Thấy", 87.06, 87.54), ("lòng", 87.54, 87.74), ("này", 87.74, 88.00), ("vui", 88.00, 88.24), ("đến", 88.24, 88.46), ("không", 88.46, 88.78), ("ngờ", 88.78, 89.12)]),
    (False, [("Dẫu", 89.12, 89.52), ("mai", 89.52, 89.70), ("sau", 89.70, 90.00), ("dòng", 90.00, 90.26), ("đời", 90.26, 90.52), ("vội", 90.52, 90.68), ("vã", 90.68, 91.12)]),
    (False, [("Vẫn", 91.12, 91.50), ("có", 91.50, 91.74), ("nơi", 91.74, 92.06), ("thuộc", 92.06, 92.18), ("về", 92.18, 92.54), ("đôi", 92.54, 92.74), ("ta", 92.74, 93.12)]),
    (False, [("Gọi", 93.12, 93.66), ("tên", 93.66, 93.80), ("em", 93.80, 94.02), ("giữa", 94.02, 94.30), ("bao", 94.30, 94.54), ("tiếng", 94.54, 94.82), ("cười...", 94.82, 95.14)]),
    (True,  [("Này", 95.14, 95.54), ("em", 95.54, 95.82), ("ơi,", 95.82, 96.48), ("mình", 96.48, 96.96), ("về", 96.96, 97.28), ("nhà", 97.28, 97.50), ("thôi!", 97.50, 98.56)]),
]


def fmt_ass(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h = cs // 360000
    cs %= 360000
    m = cs // 6000
    cs %= 6000
    s = cs // 100
    cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def run(cmd, cwd=None):
    res = subprocess.run(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace"
    )
    if res.returncode != 0:
        print("CMD FAILED:", " ".join(str(c) for c in cmd))
        print(res.stdout[-2500:])
        raise RuntimeError(f"Exit code {res.returncode}")
    return res.stdout


def stage_fonts():
    LOCAL_FONTS.mkdir(exist_ok=True)
    for src in FONT_SOURCES:
        dst = LOCAL_FONTS / src.name
        if not dst.exists():
            shutil.copy2(src, dst)


def prepare_canvas(src: Path, dst: Path):
    """Create 1350x2400 high-res 9:16 canvas with soft top/bottom readability scrims."""
    im = Image.open(src).convert("RGB")
    tw, th = 1350, 2400
    src_r = im.width / im.height
    dst_r = tw / th
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        left = (im.width - nw) // 2
        im = im.crop((left, 0, left + nw, im.height))
    else:
        nh = int(im.width / dst_r)
        top = (im.height - nh) // 2
        im = im.crop((0, top, im.width, top + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS).convert("RGBA")

    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Gentle top dark-emerald canopy scrim (y: 0 -> 28%)
    top_end = int(th * 0.28)
    for y in range(0, top_end):
        r = 1.0 - (y / top_end)
        alpha = int(115 * (r ** 1.5))
        draw.line([(0, y), (tw, y)], fill=(8, 16, 12, alpha))

    # Gentle lower warm-shadow scrim (y: 65% -> 100%)
    bot_start = int(th * 0.65)
    for y in range(bot_start, th):
        r = (y - bot_start) / (th - bot_start)
        alpha = int(165 * (r ** 1.3))
        draw.line([(0, y), (tw, y)], fill=(11, 8, 6, alpha))

    out = Image.alpha_composite(im, overlay).convert("RGB")
    out.save(dst, quality=96)


def render_spectrum_overlay(out_mov: Path, total_frames: int):
    """Render a crisp studio-grade 56-bar symmetrical FFT equalizer spectrum overlay
    (760x108 RGBA lossless utvideo) with smooth attack/decay physics, rounded pill bars,
    and warm golden bloom.
    """
    sr = 48000
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", str(AUDIO_SRC),
            "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1",
        ]
    )
    samples = np.frombuffer(raw, dtype=np.float32)

    n_fft = 2048
    window = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)

    # 28 logarithmic frequency bands from 50 Hz -> 8500 Hz (mirrored -> 56 bars)
    half_bars = 28
    edges = np.geomspace(50.0, 8500.0, half_bars + 1)
    band_bins = []
    for k in range(half_bars):
        idx = np.where((freqs >= edges[k]) & (freqs < edges[k + 1]))[0]
        if len(idx) == 0:
            nearest = int(np.argmin(np.abs(freqs - 0.5 * (edges[k] + edges[k + 1]))))
            idx = np.array([nearest])
        band_bins.append(idx)

    # Compute raw magnitudes per frame
    raw_levels = np.zeros((total_frames, half_bars), dtype=np.float32)
    hop = sr / FPS
    for f in range(total_frames):
        center = int(round(f * hop))
        st = center - n_fft // 2
        if st < 0:
            seg = np.pad(samples[: st + n_fft], (-st, 0))
        elif st + n_fft > len(samples):
            seg = np.pad(samples[st:], (0, st + n_fft - len(samples)))
        else:
            seg = samples[st : st + n_fft]
        if len(seg) < n_fft:
            seg = np.pad(seg, (0, n_fft - len(seg)))
        spec = np.abs(np.fft.rfft(seg * window))
        for k, idx in enumerate(band_bins):
            # Subtle perceptual tilt so treble/mids stay lively without bass drowning everything
            tilt = 1.0 + 0.032 * k
            raw_levels[f, k] = np.sqrt(np.mean(spec[idx] ** 2)) * tilt

    # Global robust normalization (97th percentile per-band blend so every bar dances cleanly)
    global_p98 = float(np.percentile(raw_levels, 98.5)) + 1e-6
    band_p98 = np.percentile(raw_levels, 98.0, axis=0) + 1e-6
    ref_scale = 0.55 * global_p98 + 0.45 * band_p98
    norm = np.clip(raw_levels / ref_scale, 0.0, 1.15)
    # Soft compression curve for punchy yet smooth pop response
    norm = np.power(np.clip(norm, 0.0, 1.0), 0.78)

    # Spatial bell taper gently shaping outer treble bars + smooth attack/decay physics
    taper = np.array([1.0 - 0.38 * ((k / (half_bars - 1)) ** 1.7) for k in range(half_bars)], dtype=np.float32)
    smoothed = np.zeros_like(norm)
    prev = np.zeros(half_bars, dtype=np.float32)
    for f in range(total_frames):
        target = norm[f] * taper
        # Smooth neighboring spatial blend for liquid wave cohesion
        spatial = 0.72 * target + 0.14 * np.roll(target, 1) + 0.14 * np.roll(target, -1)
        spatial[0] = 0.82 * target[0] + 0.18 * target[1]
        spatial[-1] = 0.82 * target[-1] + 0.18 * target[-2]
        cur = np.where(spatial > prev, prev + 0.62 * (spatial - prev), prev * 0.76 + 0.24 * spatial)
        # Gentle fade-in / fade-out matching audio envelope
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.35:
            env = t_sec / 0.35
        elif t_sec > DUR - 1.8:
            env = max(0.0, (DUR - t_sec) / 1.8)
        smoothed[f] = cur * env
        prev = cur

    # Render 2x supersampled RGBA frames and pipe directly to FFmpeg lossless utvideo RGBA
    ow, oh = 760, 108
    sw, sh = ow * 2, oh * 2
    total_bars = half_bars * 2  # 56 symmetrical bars
    bar_w = 12   # 6px after 2x downsample
    gap = 14     # 7px after 2x downsample
    step = bar_w + gap
    span_w = total_bars * step - gap
    x0 = (sw - span_w) // 2
    cy = sh // 2
    max_half_h = 84  # 42px up + 42px down after downsample -> crisp 84px max bar height!
    min_half_h = 6   # 3px subtle resting pill

    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{ow}x{oh}", "-r", str(FPS),
            "-i", "pipe:0",
            "-c:v", "utvideo", "-pix_fmt", "rgba",
            str(out_mov),
        ],
        stdin=subprocess.PIPE,
    )

    for f in range(total_frames):
        half = smoothed[f]
        # Mirror symmetrically: bass in the center, shimmering mids/highs flowing outward!
        bars = np.concatenate([half[::-1], half])

        glow_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        core_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core_layer)

        # Subtle refined glowing hairline baseline
        cd.rounded_rectangle([x0 - 16, cy - 2, x0 + span_w + 16, cy + 2], radius=2, fill=(255, 224, 152, 85))

        for bi, val in enumerate(bars):
            bx = x0 + bi * step
            hh = int(round(min_half_h + val * (max_half_h - min_half_h)))
            # Warm champagne-gold glow behind active bars
            glow_alpha = int(55 + 135 * val)
            gd.rounded_rectangle(
                [bx - 4, cy - hh - 4, bx + bar_w + 4, cy + hh + 4],
                radius=(bar_w + 8) // 2,
                fill=(255, 198, 76, glow_alpha),
            )
            # Crisp luminous bar: warm gold body with bright cream-white center highlight
            bar_r = bar_w // 2
            # Outer gold pill
            cd.rounded_rectangle(
                [bx, cy - hh, bx + bar_w, cy + hh],
                radius=bar_r,
                fill=(255, 214, 118, int(185 + 70 * val)),
            )
            # Bright cream-white inner core (subtle gradient feel!)
            inner_hh = max(3, int(hh * 0.68))
            cd.rounded_rectangle(
                [bx + 2, cy - inner_hh, bx + bar_w - 2, cy + inner_hh],
                radius=max(2, (bar_w - 4) // 2),
                fill=(255, 250, 236, int(190 + 65 * val)),
            )

        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=7))
        frame_hi = Image.alpha_composite(glow_layer, core_layer)
        frame_lo = frame_hi.resize((ow, oh), Image.Resampling.LANCZOS)
        ff.stdin.write(frame_lo.tobytes())

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"Spectrum FFmpeg pipe failed with code {rc}")
    print(f"Rendered 56-bar FFT spectrum overlay ({total_frames} frames): {out_mov.name}")


def build_ass_and_srt():
    # NOTE:
    # - SongTitle uses 'SVN-Dancing Script' (romantic calligraphy, NOT Anton!)
    # - ArtistName uses 'VNF Quicksand' Bold (clean luxury sans, NOT Anton, NO boxes!)
    # - LyricRoll uses 'Anton' EXCLUSIVELY for rolling karaoke lyrics!
    header = """[Script Info]
Title: Mình Về Nhà Thôi - Nấmm (TikTok 9:16 Chorus Lyric Video)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SongTitle,SVN-Dancing Script,124,&H00FFFDF8,&H00FFFDF8,&H220A0704,&HA8000000,0,0,0,0,100,100,1.5,0,1,2.6,4.5,5,40,40,40,1
Style: ArtistName,VNF Quicksand,42,&H0078DAFF,&H0078DAFF,&H240A0704,&H98000000,-1,0,0,0,100,100,12.0,0,1,1.6,2.8,5,60,60,40,1
Style: LyricRoll,Anton,74,&H006CD4FF,&H00FFFDF8,&H180B0704,&HA5000000,0,0,0,0,100,100,1.2,0,1,3.2,4.4,5,60,60,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(202604)

    # 1. Floating warm golden bokeh orbs drifting gently upward
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(26):
        t = rng.uniform(0.0, 3.8)
        while t < DUR - 0.6:
            life = rng.uniform(4.0, 6.8)
            en = min(DUR, t + life)
            x1 = rng.randint(40, 1040)
            y1 = rng.randint(200, 1860)
            dx = rng.randint(-90, 90)
            dy = rng.randint(-190, -70)
            x2 = max(20, min(1060, x1 + dx))
            y2 = max(40, min(1880, y1 + dy))
            sc = rng.randint(45, 125)
            fade_ms = int(min(1300, (en - t) * 400))
            col = rng.choice(["&H007CE4FF", "&H009CEEFF", "&H0064D0FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H8055B8FF&\\bord2.2\\blur5.0"
                f"\\alpha&H58&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.32)}\\fscy{int(sc*1.32)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.72)}\\fscy{int(sc*0.72)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.2, 1.8)

    # 2. Delicate drifting champagne-white rose petals fluttering diagonally
    petal_shape = "m 0 -7 b 5 -5 7 0 2 7 b -3 5 -6 -1 0 -7"
    for _ in range(14):
        t = rng.uniform(0.0, 3.2)
        while t < DUR - 0.8:
            life = rng.uniform(4.5, 7.5)
            en = min(DUR, t + life)
            x1 = rng.randint(80, 1080)
            y1 = rng.randint(-40, 950)
            x2 = max(-40, x1 - rng.randint(140, 320))
            y2 = min(1960, y1 + rng.randint(360, 680))
            sc = rng.randint(75, 135)
            r1 = rng.randint(-45, 45)
            r2 = r1 + rng.randint(90, 220)
            col = rng.choice(["&H00F2F7FF", "&H00E8F2FF", "&H00DFF0FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\bord0\\blur1.4"
                f"\\alpha&H48&\\fad(900,1100)\\fscx{sc}\\fscy{sc}\\frz{r1}"
                f"\\t(0,{int(life*1000)},\\frz{r2})\\p1}}{petal_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.4, 2.2)

    # 3. Twinkling 4-point golden sparkles gently framing the romantic title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    star_spots = [(155, 270, 0.2, 84), (925, 260, 1.4, 88), (275, 415, 2.3, 66), (805, 412, 0.9, 70)]
    for sx, sy, phase, max_sc in star_spots:
        t = phase
        while t < DUR - 0.6:
            en = min(DUR, t + 2.4)
            events.append(
                f"Dialogue: 2,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\pos({sx},{sy})\\1c&H00B8EEFF&\\3c&H8070D0FF&\\bord1.4\\blur3.0"
                f"\\fad(800,900)\\fscx25\\fscy25"
                f"\\t(0,1100,\\fscx{max_sc}\\fscy{max_sc}\\frz35)"
                f"\\t(1100,2400,\\fscx20\\fscy20\\frz70)\\p1}}{star_shape}{{\\p0}}"
            )
            t += 3.8

    # 4. Clean Floating Header (NO 'Ngày 1/30', NO Anton on title/artist, NO boxes!)
    t0, t_end = fmt_ass(0.0), fmt_ass(DUR)

    # Romantic Calligraphy Title: Mình Về Nhà Thôi (SVN-Dancing Script)
    events.append(
        f"Dialogue: 3,{t0},{t_end},SongTitle,,0,0,0,,"
        f"{{\\an5\\move(540,305,540,285,0,580)\\blur3.0\\t(0,450,\\blur0.25)\\fad(500,950)}}Mình Về Nhà Thôi"
    )

    # Centered thin champagne-gold divider bar well below descenders
    events.append(
        f"Dialogue: 3,{t0},{t_end},VectorFX,,0,0,0,,"
        f"{{\\an5\\pos(540,378)\\1c&H0078DAFF&\\1a&H30&\\bord0\\shad0\\fad(650,950)\\p1}}"
        f"m 0 0 l 260 0 l 260 2 l 0 2{{\\p0}}"
    )

    # Elegant Artist Name: NẤMM (VNF Quicksand Bold, airy tracking, zero box)
    events.append(
        f"Dialogue: 3,{t0},{t_end},ArtistName,,0,0,0,,"
        f"{{\\an5\\move(540,444,540,428,0,620)\\fad(600,950)}}NẤMM"
    )

    # 5. TRUE CONTINUOUS 3-STAGE ROLLING CONVEYOR-BELT ANTON KARAOKE LYRICS!
    # Vertical conveyor slots (cleanly below spectrum @ y=1286..1394, safely above TikTok bottom UI):
    Y_EXIT   = 1418  # Finished active line glides UP here and vanishes
    Y_ACTIVE = 1498  # Center active karaoke slot (100% scale, full bright + gold sweep)
    Y_NEXT   = 1580  # Waiting upcoming line slot (65% scale, soft muted white)
    Y_ENTER  = 1638  # New line glides smoothly UP from here into Y_NEXT

    WAIT_SCALE = 65
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H58&"
    TRANS_MS   = 300
    EXIT_SEC   = 0.34

    n = len(CHORUS_LINES)
    # Precompute exact centisecond-snapped line boundaries so Stage 1 -> 2 -> 3 hand off with ZERO blink!
    starts = []
    ends = []
    for i, (is_hook, words) in enumerate(CHORUS_LINES):
        st = round(max(0.0, words[0][1] - OFFSET), 2)
        starts.append(st)
    for i in range(n):
        if i + 1 < n:
            ends.append(starts[i + 1])
        else:
            ends.append(33.85)

    srt_entries = []
    for i, (is_hook, words) in enumerate(CHORUS_LINES):
        st = starts[i]
        en = ends[i]
        plain_text = " ".join(w[0] for w in words)

        # Build syllable-exact \kf karaoke tags aligned to Stage 2 [st .. en]
        kf_parts = []
        for wi, (wtext, ws, we) in enumerate(words):
            rel_s = max(0.0, ws - OFFSET)
            rel_e = max(rel_s + 0.06, we - OFFSET)
            if wi + 1 < len(words):
                next_s = max(rel_e, words[wi + 1][1] - OFFSET)
                dur_cs = max(6, int(round((next_s - rel_s) * 100)))
            else:
                dur_cs = max(12, int(round((rel_e - rel_s) * 100)))
            sep = " " if wi < len(words) - 1 else ""
            kf_parts.append(f"{{\\kf{dur_cs}}}{wtext}{sep}")
        karaoke_str = "".join(kf_parts)

        active_scale = 104 if is_hook else 100
        gold_col = "&H0058CCFF&" if is_hook else "&H006CD4FF&"
        white_col = "&H00FFFDF8&"

        # --- STAGE 1: PREVIEW (waiting below while line i-1 is singing) ---
        # Enters smoothly from Y_ENTER -> Y_NEXT at starts[i-1], stays rock steady at Y_NEXT until starts[i]
        if i > 0:
            prev_st = starts[i - 1]
            stage1_tag = (
                f"{{\\an5\\move(540,{Y_ENTER},540,{Y_NEXT},0,{TRANS_MS})"
                f"\\1c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\alpha&HFF&\\t(0,{TRANS_MS},0.65,\\alpha{WAIT_ALPHA})}}"
            )
            events.append(
                f"Dialogue: 3,{fmt_ass(prev_st)},{fmt_ass(st)},LyricRoll,,0,0,0,,{stage1_tag}{plain_text}"
            )

        # --- STAGE 2: PROMOTE TO ACTIVE + WORD-BY-WORD KARAOKE ---
        # Starts at EXACT visual state where Stage 1 ended (Y_NEXT, WAIT_SCALE, WAIT_ALPHA, white_col)
        # and glides UP into Y_ACTIVE while scaling 65% -> 100%, brightening -> opaque, and sweeping gold!
        if i == 0:
            # First line enters gracefully at t=0.00
            stage2_tag = (
                f"{{\\an5\\move(540,{Y_ACTIVE + 32},540,{Y_ACTIVE},0,260)"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx92\\fscy92\\t(0,260,0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha&HAA&\\t(0,220,\\alpha&H00&)}}"
            )
        else:
            stage2_tag = (
                f"{{\\an5\\move(540,{Y_NEXT},540,{Y_ACTIVE},0,{TRANS_MS})"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\t(0,{TRANS_MS},0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha{WAIT_ALPHA}\\t(0,{int(TRANS_MS * 0.85)},\\alpha&H00&)}}"
            )
        events.append(
            f"Dialogue: 4,{fmt_ass(st)},{fmt_ass(en)},LyricRoll,,0,0,0,,{stage2_tag}{karaoke_str}"
        )

        # --- STAGE 3: PUSH UP & FADE OUT ---
        # Starts at EXACT state where Stage 2 finished (Y_ACTIVE, active_scale, full gold_col, opaque)
        # and glides UP to Y_EXIT while shrinking slightly & fading smoothly to invisible!
        exit_end = min(DUR, en + EXIT_SEC)
        exit_ms = int(round((exit_end - en) * 1000))
        stage3_tag = (
            f"{{\\an5\\move(540,{Y_ACTIVE},540,{Y_EXIT},0,{exit_ms})"
            f"\\1c{gold_col}\\fscx{active_scale}\\fscy{active_scale}\\alpha&H00&"
            f"\\t(0,{exit_ms},0.75,\\fscx{EXIT_SCALE}\\fscy{EXIT_SCALE}\\alpha&HFF&)}}"
        )
        events.append(
            f"Dialogue: 3,{fmt_ass(en)},{fmt_ass(exit_end)},LyricRoll,,0,0,0,,{stage3_tag}{plain_text}"
        )

        srt_entries.append(f"{i + 1}\n{fmt_srt(st)} --> {fmt_srt(en)}\n{plain_text}\n")

    ASS_OUT.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    SRT_OUT.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {ASS_OUT.name} ({len(events)} events, continuous 3-stage rolling) and {SRT_OUT.name}")


def render_video():
    stage_fonts()
    canvas = PROJ / "_tmp_canvas_9x16.jpg"
    spec_mov = PROJ / "_tmp_spectrum_rgba.mkv"
    prepare_canvas(BG_IMG, canvas)

    total_frames = int(round(DUR * FPS))
    render_spectrum_overlay(spec_mov, total_frames)

    # Smooth cosine-eased slow breathing zoom-in (1.00 -> 1.08) + gentle drift
    p = f"(0.5-0.5*cos(PI*on/{total_frames}))"
    z = f"1.0+0.08*{p}"
    x = f"(iw-iw/zoom)*(0.50+0.035*sin(2*PI*on/{total_frames}))"
    y = f"(ih-ih/zoom)*(0.52-0.05*{p})"

    ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")

    fade_out_st = DUR - 1.6
    fc = (
        f"[0:v]zoompan=z='{z}':x='{x}':y='{y}':d={total_frames}:s={W}x{H}:fps={FPS},"
        f"setpts=PTS-STARTPTS[bg];"
        f"[1:v]setpts=PTS-STARTPTS[spec];"
        f"[bg][spec]overlay=(W-w)/2:1286:shortest=1,"
        f"subtitles='{ass_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={fade_out_st:.2f}:d=1.60,"
        f"format=yuv420p[vout]"
    )

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(canvas),
        "-i", str(spec_mov),
        "-i", str(AUDIO_SRC),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        str(MP4_OUT),
    ]
    print("Rendering polished 1080x1920 TikTok Chorus Lyric Video...")
    run(cmd)
    canvas.unlink(missing_ok=True)
    spec_mov.unlink(missing_ok=True)
    print("Rendered:", MP4_OUT)


def qa_verify():
    probe = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels",
        "-of", "default=noprint_wrappers=1",
        str(MP4_OUT),
    ])
    print("\n--- FFPROBE ---\n" + probe.strip())
    run(["ffmpeg", "-v", "error", "-xerror", "-i", str(MP4_OUT), "-f", "null", "-"])
    print("FULL DECODE CHECK: OK (0 errors)")

    # 1. 4-frame full-song visual strip (1.0s, 13.0s, 21.0s, 31.8s)
    stamps = [1.0, 13.0, 21.0, 31.8]
    thumbs = []
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_qa_f{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        thumbs.append(Image.open(tmp).resize((540, 960), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    grid = Image.new("RGB", (540 * 4, 960), (0, 0, 0))
    for idx, im in enumerate(thumbs):
        grid.paste(im, (idx * 540, 0))
    grid.save(QA_GRID, quality=92)
    print("Saved QA preview grid:", QA_GRID)

    # 2. 4-frame close-up of rolling transition at line 1 -> line 2 (t = 2.00s, 2.17s, 2.27s, 2.50s)
    roll_ts = [2.00, 2.17, 2.27, 2.50]
    crops = []
    for idx, ts in enumerate(roll_ts):
        tmp = PROJ / f"_qa_r{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        im = Image.open(tmp).crop((0, 1240, 1080, 1700)).resize((540, 230), Image.Resampling.LANCZOS)
        crops.append(im)
        tmp.unlink(missing_ok=True)
    rgrid = Image.new("RGB", (540 * 4, 230), (0, 0, 0))
    for idx, im in enumerate(crops):
        rgrid.paste(im, (idx * 540, 0))
    rgrid.save(QA_ROLL, quality=92)
    print("Saved rolling transition QA strip:", QA_ROLL)


def main():
    build_ass_and_srt()
    render_video()
    qa_verify()


if __name__ == "__main__":
    main()
