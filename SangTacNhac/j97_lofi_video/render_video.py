# -*- coding: utf-8 -*-
"""Render all 6 unique Lofi Lyric Video segments at 1920x1080 @ 24fps with:
- Bespoke 16:9 artwork + cinematic dark bottom scrim + smooth 40s breathing Ken Burns loop
- Real-time Audio Spectrum Visualizer (showfreqs)
- Per-song ASS overlays (Tracklist HUD, progress bar, ambient rain/fireflies, karaoke lyrics)
- Smooth fade-in / fade-out transitions and lossless concat into the final 1080p MP4.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
from lyrics_data import SONGS

PROJ = Path(__file__).resolve().parent
FPS = 24
W, H = 1920, 1080


def run(cmd, cwd=None):
    print(">>", " ".join(str(c) for c in cmd[:12]), "...", flush=True)
    res = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        print("FFMPEG ERROR OUTPUT:\n", res.stdout[-2500:], flush=True)
        raise RuntimeError(f"Command failed with code {res.returncode}")
    return res.stdout


def detect_best_encoder():
    # Test h264_qsv at 1920x1080 (sometimes QSV fails at certain pix_fmt if not nv12)
    test_cmd = [
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=0.5:r=24",
        "-pix_fmt", "nv12", "-c:v", "h264_qsv", "-global_quality", "21", "-preset", "medium",
        "-f", "null", "-"
    ]
    res = subprocess.run(test_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if res.returncode == 0:
        print("Using Intel Quick Sync hardware encoder: h264_qsv", flush=True)
        return "h264_qsv"
    print("Falling back to libx264 (veryfast, CRF 20)", flush=True)
    return "libx264"


def prepare_canvas(src_img: Path, dst_img: Path):
    """Resize/crop artwork cleanly to 2304x1296 (1.2x of 1080p) and apply a subtle
    warm vignette + dark bottom gradient scrim so lyrics & visualizer always pop cleanly.
    """
    im = Image.open(src_img).convert("RGB")
    tw, th = 2304, 1296
    src_ratio = im.width / im.height
    dst_ratio = tw / th
    if src_ratio > dst_ratio:
        new_w = int(im.height * dst_ratio)
        left = (im.width - new_w) // 2
        im = im.crop((left, 0, left + new_w, im.height))
    else:
        new_h = int(im.width / dst_ratio)
        top = (im.height - new_h) // 2
        im = im.crop((0, top, im.width, top + new_h))
    im = im.resize((tw, th), Image.Resampling.LANCZOS).convert("RGBA")

    # Subtle bottom gradient scrim for effortless lyric legibility (no harsh rectangular edges!)
    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    scrim_start = int(th * 0.58)
    for y in range(scrim_start, th):
        ratio = (y - scrim_start) / (th - scrim_start)
        alpha = int(205 * (ratio ** 1.45))
        draw.line([(0, y), (tw, y)], fill=(8, 7, 10, alpha))

    out = Image.alpha_composite(im, overlay).convert("RGB")
    out.save(dst_img, quality=95)


def make_motion_loop(canvas_img: Path, loop_mp4: Path, motion: str, encoder: str):
    """Create a silky-smooth 36-second breathing Ken Burns loop (18s forward + 18s reverse)
    with a distinct camera movement pattern per song.
    """
    half_sec = 18
    frames = half_sec * FPS  # 432 frames (~2-4 seconds to render!)

    # Smooth cosine-eased progress p in [0..1] over frames: 0.5 - 0.5*cos(PI*on/frames)
    p = f"(0.5-0.5*cos(PI*on/{frames}))"

    if motion == "zoom_in_right":
        z = f"1.0+0.09*{p}"
        x = f"(iw-iw/zoom)*(0.35+0.35*{p})"
        y = f"(ih-ih/zoom)*(0.45+0.10*{p})"
    elif motion == "zoom_out_left":
        z = f"1.09-0.09*{p}"
        x = f"(iw-iw/zoom)*(0.68-0.38*{p})"
        y = f"(ih-ih/zoom)*(0.52-0.08*{p})"
    elif motion == "pan_lr_zoom_in":
        z = f"1.04+0.06*{p}"
        x = f"(iw-iw/zoom)*(0.15+0.70*{p})"
        y = f"(ih-ih/zoom)*0.48"
    elif motion == "zoom_in_center":
        z = f"1.0+0.10*{p}"
        x = f"(iw-iw/zoom)*0.50"
        y = f"(ih-ih/zoom)*(0.52-0.08*{p})"
    elif motion == "pan_rl_zoom_out":
        z = f"1.09-0.05*{p}"
        x = f"(iw-iw/zoom)*(0.85-0.70*{p})"
        y = f"(ih-ih/zoom)*0.46"
    else:  # zoom_in_up
        z = f"1.0+0.09*{p}"
        x = f"(iw-iw/zoom)*(0.48+0.14*{p})"
        y = f"(ih-ih/zoom)*(0.65-0.30*{p})"

    # Forward 18s then reverse 18s -> seamless 36s loop!
    vf = (
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS},"
        f"split[fwd][rev_in];"
        f"[rev_in]reverse[rev];"
        f"[fwd][rev]concat=n=2:v=1:a=0,format=nv12"
    )

    if encoder == "h264_qsv":
        vcodec = ["-c:v", "h264_qsv", "-global_quality", "18", "-preset", "medium"]
    else:
        vcodec = ["-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p"]

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(canvas_img),
        "-filter_complex", vf,
        *vcodec,
        "-an",
        str(loop_mp4),
    ]
    run(cmd)


def render_song_segment(song: dict, loop_mp4: Path, out_mp4: Path, encoder: str):
    audio_path = PROJ / song["audio"]
    ass_rel = f"lyrics/{song['slug']}.ass"
    data = json.loads((PROJ / "lyrics" / f"{song['slug']}.json").read_text(encoding="utf-8"))
    dur = float(data["duration"])

    fade_out_st = max(1.0, dur - 1.5)

    # Warm spectrum color matching song mood
    spec_color = "0x9ED8FF" if song["mood"] == "rain" else "0xFFE2A8"

    # Build full filter_complex:
    # 1. Background breathing motion loop trimmed to exact song duration
    # 2. Live smooth symmetrical Lofi Audio Waveform Visualizer (showwaves cline) centered above lyrics
    # 3. ASS overlays (ambient particles + Tracklist HUD + live progress bar + karaoke lyrics)
    # 4. Smooth fade-in (1.2s) and fade-out (1.5s) for seamless transitions between songs
    fc = (
        f"[0:v]trim=duration={dur:.3f},setpts=PTS-STARTPTS[bg];"
        f"[1:a]showwaves=s=680x58:mode=cline:rate={FPS}:scale=sqrt:colors={spec_color},"
        f"format=rgba,colorchannelmixer=aa=0.62,gblur=sigma=0.4[viz];"
        f"[bg][viz]overlay=(W-w)/2:834:shortest=1,"
        f"subtitles={ass_rel},"
        f"fade=t=in:st=0:d=1.2,fade=t=out:st={fade_out_st:.3f}:d=1.5,format=nv12[vout];"
        f"[1:a]aresample=48000,afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_st:.3f}:d=1.5[aout]"
    )

    if encoder == "h264_qsv":
        vcodec = ["-c:v", "h264_qsv", "-global_quality", "20", "-preset", "medium", "-g", str(FPS * 2)]
    else:
        vcodec = ["-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", str(FPS * 2)]

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-stream_loop", "-1", "-i", str(loop_mp4),
        "-i", str(audio_path),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[aout]",
        *vcodec,
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    run(cmd, cwd=str(PROJ))


def main():
    loops_only = "--loops-only" in sys.argv
    preview_only = "--preview" in sys.argv
    t_start = time.time()
    encoder = detect_best_encoder()
    temp_dir = PROJ / "temp"
    temp_dir.mkdir(exist_ok=True)

    if preview_only:
        song = SONGS[0]
        c = temp_dir / f"{song['slug']}_canvas.jpg"
        l = temp_dir / f"{song['slug']}_loop.mp4"
        prepare_canvas(PROJ / song["image"], c)
        make_motion_loop(c, l, song["motion"], encoder)
        fc = (
            "[0:v]trim=duration=72,setpts=PTS-STARTPTS[bg];"
            "[1:a]showwaves=s=680x58:mode=cline:rate=24:scale=sqrt:colors=0xFFE2A8,"
            "format=rgba,colorchannelmixer=aa=0.62,gblur=sigma=0.4[viz];"
            f"[bg][viz]overlay=(W-w)/2:834:shortest=1,subtitles=lyrics/{song['slug']}.ass[vout]"
        )
        run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-stream_loop", "-1", "-i", str(l),
                "-i", str(PROJ / song["audio"]),
                "-filter_complex", fc,
                "-map", "[vout]", "-ss", "68", "-frames:v", "1", "-update", "1",
                str(temp_dir / "preview_v2.jpg"),
            ],
            cwd=str(PROJ),
        )
        print("Preview v2 saved OK!", flush=True)
        return

    seg_paths = []
    for song in SONGS:
        t0 = time.time()
        print(f"\n=== [{song['index']}/6] {'Loop' if loops_only else 'Rendering'} {song['title']} ===", flush=True)
        src_img = PROJ / song["image"]
        if not src_img.exists():
            raise FileNotFoundError(f"Missing artwork: {src_img}")

        canvas_img = temp_dir / f"{song['slug']}_canvas.jpg"
        loop_mp4 = temp_dir / f"{song['slug']}_loop.mp4"
        seg_mp4 = temp_dir / f"{song['slug']}_seg.mp4"

        if not canvas_img.exists():
            prepare_canvas(src_img, canvas_img)
        if not loop_mp4.exists():
            make_motion_loop(canvas_img, loop_mp4, song["motion"], encoder)
        if loops_only:
            print(f"   -> Loop ready for {song['title']} in {time.time() - t0:.1f}s", flush=True)
            continue
        render_song_segment(song, loop_mp4, seg_mp4, encoder)
        seg_paths.append(seg_mp4)
        print(f"   -> Finished {song['title']} in {time.time() - t0:.1f}s", flush=True)

    if loops_only:
        print(f"\nALL 6 MOTION LOOPS READY in {time.time() - t_start:.1f}s!", flush=True)
        return

    # Concatenate all 6 segments losslessly into master 1080p YouTube MP4
    concat_file = temp_dir / "concat_list.txt"
    concat_file.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in seg_paths) + "\n",
        encoding="utf-8",
    )

    final_mp4 = PROJ / "J97_Lofi_Chill_Full_Lyric_Video_1080p.mp4"
    print("\n=== Concatenating all 6 segments into final master MP4 ===", flush=True)
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(final_mp4),
    ])

    size_mb = final_mp4.stat().st_size / (1024 * 1024)
    print(f"\nDONE! Created {final_mp4} ({size_mb:.1f} MB) in {time.time() - t_start:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
