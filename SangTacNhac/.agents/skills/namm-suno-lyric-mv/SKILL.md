---
name: namm-suno-lyric-mv
description: >-
  Quy chuẩn sáng tác lời bài hát tiếng Việt tự nhiên, thiết lập Suno AI chống lỗi nhảy giọng gió
  (falsetto/lạc tone), kỹ thuật xử lý Lofi cover và dựng MV Lyric 1080p chống lỗi lặp nội dung YouTube
  cho kênh Nấmm Music (SangTacNhac). Kích hoạt khi viết lời nhạc, tạo Suno prompt hoặc làm MV Lyric.
---

# Quy Trình Sáng Tác Suno AI & Dựng MV Lyric — Kênh 4: Nấmm Music (`SangTacNhac/`)

## 1. Nghệ thuật Viết Lời Bài Hát Tiếng Việt (Chuẩn Nhạc Sĩ Thực Thụ)
- **Ngôn ngữ hát tự nhiên, không viết kiểu văn xuôi hay thơ cứng nhắc:** Học hỏi cách gieo vần mượt, giàu cảm xúc và bắt tai của Hứa Kim Tuyền, Mr. Siro, Jack (J97), Sơn Tùng M-TP.
- **Kiểm soát chặt số âm tiết & thanh điệu:** Không viết câu quá dài khiến Suno phải hát gấp/nuốt chữ, cũng không ngắt câu hụt hơi. Đảm bảo dấu tiếng Việt thuận chiều cao độ giai điệu.
- **Tư duy cấu trúc đẩy cao trào:**
  - Tránh hình ảnh sáo rỗng, đời thường vụn vặt hoặc sai ngữ cảnh (ví dụ: nhạc đám cưới tuyệt đối không dùng hình ảnh *"tà áo trắng"* học trò).
  - Ở lượt 2, có thể **bỏ `Pre-Chorus 2`** để từ `Verse 2` đẩy thẳng vào `Chorus` tạo cao trào mạnh và gọn bài.
  - Phần **`[Outro]`**: Ưu tiên để `[Instrumental Only, keep steady <X> BPM, ... resolve smoothly]` (hoặc câu kết thật gọn đúng nhịp) để tránh lỗi Suno tự kéo giãn làm trật nhịp ở 2 câu cuối.

## 2. Kỹ thuật Khóa Giọng Suno AI (Chống Lỗi Lên Giọng Gió / Lạc Tone)
- **Màu giọng chuẩn kênh Nấmm:** Giọng Nam sáng, trong trẻo, trẻ trung nhưng hát chắc tiếng ở quãng trung (`Bright Clear Crisp Male Vocal, pure clean youthful timbre, solid natural mid-range chest voice, comfortable moderate vocal pitch without straining high, direct upfront clean vocal mix with zero breathiness`), **không trầm đặc (baritone)** và **không lên giọng gió (falsetto)**.
- **`Exclude Styles` bắt buộc để chặn Suno tự bẻ giọng gió:**
  ```text
  breathy vocals, airy vocals, whispery singing, falsetto, head voice, screaming, overly high-pitched notes, deep baritone, dark raspy bass voice, R&B runs, heavy reverb, autotune
  ```
- **Chặn lỗi chữ cuối trước Điệp khúc tự vọt cao:** Ghi rõ chỉ dẫn `[solid chest voice, steady mid-range pitch]` ở `Verse` / `Pre-Chorus` để giữ giọng đầm chắc, chỉ khi bước vào `[Chorus]` mới mở năng lượng cao trào. Thiết lập gợi ý: `Vocal Gender: Male`, `Weirdness: 25%–35%`, `Style Influence: 80%`.
- **Khi làm bản Lofi Cover các bài hát có sẵn (như J97 Lofi):**
  - Xóa sạch toàn bộ ký hiệu hợp âm (`[C]`, `[Am]`, `[Dm]`...) và đoạn vocal mẫu vô nghĩa đầu bài nếu dễ làm Suno loạn giai điệu.
  - Lược bỏ hoặc chuyển đoạn Rap phức tạp nếu Suno bị đổi màu giọng sang người khác.
  - Nếu vướng bộ lọc bản quyền lời trên Suno, áp dụng kỹ thuật nối dấu `_` sau từ theo yêu cầu của người dùng.

## 3. Quy chuẩn Dựng MV Lyric 1080p (`16:9` — Tránh Lỗi Nội Dung Lặp Lại của YouTube)
1. **Hình nền & Bố cục Tiêu đề:**
   - Dùng video nền chuyển động mượt (`1920×1080`) có chiều sâu ánh sáng/chuyển động liên tục (không dùng ảnh tĩnh đứng im kèm sóng nhạc sơ sài khó thấy).
   - Tiêu đề bài hát và tên tác giả **`Nấmm`** phải dùng phông **`Anton`** nổi bật, căn bố cục cân đối hài hòa kèm hiệu ứng chuyển động/hạt sao tinh tế; **tuyệt đối không vẽ khung nền hộp thô kệch đè dưới chữ `Nấmm`**.
2. **Đồng bộ Karaoke & Xuất bản:**
   - Khớp thời gian từng câu/từ theo giọng hát thật bằng `faster-whisper` (`align_lyrics.py`).
   - Tạo phụ đề `.ass` hiệu ứng trượt mượt + quét màu karaoke phông **Anton** nằm gọn bên dưới cụm tiêu đề, xuất kèm `.srt`.
   - Render Full HD `1920×1080` bằng FFmpeg (`libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart`).
