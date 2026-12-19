---
description: Quy chuẩn sản xuất, kiểm định QA và vận hành tự động cho 4 kênh tại D:\YouTube-Studio (Pip & An, Góc Phố Kỳ Lạ, Snack Trouble, Nấmm Music).
---

# Quy chuẩn Hệ thống 4 Kênh — `D:\YouTube-Studio`

Khi làm việc trong Workspace này, AI Agent **bắt buộc tuân thủ** các quy tắc đã được đúc kết dưới đây mà không cần người dùng nhắc lại. Trước khi sản xuất tập mới hoặc lên lịch đăng bài, luôn đọc [Voxel-Studio/STUDIO_MANAGER.md](Voxel-Studio/STUDIO_MANAGER.md) để nắm tiến độ tập mới nhất.

## 1. Cấu trúc 4 Kênh trong Workspace
1. **`Voxel-Studio/Pip-An-Studio/`** — Kênh 1: **Pip & An** (`@pipandan`, Channel ID `UCp04yDxXTP59fls8IYVz2Yw`).
2. **`Voxel-Studio/Goc-Pho-Ky-La/`** — Kênh 2: **Góc Phố Kỳ Lạ** (`@gocphokylavn`, Channel ID `UCn0by-tGbyaDPT0NEDVyBxQ` + Fanpage Facebook **Góc Phố Kỳ Lạ**).
3. **`Voxel-Studio/Snack-Trouble/`** — Kênh 3: **Snack Trouble** (`@snacktrouble2026`, Channel ID `UC5DmU4BGLiZGHnCe9GTeGKQ`).
4. **`SangTacNhac/`** — Kênh 4: **Nấmm Music** (Suno AI Chrome Extensions + Python/Whisper/FFmpeg MV Lyric `16:9` 1080p).

---

## 2. Quy chuẩn Kỹ thuật Chung cho 3 Kênh 3D Voxel (`Voxel-Studio/`)
- **Biên dịch C++ trên Windows MinGW:** Luôn dùng cờ `g++ -std=gnu++17 -w -O3 -ffast-math -fopenmp`. **Tuyệt đối KHÔNG dùng `-march=native`** (gây lỗi AVX assembler trên MinGW Windows).
- **Tiết kiệm ổ cứng — Chỉ xuất 1 bản Master duy nhất:** Chuẩn dọc **2K `1440×2560` (9:16), `24fps`**, H.264 (`bt709`, `yuv420p`), âm thanh AAC `48000 Hz` Stereo, chuẩn hóa âm lượng **`-15 LUFS`**; không render dư các bản hoàn chỉnh `720p`/`1080p`.
- **Quy trình QA bắt buộc:**
  1. Xuất bảng xem trước khung hình (`make_keyframes.py`, `make_pipan_keyframes.py` hoặc `--contact-sheet`) trước khi render 2K để kiểm tra ánh sáng, điểm tiếp xúc mặt đất, không bị đạo cụ che nhân vật và **đồng bộ 100% tạo hình giữa mọi nhân vật (kể cả nhân vật phụ) với ảnh bìa**.
  2. Kiểm tra `ffprobe` đúng số frame và full-decode `ffmpeg -v error -xerror -i <file.mp4> -f null -` không có lỗi.
- **Quy tắc Metadata & Ảnh bìa Shorts:** **Không đánh số tập** (`EP01`, `Episode 5`...) trên tiêu đề YouTube, trong video hay trên chữ ảnh bìa để mỗi Short được thuật toán đề xuất độc lập. Sau khi tải video lên YouTube, luôn xác nhận API `thumbnails.set` đã gắn thành công ảnh bìa tùy chỉnh (không để YouTube lấy khung hình thô từ video).
- **Quản lý đăng bài & Bảo mật:**
  - Dùng `Voxel-Studio/youtube_manager.py` (`--channel pip_an | goc_pho | snack_trouble | namm`) và `Voxel-Studio/facebook_manager.py`.
  - **Không tự ý đăng công khai/hẹn lịch khi chưa có yêu cầu:** Khi sản xuất trước một lô tập, chỉ xuất sẵn thành phẩm + metadata; chỉ tải lên hoặc hẹn lịch (chu kỳ mặc định **2 ngày đăng – nghỉ 1 ngày**) khi người dùng yêu cầu. Sau mỗi lần sản xuất hoặc hẹn lịch phải cập nhật ngay vào `Voxel-Studio/STUDIO_MANAGER.md`.
  - Tuyệt đối không đẩy thư mục `secrets/`, token OAuth, `.mp4`, `.wav` tập lẻ hoặc `.exe` lên Git (ngoại trừ thư viện dùng chung `Snack-Trouble/sfx/**/*.wav`).

---

## 3. Quy chuẩn Riêng Từng Kênh

### Kênh 1 — Pip & An (`@pipandan`)
- **Thời lượng & Âm thanh:** Đúng `42.0s` (`1008` frames @ 24fps), **không lời thoại**, kể chuyện chữa lành bằng hành động & biểu cảm; luôn xuất tách kênh `bgm.wav`, `sfx.wav` và `mix.wav`.
- **Hình ảnh & Ảnh bìa:** Đồng bộ 100% tạo hình Micro-Voxel cho mọi nhân vật/thú nhỏ; ảnh bìa `1080×1920` Micro-Voxel **không chèn chữ**. Giữ nguyên các file gốc `boot.cpp`, `opening.cpp`, `rain.cpp`.
- **Khung giờ đăng:** `18:00 UTC` (`01:00 VN` sáng hôm sau).

### Kênh 2 — Góc Phố Kỳ Lạ (`@gocphokylavn` & Fanpage FB)
- **Kịch bản & Giọng đọc:** Mở đầu bằng câu Hook đặc trưng (*"Ở góc phố này..." / "Ở thị trấn này..." / "Ở thế giới này..."*), dẫn dắt 10 nhịp theo `timeline.json` (~60–70s) với cú **Plot Twist chữa lành** ở cuối. Dùng giọng Nam offline **Piper (`Goc-Pho-Ky-La/voices/minhquang.onnx`)**.
- **Nhận diện & Phụ đề:** Nhân vật dẫn chuyện mặc hoodie xanh ngọc đậm, quàng khăn vàng, cầm đèn lồng đồng phát sáng. Đốt phụ đề tiếng Việt phông **Anton**. Ảnh bìa `1080×1920` phong cách 3D Pixar có chữ tiêu đề tiếng Việt chuẩn dấu.
- **Khung giờ đăng:** `19:30 VN` (`12:30 UTC`) đồng bộ YouTube Shorts & Facebook Reels.

### Kênh 3 — Snack Trouble (`@snacktrouble2026`)
- **Thời lượng & Thoại:** Đúng `32.0s` (`768` frames @ 24fps), hài tình huống ẩm thực nhịp nhanh bằng tiếng Anh.
- **Giọng nhân vật (`edge-tts` trong `Snack-Trouble/tools/ep_audio_lib.py`):** Chỉ dùng 4 giọng cố định:
  - `jax`: `en-US-GuyNeural`
  - `bruno`: `en-US-AndrewNeural`
  - `maya`: `en-US-EmmaNeural`
  - `marco`: `en-US-RogerNeural`
  - **Tuyệt đối cấm dùng các giọng `Multilingual`** và không để các câu thoại chồng lấn thời gian (`Overlap`). Luôn sinh `voice_envelope.h` để đồng bộ khẩu hình nhân vật trong `scene.cpp`.
- **Ảnh bìa & Đăng bài:** Tạo ảnh bìa `1080×1920` bằng `Snack-Trouble/tools/make_thumb.py` (2 dòng chữ in hoa ngắn gọn phông Impact 3D trắng/vàng nghiêng nhẹ, không ghi số tập); lưu `publish.json` dùng đường dẫn tương đối; đăng qua `python youtube_manager.py upload-snack --slug <slug> --publish-at <ISO_UTC>` (khung giờ chuẩn `23:00 UTC` / `06:00 VN`).

### Kênh 4 — Nấmm Music (`SangTacNhac/`)
- **Sáng tác & Công cụ Suno:** Lời bài hát tiếng Việt giàu hình ảnh kèm thẻ cấu trúc (`[Verse]`, `[Chorus]`, `[Bridge]`, `[Outro]`) và Suno Style Prompt rõ nhạc cụ/tempo. Hai tiện ích Chrome nằm tại `SangTacNhac/` (Split Uploader) và `SangTacNhac/suno-downloader-extension/`.
- **Dựng MV Lyric (`16:9`, `1920×1080`):** Dùng `faster-whisper` khớp mốc thời gian giọng hát → sinh phụ đề `.ass` hiệu ứng karaoke mượt phông **Anton** + `.srt` → render MP4 Full HD bằng FFmpeg (`libx264 -crf 18`, `aac 256k`).
