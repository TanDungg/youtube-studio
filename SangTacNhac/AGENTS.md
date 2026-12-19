---
description: Quy chuẩn sáng tác nhạc Suno AI và dựng MV Lyric 1080p cho kênh Nấmm Music (SangTacNhac).
---

# Quy chuẩn Kênh Nhạc Nấmm (`SangTacNhac`)

- **Sáng tác & Suno Prompts:** Lời bài hát tiếng Việt chuẩn vần điệu, chia rõ cấu trúc thẻ `[Intro]`, `[Verse]`, `[Pre-Chorus]`, `[Chorus]`, `[Bridge]`, `[Outro]` kèm gợi ý Style Prompt tiếng Anh chi tiết về nhạc cụ, nhịp độ và màu giọng.
- **Tiện ích Chrome:**
  - `manifest.json` + `uploader.js` (thư mục gốc): **Suno Split Uploader** (tải audio lossless lên Suno Studio).
  - `suno-downloader-extension/`: **Suno Music Downloader** (tải hàng loạt MP3 + lyrics).
- **Pipeline Dựng MV Lyric (`16:9`, `1920×1080`):**
  1. Khớp mốc thời gian từng câu/chữ theo giọng hát thật bằng `faster-whisper`.
  2. Sinh phụ đề `.ass` hiệu ứng trượt + quét karaoke mượt (phông **Anton** tiếng Việt chuẩn dấu) kèm `.srt`.
  3. Render MP4 Full HD 1080p bằng FFmpeg (`libx264 -crf 18`, `yuv420p`, `aac 256k`, `+faststart`).
- **Bảo vệ kho Git:** Không đẩy các file media nặng (`*.mp4`, `*.mp3`, `*.wav`, `*.zip`, `temp/`) lên GitHub.
