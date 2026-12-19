# -*- coding: utf-8 -*-
"""Generate studio-grade ASS subtitle + HUD + ambient particle files for all 6 songs,
plus a combined master SRT and YouTube description with exact timestamps.
"""
import json
import math
import random
from pathlib import Path

from lyrics_data import SONGS

PROJ = Path(__file__).resolve().parent


def fmt_ass_time(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h = cs // 360000
    cs %= 360000
    m = cs // 6000
    cs %= 6000
    s = cs // 100
    cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_mmss(sec: float) -> str:
    total = int(round(max(0.0, sec)))
    m = total // 60
    s = total % 60
    return f"{m:02d}:{s:02d}"


def ass_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def build_ambient_events(mood: str, duration: float, seed: int) -> list[str]:
    rng = random.Random(seed)
    events = []

    if mood in ("fireflies", "breeze", "sunrise", "leaves"):
        count = 26 if mood == "fireflies" else 18
        color = "&H007CE4FF" if mood in ("fireflies", "sunrise") else "&H009CE6FF"
        glow = "&H8055B8FF"
        for idx in range(count):
            t = rng.uniform(0.0, 5.0)
            while t < duration - 1.0:
                life = rng.uniform(4.2, 7.5)
                en = min(duration, t + life)
                x1 = rng.randint(60, 1860)
                y1 = rng.randint(120, 900)
                dx = rng.randint(-120, 120)
                dy = rng.randint(-110, -25) if mood != "leaves" else rng.randint(45, 130)
                x2 = max(30, min(1890, x1 + dx))
                y2 = max(50, min(980, y1 + dy))
                sc = rng.randint(45, 115) if mood == "fireflies" else rng.randint(35, 85)
                fade_ms = int(min(1400, (en - t) * 420))
                # Soft glowing orb vector
                shape = "m 0 -7 b 4 -7 7 -4 7 0 b 7 4 4 7 0 7 b -4 7 -7 4 -7 0 b -7 -4 -4 -7 0 -7"
                line = (
                    f"Dialogue: 0,{fmt_ass_time(t)},{fmt_ass_time(en)},Particle,,0,0,0,,"
                    f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{color}\\3c{glow}\\bord2.5\\blur4.5"
                    f"\\alpha&H48&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                    f"\\t(0,{int(life*500)},\\fscx{int(sc*1.35)}\\fscy{int(sc*1.35)})"
                    f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.7)}\\fscy{int(sc*0.7)})"
                    f"\\p1}}{shape}{{\\p0}}"
                )
                events.append(line)
                t = en + rng.uniform(0.3, 2.4)

    elif mood in ("rain", "drizzle"):
        # Delicate translucent diagonal raindrops across the frame
        streams = 26 if mood == "rain" else 14
        for idx in range(streams):
            t = rng.uniform(0.0, 1.8)
            while t < duration - 0.5:
                life = rng.uniform(1.1, 1.9) if mood == "rain" else rng.uniform(1.6, 2.5)
                en = min(duration, t + life)
                x1 = rng.randint(100, 1920)
                y1 = rng.randint(-60, 260)
                drop_y = rng.randint(680, 1080)
                x2 = x1 - int(drop_y * 0.16)
                y2 = y1 + drop_y
                alpha = "&H92&" if mood == "rain" else "&HA8&"
                length = rng.randint(24, 46)
                shape = f"m 0 0 l -3 {length} l -1 {length} l 2 0"
                line = (
                    f"Dialogue: 0,{fmt_ass_time(t)},{fmt_ass_time(en)},Particle,,0,0,0,,"
                    f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c&H00FFEEDB&\\bord0\\blur1.2"
                    f"\\alpha{alpha}\\fad(160,220)\\p1}}{shape}{{\\p0}}"
                )
                events.append(line)
                t = en + rng.uniform(0.05, 0.55)

    return events


def build_hud_events(song: dict, duration: float) -> list[str]:
    events = []
    t0 = fmt_ass_time(0.0)
    t_end = fmt_ass_time(duration)
    accent = song["accent_ass"]

    # 1. Top-left frosted dark glass card for Tracklist (x: 44..456, y: 40..336)
    card_shape = "m 16 0 l 396 0 b 405 0 412 7 412 16 l 412 280 b 412 289 405 296 396 296 l 16 296 b 7 296 0 289 0 280 l 0 16 b 0 7 7 0 16 0"
    events.append(
        f"Dialogue: 1,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(44,40)\\1c&H000D0B09&\\1a&H42&\\3c&H00FFFFFF&\\3a&HC8&\\bord1.2\\shad0\\fad(700,900)\\p1}}{card_shape}{{\\p0}}"
    )

    # Header inside card
    events.append(
        f"Dialogue: 2,{t0},{t_end},HUDHeader,,0,0,0,,"
        f"{{\\an7\\pos(66,56)\\1c{accent}\\fad(700,900)}}♫  J97 LOFI CHILL PLAYLIST"
    )

    # Thin divider line under header
    events.append(
        f"Dialogue: 2,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(66,88)\\1c&H00FFFFFF&\\1a&HB0&\\bord0\\shad0\\fad(700,900)\\p1}}m 0 0 l 366 0 l 366 1 l 0 1{{\\p0}}"
    )

    # 6 playlist rows
    y_start = 100
    row_h = 31
    for s in SONGS:
        y = y_start + (s["index"] - 1) * row_h
        is_active = s["index"] == song["index"]
        if is_active:
            txt = f"▶  {s['index']:02d}. {s['title']}"
            events.append(
                f"Dialogue: 2,{t0},{t_end},HUDActive,,0,0,0,,"
                f"{{\\an7\\pos(64,{y})\\1c{accent}\\fad(700,900)}}{ass_escape(txt)}"
            )
        else:
            txt = f"     {s['index']:02d}. {s['title']}"
            events.append(
                f"Dialogue: 2,{t0},{t_end},HUDDim,,0,0,0,,"
                f"{{\\an7\\pos(64,{y})\\fad(700,900)}}{ass_escape(txt)}"
            )

    # Progress bar background (x: 66..432, y: 298)
    bar_w = 366
    events.append(
        f"Dialogue: 2,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(66,298)\\1c&H00FFFFFF&\\1a&HB0&\\bord0\\shad0\\fad(700,900)\\p1}}m 0 0 l {bar_w} 0 l {bar_w} 4 l 0 4{{\\p0}}"
    )

    # Animated progress bar fill across the full duration of this track
    dur_ms = int(round(duration * 1000))
    events.append(
        f"Dialogue: 3,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(66,298)\\1c{accent}\\1a&H00&\\bord0\\shad0\\fad(700,900)"
        f"\\clip(66,296,68,304)\\t(0,{dur_ms},\\clip(66,296,{66+bar_w},304))\\p1}}m 0 0 l {bar_w} 0 l {bar_w} 4 l 0 4{{\\p0}}"
    )

    # Small Track Counter caption right below progress bar
    events.append(
        f"Dialogue: 2,{t0},{t_end},HUDMeta,,0,0,0,,"
        f"{{\\an7\\pos(66,308)\\fad(700,900)}}Now Playing  •  Track {song['index']:02d} / 06  •  {fmt_mmss(duration)}"
    )

    # 2. Elegant Intro Song Title Card (0.8s -> 7.2s) at upper-center
    intro_st = fmt_ass_time(0.8)
    intro_en = fmt_ass_time(min(7.2, duration - 1.0))
    events.append(
        f"Dialogue: 3,{intro_st},{intro_en},IntroSub,,0,0,0,,"
        f"{{\\an5\\move(960,152,960,136,0,500)\\1c{accent}\\fad(600,900)}}TRACK {song['index']:02d}  •  {song['subtitle'].upper()}"
    )
    events.append(
        f"Dialogue: 3,{intro_st},{intro_en},IntroTitle,,0,0,0,,"
        f"{{\\an5\\move(960,214,960,194,0,550)\\blur3\\t(0,450,\\blur0.3)\\fad(650,950)}}{ass_escape(song['title'])}"
    )
    events.append(
        f"Dialogue: 3,{intro_st},{intro_en},HUD,,0,0,0,,"
        f"{{\\an5\\pos(960,238)\\1c{accent}\\1a&H30&\\bord0\\shad0\\fad(700,900)\\p1}}m -90 0 l 90 0 l 90 2 l -90 2{{\\p0}}"
    )

    # 3. Peaceful Outro note on final track
    if song["index"] == 6 and duration > 12.0:
        out_st = fmt_ass_time(duration - 8.5)
        out_en = fmt_ass_time(duration - 0.8)
        events.append(
            f"Dialogue: 4,{out_st},{out_en},OutroNote,,0,0,0,,"
            f"{{\\an2\\move(960,992,960,970,0,500)\\fad(900,1200)}}Cảm ơn bạn đã lắng nghe  •  Chúc bạn một ngày thật bình yên"
        )

    return events


def build_lyric_events(lines: list[dict], song: dict, duration: float) -> list[str]:
    events = []
    accent = song["accent_ass"]
    n = len(lines)

    for i, item in enumerate(lines):
        st = float(item["start"])
        en = float(item["end"])
        text = ass_escape(item["text"])
        is_chorus = bool(item.get("is_chorus", False))
        dur_cs = max(40, int(round((en - st) * 100)))
        kf_cs = max(30, int(dur_cs * 0.88))

        if is_chorus:
            # Chorus: slightly larger, warm golden karaoke fill, gentle bloom
            style = "LyricChorus"
            anim = (
                f"{{\\an2\\move(960,994,960,968,0,340)\\fad(240,260)"
                f"\\blur3.0\\t(0,240,\\blur0.3)"
                f"\\1c{accent}\\2c&H00FFFFFF&"
                f"\\fscx97\\fscy97\\t(0,300,\\fscx102\\fscy102)\\kf{kf_cs}}}"
            )
        else:
            style = "LyricVerse"
            anim = (
                f"{{\\an2\\move(960,994,960,970,0,300)\\fad(220,250)"
                f"\\blur2.8\\t(0,220,\\blur0.25)"
                f"\\1c{accent}\\2c&H00FFFDF8&\\kf{kf_cs}}}"
            )

        events.append(
            f"Dialogue: 4,{fmt_ass_time(st)},{fmt_ass_time(en)},{style},,0,0,0,,{anim}{text}"
        )

        # Upcoming next-line preview subtly below (Spotify/Lofi style)
        if i + 1 < n:
            nxt = lines[i + 1]
            gap = float(nxt["start"]) - en
            if gap < 6.5:
                nxt_text = ass_escape(nxt["text"])
                events.append(
                    f"Dialogue: 3,{fmt_ass_time(st)},{fmt_ass_time(en)},LyricNext,,0,0,0,,"
                    f"{{\\an2\\pos(960,1028)\\fad(240,220)}}{nxt_text}"
                )

    return events


def make_ass_header(title: str, accent: str) -> str:
    return f"""[Script Info]
Title: {title} - J97 Lofi Chill
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LyricVerse,SVN-Segoe UI,54,{accent},&H00FFFDF8,&H20080706,&H98000000,-1,0,0,0,100,100,0.6,0,1,1.6,2.8,2,100,100,60,1
Style: LyricChorus,SVN-Segoe UI,60,{accent},&H00FFFFFF,&H18080706,&HA0000000,-1,0,0,0,100,100,0.8,0,1,1.8,3.2,2,90,90,56,1
Style: LyricNext,SVN-Segoe UI,33,&H00CFCBC2,&H00CFCBC2,&H55080706,&H90000000,0,0,0,0,100,100,0.3,0,1,1.0,1.8,2,120,120,28,1
Style: IntroTitle,SVN-Georgia,64,&H00FFFDF8,&H00FFFDF8,&H30080706,&H90000000,-1,0,0,0,100,100,1.5,0,1,1.8,3.5,5,40,40,40,1
Style: IntroSub,SVN-Segoe UI,24,{accent},&H00FFFFFF,&H38080706,&H80000000,-1,0,0,0,100,100,3.0,0,1,1.2,2.0,5,40,40,40,1
Style: OutroNote,SVN-Georgia,40,&H00FAF3E6,&H00FAF3E6,&H30080706,&H90000000,0,-1,0,0,100,100,1.0,0,1,1.6,2.8,2,80,80,60,1
Style: HUDHeader,SVN-Segoe UI,20,{accent},&H00FFFFFF,&H00080706,&H80000000,-1,0,0,0,100,100,1.2,0,1,0,1.2,7,20,20,20,1
Style: HUDActive,SVN-Segoe UI,22,{accent},&H00FFFFFF,&H00080706,&H80000000,-1,0,0,0,100,100,0.2,0,1,0,1.2,7,20,20,20,1
Style: HUDDim,SVN-Segoe UI,20,&H00D4D2CC,&H00D4D2CC,&H00080706,&H80000000,0,0,0,0,100,100,0.2,0,1,0,1.0,7,20,20,20,1
Style: HUDMeta,SVN-Segoe UI,16,&H00B5B2AA,&H00B5B2AA,&H00080706,&H80000000,0,0,0,0,100,100,0.3,0,1,0,0.8,7,20,20,20,1
Style: HUD,VNF Quicksand,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Particle,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def main():
    master_srt = []
    srt_counter = 1
    chapters = []
    offset = 0.0

    for song in SONGS:
        json_path = PROJ / "lyrics" / f"{song['slug']}.json"
        data = json.loads(json_path.read_text(encoding="utf-8"))
        duration = float(data["duration"])
        lines = data["lines"]

        chapters.append(f"{fmt_mmss(offset)} - {song['index']:02d}. {song['title']} (Lofi Chill Ver.)")

        header = make_ass_header(song["title"], song["accent_ass"])
        events = []
        events.extend(build_ambient_events(song["mood"], duration, seed=1000 + song["index"] * 77))
        events.extend(build_hud_events(song, duration))
        events.extend(build_lyric_events(lines, song, duration))

        ass_path = PROJ / "lyrics" / f"{song['slug']}.ass"
        ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
        print(f"Wrote {ass_path.name} ({len(events)} ASS events, {duration:.2f}s)")

        for item in lines:
            st = offset + float(item["start"])
            en = offset + float(item["end"])
            master_srt.append(f"{srt_counter}\n{fmt_srt_time(st)} --> {fmt_srt_time(en)}\n{item['text']}\n")
            srt_counter += 1

        offset += duration

    (PROJ / "J97_Lofi_Full_Lyrics.srt").write_text("\n".join(master_srt), encoding="utf-8")

    yt_desc = (
        "J97 LOFI CHILL PLAYLIST | 6 Bản Nhạc Buồn Nhẹ Nhàng Thư Giãn, Học Bài & Chữa Lành (Full Lyric)\n\n"
        "Danh sách bài hát (Tracklist):\n"
        + "\n".join(chapters)
        + f"\n\nTổng thời lượng: {fmt_mmss(offset)}\n"
        "#j97lofi #lofichill #nhaclofi #thienlyoi #domdom #vebenanh #luunien #vucthamcuabinhyen #chungtaroisehanhphuc\n"
    )
    (PROJ / "youtube_chapters_description.txt").write_text(yt_desc, encoding="utf-8")
    print(f"\nTotal playlist duration: {fmt_mmss(offset)} ({offset:.2f}s)")
    print("Wrote J97_Lofi_Full_Lyrics.srt & youtube_chapters_description.txt")


if __name__ == "__main__":
    main()
