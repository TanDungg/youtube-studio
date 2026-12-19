# Kịch Bản Phân Cảnh & Bộ Prompt Sản Xuất MV Lyric: "Tết Về Nhà Đi Con"

> [!IMPORTANT]
> **Thời lượng chuẩn:** `04:24` (khớp 100% với bản master audio vừa duyệt)  
> **Tổng số cảnh:** `24 cảnh` (trung bình `8–12 giây/cảnh` — tối ưu cho các công cụ Image-to-Video như Kling, Veo, Runway, Seedance, Hailuo sinh clip 5s–10s mượt mà, không bị đổi cảnh quá gắt).  
> **Tỷ lệ khung hình mặc định:** `16:9` (YouTube / MV ngang — có thể đổi sang `9:16` cho TikTok/Reels nếu cần).

---

## Phần 1: Hồ Sơ Đồng Bộ Xuyên Suốt (Consistency Bible)

Để AI không bị "đổi mặt nhân vật" hay "nhảy bối cảnh" giữa các cảnh, **luôn tạo trước 3 ảnh chân dung nhân vật (Character Reference)** và giữ nguyên cụm mô tả cố định dưới đây trong mọi prompt.

### 1. Phong Cách Hình Ảnh Chung (Style Anchor)
> `Cinematic Vietnamese drama film still, shot on 35mm lens, Kodak Vision3 warm nostalgic color grading, natural realistic skin texture, shallow depth of field, soft film grain, photorealistic, 8k, --ar 16:9`

* **Quy tắc chuyển màu kể chuyện (Color Arc):**
  * **Nửa đầu (Thành phố — Cô đơn, áp lực):** Tông lạnh nhẹ (xanh xám đêm, ánh đèn văn phòng trắng nhạt, ánh sáng màn hình máy tính).
  * **Ở quê & Cuối bài (Gia đình — Chữa lành, sum vầy):** Tông vàng ấm (nắng chiều mật ong, đèn hiên vàng `2700K`, gạch đỏ sân quê, sắc đỏ câu đối/lịch Tết, hoa mai/đào).

### 2. Hồ Sơ 3 Nhân Vật Cố Định (Character Lock)

| Nhân vật | Mã gọi | Mô tả đồng bộ (Tiếng Anh dùng cố định trong mọi prompt) |
| :--- | :--- | :--- |
| **Con trai (Minh, 24 tuổi)** | `[SON]` | `a 24-year-old slender Vietnamese young man with tired gentle eyes, neat natural black hair, wearing a slightly rumpled light-grey button-up office shirt with rolled sleeves (later adding a warm beige canvas jacket and carrying a worn dark-navy backpack)` |
| **Mẹ (56 tuổi)** | `[MOTHER]` | `a 56-year-old gentle Vietnamese mother with kind warm eyes, subtle wrinkles, black hair tied in a low bun with visible silver strands at her temples, wearing a soft muted burgundy-brown knit cardigan over a cream blouse` |
| **Ba (58 tuổi)** | `[FATHER]` | `a 58-year-old warm Vietnamese father with short salt-and-pepper greying hair, lightly sun-tanned weathered face, gentle caring expression, wearing a faded muted olive-green collared long-sleeve shirt with sleeves rolled to forearms` |

### 3. Hồ Sơ 4 Bối Cảnh Cố Định (Setting Lock)

1. **`[OFFICE]` Văn phòng tăng ca:** Bàn làm việc đơn lẻ còn sáng đèn giữa văn phòng tối vắng người, cửa kính lớn nhìn ra thành phố đêm mưa lất phất.
2. **`[ROOM]` Phòng trọ thành phố:** Căn phòng nhỏ tường trắng ngà, ánh đèn bàn vàng dịu, giường đơn, bàn gỗ nhỏ có **khung ảnh gia đình 3 người**, ban công hẹp nhìn ra ánh đèn đô thị xa xăm.
3. **`[HOME]` Ngôi nhà quê của Ba Mẹ:** Nhà Việt Nam truyền thống mái ngói ấm cúng, **sân gạch đỏ**, chậu hoa mai vàng (hoặc hoa đào) trước hiên, **cánh cổng sắt/gỗ cũ**, **ánh đèn hiên vàng ấm**, bên trong có bộ bàn ăn gỗ, mâm cơm gia đình và **tờ lịch bloc đỏ treo tường**.
4. **`[JOURNEY]` Hành trình về quê:** Phố thị đèn hoa Tết buổi tối → Bến xe/ga tàu sáng sớm nắng vàng → Ghế cửa sổ xe khách/tàu hỏa chạy qua cánh đồng quê chiều tà.

### 4. Bộ 4 Prompt Tạo Ảnh Gốc Tham Chiếu (Reference Pack — Tạo Trước Khi Chạy 24 Cảnh)

* **`ref_son.png` (Con trai — Minh, 24 tuổi):**
  ```text
  Photorealistic 16:9 cinematic character reference portrait of a 24-year-old slender Vietnamese young man with gentle slightly tired dark eyes, natural neat short black hair, authentic realistic Vietnamese facial features and natural skin texture. Wearing a slightly rumpled light-grey cotton button-up office shirt with rolled sleeves layered under an open warm beige canvas jacket, dark-navy worn canvas backpack strap visible on one shoulder. Medium close-up chest up, natural slight 3/4 angle with calm gentle expression, soft cinematic lighting, softly blurred warm interior background, shot on 35mm lens, Kodak Vision3 warm film color grading, subtle natural film grain, --ar 16:9
  ```
* **`ref_mother.png` (Mẹ — 56 tuổi):**
  ```text
  Photorealistic 16:9 cinematic character reference portrait of a 56-year-old gentle Vietnamese mother with kind warm dark eyes, authentic subtle natural wrinkles, genuine Vietnamese countryside facial features and realistic skin texture. Black hair neatly tied back in a low bun with clearly visible silver-grey hair strands at her temples. Wearing a soft muted burgundy-brown knit cardigan over a simple cream blouse. Medium close-up chest up, natural slight 3/4 angle with a warm loving subtle smile, soft warm tungsten lighting inside a softly blurred traditional Vietnamese countryside home, shot on 35mm lens, Kodak Vision3 warm nostalgic color grading, subtle film grain, --ar 16:9
  ```
* **`ref_father.png` (Ba — 58 tuổi):**
  ```text
  Photorealistic 16:9 cinematic character reference portrait of a 58-year-old warm Vietnamese father with short salt-and-pepper greying hair at the temples, lightly sun-tanned weathered authentic Vietnamese facial features, kind laugh lines and realistic natural skin texture. Wearing a faded muted olive-green collared long-sleeve button-up shirt with sleeves rolled to forearms. Medium close-up chest up, natural slight 3/4 angle with a calm caring reassuring smile, soft golden afternoon light, softly blurred traditional Vietnamese home porch background, shot on 35mm lens, Kodak Vision3 warm nostalgic color grading, subtle film grain, --ar 16:9
  ```
* **`ref_home.png` (Ngôi nhà quê — Bối cảnh chính):**
  ```text
  Photorealistic 16:9 cinematic environment reference shot of a cozy authentic traditional Vietnamese countryside one-story tiled-roof home (straight pitched red terracotta tile roof, pale cream plastered walls, wooden double doors and shuttered windows, authentic rural Vietnamese architecture). Wide terracotta red-brick courtyard in front, warm 2700K golden porch light glowing softly under the wooden porch eaves, potted yellow apricot blossom tree with golden blooms and buds beside the steps, rustic wooden bench on the yard, old dark-metal-and-wood front gate in foreground slightly ajar opening onto a quiet rural village lane. Warm golden late-afternoon twilight, nostalgic Vietnamese Tet atmosphere, shot on 35mm lens, Kodak Vision3 color grading, subtle film grain, --ar 16:9
  ```

---

## Phần 2: Bảng Phân Cảnh Chi Tiết (24 Cảnh — Chuẩn Timecode 00:00 – 04:24)

### [INTRO] — 00:00 – 00:13

#### Cảnh 01 | `00:00 – 00:06` *(6s)* — Không khí thành phố đêm & Tiêu đề bài hát
* **Lyric hiển thị:** *(Hiển thị tựa đề nhẹ ở góc trái/giữa)* `Tết Về Nhà Đi Con`
* **Nội dung cảnh:** Cận cảnh hạt mưa nhẹ trên cửa kính văn phòng cao tầng nhìn ra phố đêm lạnh lẽo ánh đèn bokeh, bên trong phản chiếu mờ bóng người con trai ngồi làm việc một mình.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, shot on 35mm lens, close-up of a tall office window at late night with faint drizzle droplets on glass, blurred blue-and-amber city skyline bokeh outside, faint reflection of a lone young Vietnamese man sitting at a glowing laptop desk inside, cool melancholic blue shadows, nostalgic atmospheric lighting, photorealistic, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow gentle camera push-in toward the rain-streaked glass, city bokeh lights shimmering softly in the background, subtle reflection movement inside, calm cinematic melancholic mood, 24fps film motion.
  ```

#### Cảnh 02 | `00:06 – 00:13` *(7s)* — Sự đối lập ấm áp nơi quê nhà (Vào đoạn Electric Guitar Lead)
* **Lyric hiển thị:** *(Không lời — nhạc dạo guitar)*
* **Nội dung cảnh:** Chuyển cảnh êm sang ngôi nhà ở quê lúc chạng vạng, ánh đèn hiên vàng ấm hắt xuống khoảng sân gạch đỏ yên ắng và cành hoa mai/đào hé nụ trong gió chiều.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, 35mm lens, wide nostalgic shot of a cozy traditional Vietnamese countryside home at twilight, warm 2700K golden porch light glowing over a quiet red-brick courtyard, potted yellow apricot blossom tree with early buds gently blooming near the porch, warm terracotta tones, serene lonely yet heartwarming atmosphere, Kodak Vision3 color grading, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow smooth horizontal camera pan across the quiet glowing porch, yellow blossom petals and leaves swaying gently in the evening breeze, warm porch light softly illuminating the courtyard, poetic nostalgic pacing.
  ```

---

### [VERSE 1] — 00:14 – 00:41

#### Cảnh 03 | `00:14 – 00:23` *(9s)* — Tăng ca gọi video về nhà
* **Lyric hiển thị:**
  * `0:14` *Muộn lắm rồi còn ngồi tăng ca*
  * `0:17` *Qua màn hình thấy gầy hơn tháng qua*
  * `0:21` *Hỏi tới đâu cũng bảo không sao*
* **Nội dung cảnh:** Minh ngồi một mình ở bàn văn phòng tối, máy tính mở bảng tính, một tay cầm điện thoại gọi video với ba mẹ, cố gắng nở nụ cười trấn an dù đôi mắt thâm quầng mệt mỏi.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium shot of a 24-year-old slender Vietnamese young man with tired gentle eyes, neat natural black hair, wearing a slightly rumpled light-grey button-up shirt with rolled sleeves, sitting alone at a bright laptop desk in a dark empty office late at night, holding a smartphone in front of him on a video call, forcing a reassuring soft smile despite exhausted eyes, cool fluorescent ambient shadows mixed with warm phone screen glow on his face, 35mm film grain, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Subtle slow dolly-in toward the young man's face, he gently nods and forces a warm reassuring smile while speaking softly to the phone screen, slight tired blink of his eyes, natural breathing, realistic micro-expressions.
  ```

#### Cảnh 04 | `00:23 – 00:27` *(4s)* — Tắt máy, Mẹ nhìn Ba nghẹn ngào
* **Lyric hiển thị:**
  * `0:24` *Tắt máy rồi mẹ nhìn ba nghẹn ngào*
* **Nội dung cảnh:** Ở ngôi nhà quê dưới ánh đèn vàng ấm, Mẹ vừa hạ chiếc điện thoại xuống bàn gỗ sau khi cuộc gọi kết thúc, đôi mắt đỏ hoe quay sang nhìn Ba; Ba ngồi cạnh đặt bàn tay sạm nắng lên vai Mẹ, ánh mắt trầm buồn thương con.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium close-up inside a warm traditional Vietnamese countryside home under soft yellow tungsten light, a 56-year-old gentle Vietnamese mother with silver-streaked hair in a low bun wearing a muted burgundy-brown knit cardigan setting her smartphone down on a dark wooden table with glistening teary eyes, looking emotionally at a 58-year-old Vietnamese father with salt-and-pepper hair in an olive-green collared shirt who places a comforting hand on her shoulder with a quiet worried expression, intimate emotional framing, 35mm lens, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Very slow static-to-push camera, mother lowers the phone gently onto the wooden table and turns her glistening eyes toward father, father softly squeezes her shoulder and sighs subtly, deeply emotional subtle human motion.
  ```

#### Cảnh 05 | `00:28 – 00:34` *(6s)* — Khoảng sân chiều hửng nắng vắng tiếng con
* **Lyric hiển thị:**
  * `0:28` *Khoảng sân nhà chiều nay hửng nắng*
  * `0:31` *Thiếu tiếng con nên góc nào cũng vắng*
* **Nội dung cảnh:** Ánh nắng chiều vàng dịu rọi chéo qua khoảng sân gạch đỏ vắng lặng. Mẹ đứng bên hiên nhà cầm chổi tre dừng lại, ánh mắt dõi ra phía chiếc cổng cũ và bộ bàn ghế gỗ trống trải ngoài sân.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, golden late-afternoon sunlight casting long soft shadows across a quiet red-brick courtyard of a traditional Vietnamese countryside home, a 56-year-old Vietnamese mother in a muted burgundy-brown cardigan standing quietly by the wooden porch looking wistfully toward an empty wooden bench and the front gate, potted yellow apricot tree glowing in golden sunlight, nostalgic quiet solitude, Kodak warm tones, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Gentle drifting camera backward, golden sunbeams slowly shifting across the courtyard bricks, leaves swaying in soft breeze, mother gently turns her gaze toward the quiet gate, serene nostalgic stillness.
  ```

#### Cảnh 06 | `00:34 – 00:41` *(7s)* — Tờ lịch tường mỏng dần từng ngày
* **Lyric hiển thị:**
  * `0:34` *Tờ lịch tường mỏng dần từng ngày*
  * `0:37` *Chưa năm nào mong Tết bằng năm nay*
* **Nội dung cảnh:** Cận cảnh cuốn lịch bloc đỏ truyền thống treo trên tường vàng ấm của ngôi nhà chỉ còn vài tờ giấy mỏng cuối năm; bàn tay gầy guộc, có nếp nhăn của Ba nhẹ nhàng xé một tờ lịch rồi khẽ vuốt phẳng.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, intimate close-up of a traditional Vietnamese red block wall calendar hanging on a warm cream-painted wall, only a very thin stack of final December pages remaining, the weathered sun-tanned hand of a 58-year-old Vietnamese father gently tearing off a thin paper calendar page, warm afternoon window light illuminating tiny dust motes in the air, shallow depth of field, 35mm film grain, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow-motion intimate close-up, father's weathered hand gently tears off the thin calendar page cleanly and lingers for a moment looking at the remaining thin pages, dust motes drifting softly in warm sunbeams.
  ```

---

### [PRE-CHORUS 1] — 00:42 – 00:54

#### Cảnh 07 | `00:42 – 00:48` *(6s)* — Áp lực cơm áo nơi phòng trọ
* **Lyric hiển thị:**
  * `0:42` *Đừng tự trách năm qua vất vả*
  * `0:45` *Chưa để dành được nhiều tiền dư dả*
* **Nội dung cảnh:** Minh ngồi một mình bên bàn gỗ nhỏ trong phòng trọ thành phố tối muộn, ánh đèn bàn vàng hắt lên gương mặt trầm tư khi cậu nhìn cuốn sổ ghi chép chi tiêu và chiếc ví mỏng, khẽ thở dài.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium shot inside a small humble rented city room at night, a 24-year-old slender Vietnamese young man in a light-grey shirt sitting alone at a small wooden desk under a warm desk lamp, looking down thoughtfully at an open notebook and a thin leather wallet with a quiet tired expression, framed family photo softly visible on the desk corner, cool blue night shadows in background, 35mm realistic film look, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow camera arc around the desk, young man slowly closes the notebook, rests his chin briefly on his hand and lets out a quiet tired exhale, warm lamp light steady on his face.
  ```

#### Cảnh 08 | `00:48 – 00:54` *(6s)* — Gánh nặng ngoài xã hội, thả lỏng bờ vai
* **Lyric hiển thị:**
  * `0:48` *Ngoài xã hội trăm thứ nặng vai*
  * `0:52` *Về tới nhà chẳng cần gồng với ai*
* **Nội dung cảnh:** Minh tựa lưng vào thành giường trong phòng trọ, nhắm mắt lại đưa tay bóp nhẹ bờ vai mỏi mệt, gương mặt dần giãn ra khi nghĩ về gia đình.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, close-up profile of a 24-year-old slender Vietnamese young man in a light-grey shirt leaning his back against the headboard of a simple bed in his quiet city room at night, eyes gently closed, one hand massaging his tired neck and shoulder, soft warm bedside lamp light contrasting with cool blue window light, emotional vulnerability, shallow depth of field, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Very slow gentle zoom-in, the young man rolls his shoulders down to release tension, lowers his hand slowly, takes a deep calming breath with eyes closed.
  ```

---

### [CHORUS 1] — 00:55 – 01:23

#### Cảnh 09 | `00:55 – 01:08` *(13s)* — Ba Mẹ vẫn khỏe, chăm chút nhà cửa đón Tết
* **Lyric hiển thị:**
  * `0:55` *Con đi xa cốt để sống vững vàng*
  * `0:58` *Ba mẹ đâu mong chờ chuyện giàu sang*
  * `1:02` *Việc trong nhà sức ba mẹ vẫn còn*
  * `1:05` *Đừng nghĩ nhiều, Tết về nhà đi con*
* **Nội dung cảnh:** Buổi sáng nắng trong ngoài sân nhà quê: Ba xắn tay áo tỉa cành mai vàng/treo chiếc đèn lồng đỏ trước hiên với nụ cười hiền hậu, khỏe khoắn; Mẹ đứng ngay bên cạnh đưa khăn/đồ cho Ba và mỉm cười nhìn nhau đầy ấm áp.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, warm sunlit morning in the red-brick courtyard of a traditional Vietnamese home, a 58-year-old Vietnamese father in an olive-green shirt with rolled sleeves smiling warmly and energetically while hanging a red Lunar New Year lantern under the wooden porch eaves, beside him a 56-year-old Vietnamese mother in a muted burgundy-brown cardigan smiling lovingly holding a tray of fresh flowers, bright natural golden sunlight, yellow apricot blossoms blooming in foreground, heartwarming atmosphere, 35mm lens, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Smooth gentle camera glide sideways, father adjusts the red lantern steadily and smiles down at mother, mother laughs softly and looks up warmly, sunlit leaves gently swaying in the morning breeze.
  ```

#### Cảnh 10 | `01:09 – 01:23` *(14s)* — Ký ức bữa cơm sum vầy đầy tiếng cười
* **Lyric hiển thị:**
  * `1:09` *Đâu cần mang quà cáp cho đủ đầy*
  * `1:12` *Chỉ cần nghe tiếng cười lúc sum vầy*
  * `1:15` *Nuôi con lớn đâu tính chuyện bạc tiền*
  * `1:19` *Chỉ mong con trở về nhà bình yên*
* **Nội dung cảnh:** Cảnh hồi ức ánh sáng vàng mơ màng: Cả gia đình 3 người (Ba, Mẹ, Minh) quây quần bên mâm cơm Tết ấm cúng có bánh chưng, thịt kho tàu, dưa hành; Mẹ gắp thức ăn vào bát Minh, cả nhà cười rạng rỡ tự nhiên.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, warm nostalgic memory scene with soft golden glow, a Vietnamese family of three sitting joyfully around a wooden dining table filled with traditional Tet dishes including banh chung, braised pork, and pickled onions inside their cozy home, the 56-year-old mother in burgundy cardigan lovingly placing food into the bowl of her 24-year-old smiling son while the 58-year-old father in olive shirt laughs warmly beside them, golden tungsten lighting, soft dreamy halation, Kodak Vision3 35mm, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Gentle slow-motion cinematic push-in, mother smoothly places food into son's bowl, son smiles brightly and looks at both parents, father chuckles warmly lifting his chopsticks, faint warm steam rising from the soup bowl.
  ```

---

### [INSTRUMENTAL INTERLUDE] — 01:24 – 01:39

#### Cảnh 11 | `01:24 – 01:39` *(15s)* — Phố đèn hoa Tết lung linh & Nỗi nhớ nhà (Electric Guitar Solo)
* **Lyric hiển thị:** *(Không lời — nhạc giang tấu Electric Guitar Lead)*
* **Nội dung cảnh:** Minh chạy xe máy chậm rãi (hoặc đi bộ bên lề phố) ngang qua con phố chợ hoa Tết rực rỡ đèn vàng đỏ vào buổi tối ở thành phố; dòng người tấp nập chở hoa mai/hoa đào lướt qua tạo vệt sáng bokeh, Minh dừng lại nhìn theo một gia đình nhỏ chở cành hoa về nhà, ánh mắt chạnh lòng nhớ quê.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, evening street scene in a bustling Vietnamese city decorated with glowing red and gold Tet lights and vibrant flower market stalls, a 24-year-old slender Vietnamese young man wearing a light-grey shirt under an open beige canvas jacket standing thoughtfully on the sidewalk beside his parked motorbike, watching blurred passersby carrying blooming Tet flowers go home, warm golden and crimson streetlamp bokeh reflecting in his quiet nostalgic eyes, 35mm film photography, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow cinematic tracking shot around the young man standing still as festive city traffic and blurred silhouettes carrying Tet blossoms glide past in foreground and background, gentle wind ruffling his hair, glowing warm bokeh shimmering.
  ```

---

### [VERSE 2] — 01:40 – 02:07

#### Cảnh 12 | `01:40 – 01:47` *(7s)* — Một năm trôi nhanh, dự định dở dang
* **Lyric hiển thị:**
  * `1:40` *Một năm trời trôi qua thật nhanh*
  * `1:43` *Bao dự định dở dang nơi thị thành*
* **Nội dung cảnh:** Minh đứng ngoài ban công nhỏ của phòng trọ lúc chạng vạng xanh tím, tay tựa lan can nhìn về phía những tòa nhà cao tầng xa xa đang lên đèn, ánh mắt mang theo chút tiếc nuối của tuổi trẻ.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium back-three-quarter shot of a 24-year-old slender Vietnamese young man in a light-grey shirt standing on a narrow apartment balcony at blue-hour dusk, leaning his hands on the metal railing gazing out at sprawling city lights turning on in the distance, gentle evening wind in his hair, contemplative moody teal and warm amber lighting, 35mm cinema still, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow camera drift from behind his shoulder toward the city skyline, evening breeze gently moves his shirt collar and hair, distant city lights twinkling softly as twilight deepens.
  ```

#### Cảnh 13 | `01:47 – 01:53` *(6s)* — Ngại hỏi han, chần chừ định ở lại
* **Lyric hiển thị:**
  * `1:47` *Ngại họ hàng hỏi chuyện xa xôi*
  * `1:50` *Nên chần chừ định ở lại vậy thôi*
* **Nội dung cảnh:** Cận cảnh tay Minh cầm điện thoại đang mở màn hình đặt vé xe/tàu về quê; ngón cái khựng lại ngay nút xác nhận, ngập ngừng vài giây rồi tắt màn hình đặt úp xuống giường.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, over-the-shoulder close-up of a 24-year-old Vietnamese young man sitting on the edge of his bed in a dimly lit rented city room, holding a smartphone glowing with a train/bus ticket booking screen, his thumb hovering hesitantly above the screen in quiet uncertainty, soft dim tungsten lighting, shallow depth of field, photorealistic 35mm, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Intimate subtle close-up, the young man's thumb hovers hesitantly over the glowing phone screen, pauses, then slowly taps the side button to turn the screen dark and lowers the phone onto his knee.
  ```

#### Cảnh 14 | `01:54 – 02:07` *(13s)* — Bỏ quên lời người dưng, nhìn lại khung ảnh gia đình
* **Lyric hiển thị:**
  * `1:54` *Tuổi đôi mươi bước đầu còn khó*
  * `1:57` *Chuyện được thua ngoài đời ai chẳng có*
  * `2:00` *Lời người dưng nghe rồi bỏ quên*
  * `2:03` *Về nhà mình có ba mẹ kề bên*
* **Nội dung cảnh:** Minh ngồi bên bàn học, đưa tay cầm lên **khung ảnh gia đình 3 người** (Ba, Mẹ và cậu cười rạng rỡ trước hiên nhà quê); gương mặt cậu dịu lại hẳn, đôi mắt ánh lên sự ấm áp và nhẹ nhõm khi đặt mọi áp lực ngoài đời sang một bên.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, warm intimate medium close-up of a 24-year-old slender Vietnamese young man sitting at his wooden desk in his city room, gently holding a wooden framed family photograph of himself smiling happily with his Vietnamese father and mother in front of their countryside porch, warm desk lamp illuminating his softening peaceful face and moist thoughtful eyes, nostalgic warm color tone, 35mm lens, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow gentle zoom toward his face and hands, he softly runs his thumb across the edge of the framed photo, his furrowed brow relaxes into a tender faint smile, warm lamp light glowing calmly.
  ```

---

### [PRE-CHORUS 2] — 02:08 – 02:20

#### Cảnh 15 | `02:08 – 02:20` *(12s)* — Quyết định đặt vé & Xếp đồ về nhà (Bước ngoặt cảm xúc)
* **Lyric hiển thị:**
  * `2:08` *Đừng tự trách năm qua vất vả*
  * `2:11` *Chưa để dành được nhiều tiền dư dả*
  * `2:14` *Ngoài xã hội trăm thứ nặng vai*
  * `2:17` *Về tới nhà chẳng cần gồng với ai*
* **Nội dung cảnh:** Minh đặt khung ảnh xuống, cầm điện thoại bấm đặt vé dứt khoát rồi đứng dậy gấp quần áo gọn gàng cho vào chiếc **ba lô vải canvas xanh đậm** cùng một hộp trà/bánh Tết nhỏ giản dị — động tác nhẹ nhõm, gương mặt bừng sáng.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium shot in a warm-lit rented city room, a 24-year-old slender Vietnamese young man in a light-grey shirt smiling softly with relief as he neatly packs folded clothes and a modest red-wrapped box of Tet tea into a worn dark-navy canvas backpack on his bed, warm golden lamp lighting replacing the cold shadows, hopeful uplifting transition mood, 35mm realistic cinema look, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Smooth medium tracking shot, the young man neatly places the small red gift box inside his dark-navy backpack, zips it up decisively, and looks up with a genuine relieved smile.
  ```

---

### [CHORUS 2] — 02:21 – 02:49

#### Cảnh 16 | `02:21 – 02:34` *(13s)* — Lên đường từ sáng sớm (Nắng bình minh bến xe/ga tàu)
* **Lyric hiển thị:**
  * `2:21` *Con đi xa cốt để sống vững vàng*
  * `2:24` *Ba mẹ đâu mong chờ chuyện giàu sang*
  * `2:27` *Việc trong nhà sức ba mẹ vẫn còn*
  * `2:31` *Đừng nghĩ nhiều, Tết về nhà đi con*
* **Nội dung cảnh:** Sáng sớm rạng rỡ tại nhà ga / bến xe ngày giáp Tết: Minh khoác chiếc **áo khoác kaki màu be**, đeo **ba lô xanh đậm** trên vai, bước đi hòa cùng dòng người hối hả về quê trong làn nắng sớm xuyên qua mái nhà ga đầy hy vọng.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, golden sunrise rays streaming through tall windows of a bustling Vietnamese train station during Tet travel rush, a 24-year-old slender Vietnamese young man wearing a warm beige canvas jacket over a light-grey shirt, carrying a worn dark-navy backpack on his shoulders, walking forward with a calm joyful smile among soft-focus travelers carrying Tet luggage, radiant golden backlight, hopeful uplifting atmosphere, 35mm lens, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Smooth cinematic tracking shot moving backward ahead of the young man as he walks steadily forward through golden morning sunbeams, travelers moving naturally in soft focus around him, warm lens flare glowing gently.
  ```

#### Cảnh 17 | `02:35 – 02:49` *(14s)* — Ngồi bên cửa sổ chuyến xe chiều về quê
* **Lyric hiển thị:**
  * `2:35` *Đâu cần mang quà cáp cho đủ đầy*
  * `2:38` *Chỉ cần nghe tiếng cười lúc sum vầy*
  * `2:41` *Nuôi con lớn đâu tính chuyện bạc tiền*
  * `2:45` *Chỉ mong con trở về nhà bình yên*
* **Nội dung cảnh:** Minh ngồi bên cửa sổ tàu hỏa/xe khách đường dài, tựa nhẹ đầu lên kính nhìn ra những cánh đồng quê Việt Nam và hàng cây lướt qua dưới ánh hoàng hôn rực ấm; gương mặt cậu hoàn toàn bình yên.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium close-up of a 24-year-old slender Vietnamese young man in a warm beige canvas jacket sitting by the window of a Vietnamese intercity train, resting his head peacefully against the glass while gazing out at golden sunset light over green Vietnamese countryside fields and passing palm trees, warm amber afternoon sunlight illuminating his serene relaxed smile, poetic travel mood, Kodak Vision3 35mm, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Gentle rhythmic train sway motion, golden countryside fields and trees passing softly outside the window, sunset light gently flickering across the young man's calm smiling face as he blinks peacefully.
  ```

---

### [BRIDGE] — 02:50 – 03:06 *(Cao trào cảm xúc lắng đọng)*

#### Cảnh 18 | `02:50 – 02:56` *(6s)* — Mái tóc ba mẹ mỗi năm lại bạc màu
* **Lyric hiển thị:**
  * `2:50` *Tóc ba mẹ mỗi năm lại bạc màu*
  * `2:53` *Chỉ sợ mai không còn kịp bên nhau*
* **Nội dung cảnh:** Cận cảnh giàu cảm xúc bên gian bếp ấm tối 30 Tết: Ánh đèn vàng ấm chiếu rõ **những sợi tóc bạc** trên mái tóc búi thấp của Mẹ và hai bên mai của Ba khi hai ông bà lặng lẽ cùng nhau bưng nồi bánh chưng / xếp bát đũa lên mâm cơm tất niên.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, deeply emotional intimate close-up inside a warm rustic Vietnamese kitchen on New Year's Eve, warm golden tungsten light catching the visible silver-grey hair strands of the 56-year-old Vietnamese mother in her burgundy cardigan and the greying temples of the 58-year-old Vietnamese father in his olive shirt as they quietly arrange ceramic bowls and steamed Tet dishes together, gentle wrinkled hands, deeply touching nostalgic mood, 35mm lens, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Very slow tender camera push-in, mother and father move gently in quiet harmony setting bowls down, soft warm steam rising between them, golden light highlighting their silver hair strands.
  ```

#### Cảnh 19 | `02:57 – 03:06` *(9s)* — Đêm ba mươi, cánh cổng khép hờ, ánh đèn hiên đợi chờ
* **Lyric hiển thị:**
  * `2:57` *Đêm ba mươi cánh cổng vẫn khép hờ*
  * `3:00` *Ánh đèn hiên ba mẹ vẫn đợi chờ*
* **Nội dung cảnh:** Khung hình rộng cực kỳ điện ảnh đêm 30 Tết: Cánh cổng sắt/gỗ cũ của ngôi nhà quê **để khép hờ một khoảng nhỏ**, ánh đèn hiên vàng ấm tỏa ra con ngõ làng yên tĩnh phủ sương nhẹ; dưới hiên nhà, Ba và Mẹ đứng cạnh nhau ngóng mắt ra phía đầu ngõ chờ con.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, wide atmospheric shot on Vietnamese New Year's Eve night (Dem 30 Tet), the rustic front gate of the traditional countryside home left gently ajar, warm golden 2700K porch light spilling out across the red-brick courtyard into a quiet misty village lane, in the warm glow of the porch the 58-year-old father in olive shirt and 56-year-old mother in burgundy cardigan stand closely side by side gazing patiently down the lane waiting, blooming yellow apricot tree beside the porch, deeply evocative cinematic lighting, 35mm film, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow steady camera push-in from the quiet village lane toward the ajar gate and glowing porch, faint night mist drifting through the golden porch light beams, mother gently leans slightly closer to father as they wait patiently.
  ```

---

### [FINAL CHORUS] — 03:07 – 03:34 *(Đoàn tụ bùng nổ cảm xúc)*

#### Cảnh 20 | `03:07 – 03:20` *(13s)* — Khoảnh khắc đoàn tụ trước cổng nhà!
* **Lyric hiển thị:**
  * `3:07` *Con đi xa cốt để sống vững vàng*
  * `3:10` *Ba mẹ đâu mong chờ chuyện giàu sang*
  * `3:14` *Việc trong nhà sức ba mẹ vẫn còn*
  * `3:17` *Đừng nghĩ nhiều, Tết về nhà đi con*
* **Nội dung cảnh:** Khoảnh khắc đắt giá nhất MV! Minh trong áo khoác be đeo ba lô xanh đậm đẩy nhẹ cánh cổng khép hờ bước vào khoảng sân vàng ánh đèn; Mẹ vội chạy xuống bậc thềm ôm chầm lấy con trai rưng rưng nước mắt hạnh phúc, Ba bước tới đặt tay vỗ nhẹ lên lưng Minh với nụ cười rạng rỡ mà khóe mắt cay cay.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, deeply moving reunion shot in the warmly lit red-brick courtyard of a traditional Vietnamese home on New Year's Eve night, the 24-year-old slender Vietnamese young man in a beige canvas jacket with his dark-navy backpack has just stepped through the open front gate, the 56-year-old Vietnamese mother in her burgundy cardigan tightly hugging her son with tears of pure joy while the 58-year-old father in his olive shirt stands right beside them patting his son's shoulder with a radiant tear-glistening smile, warm golden porch light illuminating all three faces, blooming apricot blossoms softly blurred in background, 35mm cinema still, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Emotional slow-motion camera orbit gently curving around the embracing family, mother holds her son tighter wiping a happy tear, son smiles warmly burying his head near her shoulder, father lovingly pats his son's back grinning proudly, warm golden glow enveloping them.
  ```

#### Cảnh 21 | `03:21 – 03:34` *(13s)* — Tiếng cười sum vầy bên mâm cơm Tất niên
* **Lyric hiển thị:**
  * `3:21` *Đâu cần mang quà cáp cho đủ đầy*
  * `3:24` *Chỉ cần nghe tiếng cười lúc sum vầy*
  * `3:28` *Nuôi con lớn đâu tính chuyện bạc tiền*
  * `3:31` *Chỉ mong con trở về nhà bình yên*
* **Nội dung cảnh:** Bên trong căn nhà rực rỡ ánh đèn ấm áp: Cả 3 người ngồi quây quần quanh mâm cơm Tất niên đầy đặn (bánh chưng xanh, thịt kho trứng, canh măng, dưa hành), nâng ly chúc mừng năm mới, tiếng cười rạng rỡ xóa tan mọi vất vả của một năm dài.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, warm joyful medium-wide shot inside the cozy traditional Vietnamese family dining room on New Year's Eve, the 24-year-old son (now comfortably in his light-grey shirt), the 56-year-old mother in her burgundy cardigan, and the 58-year-old father in his olive shirt gathered closely around a wooden table laden with steaming Tet reunion dishes (banh chung, braised pork with eggs, bamboo soup), raising small glasses together laughing heartily with pure happiness, warm golden light, red Tet decorations softly glowing behind them, Kodak Vision3 35mm, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Smooth warm camera push-in, the three family members gently clink their glasses together and laugh joyfully, warm steam rising softly from the dishes on the table, natural genuine smiles and lively warm energy.
  ```

---

### [OUTRO] — 03:35 – 04:24 *(Lắng đọng & Chốt cảm xúc)*

#### Cảnh 22 | `03:35 – 03:50` *(15s)* — Bữa cơm chiều mẹ nấu vẫn thơm ngon
* **Lyric hiển thị:**
  * `3:35` *Đặt vé sớm thu xếp lên đường* *(hoặc canh khớp audio `Vé sớm thu xếp lên đường` nếu bạn chưa Inpaint chữ "Đặt")*
  * `3:38` *Về nghỉ ngơi giữa mái ấm yêu thương*
  * `3:42` *Bữa cơm chiều mẹ nấu vẫn thơm ngon*
  * `3:45` *Đừng nghĩ nhiều... Tết về nhà đi con*
* **Nội dung cảnh:** Góc quay cận ấm áp đầy yêu thương: Hơi nóng nghi ngút bay lên từ mâm cơm nhà, Mẹ ân cần gắp miếng thịt kho / bánh chưng đặt vào bát Minh, Minh ăn ngon lành như đứa trẻ nhỏ được về nhà, Ba ngồi đối diện nhìn con trai bằng ánh mắt mãn nguyện hiền hòa.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, warm intimate close-up over a steaming Vietnamese family dinner table, the 56-year-old mother's gentle hand using chopsticks to place a piece of braised pork into her 24-year-old son's rice bowl, the son smiling warmly like a comforted child as he eats, the 58-year-old father softly smiling in the warm golden background, gentle wisps of steam catching the warm tungsten light, deeply comforting nostalgic mood, 35mm shallow depth of field, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Gentle slow-motion focus shift from the steaming home-cooked food to the son's peaceful happy smile as he receives food from his mother, father nodding softly in the warm blurred background, steam drifting upward lazily.
  ```

#### Cảnh 23 | `03:51 – 04:04` *(13s)* — Lùi máy ra ngoài sân & Pháo hoa nhẹ trên bầu trời (Đoạn vocal ngân nga)
* **Lyric hiển thị:** *(Không lời — nhạc ngân & strings lắng xuống)*
* **Nội dung cảnh:** Góc quay lùi chậm từ khung cửa sổ phòng khách sáng ánh đèn vàng ấm (thấy thấp thoáng gia đình 3 người đang trò chuyện vui vẻ bên trong) lùi ra khoảng sân ngập hoa mai/đào; phía xa trên bầu trời đêm lấp lánh vài chùm pháo hoa giao thừa dịu nhẹ.
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, medium-wide shot looking from the red-brick courtyard toward the glowing warm wooden windows of the traditional Vietnamese home on New Year's Eve night, through the open window the silhouettes of the reunited family of three chatting happily around the warm dining table are softly visible, yellow apricot blossoms glowing in the porch light in foreground, soft distant golden fireworks blooming delicately in the deep indigo night sky above the tiled roof, poetic heartwarming finale, 35mm film, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Slow graceful cinematic camera pull-back from the warm illuminated house window into the courtyard, delicate distant golden fireworks blooming softly in the night sky above the roof, peaceful joyous atmosphere.
  ```

#### Cảnh 24 | `04:05 – 04:24` *(19s)* — Khép cánh cổng bình yên & Kết bài (Lời thì thầm + Humming Piano)
* **Lyric hiển thị:**
  * `4:05` *Tết về nhà... đi con.* *(chữ hiện chậm, mảnh, rồi mờ dần cùng tiếng piano)*
  * `4:15` *(Fade out nhẹ sang dòng kết)* `Chúc bạn một mùa Tết bình yên bên gia đình.`
* **Nội dung cảnh:** Toàn cảnh thanh bình ngôi nhà nhỏ sáng đèn vàng ấm giữa làng quê đêm giao thừa — lúc này **cánh cổng đã khép kín yên ấm** (vì cả nhà đã đủ mặt đông đủ bên nhau). Máy quay lia chậm hướng lên bầu trời đêm yên bình rồi mờ dần vào nền tối (fade to black).
* **Prompt tạo ảnh (T2I):**
  ```text
  Cinematic Vietnamese drama film still, serene wide establishing shot of the cozy traditional Vietnamese countryside home glowing warmly with golden porch and window lights on a peaceful New Year's Eve night, the front courtyard gate now peacefully closed symbolizing everyone is home safe, soft lantern light on the red-brick yard, calm deep starry night sky above with lingering faint firework sparkles, deeply peaceful heartwarming ending frame, Kodak Vision3 35mm, --ar 16:9
  ```
* **Prompt tạo video (I2V):**
  ```text
  Ultra-slow tranquil camera tilt upward from the warmly lit peaceful home toward the calm starry night sky, warm house lights glowing steadily below, gentle fade to stillness matching the fading piano chords.
  ```

---

## Phần 3: Quy Trình Thực Chiến Để Đồng Bộ 100% Khi Dựng MV

1. **Tạo Character Sheet trước (3 ảnh gốc):**
   * Tạo riêng 3 ảnh chân dung rõ mặt cho **`[SON]`**, **`[MOTHER]`**, **`[FATHER]`** trước khi chạy 24 cảnh.
   * Khi tạo từng cảnh (bằng **Nano Banana / Midjourney `--cref` / Kling Elements / Flux Kontext / Whisk**), luôn đính kèm ảnh gốc của những nhân vật xuất hiện trong cảnh đó làm ảnh tham chiếu (Reference Image).
2. **Mẹo đồng bộ Image-to-Video (I2V):**
   * Mỗi cảnh dài `12–15 giây` (như Cảnh 09, 10, 11, 20, 21) nên tạo **1 clip 10s** rồi làm chậm nhẹ còn `0.8x` (ra ~12.5s rất mượt cho nhạc ballad!), hoặc tách thành 2 góc máy (1 toàn cảnh 6s + 1 cận cảnh 6s) để chuyển cảnh bằng **Cross Dissolve (`0.5s – 0.8s`)**.
   * Không dùng hiệu ứng chuyển cảnh giật/nháy nhanh — Ballad Tết chỉ cần **Cross Dissolve (mờ chồng)** và **Dip to Black** ở cuối Bridge (`3:06`) hoặc cuối Outro (`4:24`).
3. **Thiết kế chữ Lyric (Typography):**
   * **Vị trí:** Đặt ở vùng an toàn `1/6` phía dưới khung hình (căn giữa).
   * **Font:** Chọn font có chân thanh lịch hoặc viết tay nhẹ (ví dụ: *Playfair Display, Lora, Cormorant Garamond, SVN-Avo*).
   * **Màu chữ:** Trắng kem (`#FFF8EE`) + Drop Shadow đen mờ (`40%`) để nổi bật trên cả nền sáng lẫn nền tối.
   * **Hiệu ứng chữ:** Chỉ cần *Fade In / Fade Out* (`0.3s`) hoặc *Soft Blur Reveal* nhẹ theo nhịp câu hát.
