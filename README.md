# YouTube Studio — Monorepo Sản xuất & Quản lý 5 Kênh (`D:\YouTube-Studio`)

Kho mã nguồn hợp nhất toàn bộ **5 kênh** sáng tạo nội dung (YouTube Shorts, Facebook Reels, YouTube Full MV `16:9` và TikTok `9:16`), bao gồm code engine C++ 3D Micro-Voxel, pipeline dựng video lyric bằng Python/Whisper/FFmpeg/FFT, pipeline dựng Shorts bình luận nhanh tiếng Việt (`Short-Remix-Lab/`), 2 Chrome Extensions cho Suno AI, bộ quy tắc `AGENTS.md`, 4 `SKILL.md`, hướng dẫn học/tái sử dụng skill và toàn bộ kiến thức đã đúc kết qua thực chiến.

> **Bảo mật & dung lượng:** Thư mục `secrets/`, các token OAuth/Facebook, file âm thanh/video tập lẻ (`.mp4`, `.mp3`, `.wav`, `.zip`, `.onnx`, `.exe`) và thư mục nháp `Short-Remix-Lab/*/work/` đều đã được chặn trong [.gitignore](.gitignore). Riêng thư viện hiệu ứng dùng chung `Voxel-Studio/Snack-Trouble/sfx/**/*.wav` và bộ font chuẩn được giữ lại để dựng tập mới ngay trên máy khác.

---

## 1. Cấu trúc toàn bộ dự án

```text
YouTube-Studio/
├── AGENTS.md                           # Quy chuẩn bắt buộc AI Agent tự động nạp cho cả 5 kênh
├── README.md                           # Tài liệu này (tổng quan & hướng dẫn cài đặt từ con số 0)
├── .gitignore                          # Bộ lọc bảo mật & loại file media nặng
├── .agents/
│   └── skills.json                     # Khai báo đường dẫn tới toàn bộ 4 skill của workspace
├── docs/
│   ├── SKILLS_AND_LEARNING_GUIDE.md    # Hướng dẫn cách học, kích hoạt, cập nhật & chuyển giao Skill/Rule
│   └── KNOWLEDGE_AND_QA.md             # Tổng hợp toàn bộ câu hỏi, bài học, Analytics, Suno/Lyric/TikTok/DistroKid
│
├── Voxel-Studio/                       # 3 kênh hoạt hình 3D Micro-Voxel + công cụ đăng bài đa nền tảng
│   ├── .agents/skills/                 # 3 skill: pip-an-voxel-shorts, goc-pho-ky-la-shorts, snack-trouble-voxel
│   ├── AGENTS.md                       # Quy chuẩn riêng khối 3D Voxel
│   ├── STUDIO_MANAGER.md               # Sổ theo dõi tiến độ tập, Video ID & lịch đăng cả 5 kênh
│   ├── youtube_manager.py              # CLI YouTube Data API v3 + Analytics + upload + reschedule + set-thumbnail
│   ├── facebook_manager.py             # CLI Facebook Graph API (Reels, comments, status)
│   ├── batch_schedule.py / _fb.py      # Script kiểm tra & lên lịch hàng loạt an toàn (chống trùng)
│   ├── requirements.txt                # Thư viện Python cho Voxel-Studio
│   ├── tools/                          # QA, xuất bảng 12 frame, tải model Piper, tái tạo audio
│   ├── Pip-An-Studio/                  # Kênh 1: Pip & An (@pipandan) — 42s không lời, EP001–EP015
│   ├── Goc-Pho-Ky-La/                  # Kênh 2: Góc Phố Kỳ Lạ (@gocphokylavn + FB Page) — EP001–EP020
│   ├── Snack-Trouble/                  # Kênh 3: Snack Trouble (@snacktrouble2026) — hài EN, 20 tập + SFX
│   └── secrets/                        # (KHÔNG đẩy lên Git — chép thủ công hoặc cấp OAuth mới)
│
├── SangTacNhac/                        # Kênh 4: Nấmm Music (YouTube @dunglun1998 16:9 & TikTok @namm2306 9:16)
│   ├── .agents/skills/                 # Skill: namm-suno-lyric-mv
│   ├── AGENTS.md                       # Quy chuẩn riêng Nấmm Music
│   ├── manifest.json / uploader.js     # Chrome Extension 1: Suno Split Uploader
│   ├── suno-downloader-extension/      # Chrome Extension 2: Suno Music Downloader
│   ├── wasm/                           # WebAssembly hỗ trợ xử lý audio lossless
│   ├── j97_lofi_video/                 # Pipeline MV Lofi Playlist 16:9 (Whisper + ASS + FFmpeg)
│   ├── minh_ve_nha_thoi/               # Ngày 1/30: Mình Về Nhà Thôi (Full MV 16:9 + TikTok 9:16)
│   ├── tet_ve_nha_di_con/              # Ngày 2/30: Tết Về Nhà Đi Con (Full MV 16:9 + TikTok 9:16)
│   ├── tap_cach_quen_em/               # Ngày 3/30: Chẳng Cần Nói Chia Tay (Full MV 16:9 + TikTok 9:16)
│   ├── loi_hua_tam_xa/                 # Ngày 4/30: Tạm Xa Là Bao Lâu (TikTok 9:16)
│   ├── bat_den_nhip_tim_em/            # Ngày 5/30: Chút Nắng Đầu Ngày (TikTok 9:16)
│   ├── che_do_may_bay/                 # Ngày 6/30: Anh Nợ Em Một Lời Xin Lỗi (TikTok 9:16 — LED Mẫu 3)
│   ├── giam_anh_trong_mua_mua/         # Ngày 7/30: Giam Anh Trong Mùa Mưa (Lời Việt《跳楼机》— TikTok 9:16)
│   └── Thanh_Pham_Hoan_Thien/          # Gom metadata & ảnh bìa đã hoàn thiện
│
└── Short-Remix-Lab/                    # Kênh 5: Bình Luận Nhanh (@binhluannhanh60s — Shorts 9:16 30fps)
    ├── channel_branding/               # Avatar 1024x1024 & Banner 2560x1440 kênh Bình Luận Nhanh
    ├── yt_rb3N-HIODGM/                 # Short 1: IShowSpeed Chốt Tour Châu Á — Có Việt Nam
    ├── speed_billionaire/              # Short 2: IShowSpeed Ngồi Cạnh Tỷ Phú Hà Du Quân
    ├── yt_FLp7zBsNtaY/                 # Short 3: Đấu Trường Bóng Đỏ 2,5 Tỷ MrBeast x AMP
    ├── yt_iitET2IZ0rE/                 # Short 4: Wipeout $100K IShowSpeed x KSI x MrBeast
    ├── yt_yhB3BgJyGl8/                 # Short 5: Sinh Tồn 7 Ngày Giữa Đại Dương
    └── yt_ndAQfTzlVjc/                 # Short 6: Sinh Tồn 7 Ngày Dưới Hang Sâu 5KM
```

---

## 2. Tài liệu nên đọc đầu tiên

| Tài liệu | Nội dung chính |
| :--- | :--- |
| [AGENTS.md](AGENTS.md) | Quy chuẩn cứng bắt buộc cho cả 4 kênh (cờ biên dịch, 2K `-15 LUFS`, QA, bảo mật, giọng đọc, không ghi số tập). |
| [Voxel-Studio/STUDIO_MANAGER.md](Voxel-Studio/STUDIO_MANAGER.md) | Tiến độ tập mới nhất, Video ID, lịch hẹn YouTube / Facebook / TikTok. |
| [docs/SKILLS_AND_LEARNING_GUIDE.md](docs/SKILLS_AND_LEARNING_GUIDE.md) | **Cách học các skill**, cách dùng `/learn` lưu bài học mới, mẫu prompt kích hoạt từng kênh. |
| [docs/KNOWLEDGE_AND_QA.md](docs/KNOWLEDGE_AND_QA.md) | **Toàn bộ kiến thức & thông tin đã hỏi**: sửa lời theo hợp âm, khóa giọng gió/nhảy tone Suno, phân tích Hứa Kim Tuyền & nhạc suy Gen Z, chuẩn TikTok `9:16` (FFT 56 cột, Anton cuộn 3 tầng, tách font), quy trình đăng TikTok `@namm2306`. |
| [Voxel-Studio/README.md](Voxel-Studio/README.md) | Hướng dẫn chi tiết tái tạo & render 3 kênh 3D Voxel trên máy mới. |
| [SangTacNhac/README.md](SangTacNhac/README.md) | Hướng dẫn chi tiết 2 Chrome Extensions Suno & pipeline MV `16:9`. |

---

## 3. Hướng dẫn cài đặt trên máy mới (từ con số 0)

### Bước 1: Clone kho mã nguồn
```powershell
git clone https://github.com/TanDungg/youtube-studio.git
cd youtube-studio
```

### Bước 2: Cài công cụ hệ thống (Windows PowerShell)
```powershell
winget install -e --id Python.Python.3.11
winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT
winget install -e --id Gyan.FFmpeg
winget install -e --id OpenJS.NodeJS.LTS
```
Đóng mở lại PowerShell rồi kiểm tra:
```powershell
python --version
g++ --version
ffmpeg -version
node --version
```
> **Lưu ý biên dịch C++ trên Windows MinGW:** Luôn dùng `g++ -std=gnu++17 -w -O3 -ffast-math -fopenmp`. **Tuyệt đối KHÔNG dùng `-march=native`** (gây lỗi AVX assembler trên MinGW Windows).

### Bước 3: Cài thư viện Python
```powershell
# Khối 3 kênh 3D Voxel
pip install -r Voxel-Studio/requirements.txt

# Khối kênh nhạc Nấmm & Kênh 5 Bình Luận Nhanh (Whisper + FFT + Piper + yt-dlp)
pip install faster-whisper pillow numpy scipy piper-tts yt-dlp
```

### Bước 4: Tải model giọng đọc tiếng Việt offline (Piper) & khôi phục `secrets/`
```powershell
cd Voxel-Studio
python tools/download_voice.py   # Tải minhquang.onnx (~60.6 MB) cho Góc Phố Kỳ Lạ & Bình Luận Nhanh
```
Copy thư mục `secrets/` từ máy cũ (qua USB / Drive riêng tư, không gửi công khai) vào `Voxel-Studio/secrets/`, hoặc chạy cấp quyền mới:
```powershell
python youtube_manager.py auth --channel pip_an
python youtube_manager.py auth --channel goc_pho
python youtube_manager.py auth --channel snack_trouble
python youtube_manager.py auth --channel namm
python youtube_manager.py auth --channel remix
```

### Bước 5: Nạp lại 2 Chrome Extensions cho Suno AI
Mở `chrome://extensions` → bật **Developer mode** → **Load unpacked**:
1. **Suno Split Uploader:** `<thư-mục-repo>/SangTacNhac`
2. **Suno Music Downloader:** `<thư-mục-repo>/SangTacNhac/suno-downloader-extension`

---

## 4. Lệnh sử dụng nhanh hàng ngày

### Quản lý & đăng bài đa kênh (`Voxel-Studio/`)
```powershell
cd Voxel-Studio
python youtube_manager.py status --channel all
python facebook_manager.py status
python youtube_manager.py analytics --channel pip_an --days 28
python youtube_manager.py upload-snack --slug <slug> --publish-at <ISO_UTC>
```

### Dựng video 3D Voxel 2K (`1440×2560`, `24fps`, `-15 LUFS`)
```powershell
# Pip & An (kiểm tra 12 frame -> render -> QA)
python tools/make_pipan_keyframes.py EP015
python Pip-An-Studio/EP015/build_ep015.py --width 1440 --threads 12
python tools/qa_pipan.py EP015

# Góc Phố Kỳ Lạ (kiểm tra 12 frame -> render -> QA)
python tools/make_keyframes.py EP020
python Goc-Pho-Ky-La/EP020/build_ep020.py --width 1440 --threads 12
python tools/qa_gocpho.py EP020

# Snack Trouble (tự build audio + voice_envelope.h + render + contact sheet)
python Snack-Trouble/studio.py <slug> --width 1440 --threads 12 --full --out <Ten-Tap>-Final.mp4 --contact-sheet episodes/<slug>/output/preview-sheet.jpg
```

### Dựng video lyric TikTok `9:16` (`1080×1920`, `30fps`, FFT 56 cột + Anton cuộn 3 tầng)
Đặt file `.mp3` gốc của bài vào đúng thư mục dự án (`SangTacNhac/minh_ve_nha_thoi/Minh_Ve_Nha_Thoi_Namm.mp3` hoặc `SangTacNhac/tet_ve_nha_di_con/Tết về nhà đi con.mp3`), sau đó chạy:
```powershell
# Cắt lại audio đoạn vàng (nếu chưa có) rồi chạy script dựng video + thumbnail + QA
cd SangTacNhac/minh_ve_nha_thoi
python build_tiktok_chorus.py
python make_tiktok_thumb.py

cd ../tet_ve_nha_di_con
python build_tiktok_tet.py
```
*(Thư mục `_fonts/` đã đóng gói sẵn 3 font `SVN-Dancing Script`, `VNF Quicksand Bold`, `Anton-Regular.ttf` để render tiếng Việt chuẩn dấu ngay trên máy mới.)*

### Lưu ý khi tải repo & đồng bộ sau này
- Kho Git gốc cục bộ ban đầu chứa 2 repo con cũ (`Voxel-Studio/.git` trỏ `SourceLamVideoMinecraft.git` và `SangTacNhac/.git` trỏ `SangTacNhac.git`). Khi muốn làm việc trực tiếp trên 1 monorepo duy nhất trên máy mới, chỉ cần `git clone https://github.com/TanDungg/youtube-studio.git` là có đủ toàn bộ source code, tài liệu, font và SFX.
