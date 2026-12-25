# -*- coding: utf-8 -*-
"""Build TikTok 9:16 (1080x1920 @ 30fps) Lyric Video + Matching Cover Thumbnail for
Bridge -> Drop Piano -> Final Chorus (03:01.60 -> 04:02.60, 61.00s) of
'Tạm Xa Là Bao Lâu' — Nấmm Music.

Follows the finalized Nấmm Music visual design system:
- Stacked two-tone Gaussian-glow PNG title ('SVN-Dancing Script': white + champagne gold),
  glowing gold hairline divider, and airy 'VNF Quicksand' Bold artist ('NẤMM').
- Zero boxes behind text, zero 'Ngày X/30' clutter on video or thumbnail.
- 'Anton' reserved exclusively for continuous 3-stage rolling conveyor-belt karaoke lyrics
  aligned word-by-word via faster-whisper.
- True 56-bar symmetrical FFT champagne-gold equalizer with smooth attack/decay physics.
- Bespoke 9:16 Makoto Shinkai starry Milky Way rooftop illustration with gentle Ken Burns,
  floating golden starlight bokeh orbs, and twinkling 4-point night sparkles.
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
    r"\tam_xa_rooftop_v4_1797905060202.jpg"
)
BG_IMG = PROJ / "bg_tam_xa_9x16.jpg"
AUDIO_SRC = PROJ / "Tam_Xa_La_Bao_Lau_Bridge_TikTok.mp3"
TITLE_PNG = PROJ / "_tmp_tam_xa_title_rgba.png"
ASS_OUT = PROJ / "Tam_Xa_La_Bao_Lau_TikTok.ass"
SRT_OUT = PROJ / "Tam_Xa_La_Bao_Lau_TikTok.srt"
MP4_OUT = PROJ / "Tam_Xa_La_Bao_Lau_TikTok_1080x1920.mp4"
THUMB_OUT = PROJ / "Tam_Xa_La_Bao_Lau_TikTok_Thumbnail_1080x1920.jpg"
QA_GRID = PROJ / "_qa_tam_xa_tiktok_preview.jpg"
QA_ROLL = PROJ / "_qa_tam_xa_rolling_transition.jpg"

W, H = 1080, 1920
FPS = 30
OFFSET = 181.60
DUR = 61.00

# Exact faster-whisper word-level timestamps for Bridge -> Drop Piano -> Final Chorus
LINES = [
    (False, [("Ngày", 182.26, 183.02), ("còn", 183.02, 183.28), ("thương,", 183.28, 183.80), ("em", 183.80, 184.04), ("chờ", 184.04, 184.20), ("anh", 184.20, 184.48), ("đổi", 184.48, 185.10), ("thay", 185.10, 186.26)]),
    (False, [("Ngày", 186.64, 186.74), ("hiểu", 186.74, 187.04), ("ra,", 187.04, 187.42), ("em", 187.42, 187.62), ("chẳng", 187.62, 187.92), ("muốn", 187.92, 188.18), ("ở", 188.18, 188.82), ("lại", 188.82, 189.66)]),
    (False, [("Cứ", 190.04, 190.22), ("hẹn", 190.22, 190.50), ("yêu", 190.50, 190.70), ("thương", 190.70, 191.10), ("vào", 191.10, 191.38), ("một", 191.38, 191.90), ("ngày", 191.90, 192.26), ("mai", 192.26, 192.94)]),
    (False, [("Đâu", 193.02, 193.40), ("ngờ", 193.40, 193.88), ("tỉnh", 193.88, 194.40), ("giấc", 194.40, 194.74), ("chẳng", 194.74, 195.06), ("còn", 195.06, 195.50), ("một", 195.50, 195.98), ("ai", 195.98, 197.00)]),
    (False, [("Giá", 197.14, 197.48), ("như", 197.48, 197.74), ("ngày", 197.74, 198.14), ("ấy", 198.14, 198.70), ("biết", 198.70, 199.16), ("nâng", 199.16, 199.70), ("niu", 199.70, 200.58)]),
    (False, [("Những", 200.88, 201.10), ("phút", 201.10, 201.40), ("bên", 201.40, 201.78), ("nhau", 201.78, 202.56), ("dù", 202.56, 202.90), ("ít", 202.90, 203.62), ("nhiều", 203.62, 204.18)]),
    (False, [("Thì", 204.20, 205.12), ("giờ", 205.12, 205.48), ("đây", 205.48, 205.86), ("anh", 205.86, 206.10), ("đâu", 206.10, 206.58), ("phải", 206.58, 207.24), ("chờ", 207.24, 207.94)]),
    (True,  [("Tìm", 207.96, 208.46), ("lại", 208.46, 208.82), ("em", 208.82, 209.12), ("giữa", 209.12, 209.74), ("những", 209.74, 210.32), ("giấc", 210.32, 211.00), ("mơ...", 211.00, 213.60)]),
    (True,  [("Tạm", 214.00, 214.64), ("xa", 214.64, 215.02), ("là", 215.02, 215.26), ("bao", 215.26, 215.80), ("lâu", 215.80, 216.90)]),
    (False, [("Giờ", 217.30, 218.04), ("thì", 218.04, 218.32), ("anh", 218.32, 218.70), ("đã", 218.70, 219.40), ("hiểu", 219.40, 220.10), ("rồi", 220.10, 220.96)]),
    (False, [("Một", 220.98, 221.44), ("người", 221.44, 221.68), ("buông", 221.68, 221.90), ("tay", 221.90, 222.14), ("từ", 222.14, 222.38), ("ngày", 222.38, 222.78), ("ấy", 222.78, 223.26)]),
    (True,  [("Một", 223.28, 223.72), ("người", 223.72, 224.24), ("vẫn", 224.24, 224.78), ("đợi", 224.78, 225.72), ("đến", 225.72, 226.76), ("hôm", 226.76, 227.60), ("nay", 227.60, 228.66)]),
    (True,  [("Tạm", 228.68, 229.42), ("xa", 229.42, 229.72), ("là", 229.72, 230.02), ("bao", 230.02, 230.50), ("xa", 230.50, 231.78)]),
    (True,  [("Là", 231.80, 232.36), ("hai", 232.36, 232.74), ("thế", 232.74, 233.10), ("giới", 233.10, 234.10), ("đôi", 234.10, 234.56), ("ta", 234.56, 235.94)]),
    (False, [("Dù", 235.96, 236.14), ("chung", 236.14, 236.38), ("một", 236.38, 236.64), ("bầu", 236.64, 236.88), ("trời", 236.88, 237.10), ("rộng", 237.10, 237.44), ("lớn", 237.44, 237.98)]),
    (True,  [("Cũng", 238.00, 238.24), ("chẳng", 238.24, 238.60), ("còn", 238.60, 238.92), ("đường", 238.92, 239.16), ("về", 239.16, 239.64), ("bên", 239.64, 240.20), ("nhau", 240.20, 242.10)]),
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
    """Create 1350x2400 high-res 9:16 canvas with gentle night-indigo top scrim and lower
    concrete-shadow scrim so the glowing title, FFT spectrum, and Anton rolling lyrics pop cleanly.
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
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    top_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_scrim)
    top_end = int(th * 0.28)
    for y in range(0, top_end):
        r = 1.0 - (y / top_end)
        alpha = int(74 * (r ** 1.45))
        td.line([(0, y), (tw, y)], fill=(6, 10, 24, alpha))

    bot_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_scrim)
    bot_start = int(th * 0.74)
    for y in range(bot_start, th):
        r = (y - bot_start) / (th - bot_start)
        alpha = int(170 * (r ** 1.25))
        bd.line([(0, y), (tw, y)], fill=(7, 10, 20, alpha))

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
    Line 1: 'Tạm Xa'     (white + soft starlight halo)
    Line 2: 'Là Bao Lâu' (champagne gold + warm amber halo)
    Hairline golden divider + airy tracked 'NẤMM' (zero box, zero 'Ngày X/30').
    """
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    td = ImageDraw.Draw(txt)

    f_l1 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 136)
    f_l2 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 142)
    f_artist = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), 40)

    def centered(s, y, font, fill, glow_col, stroke_w=2):
        bb = td.textbbox((0, 0), s, font=font)
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        gd.text((x, y), s, font=font, fill=glow_col)
        td.text((x + 4, y + 6), s, font=font, fill=(6, 10, 22, 210))
        td.text((x, y), s, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=(10, 14, 28, 170))

    y1 = 152 if not is_thumb else 166
    y2 = y1 + 146
    centered("Tạm Xa", y1, f_l1, (255, 253, 248, 255), (210, 228, 255, 138), stroke_w=2)
    centered("Là Bao Lâu", y2, f_l2, (255, 220, 126, 255), (255, 190, 82, 160), stroke_w=2)

    div_y = y2 + 200
    gd.rounded_rectangle([392, div_y - 3, 688, div_y + 5], radius=4, fill=(255, 206, 104, 135))
    td.rounded_rectangle([408, div_y, 672, div_y + 3], radius=2, fill=(255, 224, 138, 236))

    artist_y = div_y + 24
    draw_tracked_text(
        gd, "NẤMM", artist_y, f_artist, (255, 198, 86, 135), tracking=16
    )
    draw_tracked_text(
        td, "NẤMM", artist_y, f_artist, (255, 224, 134, 255), tracking=16,
        stroke_w=1, stroke_fill=(10, 14, 26, 185),
        shadow_offset=(3, 4), shadow_col=(6, 10, 20, 215),
    )

    glow = glow.filter(ImageFilter.GaussianBlur(radius=11))
    return Image.alpha_composite(Image.alpha_composite(layer, glow), txt)


def render_spectrum_overlay(out_mov: Path, total_frames: int):
    """Render studio-grade 56-bar symmetrical FFT equalizer spectrum overlay
    (760x104 RGBA lossless utvideo) with smooth attack/decay physics & champagne-gold glow.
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
    edges = np.geomspace(50.0, 8500.0, half_bars + 1)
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
            tilt = 1.0 + 0.032 * k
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
        cur = np.where(spatial > prev, prev + 0.62 * (spatial - prev), prev * 0.77 + 0.23 * spatial)
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.35:
            env = t_sec / 0.35
        elif t_sec > DUR - 2.4:
            env = max(0.0, (DUR - t_sec) / 2.4)
        smoothed[f] = cur * env
        prev = cur

    ow, oh = 760, 104
    sw, sh = ow * 2, oh * 2
    total_bars = half_bars * 2
    bar_w, gap = 12, 14
    step = bar_w + gap
    span_w = total_bars * step - gap
    x0 = (sw - span_w) // 2
    cy = sh // 2
    max_half_h = 80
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

        cd.rounded_rectangle([x0 - 16, cy - 2, x0 + span_w + 16, cy + 2], radius=2, fill=(255, 224, 152, 85))

        for bi, val in enumerate(bars):
            bx = x0 + bi * step
            hh = int(round(min_half_h + val * (max_half_h - min_half_h)))
            gd.rounded_rectangle(
                [bx - 4, cy - hh - 4, bx + bar_w + 4, cy + hh + 4],
                radius=(bar_w + 8) // 2,
                fill=(255, 198, 92, int(52 + 138 * val)),
            )
            cd.rounded_rectangle(
                [bx, cy - hh, bx + bar_w, cy + hh],
                radius=bar_w // 2,
                fill=(255, 218, 128, int(185 + 70 * val)),
            )
            inner_hh = max(3, int(hh * 0.68))
            cd.rounded_rectangle(
                [bx + 2, cy - inner_hh, bx + bar_w - 2, cy + inner_hh],
                radius=max(2, (bar_w - 4) // 2),
                fill=(255, 251, 240, int(190 + 65 * val)),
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
Title: Tạm Xa Là Bao Lâu - Nấmm (TikTok 9:16 Lyric Video)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LyricRoll,Anton,58,&H0076D8FF,&H00FFFDF8,&H180B0D18,&HA8000000,0,0,0,0,100,100,0.8,0,1,3.0,4.2,5,54,54,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(202622)

    # 1. Floating warm lantern-gold & silver starlight bokeh orbs drifting gently upward
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(28):
        t = rng.uniform(0.0, 4.0)
        while t < DUR - 0.6:
            life = rng.uniform(4.4, 7.4)
            en = min(DUR, t + life)
            x1 = rng.randint(40, 1040)
            y1 = rng.randint(180, 1860)
            dx = rng.randint(-75, 75)
            dy = rng.randint(-190, -70)
            x2 = max(20, min(1060, x1 + dx))
            y2 = max(40, min(1880, y1 + dy))
            sc = rng.randint(36, 108)
            fade_ms = int(min(1300, (en - t) * 400))
            col = rng.choice(["&H0080DCFF", "&H00A2EAFF", "&H00FFE6CC", "&H0070C8FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H805AAEFF&\\bord2.0\\blur5.0"
                f"\\alpha&H66&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.30)}\\fscy{int(sc*1.30)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.72)}\\fscy{int(sc*0.72)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.2, 1.8)

    # 2. Twinkling 4-point Milky Way starlight sparkles across the upper night sky & title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    star_spots = [
        (135, 200, 0.2, 80), (945, 208, 1.3, 86),
        (242, 504, 2.1, 62), (838, 500, 0.8, 66),
        (170, 620, 1.7, 54), (890, 660, 0.5, 58),
    ]
    for sx, sy, phase, max_sc in star_spots:
        t = phase
        while t < DUR - 0.6:
            en = min(DUR, t + 2.5)
            events.append(
                f"Dialogue: 2,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\pos({sx},{sy})\\1c&H00D4F2FF&\\3c&H8078D2FF&\\bord1.4\\blur3.0"
                f"\\fad(800,900)\\fscx22\\fscy22"
                f"\\t(0,1150,\\fscx{max_sc}\\fscy{max_sc}\\frz35)"
                f"\\t(1150,2500,\\fscx18\\fscy18\\frz70)\\p1}}{star_shape}{{\\p0}}"
            )
            t += 3.8

    # 3. TRUE CONTINUOUS 3-STAGE ROLLING CONVEYOR-BELT ANTON KARAOKE LYRICS
    # Cleanly below 56-bar spectrum @ y=1444..1548 on the dark rooftop concrete, safely above TikTok UI!
    Y_EXIT   = 1554
    Y_ACTIVE = 1622
    Y_NEXT   = 1690
    Y_ENTER  = 1742

    WAIT_SCALE = 66
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H5C&"
    TRANS_MS   = 290
    EXIT_SEC   = 0.36

    n = len(LINES)
    starts = [round(max(0.0, words[0][1] - OFFSET), 2) for _, words in LINES]
    ends = [starts[i + 1] if i + 1 < n else round(242.10 - OFFSET, 2) for i in range(n)]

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
        gold_col = "&H0062D0FF&" if is_hook else "&H0076DCFF&"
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
    """Generate matching 1080x1920 TikTok cover thumbnail for 'Tạm Xa Là Bao Lâu'."""
    im = Image.open(BG_IMG).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))

    im = im.resize((int(W * 1.06), int(H * 1.06)), Image.Resampling.LANCZOS)
    cx = (im.width - W) // 2
    cy_crop = int((im.height - H) * 0.50)
    im = im.crop((cx, cy_crop, cx + W, cy_crop + H))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    top_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd1 = ImageDraw.Draw(top_scrim)
    for y in range(0, int(H * 0.28)):
        r = 1.0 - y / (H * 0.28)
        sd1.line([(0, y), (W, y)], fill=(6, 10, 24, int(88 * (r ** 1.45))))

    bot_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd2 = ImageDraw.Draw(bot_scrim)
    bot_start = int(H * 0.74)
    for y in range(bot_start, H):
        r = (y - bot_start) / (H - bot_start)
        sd2.line([(0, y), (W, y)], fill=(7, 10, 20, int(185 * (r ** 1.25))))

    im = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim)
    title_img = build_title_layer(is_thumb=True)
    im = Image.alpha_composite(im, title_img)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    half_bars = 28
    bar_w, gap = 6, 7
    step = bar_w + gap
    span = (half_bars * 2) * step - gap
    x0 = (W - span) // 2
    cy = 1522
    td.rounded_rectangle([x0 - 10, cy - 1, x0 + span + 10, cy + 1], radius=1, fill=(255, 224, 152, 95))
    for bi in range(half_bars * 2):
        d_center = abs(bi - (half_bars - 0.5)) / half_bars
        wave = (0.55 + 0.45 * abs(math.sin(bi * 0.52 + 0.4))) * (1.0 - 0.70 * (d_center ** 1.35))
        hh = int(round(4 + wave * 34))
        bx = x0 + bi * step
        gd.rounded_rectangle([bx - 2, cy - hh - 2, bx + bar_w + 2, cy + hh + 2], radius=5, fill=(255, 200, 92, int(72 + 120 * wave)))
        td.rounded_rectangle([bx, cy - hh, bx + bar_w, cy + hh], radius=3, fill=(255, 220, 128, 240))
        ihh = max(2, int(hh * 0.65))
        td.rounded_rectangle([bx + 1, cy - ihh, bx + bar_w - 1, cy + ihh], radius=2, fill=(255, 251, 240, 245))

    f_hook = ImageFont.truetype(str(LOCAL_FONTS / "Anton-Regular.ttf"), 56)
    hook_txt = "\u201cTạm xa... là bao lâu?\u201d"
    bb = td.textbbox((0, 0), hook_txt, font=f_hook)
    hx = (W - (bb[2] - bb[0])) // 2 - bb[0]
    hy = 1594
    gd.text((hx, hy), hook_txt, font=f_hook, fill=(255, 194, 72, 130))
    td.text((hx + 4, hy + 5), hook_txt, font=f_hook, fill=(6, 10, 20, 220))
    td.text((hx, hy), hook_txt, font=f_hook, fill=(255, 220, 118, 255), stroke_width=3, stroke_fill=(10, 14, 24, 200))

    def draw_star(cx_s, cy_s, r, alpha=205):
        pts = []
        for k in range(8):
            ang = k * math.pi / 4
            rad = r if k % 2 == 0 else r * 0.22
            pts.append((cx_s + math.cos(ang) * rad, cy_s + math.sin(ang) * rad))
        gd.polygon(pts, fill=(255, 232, 160, alpha))
        td.polygon(pts, fill=(255, 251, 235, alpha))

    draw_star(128, 206, 15, 195)
    draw_star(952, 212, 17, 205)
    draw_star(246, 506, 12, 175)
    draw_star(834, 502, 13, 180)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=9))
    final = Image.alpha_composite(Image.alpha_composite(im, glow), txt).convert("RGB")
    final.save(THUMB_OUT, quality=96)
    print("Saved thumbnail:", THUMB_OUT)


def render_video():
    shutil.copy2(SRC_ART, BG_IMG)
    stage_fonts()
    canvas = PROJ / "_tmp_tx_canvas_9x16.jpg"
    spec_mov = PROJ / "_tmp_tx_spectrum_rgba.mkv"
    prepare_canvas(BG_IMG, canvas)

    build_title_layer(is_thumb=False).save(TITLE_PNG)

    total_frames = int(round(DUR * FPS))
    render_spectrum_overlay(spec_mov, total_frames)

    p = f"(0.5-0.5*cos(PI*on/{total_frames}))"
    z = f"1.05+0.07*{p}"
    x = f"(iw-iw/zoom)*(0.50+0.025*sin(2*PI*on/{total_frames}))"
    y = f"(ih-ih/zoom)*(0.54-0.10*{p})"

    ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")

    fade_out_st = DUR - 2.3
    fc = (
        f"[0:v]zoompan=z='{z}':x='{x}':y='{y}':d={total_frames}:s={W}x{H}:fps={FPS},"
        f"setpts=PTS-STARTPTS[bg];"
        f"[1:v]setpts=PTS-STARTPTS[spec];"
        f"[2:v]format=rgba,fade=t=in:st=0:d=0.60:alpha=1,fade=t=out:st={fade_out_st:.2f}:d=2.20:alpha=1[title];"
        f"[bg][spec]overlay=(W-w)/2:1444:shortest=1[bg_s];"
        f"[bg_s][title]overlay=0:0:shortest=1,"
        f"subtitles='{ass_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={fade_out_st:.2f}:d=2.30,"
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
    print("Rendering 1080x1920 Tạm Xa Là Bao Lâu TikTok Lyric Video...")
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

    # 4-frame full-clip QA strip (Bridge start, Bridge build, Piano Drop, Final Chorus peak)
    stamps = [4.0, 21.0, 34.0, 50.0]
    thumbs = []
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_qa_txf{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        thumbs.append(Image.open(tmp).resize((540, 960), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    grid = Image.new("RGB", (540 * 4, 960), (0, 0, 0))
    for idx, im in enumerate(thumbs):
        grid.paste(im, (idx * 540, 0))
    grid.save(QA_GRID, quality=92)
    print("Saved QA grid:", QA_GRID)

    # 4-frame rolling transition close-up: Giấc mơ -> Tạm xa là bao lâu @ t=32.40s
    roll_ts = [32.22, 32.45, 32.60, 32.88]
    crops = []
    for idx, ts in enumerate(roll_ts):
        tmp = PROJ / f"_qa_txr{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        im = Image.open(tmp).crop((0, 1400, 1080, 1820)).resize((540, 210), Image.Resampling.LANCZOS)
        crops.append(im)
        tmp.unlink(missing_ok=True)
    rgrid = Image.new("RGB", (540 * 4, 210), (0, 0, 0))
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
