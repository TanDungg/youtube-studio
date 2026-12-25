# -*- coding: utf-8 -*-
"""Build TikTok 9:16 (1080x1920 @ 30fps) Lyric Video + Matching Cover Thumbnail for
Pre-Drop -> Chorus 1 + Whistle Hook (00:38.75 -> 01:12.75, 34.00s) of
'Chút Nắng Đầu Ngày' — Nấmm Music.

Follows the finalized Nấmm Music visual design system:
- Stacked two-tone Gaussian-glow PNG title ('SVN-Dancing Script': white + warm sunlit gold),
  glowing gold hairline divider, and airy 'VNF Quicksand' Bold artist ('NẤMM').
- Zero boxes behind text, zero 'Ngày X/30' clutter on video or thumbnail.
- 'Anton' reserved exclusively for continuous 3-stage rolling conveyor-belt karaoke lyrics
  aligned word-by-word via faster-whisper.
- True 56-bar symmetrical FFT champagne-gold equalizer placed cleanly below NẤMM in the
  sunlit foliage gap above the couple so the couple stays 100% unobstructed.
- Bespoke 9:16 Makoto Shinkai sunlit Vietnamese street illustration with gentle Ken Burns,
  floating sunlit dust motes, drifting fresh spring leaves, and twinkling sparkles.
"""
import math
import random
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

PROJ = Path(__file__).resolve().parent
LOCAL_FONTS = PROJ / "_fonts"
FONT_SOURCES = [
    Path(r"C:\Windows\Fonts\SVN-Dancing script.ttf"),
    Path(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf"),
    Path(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf"),
]

SRC_ART = Path(
    r"C:\Users\admin\.gemini\antigravity\brain\e926513c-b4da-45a5-9c27-229f28c14773"
    r"\chut_nang_dau_ngay_var1_tree_street_1797924887388.jpg"
)
BG_IMG = PROJ / "bg_chut_nang_9x16.jpg"
AUDIO_SRC = PROJ / "Chut_Nang_Dau_Ngay_Chorus_TikTok.mp3"
TITLE_PNG = PROJ / "_tmp_chut_nang_title_rgba.png"
ASS_OUT = PROJ / "Chut_Nang_Dau_Ngay_TikTok.ass"
SRT_OUT = PROJ / "Chut_Nang_Dau_Ngay_TikTok.srt"
MP4_OUT = PROJ / "Chut_Nang_Dau_Ngay_TikTok_1080x1920.mp4"
THUMB_OUT = PROJ / "Chut_Nang_Dau_Ngay_TikTok_Thumbnail_1080x1920.jpg"
QA_GRID = PROJ / "_qa_chut_nang_tiktok_preview.jpg"
QA_ROLL = PROJ / "_qa_chut_nang_rolling_transition.jpg"

W, H = 1080, 1920
FPS = 30
OFFSET = 38.75
DUR = 34.00

# Exact faster-whisper word-level timestamps for Pre-Drop -> Chorus 1
LINES = [
    (False, [("Ai", 38.92, 39.14), ("cho", 39.14, 39.46), ("anh", 39.46, 39.74), ("cứ", 39.74, 40.04), ("cười", 40.04, 40.34), ("thế", 40.34, 40.78), ("thôi", 40.78, 41.16)]),
    (False, [("Làm", 41.38, 41.62), ("tim", 41.62, 41.88), ("em", 41.88, 42.18), ("lỡ", 42.18, 42.46), ("nhịp", 42.46, 42.82), ("mất", 42.82, 43.06), ("rồi", 43.06, 43.46)]),
    (False, [("Phố", 43.88, 44.02), ("ngoài", 44.02, 44.24), ("kia", 44.24, 44.58), ("dẫu", 44.58, 44.88), ("đông", 44.88, 45.16), ("người", 45.16, 45.40), ("qua", 45.40, 45.66)]),
    (True,  [("Em", 45.82, 45.90), ("chỉ", 45.90, 46.06), ("muốn", 46.06, 46.40), ("bên", 46.40, 46.72), ("cạnh", 46.72, 47.04), ("anh", 47.04, 47.60), ("mà...", 47.60, 48.60)]),
    (True,  [("Gửi", 49.16, 49.46), ("vào", 49.46, 49.68), ("tay", 49.68, 50.18), ("anh", 50.18, 50.52), ("chút", 50.52, 50.84), ("nắng", 50.84, 51.36), ("đầu", 51.36, 51.72), ("ngày", 51.72, 52.20)]),
    (False, [("Cho", 52.52, 52.68), ("buồn", 52.68, 52.98), ("phiền", 52.98, 53.30), ("bay", 53.30, 53.56), ("theo", 53.56, 53.96), ("gió", 53.96, 54.30), ("mây", 54.30, 54.66)]),
    (False, [("Nhìn", 54.96, 55.08), ("nụ", 55.08, 55.38), ("cười", 55.38, 55.70), ("anh", 55.70, 56.06), ("ấm", 56.06, 56.28), ("áp", 56.28, 56.56), ("thế", 56.56, 56.96), ("này", 56.96, 57.28)]),
    (False, [("Lòng", 57.64, 57.76), ("em", 57.76, 58.08), ("bỗng", 58.08, 58.40), ("dịu", 58.40, 58.68), ("dàng", 58.68, 58.86), ("biết", 58.86, 59.10), ("mấy", 59.10, 59.50)]),
    (False, [("Chẳng", 59.60, 59.88), ("cần", 59.88, 60.14), ("điều", 60.14, 60.42), ("ước", 60.42, 60.78), ("xa", 60.78, 61.04), ("xôi", 61.04, 61.34), ("anh", 61.34, 61.66), ("ơi", 61.66, 61.90)]),
    (False, [("Chỉ", 62.20, 62.24), ("cần", 62.24, 62.56), ("mỗi", 62.56, 62.90), ("sớm", 62.90, 63.30), ("thấy", 63.30, 63.64), ("anh", 63.64, 63.82), ("mỉm", 63.82, 64.22), ("cười", 64.22, 64.42)]),
    (False, [("Chỉ", 64.68, 64.86), ("cần", 64.86, 65.06), ("anh", 65.06, 65.30), ("giữ", 65.30, 65.58), ("chặt", 65.58, 65.88), ("tay", 65.88, 66.08), ("em", 66.08, 66.36), ("thôi", 66.36, 66.88)]),
    (True,  [("Thế", 67.14, 67.32), ("giới", 67.32, 67.56), ("bé", 67.56, 68.00), ("lại", 68.00, 68.58), ("vừa", 68.84, 68.98), ("đôi", 68.98, 69.56), ("ta", 69.56, 70.08), ("rồi", 70.08, 70.85)]),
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
    """Create 1350x2400 high-res 9:16 canvas with subtle emerald-forest top scrim and
    warm shadowed lower scrim so the glowing title, FFT spectrum, and Anton rolling lyrics pop cleanly.
    """
    im = Image.open(src).convert("RGB")
    tw, th = 1350, 2400
    src_r, dst_r = im.width / im.height, tw / th
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        left = (im.width - nw) // 2
        im = im.crop((left, 0, left + nw, im.height))
    else:
        nh = int(im.width / dst_r)
        top = (im.height - nh) // 2
        im = im.crop((0, top, im.width, top + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = im.convert("RGBA")

    top_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_scrim)
    top_end = int(th * 0.34)
    for y in range(0, top_end):
        r = 1.0 - (y / top_end)
        alpha = int(118 * (r ** 1.35))
        td.line([(0, y), (tw, y)], fill=(12, 24, 18, alpha))

    bot_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_scrim)
    bot_start = int(th * 0.72)
    for y in range(bot_start, th):
        r = (y - bot_start) / (th - bot_start)
        alpha = int(192 * (r ** 1.15))
        bd.line([(0, y), (tw, y)], fill=(14, 18, 24, alpha))

    out = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim).convert("RGB")
    out.save(dst, quality=96)


def draw_tracked_text(draw, text, y, font, fill, tracking=0, stroke_w=0, stroke_fill=None, shadow_offset=None, shadow_col=None):
    chars = list(text)
    widths = [draw.textbbox((0, 0), c, font=font)[2] - draw.textbbox((0, 0), c, font=font)[0] for c in chars]
    total_w = sum(widths) + tracking * (len(chars) - 1)
    px = (W - total_w) // 2
    for c, cw in zip(chars, widths):
        if shadow_offset and shadow_col:
            draw.text((px + shadow_offset[0], y + shadow_offset[1]), c, font=font, fill=shadow_col)
        if stroke_w > 0 and stroke_fill:
            draw.text((px, y), c, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)
        else:
            draw.text((px, y), c, font=font, fill=fill)
        px += cw + tracking


def build_title_layer(is_thumb: bool = False) -> Image.Image:
    """Render pixel-perfect two-tone glowing calligraphy header (RGBA 1080x1920):
    Line 1: 'Chút Nắng' (white + warm sunlight halo)
    Line 2: 'Đầu Ngày'  (warm champagne gold + amber halo)
    Hairline golden divider + airy tracked 'NẤMM' (zero box, zero 'Ngày X/30').
    """
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    td = ImageDraw.Draw(txt)

    f_l1 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 136)
    f_l2 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 144)
    f_artist = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), 40)

    def centered(s, y, font, fill, glow_col, stroke_w=2):
        bb = td.textbbox((0, 0), s, font=font)
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        gd.text((x, y), s, font=font, fill=glow_col)
        td.text((x + 4, y + 6), s, font=font, fill=(10, 18, 12, 215))
        td.text((x, y), s, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=(14, 24, 16, 180))

    y1 = 136 if not is_thumb else 148
    y2 = y1 + 144
    centered("Chút Nắng", y1, f_l1, (255, 253, 248, 255), (255, 224, 140, 148), stroke_w=2)
    centered("Đầu Ngày", y2, f_l2, (255, 224, 122, 255), (255, 192, 74, 165), stroke_w=2)

    div_y = y2 + 196
    gd.rounded_rectangle([392, div_y - 3, 688, div_y + 5], radius=4, fill=(255, 206, 98, 145))
    td.rounded_rectangle([408, div_y, 672, div_y + 3], radius=2, fill=(255, 228, 140, 240))

    artist_y = div_y + 22
    draw_tracked_text(
        gd, "NẤMM", artist_y, f_artist, (255, 196, 82, 145), tracking=16
    )
    draw_tracked_text(
        td, "NẤMM", artist_y, f_artist, (255, 232, 142, 255), tracking=16,
        stroke_w=1, stroke_fill=(12, 20, 14, 195),
        shadow_offset=(3, 4), shadow_col=(10, 16, 12, 220),
    )

    glow = glow.filter(ImageFilter.GaussianBlur(radius=11))
    return Image.alpha_composite(Image.alpha_composite(layer, glow), txt)


def render_spectrum_overlay(out_mov: Path, total_frames: int):
    """Render studio-grade 56-bar symmetrical FFT equalizer spectrum overlay
    (740x96 RGBA lossless utvideo) with smooth attack/decay physics & golden sunlight glow.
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

    half_bars = 28
    edges = np.geomspace(55.0, 9000.0, half_bars + 1)
    band_bins = []
    for k in range(half_bars):
        idx = np.where((freqs >= edges[k]) & (freqs < edges[k + 1]))[0]
        if len(idx) == 0:
            nearest = int(np.argmin(np.abs(freqs - 0.5 * (edges[k] + edges[k + 1]))))
            idx = np.array([nearest])
        band_bins.append(idx)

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
            tilt = 1.0 + 0.030 * k
            raw_levels[f, k] = np.sqrt(np.mean(spec[idx] ** 2)) * tilt

    global_p98 = float(np.percentile(raw_levels, 98.5)) + 1e-6
    band_p98 = np.percentile(raw_levels, 98.0, axis=0) + 1e-6
    ref_scale = 0.55 * global_p98 + 0.45 * band_p98
    norm = np.power(np.clip(raw_levels / ref_scale, 0.0, 1.0), 0.78)

    taper = np.array([1.0 - 0.36 * ((k / (half_bars - 1)) ** 1.7) for k in range(half_bars)], dtype=np.float32)
    smoothed = np.zeros_like(norm)
    prev = np.zeros(half_bars, dtype=np.float32)
    for f in range(total_frames):
        target = norm[f] * taper
        spatial = 0.72 * target + 0.14 * np.roll(target, 1) + 0.14 * np.roll(target, -1)
        spatial[0] = 0.82 * target[0] + 0.18 * target[1]
        spatial[-1] = 0.82 * target[-1] + 0.18 * target[-2]
        cur = np.where(spatial > prev, prev + 0.65 * (spatial - prev), prev * 0.75 + 0.25 * spatial)
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.25:
            env = t_sec / 0.25
        elif t_sec > DUR - 1.8:
            env = max(0.0, (DUR - t_sec) / 1.8)
        smoothed[f] = cur * env
        prev = cur

    ow, oh = 740, 96
    sw, sh = ow * 2, oh * 2
    total_bars = half_bars * 2
    bar_w, gap = 12, 13
    step = bar_w + gap
    span_w = total_bars * step - gap
    x0 = (sw - span_w) // 2
    cy = sh // 2
    max_half_h = 74
    min_half_h = 6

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
        bars = np.concatenate([half[::-1], half])

        glow_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        core_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core_layer)

        cd.rounded_rectangle([x0 - 16, cy - 2, x0 + span_w + 16, cy + 2], radius=2, fill=(255, 232, 156, 100))

        for bi, val in enumerate(bars):
            bx = x0 + bi * step
            hh = int(round(min_half_h + val * (max_half_h - min_half_h)))
            gd.rounded_rectangle(
                [bx - 4, cy - hh - 4, bx + bar_w + 4, cy + hh + 4],
                radius=(bar_w + 8) // 2,
                fill=(255, 194, 72, int(64 + 148 * val)),
            )
            cd.rounded_rectangle(
                [bx, cy - hh, bx + bar_w, cy + hh],
                radius=bar_w // 2,
                fill=(255, 224, 122, int(200 + 55 * val)),
            )
            inner_hh = max(3, int(hh * 0.68))
            cd.rounded_rectangle(
                [bx + 2, cy - inner_hh, bx + bar_w - 2, cy + inner_hh],
                radius=max(2, (bar_w - 4) // 2),
                fill=(255, 253, 242, int(205 + 50 * val)),
            )

        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=7))
        frame_lo = Image.alpha_composite(glow_layer, core_layer).resize((ow, oh), Image.Resampling.LANCZOS)
        ff.stdin.write(frame_lo.tobytes())

    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("Spectrum FFmpeg pipe failed")
    print(f"Rendered 56-bar FFT spectrum overlay ({total_frames} frames)")


def build_ass_and_srt():
    header = """[Script Info]
Title: Chút Nắng Đầu Ngày - Nấmm (TikTok 9:16 Lyric Video)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LyricRoll,Anton,58,&H006ED8FF,&H00FFFDF8,&H120C1410,&HA8000000,0,0,0,0,100,100,0.8,0,1,3.2,4.4,5,54,54,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(20262205)

    # 1. Floating warm sunlit bokeh dust motes drifting diagonally on the morning breeze
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(28):
        t = rng.uniform(0.0, 3.0)
        while t < DUR - 0.5:
            life = rng.uniform(3.8, 6.4)
            en = min(DUR, t + life)
            x1 = rng.randint(40, 1040)
            y1 = rng.randint(160, 1840)
            dx = rng.randint(45, 130)
            dy = rng.randint(-160, -50)
            x2 = max(20, min(1060, x1 + dx))
            y2 = max(40, min(1880, y1 + dy))
            sc = rng.randint(32, 102)
            fade_ms = int(min(1100, (en - t) * 400))
            col = rng.choice(["&H0088E6FF", "&H00A8F0FF", "&H00C6F6FF", "&H0074D8FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H8068C8FF&\\bord2.0\\blur4.5"
                f"\\alpha&H5A&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.32)}\\fscy{int(sc*1.32)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.72)}\\fscy{int(sc*0.72)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.15, 1.4)

    # 2. Fresh sunlit green-gold leaves drifting gently down the morning breeze
    leaf_shape = "m 0 -8 b 5 -5 7 0 2 8 b -3 5 -6 -1 0 -8"
    for _ in range(14):
        t = rng.uniform(0.0, 2.8)
        while t < DUR - 0.6:
            life = rng.uniform(4.2, 6.8)
            en = min(DUR, t + life)
            x1 = rng.randint(20, 940)
            y1 = rng.randint(-40, 820)
            x2 = min(1120, x1 + rng.randint(150, 340))
            y2 = min(1940, y1 + rng.randint(360, 660))
            sc = rng.randint(65, 115)
            r1 = rng.randint(-45, 45)
            r2 = r1 + rng.randint(90, 210)
            col = rng.choice(["&H0078E4B8", "&H0088ECDA", "&H0082DAFF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\bord0\\blur1.2"
                f"\\alpha&H48&\\fad(800,1000)\\fscx{sc}\\fscy{sc}\\frz{r1}"
                f"\\t(0,{int(life*1000)},\\frz{r2})\\p1}}{leaf_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.4, 2.0)

    # 3. Twinkling 4-point morning sun sparkles framing the calligraphy title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    star_spots = [
        (135, 190, 0.2, 82), (945, 196, 1.2, 86),
        (246, 488, 2.0, 64), (836, 484, 0.8, 68),
    ]
    for sx, sy, phase, max_sc in star_spots:
        t = phase
        while t < DUR - 0.5:
            en = min(DUR, t + 2.3)
            events.append(
                f"Dialogue: 2,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\pos({sx},{sy})\\1c&H00D4F4FF&\\3c&H8080D8FF&\\bord1.4\\blur3.0"
                f"\\fad(750,850)\\fscx22\\fscy22"
                f"\\t(0,1100,\\fscx{max_sc}\\fscy{max_sc}\\frz35)"
                f"\\t(1100,2300,\\fscx18\\fscy18\\frz70)\\p1}}{star_shape}{{\\p0}}"
            )
            t += 3.5

    # 4. TRUE CONTINUOUS 3-STAGE ROLLING CONVEYOR-BELT ANTON KARAOKE LYRICS
    # Cleanly over the rich shadowed lower scrim, safely above TikTok bottom UI!
    Y_EXIT   = 1546
    Y_ACTIVE = 1614
    Y_NEXT   = 1682
    Y_ENTER  = 1734

    WAIT_SCALE = 66
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H56&"
    TRANS_MS   = 260
    EXIT_SEC   = 0.34

    n = len(LINES)
    starts = [round(max(0.0, words[0][1] - OFFSET), 2) for _, words in LINES]
    ends = [starts[i + 1] if i + 1 < n else round(71.25 - OFFSET, 2) for i in range(n)]

    srt_entries = []
    for i, (is_hook, words) in enumerate(LINES):
        st = starts[i]
        en = ends[i]
        plain_text = " ".join(w[0] for w in words)

        kf_parts = []
        for wi, (wtext, ws, we) in enumerate(words):
            rel_s = max(0.0, ws - OFFSET)
            rel_e = max(rel_s + 0.06, we - OFFSET)
            if wi + 1 < len(words):
                next_s = max(rel_e, words[wi + 1][1] - OFFSET)
                dur_cs = max(6, int(round((next_s - rel_s) * 100)))
            else:
                dur_cs = max(14, int(round((rel_e - rel_s) * 100)))
            sep = " " if wi < len(words) - 1 else ""
            kf_parts.append(f"{{\\kf{dur_cs}}}{wtext}{sep}")
        karaoke_str = "".join(kf_parts)

        active_scale = 104 if is_hook else 100
        gold_col = "&H005ED0FF&" if is_hook else "&H0072DCFF&"
        white_col = "&H00FFFDF8&"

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

        if i == 0:
            stage2_tag = (
                f"{{\\an5\\move(540,{Y_ACTIVE + 30},540,{Y_ACTIVE},0,240)"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx92\\fscy92\\t(0,240,0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha&HAA&\\t(0,200,\\alpha&H00&)}}"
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
    print(f"Wrote {ASS_OUT.name} ({len(events)} events) and {SRT_OUT.name}")


def render_thumbnail():
    """Generate matching 1080x1920 TikTok cover thumbnail for 'Chút Nắng Đầu Ngày'."""
    im = Image.open(BG_IMG).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))

    im = im.resize((int(W * 1.05), int(H * 1.05)), Image.Resampling.LANCZOS)
    cx = (im.width - W) // 2
    cy_crop = int((im.height - H) * 0.45)
    im = im.crop((cx, cy_crop, cx + W, cy_crop + H))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    im = ImageEnhance.Color(im).enhance(1.07)
    im = im.convert("RGBA")

    top_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd1 = ImageDraw.Draw(top_scrim)
    for y in range(0, int(H * 0.34)):
        r = 1.0 - y / (H * 0.34)
        sd1.line([(0, y), (W, y)], fill=(12, 24, 18, int(125 * (r ** 1.35))))

    bot_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd2 = ImageDraw.Draw(bot_scrim)
    bot_start = int(H * 0.72)
    for y in range(bot_start, H):
        r = (y - bot_start) / (H - bot_start)
        sd2.line([(0, y), (W, y)], fill=(14, 18, 24, int(198 * (r ** 1.15))))

    im = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim)
    title_img = build_title_layer(is_thumb=True)
    im = Image.alpha_composite(im, title_img)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    # 56-bar sunlit champagne-gold equalizer emblem right below NẤMM in the foliage gap
    half_bars = 28
    bar_w, gap = 6, 6
    step = bar_w + gap
    span = (half_bars * 2) * step - gap
    x0 = (W - span) // 2
    cy = 608
    td.rounded_rectangle([x0 - 10, cy - 1, x0 + span + 10, cy + 1], radius=1, fill=(255, 230, 152, 110))
    for bi in range(half_bars * 2):
        d_center = abs(bi - (half_bars - 0.5)) / half_bars
        wave = (0.55 + 0.45 * abs(math.sin(bi * 0.52 + 0.4))) * (1.0 - 0.70 * (d_center ** 1.35))
        hh = int(round(4 + wave * 32))
        bx = x0 + bi * step
        gd.rounded_rectangle([bx - 2, cy - hh - 2, bx + bar_w + 2, cy + hh + 2], radius=5, fill=(255, 196, 76, int(82 + 130 * wave)))
        td.rounded_rectangle([bx, cy - hh, bx + bar_w, cy + hh], radius=3, fill=(255, 224, 122, 245))
        ihh = max(2, int(hh * 0.65))
        td.rounded_rectangle([bx + 1, cy - ihh, bx + bar_w - 1, cy + ihh], radius=2, fill=(255, 253, 242, 248))

    f_hook = ImageFont.truetype(str(LOCAL_FONTS / "Anton-Regular.ttf"), 52)
    hook_txt = "\u201cGửi vào tay anh chút nắng đầu ngày...\u201d"
    bb = td.textbbox((0, 0), hook_txt, font=f_hook)
    hx = (W - (bb[2] - bb[0])) // 2 - bb[0]
    hy = 1612
    gd.text((hx, hy), hook_txt, font=f_hook, fill=(255, 194, 72, 138))
    td.text((hx + 4, hy + 5), hook_txt, font=f_hook, fill=(10, 14, 18, 225))
    td.text((hx, hy), hook_txt, font=f_hook, fill=(255, 226, 122, 255), stroke_width=3, stroke_fill=(12, 18, 16, 205))

    def draw_star(cx_s, cy_s, r, alpha=210):
        pts = []
        for k in range(8):
            ang = k * math.pi / 4
            rad = r if k % 2 == 0 else r * 0.22
            pts.append((cx_s + math.cos(ang) * rad, cy_s + math.sin(ang) * rad))
        gd.polygon(pts, fill=(255, 234, 158, alpha))
        td.polygon(pts, fill=(255, 253, 238, alpha))

    draw_star(128, 198, 15, 200)
    draw_star(952, 204, 17, 210)
    draw_star(244, 494, 12, 180)
    draw_star(838, 490, 13, 185)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=9))
    final = Image.alpha_composite(Image.alpha_composite(im, glow), txt).convert("RGB")
    final.save(THUMB_OUT, quality=96)
    print("Saved thumbnail:", THUMB_OUT)


def render_video():
    shutil.copy2(SRC_ART, BG_IMG)
    stage_fonts()
    canvas = PROJ / "_tmp_cn_canvas_9x16.jpg"
    spec_mov = PROJ / "_tmp_cn_spectrum_rgba.mkv"
    prepare_canvas(BG_IMG, canvas)

    build_title_layer(is_thumb=False).save(TITLE_PNG)

    total_frames = int(round(DUR * FPS))
    render_spectrum_overlay(spec_mov, total_frames)

    p = f"(0.5-0.5*cos(PI*on/{total_frames}))"
    z = f"1.04+0.06*{p}"
    x = f"(iw-iw/zoom)*(0.50+0.025*sin(2*PI*on/{total_frames}))"
    y = f"(ih-ih/zoom)*(0.48-0.08*{p})"

    ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")

    fade_out_st = DUR - 1.8
    fc = (
        f"[0:v]zoompan=z='{z}':x='{x}':y='{y}':d={total_frames}:s={W}x{H}:fps={FPS},"
        f"setpts=PTS-STARTPTS[bg];"
        f"[1:v]setpts=PTS-STARTPTS[spec];"
        f"[2:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1,fade=t=out:st={fade_out_st:.2f}:d=1.70:alpha=1[title];"
        f"[bg][spec]overlay=(W-w)/2:558:shortest=1[bg_s];"
        f"[bg_s][title]overlay=0:0:shortest=1,"
        f"subtitles='{ass_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.30,fade=t=out:st={fade_out_st:.2f}:d=1.80,"
        f"format=yuv420p[vout]"
    )

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(canvas),
        "-i", str(spec_mov),
        "-loop", "1", "-framerate", str(FPS), "-i", str(TITLE_PNG),
        "-i", str(AUDIO_SRC),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "3:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        str(MP4_OUT),
    ]
    print("Rendering 1080x1920 Chút Nắng Đầu Ngày TikTok Lyric Video...")
    run(cmd)
    canvas.unlink(missing_ok=True)
    spec_mov.unlink(missing_ok=True)
    TITLE_PNG.unlink(missing_ok=True)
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

    # 4-frame full-clip QA strip (Pre-Drop, Drop into Chorus, Mid-Chorus, Final Hook)
    stamps = [2.2, 11.4, 21.8, 30.2]
    thumbs = []
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_qa_cnf{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        thumbs.append(Image.open(tmp).resize((540, 960), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    grid = Image.new("RGB", (540 * 4, 960), (0, 0, 0))
    for idx, im in enumerate(thumbs):
        grid.paste(im, (idx * 540, 0))
    grid.save(QA_GRID, quality=92)
    print("Saved QA grid:", QA_GRID)

    # 4-frame rolling transition close-up: Em chỉ muốn bên cạnh anh mà -> Gửi vào tay anh chút nắng đầu ngày @ t=10.41s
    roll_ts = [10.22, 10.45, 10.58, 10.85]
    crops = []
    for idx, ts in enumerate(roll_ts):
        tmp = PROJ / f"_qa_cnr{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        im = Image.open(tmp).crop((0, 1460, 1080, 1840)).resize((540, 190), Image.Resampling.LANCZOS)
        crops.append(im)
        tmp.unlink(missing_ok=True)
    rgrid = Image.new("RGB", (540 * 4, 190), (0, 0, 0))
    for idx, im in enumerate(crops):
        rgrid.paste(im, (idx * 540, 0))
    rgrid.save(QA_ROLL, quality=92)
    print("Saved rolling transition QA strip:", QA_ROLL)


def main():
    stage_fonts()
    build_ass_and_srt()
    render_video()
    render_thumbnail()
    qa_verify()


if __name__ == "__main__":
    main()
