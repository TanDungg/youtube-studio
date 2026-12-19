# SangTacNhac — Bộ Công Cụ Sáng Tác & Dựng MV Lyric (Suno AI + Chrome Extensions + FFmpeg)

Kho lưu trữ toàn bộ mã nguồn tiện ích Chrome, kịch bản dựng MV Lyric tự động bằng Python/FFmpeg, cùng tài nguyên lời bài hát, storyboard và phụ đề cho kênh nhạc **Nấmm**.

---

## 1. Cấu trúc thư mục

```text
SangTacNhac/
├── manifest.json                 # Chrome Extension 1: Suno Split Uploader (tải bài hát full lên Suno Studio)
├── background.js
├── uploader.html
├── uploader.js
├── wasm/                         # Module WebAssembly hỗ trợ tách/ghép audio lossless
├── suno-downloader-extension/    # Chrome Extension 2: Suno Music Downloader (tải hàng loạt MP3 + lyrics)
├── j97_lofi_video/               # Pipeline Python tự động align lyrics (Whisper) -> tạo .ass -> render 1080p MP4
├── tet_ve_nha_di_con/            # Dự án MV Lyric "Tết Về Nhà Đi Con" (storyboard, phụ đề .srt/.ass, 24 ảnh cảnh & ảnh bìa)
└── minh_ve_nha_thoi/             # Dự án bài cưới "Mình Về Nhà Thôi" (lyrics chuẩn & Suno prompts)
```

> **Lưu ý:** Các file media nặng (`*.mp4`, `*.mp3`, `*.wav`, `*.zip`, thư mục `temp/`) đã được loại trừ trong `.gitignore` để tuân thủ giới hạn dung lượng của GitHub. Khi dùng ở máy mới, bạn chỉ cần bỏ file nhạc `.mp3` / clip `.mp4` gốc vào đúng thư mục dự án tương ứng.

---

## 2. Cách tải về và dùng trên máy tính khác

### Bước 1: Clone kho mã nguồn
```bash
git clone https://github.com/TanDungg/SangTacNhac.git
cd SangTacNhac
```

---

### Bước 2: Cài đặt 2 tiện ích Chrome (Extension)

#### A. Cài **Suno Split Uploader** *(tải bài hát full lên Suno lossless)*
1. Mở Chrome và truy cập: `chrome://extensions`
2. Bật **Chế độ cho nhà phát triển (Developer mode)** ở góc trên bên phải.
3. Bấm **Tải tiện ích đã giải nén (Load unpacked)**.
4. Chọn **thư mục gốc `SangTacNhac`** (nơi chứa `manifest.json` và `uploader.html`).
5. Đăng nhập tài khoản tại `https://suno.com`, sau đó bấm biểu tượng **Suno Split Uploader** trên thanh công cụ Chrome để mở giao diện tải bài lên.

#### B. Cài **Suno Music Downloader** *(tải nhanh MP3 & lyrics từ Suno)*
1. Tại `chrome://extensions` (đã bật Developer mode), bấm **Load unpacked**.
2. Chọn thư mục con **`SangTacNhac/suno-downloader-extension`**.
3. Mở trang **Library / Create / Playlist** trên `https://suno.com`, cuộn qua danh sách bài hát rồi bấm biểu tượng extension để chọn và tải về.

---

### Bước 3: Chạy Pipeline dựng MV Lyric bằng Python & FFmpeg (`j97_lofi_video/`)

#### Yêu cầu môi trường trên máy mới
- **Python 3.10+**
- **FFmpeg (Full Build)** đã thêm vào biến môi trường `PATH` (kiểm tra bằng lệnh `ffmpeg -version`).
- Các phông chữ tiếng Việt cần thiết (`Anton`, `Roboto`, `SVN-*` nếu dùng lại file `.ass`).

#### Cài đặt thư viện Python
```bash
pip install faster-whisper pillow
```

#### Chạy dựng video (đường dẫn đã được chuyển sang tự động nhận theo thư mục hiện tại)
1. Đặt các file nhạc `.mp3` tương ứng vào thư mục `j97_lofi_video/audio/`.
2. Chạy lần lượt 3 bước:
   ```bash
   cd j97_lofi_video
   python align_lyrics.py   # Tự động khớp mốc thời gian lời bài hát theo giọng hát bằng faster-whisper
   python build_ass.py      # Tạo file phụ đề .ass có hiệu ứng karaoke, HUD & phụ đề .srt
   python render_video.py   # Render xuất video Full HD 1080p MP4 bằng FFmpeg
   ```

---

### Bước 4: Dùng lại dự án MV Lyric `"Tết Về Nhà Đi Con"` (`tet_ve_nha_di_con/`)

Thư mục `tet_ve_nha_di_con/` đã lưu sẵn:
- **Kịch bản 24 cảnh & Prompt I2V:** `lyric_video_storyboard.md`
- **Ảnh bìa chính (`16:9`):** `namm_tet_photo_v4.jpg` và `lyric_bg_hero.jpg`
- **Bộ 4 ảnh tham chiếu nhân vật/bối cảnh (`references/`) & 24 ảnh cảnh (`scenes/`)**
- **Phụ đề chuẩn timecode:** `tet_ve_nha_di_con.srt` và `tet_ve_nha_di_con.ass` (đã thiết kế sẵn hiệu ứng trượt lên + quét karaoke phông **Anton** + hạt sao lấp lánh quanh tiêu đề).

Để render lại video 1080p trên máy khác bằng FFmpeg (chỉ cần đặt file nhạc `Tết về nhà đi con.mp3` và clip loop 8s `flow_namm_loop_8s.mp4` vào `tet_ve_nha_di_con/`):
```bash
ffmpeg -y -stream_loop -1 -i flow_namm_loop_8s.mp4 -i "Tết về nhà đi con.mp3" \
  -vf "scale=1920:1080:flags=lanczos,ass=tet_ve_nha_di_con.ass,fade=t=in:st=0:d=2.0,fade=t=out:st=260.9:d=3.5" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -t 264.4 -movflags +faststart \
  Tet_Ve_Nha_Di_Con_1080p.mp4
```

---

## 3. Đồng bộ cập nhật giữa nhiều máy
Khi sửa code hoặc thêm bài hát mới:
```bash
git add .
git commit -m "Cap nhat noi dung moi"
git push
```
Ở máy khác muốn kéo bản mới nhất về:
```bash
git pull
```
