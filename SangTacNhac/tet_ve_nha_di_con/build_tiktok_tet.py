# -*- coding: utf-8 -*-
"""Build TikTok 9:16 (1080x1920 @ 30fps) Lyric Video + Matching Cover Thumbnail for
Đoạn vàng 1 (00:48.56 -> 01:26.06, 37.50s) of 'Tết Về Nhà Đi Con' — Nấmm Music.

Matches the exact finalized Nấmm TikTok studio design system:
- Romantic calligraphy title ('SVN-Dancing Script') + airy 'VNF Quicksand' Bold artist ('NẤMM'),
  zero boxes, no 'Ngày X/30' banner clutter on video or thumbnail.
- Anton reserved exclusively for continuous 3-stage rolling conveyor-belt karaoke lyrics
  aligned word-by-word via faster-whisper.
- True 56-bar symmetrical FFT golden equalizer visualizer with smooth attack/decay physics.
- Bespoke 9:16 warm twilight Vietnamese Tet homecoming artwork with subtle Ken Burns motion,
  drifting yellow hoa mai petals, glowing lantern bokeh, and twinkling sparkles.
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
    r"\tet_ve_nha_di_con_homecoming_v2_1797654260570.jpg"
)
BG_IMG = PROJ / "bg_tet_9x16.jpg"
AUDIO_SRC = PROJ / "Tet_Ve_Nha_Di_Con_DoanVang1_TikTok.mp3"
ASS_OUT = PROJ / "Tet_Ve_Nha_Di_Con_TikTok.ass"
SRT_OUT = PROJ / "Tet_Ve_Nha_Di_Con_TikTok.srt"
MP4_OUT = PROJ / "Tet_Ve_Nha_Di_Con_TikTok_1080x1920.mp4"
THUMB_OUT = PROJ / "Tet_Ve_Nha_Di_Con_TikTok_Thumbnail_1080x1920.jpg"
QA_GRID = PROJ / "_qa_tet_tiktok_preview.jpg"
QA_ROLL = PROJ / "_qa_tet_rolling_transition.jpg"

W, H = 1080, 1920
FPS = 30
OFFSET = 48.56
DUR = 37.50

# Exact Whisper word-level aligned Đoạn vàng 1 (Pre-Chorus tail + full Chorus 1)
TET_LINES = [
    (False, [("Ngoài", 48.68, 49.00), ("xã", 49.00, 49.26), ("hội", 49.26, 49.58), ("trăm", 49.58, 49.86), ("thứ", 49.86, 50.18), ("nặng", 50.18, 50.76), ("vai", 50.76, 51.80)]),
    (True,  [("Về", 51.80, 52.22), ("tới", 52.22, 52.52), ("nhà", 52.52, 52.96), ("chẳng", 52.96, 53.32), ("cần", 53.32, 53.52), ("gồng", 53.52, 53.74), ("với", 53.74, 54.08), ("ai", 54.08, 54.78)]),
    (False, [("Con", 54.78, 55.44), ("đi", 55.44, 55.66), ("xa", 55.66, 56.14), ("cốt", 56.14, 56.44), ("để", 56.44, 56.80), ("sống", 56.80, 57.18), ("vững", 57.18, 57.54), ("vàng", 57.54, 58.52)]),
    (False, [("Ba", 58.52, 58.90), ("mẹ", 58.90, 59.16), ("đâu", 59.16, 59.44), ("mong", 59.44, 59.92), ("chờ", 59.92, 60.20), ("chuyện", 60.20, 60.56), ("giàu", 60.56, 60.94), ("sang", 60.94, 61.56)]),
    (False, [("Việc", 61.56, 62.32), ("trong", 62.32, 62.54), ("nhà", 62.54, 62.82), ("sức", 62.82, 63.30), ("ba", 63.30, 63.72), ("mẹ", 63.72, 64.08), ("vẫn", 64.08, 64.26), ("còn", 64.26, 64.82)]),
    (True,  [("Đừng", 64.82, 65.32), ("nghĩ", 65.32, 65.66), ("nhiều,", 65.66, 66.16), ("Tết", 66.16, 66.76), ("về", 66.76, 67.08), ("nhà", 67.08, 67.34), ("đi", 67.34, 67.82), ("con", 67.82, 68.82)]),
    (False, [("Đâu", 68.82, 69.20), ("cần", 69.20, 69.40), ("mang", 69.40, 69.62), ("quà", 69.62, 69.76), ("cáp", 69.76, 70.42), ("cho", 70.42, 70.76), ("đủ", 70.76, 71.38), ("đầy", 71.38, 71.90)]),
    (False, [("Chỉ", 71.90, 72.60), ("cần", 72.60, 72.80), ("nghe", 72.80, 73.06), ("tiếng", 73.06, 73.30), ("cười", 73.30, 73.74), ("lúc", 73.74, 74.26), ("sum", 74.26, 74.68), ("vầy", 74.68, 75.70)]),
    (False, [("Nuôi", 75.70, 76.06), ("con", 76.06, 76.34), ("lớn", 76.34, 77.22), ("đâu", 77.22, 77.36), ("tính", 77.36, 77.54), ("chuyện", 77.54, 77.82), ("bạc", 77.82, 78.10), ("tiền", 78.10, 78.70)]),
    (True,  [("Chỉ", 78.70, 79.08), ("mong", 79.08, 79.36), ("con", 79.36, 79.82), ("trở", 79.82, 80.54), ("về", 80.54, 80.90), ("nhà", 80.90, 81.26), ("bình", 81.26, 81.62), ("yên", 81.62, 83.40)]),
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
    """Create 1350x2400 high-res 9:16 canvas with gentle top twilight scrim and lower
    warm-shadow scrim so the spectrum & rolling Anton lyrics pop cleanly below the son's shoes.
    """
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
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = im.convert("RGBA")

    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Gentle twilight-indigo top scrim (y: 0 -> 26%)
    top_end = int(th * 0.26)
    for y in range(0, top_end):
        r = 1.0 - (y / top_end)
        alpha = int(95 * (r ** 1.5))
        draw.line([(0, y), (tw, y)], fill=(8, 12, 22, alpha))

    # Smooth lower warm-brown terracotta scrim (y: 68% -> 100%)
    bot_start = int(th * 0.68)
    for y in range(bot_start, th):
        r = (y - bot_start) / (th - bot_start)
        alpha = int(175 * (r ** 1.3))
        draw.line([(0, y), (tw, y)], fill=(12, 8, 6, alpha))

    out = Image.alpha_composite(im, overlay).convert("RGB")
    out.save(dst, quality=96)


def render_spectrum_overlay(out_mov: Path, total_frames: int):
    """Render studio-grade 56-bar symmetrical FFT equalizer spectrum overlay
    (760x108 RGBA lossless utvideo) with smooth attack/decay physics & warm lantern-gold glow.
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

    taper = np.array([1.0 - 0.38 * ((k / (half_bars - 1)) ** 1.7) for k in range(half_bars)], dtype=np.float32)
    smoothed = np.zeros_like(norm)
    prev = np.zeros(half_bars, dtype=np.float32)
    for f in range(total_frames):
        target = norm[f] * taper
        spatial = 0.72 * target + 0.14 * np.roll(target, 1) + 0.14 * np.roll(target, -1)
        spatial[0] = 0.82 * target[0] + 0.18 * target[1]
        spatial[-1] = 0.82 * target[-1] + 0.18 * target[-2]
        cur = np.where(spatial > prev, prev + 0.60 * (spatial - prev), prev * 0.77 + 0.23 * spatial)
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.35:
            env = t_sec / 0.35
        elif t_sec > DUR - 2.2:
            env = max(0.0, (DUR - t_sec) / 2.2)
        smoothed[f] = cur * env
        prev = cur

    ow, oh = 760, 108
    sw, sh = ow * 2, oh * 2
    total_bars = half_bars * 2
    bar_w, gap = 12, 14
    step = bar_w + gap
    span_w = total_bars * step - gap
    x0 = (sw - span_w) // 2
    cy = sh // 2
    max_half_h = 84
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
                fill=(255, 194, 72, int(55 + 135 * val)),
            )
            cd.rounded_rectangle(
                [bx, cy - hh, bx + bar_w, cy + hh],
                radius=bar_w // 2,
                fill=(255, 212, 114, int(185 + 70 * val)),
            )
            inner_hh = max(3, int(hh * 0.68))
            cd.rounded_rectangle(
                [bx + 2, cy - inner_hh, bx + bar_w - 2, cy + inner_hh],
                radius=max(2, (bar_w - 4) // 2),
                fill=(255, 250, 236, int(190 + 65 * val)),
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
Title: Tết Về Nhà Đi Con - Nấmm (TikTok 9:16 Lyric Video)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SongTitle,SVN-Dancing Script,122,&H00FFFDF8,&H00FFFDF8,&H220A080C,&HA8000000,0,0,0,0,100,100,1.5,0,1,2.6,4.5,5,40,40,40,1
Style: ArtistName,VNF Quicksand,42,&H0078DAFF,&H0078DAFF,&H240A080C,&H98000000,-1,0,0,0,100,100,12.0,0,1,1.6,2.8,5,60,60,40,1
Style: LyricRoll,Anton,66,&H006CD4FF,&H00FFFDF8,&H180B0704,&HA5000000,0,0,0,0,100,100,1.0,0,1,3.0,4.2,5,55,55,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(202612)

    # 1. Floating warm golden lantern-glow bokeh orbs drifting gently upward
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(26):
        t = rng.uniform(0.0, 3.8)
        while t < DUR - 0.6:
            life = rng.uniform(4.2, 7.0)
            en = min(DUR, t + life)
            x1 = rng.randint(40, 1040)
            y1 = rng.randint(180, 1860)
            dx = rng.randint(-85, 85)
            dy = rng.randint(-190, -70)
            x2 = max(20, min(1060, x1 + dx))
            y2 = max(40, min(1880, y1 + dy))
            sc = rng.randint(42, 120)
            fade_ms = int(min(1300, (en - t) * 400))
            col = rng.choice(["&H006CD8FF", "&H008EE6FF", "&H005AC4FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H804AA8FF&\\bord2.2\\blur5.0"
                f"\\alpha&H5A&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.32)}\\fscy{int(sc*1.32)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.72)}\\fscy{int(sc*0.72)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.2, 1.8)

    # 2. Delicate drifting golden-yellow hoa mai petals fluttering in the breeze
    petal_shape = "m 0 -7 b 5 -5 7 0 2 7 b -3 5 -6 -1 0 -7"
    for _ in range(16):
        t = rng.uniform(0.0, 3.2)
        while t < DUR - 0.8:
            life = rng.uniform(4.6, 7.6)
            en = min(DUR, t + life)
            x1 = rng.randint(80, 1080)
            y1 = rng.randint(-40, 950)
            x2 = max(-40, x1 - rng.randint(150, 330))
            y2 = min(1960, y1 + rng.randint(360, 680))
            sc = rng.randint(75, 130)
            r1 = rng.randint(-45, 45)
            r2 = r1 + rng.randint(90, 220)
            col = rng.choice(["&H0064DCFF", "&H0080E4FF", "&H009CEDFF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\bord0\\blur1.3"
                f"\\alpha&H45&\\fad(900,1100)\\fscx{sc}\\fscy{sc}\\frz{r1}"
                f"\\t(0,{int(life*1000)},\\frz{r2})\\p1}}{petal_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.4, 2.2)

    # 3. Twinkling 4-point warm sparkles framing the calligraphy title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    star_spots = [(130, 240, 0.2, 84), (950, 232, 1.4, 88), (275, 404, 2.3, 66), (805, 400, 0.9, 70)]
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

    # 4. Clean Floating Header in Deep Twilight Sky (NO Anton, NO boxes, NO 'Ngày X/30')
    t0, t_end = fmt_ass(0.0), fmt_ass(DUR)
    events.append(
        f"Dialogue: 3,{t0},{t_end},SongTitle,,0,0,0,,"
        f"{{\\an5\\move(540,285,540,265,0,580)\\blur3.0\\t(0,450,\\blur0.25)\\fad(500,1100)}}Tết Về Nhà Đi Con"
    )
    events.append(
        f"Dialogue: 3,{t0},{t_end},VectorFX,,0,0,0,,"
        f"{{\\an5\\pos(540,358)\\1c&H0078DAFF&\\1a&H30&\\bord0\\shad0\\fad(650,1100)\\p1}}"
        f"m 0 0 l 260 0 l 260 2 l 0 2{{\\p0}}"
    )
    events.append(
        f"Dialogue: 3,{t0},{t_end},ArtistName,,0,0,0,,"
        f"{{\\an5\\move(540,424,540,408,0,620)\\fad(600,1100)}}NẤMM"
    )

    # 5. TRUE CONTINUOUS 3-STAGE ROLLING CONVEYOR-BELT ANTON KARAOKE LYRICS
    # Cleanly below 56-bar spectrum @ y=1322..1430 and safely above TikTok bottom UI!
    Y_EXIT   = 1446
    Y_ACTIVE = 1522
    Y_NEXT   = 1598
    Y_ENTER  = 1652

    WAIT_SCALE = 66
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H58&"
    TRANS_MS   = 300
    EXIT_SEC   = 0.36

    n = len(TET_LINES)
    starts = [round(max(0.0, words[0][1] - OFFSET), 2) for _, words in TET_LINES]
    ends = [starts[i + 1] if i + 1 < n else 35.10 for i in range(n)]

    srt_entries = []
    for i, (is_hook, words) in enumerate(TET_LINES):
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
        gold_col = "&H0058CCFF&" if is_hook else "&H006CD4FF&"
        white_col = "&H00FFFDF8&"

        # Stage 1: Preview waiting below during line i-1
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

        # Stage 2: Promote seamlessly from Y_NEXT -> Y_ACTIVE + word-by-word karaoke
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

        # Stage 3: Push up & fade out cleanly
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
    """Generate matching 1080x1920 TikTok cover thumbnail for 'Tết Về Nhà Đi Con'."""
    im = Image.open(BG_IMG).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))
    # Gentle 6% crop biased slightly lower so the son's feet sit cleanly above equalizer
    im = im.resize((int(W * 1.06), int(H * 1.06)), Image.Resampling.LANCZOS)
    cx = (im.width - W) // 2
    cy_crop = int((im.height - H) * 0.85)
    im = im.crop((cx, cy_crop, cx + W, cy_crop + H))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(0, int(H * 0.28)):
        r = 1.0 - y / (H * 0.28)
        sd.line([(0, y), (W, y)], fill=(8, 12, 22, int(105 * (r ** 1.45))))
    bot_start = int(H * 0.68)
    for y in range(bot_start, H):
        r = (y - bot_start) / (H - bot_start)
        sd.line([(0, y), (W, y)], fill=(11, 7, 5, int(180 * (r ** 1.3))))
    im = Image.alpha_composite(im, scrim)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    f_title = ImageFont.truetype(r"C:\Windows\Fonts\SVN-Dancing script.ttf", 128)
    f_artist = ImageFont.truetype(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf", 40)
    f_hook = ImageFont.truetype(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf", 58)

    def draw_centered(text, y, font, fill, glow_col=None, stroke_w=2, tracking=0):
        shadow_col = (8, 6, 4, 215)
        stroke_fill = (12, 9, 6, 195)
        if tracking > 0:
            chars = list(text)
            widths = [td.textbbox((0, 0), c, font=font)[2] - td.textbbox((0, 0), c, font=font)[0] for c in chars]
            total_w = sum(widths) + tracking * (len(chars) - 1)
            px = (W - total_w) // 2
            for c, cw in zip(chars, widths):
                if glow_col:
                    gd.text((px, y), c, font=font, fill=glow_col)
                td.text((px + 3, y + 4), c, font=font, fill=shadow_col)
                td.text((px, y), c, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)
                px += cw + tracking
            return
        bb = td.textbbox((0, 0), text, font=font)
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        if glow_col:
            gd.text((x, y), text, font=font, fill=glow_col)
        td.text((x + 4, y + 6), text, font=font, fill=shadow_col)
        td.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)

    draw_centered("Tết Về Nhà Đi Con", 200, f_title, (255, 253, 248, 255), glow_col=(255, 210, 120, 130), stroke_w=2)
    gd.rounded_rectangle([395, 366, 685, 372], radius=3, fill=(255, 200, 90, 140))
    td.rounded_rectangle([405, 368, 675, 371], radius=2, fill=(255, 218, 126, 225))
    draw_centered("NẤMM", 392, f_artist, (255, 218, 120, 255), glow_col=(255, 195, 70, 120), stroke_w=1, tracking=16)

    # 56-bar golden equalizer emblem below son's footsteps
    half_bars = 28
    bar_w, gap = 6, 7
    step = bar_w + gap
    span = (half_bars * 2) * step - gap
    x0 = (W - span) // 2
    cy = 1380
    td.rounded_rectangle([x0 - 10, cy - 1, x0 + span + 10, cy + 1], radius=1, fill=(255, 224, 152, 95))
    for bi in range(half_bars * 2):
        d_center = abs(bi - (half_bars - 0.5)) / half_bars
        wave = (0.55 + 0.45 * abs(math.sin(bi * 0.48 + 0.6))) * (1.0 - 0.72 * (d_center ** 1.35))
        hh = int(round(4 + wave * 34))
        bx = x0 + bi * step
        gd.rounded_rectangle([bx - 2, cy - hh - 2, bx + bar_w + 2, cy + hh + 2], radius=5, fill=(255, 198, 76, int(75 + 120 * wave)))
        td.rounded_rectangle([bx, cy - hh, bx + bar_w, cy + hh], radius=3, fill=(255, 218, 124, 240))
        ihh = max(2, int(hh * 0.65))
        td.rounded_rectangle([bx + 1, cy - ihh, bx + bar_w - 1, cy + ihh], radius=2, fill=(255, 251, 238, 245))

    draw_centered("\u201cĐừng nghĩ nhiều, Tết về nhà đi con\u201d", 1456, f_hook, (255, 214, 108, 255), glow_col=(255, 185, 60, 130), stroke_w=3)

    def draw_star(cx_s, cy_s, r, alpha=205):
        pts = []
        for k in range(8):
            ang = k * math.pi / 4
            rad = r if k % 2 == 0 else r * 0.22
            pts.append((cx_s + math.cos(ang) * rad, cy_s + math.sin(ang) * rad))
        gd.polygon(pts, fill=(255, 230, 150, alpha))
        td.polygon(pts, fill=(255, 250, 230, alpha))

    draw_star(90, 220, 16, 195)
    draw_star(990, 212, 18, 205)
    draw_star(255, 408, 12, 175)
    draw_star(825, 404, 13, 180)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=9))
    final = Image.alpha_composite(Image.alpha_composite(im, glow), txt).convert("RGB")
    final.save(THUMB_OUT, quality=96)
    print("Saved thumbnail:", THUMB_OUT)


def render_video():
    shutil.copy2(SRC_ART, BG_IMG)
    stage_fonts()
    canvas = PROJ / "_tmp_tet_canvas_9x16.jpg"
    spec_mov = PROJ / "_tmp_tet_spectrum_rgba.mkv"
    prepare_canvas(BG_IMG, canvas)

    total_frames = int(round(DUR * FPS))
    render_spectrum_overlay(spec_mov, total_frames)

    # Gentle breathing Ken Burns biased slightly lower (y ~ 0.78 -> 0.64) so the son's
    # shoes sit comfortably above the 56-bar equalizer while keeping vast dark twilight sky on top!
    p = f"(0.5-0.5*cos(PI*on/{total_frames}))"
    z = f"1.06+0.07*{p}"
    x = f"(iw-iw/zoom)*(0.50+0.03*sin(2*PI*on/{total_frames}))"
    y = f"(ih-ih/zoom)*(0.78-0.12*{p})"

    ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")

    fade_out_st = DUR - 2.0
    fc = (
        f"[0:v]zoompan=z='{z}':x='{x}':y='{y}':d={total_frames}:s={W}x{H}:fps={FPS},"
        f"setpts=PTS-STARTPTS[bg];"
        f"[1:v]setpts=PTS-STARTPTS[spec];"
        f"[bg][spec]overlay=(W-w)/2:1322:shortest=1,"
        f"subtitles='{ass_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={fade_out_st:.2f}:d=2.00,"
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
    print("Rendering 1080x1920 Tết Về Nhà Đi Con TikTok Lyric Video...")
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

    # 4-frame full-song QA strip (1.8s, 8.0s, 18.2s, 32.5s)
    stamps = [1.8, 8.0, 18.2, 32.5]
    thumbs = []
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_qa_tf{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        thumbs.append(Image.open(tmp).resize((540, 960), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    grid = Image.new("RGB", (540 * 4, 960), (0, 0, 0))
    for idx, im in enumerate(thumbs):
        grid.paste(im, (idx * 540, 0))
    grid.save(QA_GRID, quality=92)
    print("Saved QA grid:", QA_GRID)

    # 4-frame rolling transition close-up (line 5 -> line 6 hook @ t = 16.26s)
    roll_ts = [16.12, 16.34, 16.46, 16.70]
    crops = []
    for idx, ts in enumerate(roll_ts):
        tmp = PROJ / f"_qa_tr{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        im = Image.open(tmp).crop((0, 1280, 1080, 1730)).resize((540, 225), Image.Resampling.LANCZOS)
        crops.append(im)
        tmp.unlink(missing_ok=True)
    rgrid = Image.new("RGB", (540 * 4, 225), (0, 0, 0))
    for idx, im in enumerate(crops):
        rgrid.paste(im, (idx * 540, 0))
    rgrid.save(QA_ROLL, quality=92)
    print("Saved rolling transition QA strip:", QA_ROLL)


def main():
    build_ass_and_srt()
    render_video()
    render_thumbnail()
    qa_verify()


if __name__ == "__main__":
    main()
