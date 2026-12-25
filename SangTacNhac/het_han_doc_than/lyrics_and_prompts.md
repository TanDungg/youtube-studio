# Lỡ Thương Em Mất Rồi — Sáng tác: Nấmm (Bản tối ưu Melody & Hòa âm Canon Pop Tone G, 96 BPM)

> **Chẩn đoán & khắc phục lỗi "ngang":**
> 1. **Lyric:** Bỏ kiểu ngắt câu đều `6 + ... + 3` trên mọi dòng (gây hiệu ứng đọc đều/ngang); đổi sang cấu trúc **bậc thang tạo đường cong giai điệu (`5 - 6 - 6 - 8` ở Chorus, `5 - 6 - 6 - 7` ở Verse)** để giọng tự đẩy lên cao trào tự nhiên ở câu chốt.
> 2. **Hòa âm:** Không lặp cứng 1 vòng Canon từ đầu đến cuối; tách rõ **3 vòng hợp âm** cho Verse (Canon bass đi xuống), Pre-Chorus (leo thang nâng cao độ), Chorus (Canon mở kết về `G` sáng bừng) và Bridge (chuyển `Em7` sâu lắng).
> 3. **Prompt Suno v6.1:** Chặn thẳng `monotone, flat melody, talk-singing` trong Exclude và bỏ lệnh cấm quá gắt (`high notes, vocal runs`) vốn làm Suno bóp dẹt quãng giai điệu.

---

## 1. Bảng Hòa Âm Từng Đoạn *(Tone G — Capo 4 nếu muốn về Tone B bản gốc)*
- **Verse (`G` Canon bass đi xuống mượt):** `G – D/F# – Em7 – Bm7 – Cmaj7 – G/B – Am7 – D7`
- **Pre-Chorus (Leo hợp âm tạo lực bật vào Điệp khúc):** `Cmaj7 – D7 – Bm7 – Em7 – Am7 – Bm7 – Cmaj7 – D9`
- **Chorus (Canon Pop kết sáng, dễ bắt tai):** `G – D/F# – Em7 – Bm7 – Cmaj7 – D7 – G – D/F#` → `Em7 – Bm7 – Cmaj7 – D7 – G`
- **Bridge (Chuyển màu trầm ấm chân thành):** `Em7 – Bm7 – Cmaj7 – Gmaj7 – Am7 – Bm7 – Cmaj7 – D9`

---

## 2. Cài đặt Suno v6.1
- **Model:** `v6.1`
- **Vocal Gender:** `Male`
- **Weirdness:** `35%` *(tăng nhẹ từ 30% → 35% để melody bung sáng tạo, không bị an toàn/đều đều)*
- **Style Influence:** `75%–80%`

---

## 3. Style of Music *(Dán vào ô Style)*
```text
Modern Vietnamese romantic acoustic pop, bright catchy pop melody, key of G major, 96 BPM, 4/4, melodic Canon chord progression (G - D/F# - Em7 - Bm7 - Cmaj7 - G/B - Am7 - D7) with uplifting Pre-Chorus lift (Cmaj7 - D7 - Bm7 - Em7 - Am7 - D9) and warm tender Bridge (Em7 - Bm7 - Cmaj7 - G - Am7 - D9), solo young male singer, bright clear youthful vocal, expressive melodic phrasing with joyful dynamic lift in the chorus, solid natural mid-range chest voice, clean upfront dry pop vocal mix, precise Vietnamese pronunciation, infectious sing-along chorus hook, crisp strummed acoustic guitar, playful clean electric guitar melodies, warm bouncy pop bass, soft bright piano chords and lively light pop drums, sweet cheerful contemporary V-pop production
```

---

## 4. Exclude Styles *(Dán riêng vào ô Exclude Styles — không dấu `-`)*
```text
monotone, flat melody, boring melody, spoken word, talk-singing, rap, fast singing, rapid singing, rushed phrasing, stiff robotic rhythm, nursery rhyme, falsetto, head voice, breathy vocals, airy vocals, airy endings, whispering, screaming, shouting, straining high, octave jumps, belting, deep baritone, dark raspy bass voice, excessive vocal runs, key change, modulation, heavy reverb, female vocals, duet, backing vocals, choir, bolero, EDM, autotune
```

---

## 5. Lyrics hoàn chỉnh *(Cấu trúc bậc thang `5-6-6-8` tạo đường cong melody bắt tai)*

```text
[Intro - Bright Catchy Acoustic Guitar Melody & Soft Piano, G Major Canon]

[Verse 1 - Light Bouncy Melodic Phrasing, Bright Clear Chest Voice]

Chẳng biết từ lúc nào
Mà lòng anh cứ xôn xao
Từng khen độc thân thật vui
Gặp em một giây, đổ mất rồi

Muốn giữ riêng em từ đây
Đón đưa qua sáng nắng chiều mây
Lỡ ai lướt qua nhìn em
Là anh ghen ngay, chẳng nói thêm

[Pre-Chorus - Rising Melodic Climb, Smooth Expressive Vocal]

Em cứ cười rồi vờ như không
Làm tim anh xao xuyến trong lòng
Đừng chạy trốn nữa em ơi
Lại đây anh nói một câu này thôi

[Chorus - Bright Catchy Soaring Pop Hook, Joyful Chest Voice, Same Key]

Lỡ thương em mất rồi
Biết làm sao đây em ơi
Mỗi khi em cười thật tươi
Là tim anh thấy cả trời rạng ngời

Chẳng lo giông bão đâu
Nắm tay nhau đi thật lâu
Chuyện hai nhà đừng lo nha
Mẹ anh mong sớm đón em về nhà

[Instrumental - Playful Clean Electric Guitar Hook & Acoustic Groove]

[Verse 2 - Warm Playful Melody, Bright Clear Chest Voice]

Em hỏi sao hay cười
Vì bên em thấy yêu đời
Mấy quán quen em thích đi
Anh thuộc hết lối, nhớ không sót gì

Cuối tuần vòng quanh phố đêm
Chở theo cơn gió dịu êm
Chỉ mong đèn đỏ thật lâu
Chạy chậm một chút, chẳng vội đi đâu

[Pre-Chorus - Rising Melodic Climb, Smooth Expressive Vocal]

Em cứ cười rồi vờ như không
Làm tim anh xao xuyến trong lòng
Đừng chạy trốn nữa em ơi
Lại đây anh nói một câu này thôi

[Chorus - Bright Catchy Soaring Pop Hook, Joyful Chest Voice, Same Key]

Lỡ thương em mất rồi
Biết làm sao đây em ơi
Mỗi khi em cười thật tươi
Là tim anh thấy cả trời rạng ngời

Chẳng lo giông bão đâu
Nắm tay nhau đi thật lâu
Chuyện hai nhà đừng lo nha
Mẹ anh mong sớm đón em về nhà

[Bridge - Tender Acoustic & Piano Shift, Sincere Warm Vocal]

Trước khi gặp em giữa đời
Từng đêm trôi qua lặng lẽ thôi
Cứ nghĩ mình quen một mình
Nào ngờ em đến hóa thành bình minh

Gác hết mấy câu đùa vui
Để anh nói khẽ một lời
Dù mai này bao đổi thay
Nguyện đi cùng em đến hết tháng ngày

[Final Chorus - Full Bright Joyful Arrangement, Same Key]

Lỡ thương em mất rồi
Biết làm sao đây em ơi
Mỗi khi em cười thật tươi
Là tim anh thấy cả trời rạng ngời

Chẳng lo giông bão đâu
Nắm tay nhau đi thật lâu
Chuyện hai nhà đừng lo nha
Mẹ anh mong sớm đón em về nhà

[Outro - Sweet Acoustic Guitar & Soft Piano Resolve]

Thế nhé, đừng trốn nữa nha
Cuối tuần anh ghé thăm nhà
Lỡ thương em mất rồi
Cả đời này chỉ thương mình em thôi

[Instrumental Outro - Warm Acoustic Guitar & Piano Resolve in Gmaj7]
[End]
```
