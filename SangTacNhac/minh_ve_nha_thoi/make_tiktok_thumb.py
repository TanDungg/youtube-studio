# -*- coding: utf-8 -*-
"""Generate 1080x1920 (9:16) TikTok cover thumbnail for 'Mình Về Nhà Thôi' - Nấmm."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "bg_wedding_9x16.jpg"
OUT = PROJ / "Minh_Ve_Nha_Thoi_TikTok_Thumbnail_1080x1920.jpg"

W, H = 1080, 1920


def main():
    im = Image.open(SRC).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    # Soft cinematic top/bottom readability scrims
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(0, int(H * 0.30)):
        r = 1.0 - y / (H * 0.30)
        sd.line([(0, y), (W, y)], fill=(7, 15, 11, int(125 * (r ** 1.45))))
    bot_start = int(H * 0.66)
    for y in range(bot_start, H):
        r = (y - bot_start) / (H - bot_start)
        sd.line([(0, y), (W, y)], fill=(10, 7, 5, int(175 * (r ** 1.3))))
    im = Image.alpha_composite(im, scrim)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    f_title = ImageFont.truetype(r"C:\Windows\Fonts\SVN-Dancing script.ttf", 134)
    f_artist = ImageFont.truetype(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf", 40)
    f_hook = ImageFont.truetype(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf", 62)

    def draw_centered_text(
        text, y, font, fill,
        shadow_col=(8, 6, 4, 215), glow_col=None,
        stroke_w=2, stroke_fill=(12, 9, 6, 195), tracking=0
    ):
        if tracking > 0:
            chars = list(text)
            widths = [td.textbbox((0, 0), c, font=font)[2] - td.textbbox((0, 0), c, font=font)[0] for c in chars]
            total_w = sum(widths) + tracking * (len(chars) - 1)
            cx = (W - total_w) // 2
            for c, cw in zip(chars, widths):
                if glow_col:
                    gd.text((cx, y), c, font=font, fill=glow_col)
                td.text((cx + 3, y + 4), c, font=font, fill=shadow_col)
                td.text((cx, y), c, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)
                cx += cw + tracking
            return
        bb = td.textbbox((0, 0), text, font=font)
        tw = bb[2] - bb[0]
        x = (W - tw) // 2 - bb[0]
        if glow_col:
            gd.text((x, y), text, font=font, fill=glow_col)
        td.text((x + 4, y + 6), text, font=font, fill=shadow_col)
        td.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)

    # 1. Romantic calligraphy title inside rich dark emerald canopy (y=215..445)
    draw_centered_text(
        "Mình Về Nhà Thôi", 215, f_title,
        (255, 253, 248, 255), glow_col=(255, 210, 120, 130), stroke_w=2
    )

    # Centered thin champagne-gold divider bar
    gd.rounded_rectangle([395, 382, 685, 388], radius=3, fill=(255, 200, 90, 140))
    td.rounded_rectangle([405, 384, 675, 387], radius=2, fill=(255, 218, 126, 225))

    # 2. Artist signature cleanly in dark canopy (NO BOX behind NẤMM)
    draw_centered_text(
        "NẤMM", 408, f_artist,
        (255, 218, 120, 255), glow_col=(255, 195, 70, 120), stroke_w=1, tracking=16
    )

    # 3. Sleek symmetrical 56-bar golden equalizer emblem below couple's feet
    half_bars = 28
    bar_w, gap = 6, 7
    step = bar_w + gap
    span = (half_bars * 2) * step - gap
    x0 = (W - span) // 2
    cy = 1345
    td.rounded_rectangle([x0 - 10, cy - 1, x0 + span + 10, cy + 1], radius=1, fill=(255, 224, 152, 95))
    for bi in range(half_bars * 2):
        d_center = abs(bi - (half_bars - 0.5)) / half_bars
        wave = (0.55 + 0.45 * abs(math.sin(bi * 0.48 + 0.4))) * (1.0 - 0.72 * (d_center ** 1.35))
        hh = int(round(4 + wave * 34))
        bx = x0 + bi * step
        gd.rounded_rectangle([bx - 2, cy - hh - 2, bx + bar_w + 2, cy + hh + 2], radius=5, fill=(255, 198, 76, int(75 + 120 * wave)))
        td.rounded_rectangle([bx, cy - hh, bx + bar_w, cy + hh], radius=3, fill=(255, 218, 124, 240))
        ihh = max(2, int(hh * 0.65))
        td.rounded_rectangle([bx + 1, cy - ihh, bx + bar_w - 1, cy + ihh], radius=2, fill=(255, 251, 238, 245))

    # 4. Crisp Anton golden hook lyric inside 3:4 & TikTok safe lower-middle zone
    draw_centered_text(
        "\u201cTừ hôm nay về chung một nhà\u201d", 1424, f_hook,
        (255, 214, 108, 255), glow_col=(255, 185, 60, 130), stroke_w=3
    )

    # 5. Subtle 4-point sparkles framing the title
    def draw_star(cx, cy, r, alpha=210):
        pts = []
        for k in range(8):
            ang = k * math.pi / 4
            rad = r if k % 2 == 0 else r * 0.22
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        gd.polygon(pts, fill=(255, 230, 150, alpha))
        td.polygon(pts, fill=(255, 250, 230, alpha))

    draw_star(90, 232, 16, 195)
    draw_star(988, 225, 18, 205)
    draw_star(245, 422, 12, 175)
    draw_star(835, 418, 13, 180)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=9))
    final = Image.alpha_composite(Image.alpha_composite(im, glow), txt).convert("RGB")
    final.save(OUT, quality=96)
    print("Saved thumbnail:", OUT, final.size)


if __name__ == "__main__":
    main()
