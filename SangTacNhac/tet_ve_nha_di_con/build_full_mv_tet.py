# -*- coding: utf-8 -*-
"""Build Upgraded Official 16:9 (1920x1080 @ 30fps) Lyric Video + Matching YouTube Thumbnail
for 'Tết Về Nhà Đi Con' — Nấmm Music (Full 04:24.40 song).

Fixes both flaws from the old 16:9 MV:
1. Completely removes the old 'Veo' watermark via a bespoke, clean widescreen 16:9 Vietnamese
   Tet homecoming illustration matching the TikTok cover's characters & red-tiled house.
2. Fixes the 03:35 lyric typo to exact sung audio: 'Về sớm thu xếp lên đường'
   (re-aligned word-by-word across all 58 lines via faster-whisper).

Applies the finalized Nấmm Music 16:9 design system (100% cohesive with
'Mình Về Nhà Thôi' and 'Chẳng Cần Nói Chia Tay'):
- Rule-of-Thirds left hero column (cx=385): '— LYRIC VIDEO —', stacked two-tone glowing
  PNG calligraphy title ('SVN-Dancing Script': white 'Tết Về Nhà' + gold 'Đi Con'),
  glowing gold divider, airy 'VNF Quicksand' Bold 'NẤMM' (zero box), and live 44-bar FFT EQ.
- 'Anton' reserved exclusively for continuous 3-stage rolling conveyor-belt karaoke lyrics
  (58 lines, interlude-aware clean exits & lead-ins).
- Audio normalized to -15.0 LUFS, AAC 256k 48kHz Stereo; H.264 CRF 18 BT.709 yuv420p +faststart.
"""
import json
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
    r"\tet_homecoming_widescreen_v3_1797672193896.jpg"
)
BG_IMG = PROJ / "bg_tet_16x9.jpg"
AUDIO_SRC = PROJ / "Tết về nhà đi con.mp3"
ALIGNED_JSON = PROJ / "_aligned_full_tet.json"

ASS_OUT = PROJ / "Tet_Ve_Nha_Di_Con_Full.ass"
SRT_OUT = PROJ / "Tet_Ve_Nha_Di_Con_Full.srt"
MP4_OUT = PROJ / "Tet_Ve_Nha_Di_Con_Namm_Official_Lyric_Video_1080p.mp4"
THUMB_OUT = PROJ / "Tet_Ve_Nha_Di_Con_YouTube_Thumbnail_1080p.jpg"
QA_GRID = PROJ / "_qa_tet_full_mv_preview.jpg"
QA_ROLL = PROJ / "_qa_tet_full_mv_rolling.jpg"

W, H = 1920, 1080
FPS = 30
LEFT_CX = 385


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
    """Prepare 2304x1296 high-res 16:9 canvas with seamless separately composited scrims."""
    im = Image.open(src).convert("RGB")
    tw, th = 2304, 1296
    src_r, dst_r = im.width / im.height, tw / th
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = im.convert("RGBA")

    left_overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ld = ImageDraw.Draw(left_overlay)
    left_end = int(tw * 0.44)
    for x in range(0, left_end):
        r = 1.0 - (x / left_end)
        alpha = int(130 * (r ** 1.45))
        ld.line([(x, 0), (x, th)], fill=(7, 10, 20, alpha))

    pocket = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pocket)
    pd.ellipse([int(tw * 0.01), int(th * 0.09), int(tw * 0.40), int(th * 0.72)], fill=(7, 10, 20, 95))
    pocket = pocket.filter(ImageFilter.GaussianBlur(radius=106))

    bot_overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_overlay)
    bot_start = int(th * 0.74)
    for y in range(bot_start, th):
        r = (y - bot_start) / (th - bot_start)
        alpha = int(196 * (r ** 1.25))
        bd.line([(0, y), (tw, y)], fill=(12, 8, 6, alpha))

    out = Image.alpha_composite(
        Image.alpha_composite(Image.alpha_composite(im, left_overlay), pocket),
        bot_overlay,
    ).convert("RGB")
    out.save(dst, quality=96)


def make_title_overlay_png(out_png: Path, include_eq_emblem: bool = False, include_hook_line: bool = False):
    """Render pixel-perfect transparent 1920x1080 RGBA glowing two-tone hero lockup at cx=385."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    f_eye = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), 25)
    f_l1 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 126)
    f_l2 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 154)
    f_a = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), 42)

    def dt(text, cx_pos, y, font, fill, glow_c=None, glow_r=0, sw=2, tr=0, sh=(4, 6)):
        if tr > 0:
            ws = [td.textbbox((0, 0), c, font=font)[2] - td.textbbox((0, 0), c, font=font)[0] for c in text]
            px = cx_pos - (sum(ws) + tr * (len(text) - 1)) // 2
            for c, cw in zip(text, ws):
                if glow_c:
                    gd.text((px, y), c, font=font, fill=glow_c, stroke_width=glow_r, stroke_fill=glow_c)
                td.text((px + sh[0], y + sh[1]), c, font=font, fill=(8, 6, 4, 230))
                td.text((px, y), c, font=font, fill=fill, stroke_width=sw, stroke_fill=(12, 9, 6, 205))
                px += cw + tr
            return
        bb = td.textbbox((0, 0), text, font=font)
        x = cx_pos - (bb[2] - bb[0]) // 2 - bb[0]
        if glow_c:
            gd.text((x, y), text, font=font, fill=glow_c, stroke_width=glow_r, stroke_fill=glow_c)
        td.text((x + sh[0], y + sh[1]), text, font=font, fill=(8, 6, 4, 235))
        td.text((x, y), text, font=font, fill=fill, stroke_width=sw, stroke_fill=(12, 9, 6, 205))

    cx = LEFT_CX
    td.rounded_rectangle([cx - 245, 184, cx - 148, 187], radius=1, fill=(255, 222, 130, 220))
    td.rounded_rectangle([cx + 148, 184, cx + 245, 187], radius=1, fill=(255, 222, 130, 220))
    dt("LYRIC VIDEO", cx, 169, f_eye, (255, 244, 210, 255), glow_c=(255, 205, 100, 140), glow_r=4, sw=1, tr=7, sh=(2, 3))

    dt("Tết Về Nhà", cx, 214, f_l1, (255, 254, 250, 255), glow_c=(255, 220, 140, 175), glow_r=10, sw=3, sh=(5, 8))
    dt("Đi Con", cx, 354, f_l2, (255, 216, 102, 255), glow_c=(255, 180, 48, 190), glow_r=12, sw=3, sh=(5, 8))

    div_y = 560
    gd.rounded_rectangle([cx - 155, div_y - 2, cx + 155, div_y + 6], radius=4, fill=(255, 195, 70, 185))
    td.rounded_rectangle([cx - 145, div_y, cx + 145, div_y + 4], radius=2, fill=(255, 224, 132, 245))

    dt("NẤMM", cx, 586, f_a, (255, 224, 126, 255), glow_c=(255, 186, 52, 170), glow_r=8, sw=2, tr=18, sh=(3, 5))

    if include_eq_emblem:
        half_bars = 22
        bar_w, gap = 6, 7
        step = bar_w + gap
        span = half_bars * 2 * step - gap
        x0 = cx - span // 2
        cy_eq = 708
        td.rounded_rectangle([x0 - 10, cy_eq - 1, x0 + span + 10, cy_eq + 1], radius=1, fill=(255, 224, 152, 100))
        for bi in range(half_bars * 2):
            d = abs(bi - (half_bars - 0.5)) / half_bars
            wv = (0.52 + 0.48 * abs(math.sin(bi * 0.50 + 0.5))) * (1.0 - 0.72 * (d ** 1.35))
            hh = int(round(4 + wv * 30))
            bx = x0 + bi * step
            gd.rounded_rectangle([bx - 2, cy_eq - hh - 2, bx + bar_w + 2, cy_eq + hh + 2], radius=5, fill=(255, 198, 76, int(75 + 125 * wv)))
            td.rounded_rectangle([bx, cy_eq - hh, bx + bar_w, cy_eq + hh], radius=3, fill=(255, 218, 124, 240))
            ihh = max(2, int(hh * 0.66))
            td.rounded_rectangle([bx + 1, cy_eq - ihh, bx + bar_w - 1, cy_eq + ihh], radius=2, fill=(255, 251, 238, 245))

        def draw_star(sx, sy, r, alpha=210):
            pts = [(sx + math.cos(k * math.pi / 4) * (r if k % 2 == 0 else r * 0.22),
                    sy + math.sin(k * math.pi / 4) * (r if k % 2 == 0 else r * 0.22)) for k in range(8)]
            gd.polygon(pts, fill=(255, 230, 150, alpha))
            td.polygon(pts, fill=(255, 250, 230, alpha))

        draw_star(75, 270, 17, 200)
        draw_star(695, 252, 19, 210)
        draw_star(120, 560, 14, 185)
        draw_star(650, 564, 15, 190)

    if include_hook_line:
        f_sub = ImageFont.truetype(str(LOCAL_FONTS / "Anton-Regular.ttf"), 50)
        dt("\u201cĐừng nghĩ nhiều, Tết về nhà đi con\u201d", 960, 962, f_sub, (255, 214, 108, 255), glow_c=(255, 185, 60, 150), glow_r=6, sw=3, sh=(4, 6))

    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    overlay = Image.alpha_composite(glow, txt)
    overlay.save(out_png)
    return overlay


def make_motion_loop(canvas_img: Path, loop_mp4: Path):
    """Create a silky-smooth 36s seamless cosine-eased Ken Burns loop biased slightly lower
    so the son's sneakers lift cleanly above the bottom rolling karaoke line."""
    half_sec = 18
    frames = half_sec * FPS
    p = f"(0.5-0.5*cos(PI*on/{frames}))"
    z = f"1.045+0.045*{p}"
    x = f"(iw-iw/zoom)*(0.52+0.04*{p})"
    y = f"(ih-ih/zoom)*(0.66-0.08*{p})"

    vf = (
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS},"
        f"split[fwd][rev_in];"
        f"[rev_in]reverse[rev];"
        f"[fwd][rev]concat=n=2:v=1:a=0,format=yuv420p"
    )
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(canvas_img),
        "-filter_complex", vf,
        "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-an", str(loop_mp4),
    ])
    print(f"Created seamless 36s Ken Burns loop: {loop_mp4.name}")


def render_spectrum_overlay(norm_wav: Path, out_mov: Path, dur: float):
    """Render studio-grade 44-bar symmetrical FFT equalizer overlay (616x92 RGBA utvideo)."""
    total_frames = int(round(dur * FPS))
    sr = 48000
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", str(norm_wav),
            "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1",
        ]
    )
    samples = np.frombuffer(raw, dtype=np.float32)

    n_fft = 2048
    window = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)

    half_bars = 22  # 44 crisp bars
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
            raw_levels[f, k] = np.sqrt(np.mean(spec[idx] ** 2)) * (1.0 + 0.032 * k)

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
        cur = np.where(spatial > prev, prev + 0.60 * (spatial - prev), prev * 0.77 + 0.23 * spatial)
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.8:
            env = t_sec / 0.8
        elif t_sec > dur - 3.5:
            env = max(0.0, (dur - t_sec) / 3.5)
        smoothed[f] = cur * env
        prev = cur

    ow, oh = 616, 92
    sw, sh = ow * 2, oh * 2
    total_bars = half_bars * 2
    bar_w, gap = 12, 14
    step = bar_w + gap
    span_w = total_bars * step - gap
    x0 = (sw - span_w) // 2
    cy = sh // 2
    max_half_h = 68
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

        cd.rounded_rectangle([x0 - 20, cy - 2, x0 + span_w + 20, cy + 2], radius=2, fill=(255, 224, 152, 85))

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

        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=6))
        frame_lo = Image.alpha_composite(glow_layer, core_layer).resize((ow, oh), Image.Resampling.LANCZOS)
        ff.stdin.write(frame_lo.tobytes())

    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("Spectrum FFmpeg pipe failed")
    print(f"Rendered 44-bar FFT spectrum overlay ({total_frames} frames): {out_mov.name}")


def build_ass_and_srt(aligned_data: dict):
    dur = float(aligned_data["duration"])
    raw_lines = aligned_data["lines"]

    header = """[Script Info]
Title: Tết Về Nhà Đi Con - Nấmm (Official Full Lyric Video 16:9)
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: OutroNote,VNF Quicksand,34,&H00FAF3E6,&H00FAF3E6,&H280C0806,&H98000000,0,-1,0,0,100,100,1.8,0,1,1.8,2.8,5,40,40,40,1
Style: LyricRoll,Anton,58,&H006CD4FF,&H00FFFDF8,&H180B0704,&HA8000000,0,0,0,0,100,100,1.0,0,1,2.8,4.0,5,80,80,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(202626)

    # 1. Floating warm golden lantern-glow bokeh orbs
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(28):
        t = rng.uniform(0.0, 4.5)
        while t < dur - 1.2:
            life = rng.uniform(4.8, 8.2)
            en = min(dur, t + life)
            x1 = rng.randint(60, 1860)
            y1 = rng.randint(120, 960)
            x2 = max(30, min(1890, x1 + rng.randint(-120, 120)))
            y2 = max(40, min(1020, y1 - rng.randint(65, 165)))
            sc = rng.randint(42, 118)
            fade_ms = int(min(1500, (en - t) * 420))
            col = rng.choice(["&H006CD8FF", "&H008EE6FF", "&H005AC4FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H804AA8FF&\\bord2.0\\blur5.0"
                f"\\alpha&H5C&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.30)}\\fscy{int(sc*1.30)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.72)}\\fscy{int(sc*0.72)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.6, 2.8)

    # 2. Delicate drifting golden-yellow hoa mai petals fluttering across frame
    petal_shape = "m 0 -7 b 5 -5 7 0 2 7 b -3 5 -6 -1 0 -7"
    for _ in range(18):
        t = rng.uniform(0.0, 4.0)
        while t < dur - 1.2:
            life = rng.uniform(5.2, 8.8)
            en = min(dur, t + life)
            x1 = rng.randint(200, 1920)
            y1 = rng.randint(-40, 560)
            x2 = max(-40, x1 - rng.randint(220, 480))
            y2 = min(1100, y1 + rng.randint(320, 620))
            sc = rng.randint(70, 125)
            r1 = rng.randint(-45, 45)
            r2 = r1 + rng.randint(90, 220)
            col = rng.choice(["&H0064DCFF", "&H0080E4FF", "&H009CEDFF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\bord0\\blur1.3"
                f"\\alpha&H45&\\fad(950,1200)\\fscx{sc}\\fscy{sc}\\frz{r1}"
                f"\\t(0,{int(life*1000)},\\frz{r2})\\p1}}{petal_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.8, 3.0)

    # 3. Twinkling 4-point sparkles framing the left hero calligraphy title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    star_spots = [(75, 270, 0.3, 86), (695, 252, 1.5, 90), (120, 560, 2.4, 68), (650, 564, 1.0, 72)]
    for sx, sy, phase, max_sc in star_spots:
        t = phase
        while t < dur - 2.0:
            en = min(dur - 0.5, t + 2.5)
            events.append(
                f"Dialogue: 2,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\pos({sx},{sy})\\1c&H00B8EEFF&\\3c&H8070D0FF&\\bord1.4\\blur3.0"
                f"\\fad(850,950)\\fscx24\\fscy24"
                f"\\t(0,1150,\\fscx{max_sc}\\fscy{max_sc}\\frz35)"
                f"\\t(1150,2500,\\fscx20\\fscy20\\frz70)\\p1}}{star_shape}{{\\p0}}"
            )
            t += 4.2

    # 4. Subtle 3px champagne-gold bottom playback progress bar
    dur_ms = int(round(dur * 1000))
    events.append(
        f"Dialogue: 2,{fmt_ass(0.0)},{fmt_ass(dur)},VectorFX,,0,0,0,,"
        f"{{\\an7\\pos(0,1076)\\1c&H00FFFFFF&\\1a&HD2&\\bord0\\shad0\\p1}}m 0 0 l 1920 0 l 1920 4 l 0 4{{\\p0}}"
    )
    events.append(
        f"Dialogue: 3,{fmt_ass(0.0)},{fmt_ass(dur)},VectorFX,,0,0,0,,"
        f"{{\\an7\\pos(0,1076)\\1c&H0078DAFF&\\1a&H18&\\bord0\\shad0"
        f"\\clip(0,1075,2,1080)\\t(0,{dur_ms},\\clip(0,1075,1920,1080))\\p1}}m 0 0 l 1920 0 l 1920 4 l 0 4{{\\p0}}"
    )

    # 5. Interlude-aware monotonic line start/end slots
    n = len(raw_lines)
    starts = []
    for i, item in enumerate(raw_lines):
        st = round(max(0.0, float(item["words"][0]["s"])), 2)
        if i > 0 and st < starts[i - 1] + 0.6:
            st = round(starts[i - 1] + 0.6, 2)
        starts.append(st)

    sung_ends = []
    for i, item in enumerate(raw_lines):
        sung_ends.append(round(max(starts[i] + 0.5, float(item["words"][-1]["e"])), 2))

    GAP_THRESHOLD = 3.8
    ends = []
    for i in range(n):
        if i + 1 < n:
            gap = starts[i + 1] - sung_ends[i]
            if gap > GAP_THRESHOLD:
                ends.append(round(min(starts[i + 1] - 0.5, sung_ends[i] + 0.65), 2))
            else:
                ends.append(starts[i + 1])
        else:
            ends.append(round(min(dur - 0.8, sung_ends[i] + 1.0), 2))

    # 6. TRUE CONTINUOUS 3-STAGE ROLLING CONVEYOR-BELT ANTON KARAOKE LYRICS
    # Cleanly across the shadowed terracotta-brick foreground (y=902..1068)
    LYR_X    = 960
    Y_EXIT   = 904
    Y_ACTIVE = 964
    Y_NEXT   = 1020
    Y_ENTER  = 1068

    WAIT_SCALE = 66
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H5C&"
    TRANS_MS   = 290
    EXIT_SEC   = 0.36
    INTERLUDE_LEAD = 1.6

    srt_entries = []
    for i, item in enumerate(raw_lines):
        is_hook = bool(item["is_hook"])
        words = item["words"]
        plain_text = item["text"]
        st = starts[i]
        en = ends[i]

        kf_parts = []
        for wi, wd in enumerate(words):
            ws = max(st, float(wd["s"]))
            we = max(ws + 0.06, float(wd["e"]))
            if wi + 1 < len(words):
                nxt_s = max(we, float(words[wi + 1]["s"]))
                dur_cs = max(6, int(round((nxt_s - ws) * 100)))
            else:
                dur_cs = max(14, int(round((min(en, we + 0.15) - ws) * 100)))
            sep = " " if wi < len(words) - 1 else ""
            kf_parts.append(f"{{\\kf{dur_cs}}}{wd['w']}{sep}")
        karaoke_str = "".join(kf_parts)

        active_scale = 104 if is_hook else 100
        gold_col = "&H0058CCFF&" if is_hook else "&H006CD4FF&"
        white_col = "&H00FFFDF8&"

        if i == 0:
            prev_show = max(0.0, round(st - INTERLUDE_LEAD, 2))
        else:
            prev_gap = st - sung_ends[i - 1]
            prev_show = round(st - INTERLUDE_LEAD, 2) if prev_gap > GAP_THRESHOLD else starts[i - 1]

        stage1_tag = (
            f"{{\\an5\\move({LYR_X},{Y_ENTER},{LYR_X},{Y_NEXT},0,{TRANS_MS})"
            f"\\1c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
            f"\\alpha&HFF&\\t(0,{TRANS_MS},0.65,\\alpha{WAIT_ALPHA})}}"
        )
        events.append(
            f"Dialogue: 3,{fmt_ass(prev_show)},{fmt_ass(st)},LyricRoll,,0,0,0,,{stage1_tag}{plain_text}"
        )

        stage2_tag = (
            f"{{\\an5\\move({LYR_X},{Y_NEXT},{LYR_X},{Y_ACTIVE},0,{TRANS_MS})"
            f"\\1c{gold_col}\\2c{white_col}"
            f"\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
            f"\\t(0,{TRANS_MS},0.65,\\fscx{active_scale}\\fscy{active_scale})"
            f"\\alpha{WAIT_ALPHA}\\t(0,{int(TRANS_MS * 0.85)},\\alpha&H00&)}}"
        )
        events.append(
            f"Dialogue: 4,{fmt_ass(st)},{fmt_ass(en)},LyricRoll,,0,0,0,,{stage2_tag}{karaoke_str}"
        )

        exit_end = min(dur - 0.1, en + EXIT_SEC)
        exit_ms = max(80, int(round((exit_end - en) * 1000)))
        stage3_tag = (
            f"{{\\an5\\move({LYR_X},{Y_ACTIVE},{LYR_X},{Y_EXIT},0,{exit_ms})"
            f"\\1c{gold_col}\\fscx{active_scale}\\fscy{active_scale}\\alpha&H00&"
            f"\\t(0,{exit_ms},0.75,\\fscx{EXIT_SCALE}\\fscy{EXIT_SCALE}\\alpha&HFF&)}}"
        )
        events.append(
            f"Dialogue: 3,{fmt_ass(en)},{fmt_ass(exit_end)},LyricRoll,,0,0,0,,{stage3_tag}{plain_text}"
        )

        srt_entries.append(f"{i + 1}\n{fmt_srt(st)} --> {fmt_srt(en)}\n{plain_text}\n")

    # 7. Warm Tet closing wish during final piano tail (251.5s -> 263.0s)
    events.append(
        f"Dialogue: 4,{fmt_ass(251.5)},{fmt_ass(dur - 1.4)},OutroNote,,0,0,0,,"
        f"{{\\an5\\move({LYR_X},982,{LYR_X},962,0,650)\\fad(1000,1800)}}"
        f"Chúc mọi người con xa quê một mùa Tết sum vầy bình an  •  Nấmm"
    )

    ASS_OUT.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    SRT_OUT.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {ASS_OUT.name} ({len(events)} events, {n} rolling lines) and {SRT_OUT.name}")


def render_thumbnail():
    """Generate matching 1920x1080 (16:9) YouTube Official Lyric Video thumbnail."""
    im = Image.open(BG_IMG).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))
    im = im.resize((int(W * 1.045), int(H * 1.045)), Image.Resampling.LANCZOS)
    cx = (im.width - W) // 2
    cy = int((im.height - H) * 0.66)
    im = im.crop((cx, cy, cx + W, cy + H))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    left_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lsd = ImageDraw.Draw(left_scrim)
    for x in range(0, int(W * 0.44)):
        r = 1.0 - x / (W * 0.44)
        lsd.line([(x, 0), (x, H)], fill=(7, 10, 20, int(130 * (r ** 1.45))))
    pocket = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pocket).ellipse([20, 95, 760, 765], fill=(7, 10, 20, 95))
    pocket = pocket.filter(ImageFilter.GaussianBlur(radius=90))
    bot_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bsd = ImageDraw.Draw(bot_scrim)
    bot_start = int(H * 0.74)
    for y in range(bot_start, H):
        r = (y - bot_start) / (H - bot_start)
        bsd.line([(0, y), (W, y)], fill=(12, 8, 6, int(196 * (r ** 1.25))))

    im = Image.alpha_composite(
        Image.alpha_composite(Image.alpha_composite(im, left_scrim), pocket),
        bot_scrim,
    )

    tmp_ov = PROJ / "_tmp_tet_thumb_ov.png"
    ov = make_title_overlay_png(tmp_ov, include_eq_emblem=True, include_hook_line=True)
    tmp_ov.unlink(missing_ok=True)
    final = Image.alpha_composite(im, ov).convert("RGB")
    final.save(THUMB_OUT, quality=96)
    print("Saved 16:9 thumbnail:", THUMB_OUT)


def render_video():
    shutil.copy2(SRC_ART, BG_IMG)
    stage_fonts()
    aligned = json.loads(ALIGNED_JSON.read_text(encoding="utf-8"))
    dur = float(aligned["duration"])

    norm_wav = PROJ / "_tmp_tet_full_norm.wav"
    canvas = PROJ / "_tmp_tet_canvas_16x9.jpg"
    loop_mp4 = PROJ / "_tmp_tet_loop_16x9.mp4"
    spec_mov = PROJ / "_tmp_tet_spec_16x9.mkv"
    title_png = PROJ / "_tmp_tet_title_overlay.png"

    print("Normalizing full Tet audio to -15 LUFS...")
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(AUDIO_SRC), "-vn",
        "-af", "loudnorm=I=-15:TP=-1.2:LRA=11",
        "-ar", "48000", "-ac", "2",
        str(norm_wav),
    ])

    prepare_canvas(BG_IMG, canvas)
    make_motion_loop(canvas, loop_mp4)
    make_title_overlay_png(title_png, include_eq_emblem=False, include_hook_line=False)
    render_spectrum_overlay(norm_wav, spec_mov, dur)
    build_ass_and_srt(aligned)

    ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")
    fade_out_st = dur - 3.0
    eq_x = LEFT_CX - 616 // 2  # 77
    eq_y = 662

    fc = (
        f"[0:v]trim=duration={dur:.3f},setpts=PTS-STARTPTS[bg];"
        f"[3:v]format=rgba,fade=t=in:st=0.25:d=0.95:alpha=1,fade=t=out:st={dur - 2.6:.2f}:d=2.0:alpha=1[ttl];"
        f"[1:v]setpts=PTS-STARTPTS[spec];"
        f"[bg][ttl]overlay=0:0:shortest=1[bgt];"
        f"[bgt][spec]overlay={eq_x}:{eq_y}:shortest=1,"
        f"subtitles='{ass_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=1.2,fade=t=out:st={fade_out_st:.2f}:d=3.00,"
        f"format=yuv420p[vout]"
    )

    print("Rendering upgraded 1920x1080 Tết Về Nhà Đi Con Official Full Lyric Video...")
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-stream_loop", "-1", "-i", str(loop_mp4),
        "-i", str(spec_mov),
        "-i", str(norm_wav),
        "-loop", "1", "-framerate", str(FPS), "-i", str(title_png),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-t", f"{dur:.3f}",
        "-movflags", "+faststart",
        str(MP4_OUT),
    ])

    for tmp in (norm_wav, canvas, loop_mp4, spec_mov, title_png):
        tmp.unlink(missing_ok=True)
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

    # 6-frame contact sheet: Intro, Verse 1, Chorus 1 hook, Verse 2, Bridge, FIXED Line 53 @ 216.8s!
    stamps = [5.0, 16.0, 66.8, 102.0, 171.5, 216.8]
    thumbs = []
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_qa_tmv_{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        thumbs.append(Image.open(tmp).resize((640, 360), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    grid = Image.new("RGB", (640 * 3, 360 * 2), (0, 0, 0))
    for idx, im in enumerate(thumbs):
        grid.paste(im, ((idx % 3) * 640, (idx // 3) * 360))
    grid.save(QA_GRID, quality=92)
    print("Saved QA grid:", QA_GRID)

    # Close-up rolling transition around Line 53 ('Chỉ mong con trở về nhà bình yên' -> 'Về sớm thu xếp lên đường')
    roll_ts = [215.66, 215.88, 216.02, 216.30]
    crops = []
    for idx, ts in enumerate(roll_ts):
        tmp = PROJ / f"_qa_tmvr_{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        crops.append(Image.open(tmp).crop((360, 850, 1560, 1080)).resize((600, 115), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    rgrid = Image.new("RGB", (600 * 2, 115 * 2), (0, 0, 0))
    for idx, im in enumerate(crops):
        rgrid.paste(im, ((idx % 2) * 600, (idx // 2) * 115))
    rgrid.save(QA_ROLL, quality=92)
    print("Saved rolling QA strip:", QA_ROLL)


def main():
    render_video()
    render_thumbnail()
    qa_verify()


if __name__ == "__main__":
    main()
