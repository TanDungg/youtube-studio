# Hướng Dẫn Học, Kích Hoạt & Quản Lý Các Skill / Rule (`AGENTS.md`)

Tài liệu này giúp bạn (hoặc AI Agent trên bất kỳ máy tính nào khác) **hiểu nhanh, nạp đúng, sử dụng đúng và cập nhật bền vững** toàn bộ hệ thống Rule & Skill của workspace `YouTube-Studio`.

---

## 1. Cấu trúc hệ thống Rule & Skill trong kho này

Antigravity tự động phát hiện rule và skill thông qua 2 cơ chế chuẩn:

1. **Rules tự động nạp (`AGENTS.md`):**
   - [AGENTS.md](../AGENTS.md) *(root — áp dụng cho cả 4 kênh)*
   - [Voxel-Studio/AGENTS.md](../Voxel-Studio/AGENTS.md) *(quy chuẩn riêng khối 3 kênh 3D Voxel)*
   - [SangTacNhac/AGENTS.md](../SangTacNhac/AGENTS.md) *(quy chuẩn riêng kênh Nấmm Music)*
2. **Skills chuyên sâu theo kênh (`.agents/skills.json`):**
   Root [.agents/skills.json](../.agents/skills.json) khai báo 2 thư mục gốc:
   ```json
   {
     "entries": [
       { "path": "Voxel-Studio/.agents/skills" },
       { "path": "SangTacNhac/.agents/skills" }
     ]
   }
   ```
   Nhờ vậy, chỉ cần mở thư mục gốc `YouTube-Studio/` trong Antigravity là cả **4 skill** tự động sẵn sàng (không cần copy trùng lặp).

---

## 2. Danh mục 4 Skill hiện có & khi nào kích hoạt

| Skill (`name`) | Đường dẫn | Kích hoạt khi | Nội dung cốt lõi cần nắm |
| :--- | :--- | :--- | :--- |
| **`pip-an-voxel-shorts`** | `Voxel-Studio/.agents/skills/pip-an-voxel-shorts/SKILL.md` | Làm việc với kênh **Pip & An** (`@pipandan`) hoặc `Pip-An-Studio/`. | `42.0s` (`1008f`), không lời thoại, kể chuyện chữa lành, giữ `boot.cpp`/`opening.cpp`/`rain.cpp`, tách kênh `bgm/sfx/mix.wav`, ảnh bìa Micro-Voxel **không chữ**, đăng `18:00 UTC`. |
| **`goc-pho-ky-la-shorts`** | `Voxel-Studio/.agents/skills/goc-pho-ky-la-shorts/SKILL.md` | Làm việc với kênh **Góc Phố Kỳ Lạ** (`@gocphokylavn` + FB Page). | Hook *"Ở góc phố/thị trấn/thế giới này..."*, 10 nhịp `timeline.json` (~60–70s) + Plot Twist chữa lành, giọng Nam Piper `minhquang.onnx`, phụ đề `Anton`, ảnh bìa 3D Pixar chữ vòm chuẩn dấu, đăng `19:30 VN` (`12:30 UTC`). |
| **`snack-trouble-voxel`** | `Voxel-Studio/.agents/skills/snack-trouble-voxel/SKILL.md` | Làm việc với kênh **Snack Trouble** (`@snacktrouble2026`). | `32.0s` (`768f`), hài ẩm thực tiếng Anh, khóa cứng 4 giọng `edge-tts` (`Guy`, `Andrew`, `Emma`, `Roger` — cấm `Multilingual`), `voice_envelope.h`, ảnh bìa Impact 3D, đăng `23:00 UTC`. |
| **`namm-suno-lyric-mv`** | `SangTacNhac/.agents/skills/namm-suno-lyric-mv/SKILL.md` | Sáng tác lời tiếng Việt, tạo Suno Prompt, làm Lofi Cover hoặc dựng MV Lyric cho **Nấmm Music**. | Lời hát tự nhiên kiểm soát âm tiết/thanh điệu, khóa giọng Nam quãng trung chắc tiếng (chống falsetto/nhảy tone), dựng MV `16:9` & TikTok `9:16` bằng Whisper + ASS + FFmpeg. *(Xem thêm bản cập nhật thực chiến mới nhất trong [KNOWLEDGE_AND_QA.md](KNOWLEDGE_AND_QA.md).)* |

---

## 3. Cách "học" và kích hoạt Skill hiệu quả trong phiên làm việc mới

Khi mở phiên chat mới với AI Agent (Antigravity hoặc bất kỳ coding agent nào khác):

1. **Cách nhanh nhất — Gọi trực tiếp tên skill + file tiến độ:**
   > *"Bạn đọc `AGENTS.md`, `Voxel-Studio/STUDIO_MANAGER.md` và học skill `namm-suno-lyric-mv` (kèm `docs/KNOWLEDGE_AND_QA.md`) rồi tiếp tục làm bài Ngày 3 cho Nấmm Music nhé."*
2. **Với 3 kênh 3D Voxel:**
   - *"Đọc `pip-an-voxel-shorts/SKILL.md` và `STUDIO_MANAGER.md` để làm tiếp EP016 cho Pip & An."*
   - *"Đọc `goc-pho-ky-la-shorts/SKILL.md` và `STUDIO_MANAGER.md` để lên kịch bản EP021 cho Góc Phố Kỳ Lạ."*
   - *"Đọc `snack-trouble-voxel/SKILL.md` và `STUDIO_MANAGER.md` để sản xuất tập mới cho Snack Trouble."*
3. **Nguyên tắc vàng khi dùng Skill:**
   - Skill là **quy trình & checklist** (làm sao cho đúng).
   - `AGENTS.md` là **rào chắn cứng** (luôn phải tuân thủ: không `-march=native`, 1 bản master 2K `-15 LUFS`, không đẩy `secrets/`, không đánh số tập trên title/thumbnail, không tự ý đăng công khai khi chưa có yêu cầu).
   - `docs/KNOWLEDGE_AND_QA.md` là **sổ tay kinh nghiệm thực chiến** (những lỗi đã từng vấp phải & cách khắc phục đã kiểm chứng).

---

## 4. Cách cập nhật Skill bền vững bằng `/learn`

Mỗi khi bạn phát hiện lỗi mới, sửa phong cách video, chốt giọng đọc/font chữ mới hoặc tinh chỉnh prompt Suno tốt hơn:

1. Gõ lệnh **`/learn`** trong chat Antigravity (và nêu rõ bài học muốn giữ lại nếu bắt đầu cuộc trò chuyện mới).
2. AI Agent sẽ phân loại:
   - **Rule (`AGENTS.md`):** Quy tắc ngắn, cứng, áp dụng rộng rãi.
   - **Skill (`SKILL.md`):** Quy trình nhiều bước, lệnh CLI, bảng tham số chi tiết.
3. Agent **luôn tạo bản đề xuất (`learning_proposal.md`) trước** để bạn duyệt diff — chỉ sửa file thật sau khi bạn đồng ý.
4. Sau khi cập nhật, chạy:
   ```powershell
   git add -A
   git commit -m "Update skill/docs: <mô tả ngắn>"
   git push
   ```
   để đồng bộ sang mọi máy tính khác.

---

## 5. Cách dùng Skill ở công cụ AI khác (Claude Code, Cursor, Gemini CLI...)

Mỗi file `SKILL.md` là Markdown thuần túy (YAML frontmatter `name`/`description` + nội dung hướng dẫn rõ ràng). Nếu dùng ở công cụ không tự đọc `.agents/skills.json`, bạn chỉ cần trỏ công cụ đó đọc trực tiếp 3 file:
1. `AGENTS.md`
2. `Voxel-Studio/.agents/skills/<tên-skill>/SKILL.md` (hoặc `SangTacNhac/.agents/skills/namm-suno-lyric-mv/SKILL.md`)
3. `docs/KNOWLEDGE_AND_QA.md`
