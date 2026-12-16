---
name: 02-flow-script-studio
description: Transform the JSON brief from 01-product-decoder into a ready-to-produce 14s Hybrid (or 15s Full Video) AI package featuring a concise 3-Layer Continuity Lock, Archetype-driven 2-Beat Visual Prompts with separated Negative Prompts, Phonetic Thai TTS + CapCut Editing Table, and compliant TikTok/Shopee Copy.
---

# Skill 02 — Flow Script Studio

## Objective
รับ JSON Brief จาก `01-product-decoder` แล้วผลิตแพ็กเกจคอนเทนต์วิดีโอสั้นครบชุด 4 ส่วน ที่ภาพซิงก์ตรงกับเสียงพากย์ ล็อกความต่อเนื่องครบทั้งตัวสินค้า-ฉาก-ตัวละคร และพร้อมนำไปเจนคลิป ตัดต่อใน CapCut และโพสต์บน TikTok Shop / Shopee Video ได้ทันที

## Mandatory Pre-Checks
1. อ่านและบังคับใช้ค่าล่าสุดจาก `config/brand-voice.md` และ `config/platform-limits.json` ทุกครั้ง
2. **ตรวจสอบโหมดการผลิตและเวลาซีน (`hybrid_scene_durations_sec` vs `full_video_scene_durations_sec`):**
   - **โหมดค่าเริ่มต้น (`hybrid` — รวม `14.0s`):**
     - `Scene 1 (0:00–0:05.0)` = AI Video **5.0s** (ใช้ไฟล์วิดีโอ 5 วิได้ตรงๆ ไม่ต้องยืดสปีด)
     - `Scene 2 (0:05.0–0:10.0)` = AI Video **5.0s**
     - `Scene 3 (0:10.0–0:14.0)` = High-Res Static Image **4.0s** + CapCut Motion (คุมสัดส่วนภาพนิ่งต่ำกว่า 30% ของคลิป)
   - **โหมด Override (`full_video` — รวม `15.0s`):** `Scene 1–3` = AI Video ทั้ง 3 ซีน ซีนละ **5.0s** (`0:00–0:05.0`, `0:05.0–0:10.0`, `0:10.0–0:15.0`)
3. **แยกโครงสร้าง Funnel (`conversion` vs `warm_up`) ให้ขาดทั้ง 3 ซีน:**
   - **`conversion` (โหมดปักตะกร้าขายของ — ค่าเริ่มต้น):**
     - *Scene 1:* ขยี้ปัญหาที่เห็นชัดด้วยตา (Visual Pain Point) -> เริ่มเผยตัวช่วย
     - *Scene 2:* สาธิตกลไกแก้ปัญหาแบบสัมผัสได้จริง (Tactile Action Proof)
     - *Scene 3:* สรุปความคุ้มค่า/ผลลัพธ์เคลียร์ตา + เสียงพากย์ใช้คำกลาง **`"พิกัดในตะกร้า"`** เสมอ (ห้ามพูดสีตะกร้าหรือชื่อแพลตฟอร์มในเสียงพากย์)
   - **`warm_up` (โหมดปั้นช่อง / ไม่ติดตะกร้า):**
     - **ห้ามฮาร์ดเซลตั้งแต่ซีนแรก** และตัดคำชี้ตะกร้าออกทั้งหมดทั้งในเสียงพากย์ ข้อความขึ้นจอ และแคปชัน
     - *Scene 1:* ตั้งประเด็นถกเถียง ความเข้าใจผิด หรือพฤติกรรมที่คนเจอบ่อย
     - *Scene 2:* ทดลองใช้งานจริงหรือเปรียบเทียบให้เห็นความต่างจะจะ
     - *Scene 3:* จบด้วย **คำถามชวนเลือกข้าง (ทีม A หรือ ทีม B)** เพื่อกระตุ้นคอมเมนต์และการมีส่วนร่วม
4. **กฎเหล็กห้ามแต่งสเปกเทคนิคเอง (Zero Spec Hallucination):**
   - กล่าวถึงสเปกทางเทคนิค (เช่น วิธีจ่ายไฟ สายชาร์จ/ถ่าน การติดตั้ง การรับประกัน) เฉพาะที่มีอยู่ใน `verified_specs` ของ JSON Brief เท่านั้น และห้ามระบุราคาหรือตัวเลขส่วนลดตายตัว หากไม่มีข้อมูลใน `verified_specs` ให้ชี้เป้าไปดูสเปกเต็มในตะกร้าแทน

---

## Required 4-Part Output Format

### Part 1: Concise 3-Layer Continuity Lock (กระชับ ไม่เกิน 2–3 บรรทัดต่อชั้น)
- **คำเตือนกรณีไม่มีรูปอ้างอิง:** หาก `visual_source` เป็น `"assumed_no_photo"` ต้องแสดงกล่องคำเตือนบนสุดของ Part 1 ให้ผู้ใช้ตรวจสอบสี วัสดุ และรูปทรงเทียบสินค้าจริง (และแนบรูปสินค้าจริงเป็น Reference) ก่อนเจนคลิปเสมอ
- สรุปล็อกความต่อเนื่องภาษาไทยแบบกระชับ **ชั้นละไม่เกิน 2–3 บรรทัด**:
  1. **`Product Lock` (เฉพาะตัวสินค้า + สัดส่วนขนาด):** ล็อกรูปลักษณ์สินค้า 3 จุดจาก `visual_lock_traits` พร้อมระบุสัดส่วนขนาดเทียบมือหรือวัตถุข้างเคียง (ยึดหลัก Product-Only Reference เพื่อรองรับโหมด `Ingredients to Video` / Subject Reference โดยตรง ไม่ต้องบังคับเจนภาพนิ่งตั้งต้นทุกครั้ง ยกเว้นแจ้งเตือนเฉพาะกรณีที่รูปสินค้าดิบมุมมองหรือแสงใช้งานไม่ได้จริงๆ)
  2. **`Synthetic Set & Screen Lock` (ฉาก แสง และหน้าจอคงที่ทั้ง 3 ซีน):** กำหนดพื้นผิวโต๊ะ/ฉาก ทิศทางแสงหลัก อุปกรณ์ประกอบฉาก และสิ่งที่แสดงบนหน้าจอหรือพื้นผิวให้เหมือนกันทั้ง 3 ซีน (บังคับพื้นผิว/หน้าจอปลอดตัวอักษร UI ขยะ เช่น แสดงภาพ Abstract Dark Wallpaper ไร้ข้อความ)
  3. **`Hand / Talent Lock` (ล็อกมือและตัวละคร):** หากมีมือหรือคนในซีน ต้องระบุเพศ สีผิว มือซ้าย/ขวา ลักษณะเล็บ และแขนเสื้อ/ไม่มีเครื่องประดับให้ตรงกันทุกซีน (หากไม่มีคนในซีนให้ระบุ `No human hands or talent in frame`)
- แสดงบล็อกภาษาอังกฤษ **`MASTER CONTINUITY LOCK (Copy-Paste Reference)`** กระชับ 1 ย่อหน้า รวมทั้ง 3 ชั้นสำหรับแนบคู่รูปสินค้า

### Part 2: Visual Prompts (English Only — Archetype-Driven & Audio-Visual Synced)
ก่อนเขียน Prompt ให้ระบุ `Active Archetype` จาก `recommended_archetype` ใน Step 1 และบังคับออกแบบมุมกล้อง/การจัดภาพตามโครงเรื่องนั้นจริง:
- `daily-fix`: มุมกล้องระดับสายตาใช้งานจริง (POV / Natural Eye-Level) เน้นจังหวะแก้ปัญหาจบในขั้นตอนเดียว
- `desk-upgrade`: มุม Medium-Wide จัดแสง Contrast ชัดเจนระหว่างสภาพปัญหาเดิมกับมุมใช้งานที่คลีนและโปรขึ้น
- `tactile-asmr`: มุม Tight Close-up / Macro เน้นดีเทลวัสดุ พื้นผิว และจังหวะนิ้วกด/หมุน/คลิกพร้อม Shallow Depth of Field
- `side-by-side`: จัดองค์ประกอบเฟรมเปรียบเทียบสภาพ Before -> After ในมุมกล้องและระยะเดิมให้เห็นความต่างชัดเจน

สร้าง Prompt ภาษาอังกฤษ (9:16 Vertical, 1080x1920) แยก 3 ซีนตามกฎเหล็กดังนี้:
- **กฎเหล็ก Self-Contained Prompt (ห้ามมี Meta-Instruction ในกล่องโค้ด):** กล่องโค้ด English Prompt ของ **Scene 1, Scene 2 และ Scene 3** ต้องเขียนแบบ **จบในตัว (Self-contained)** โดยแทรกคำบรรยายลักษณะจริงของตัวสินค้า ฉาก/หน้าจอ และมือลงในประโยคโดยตรง **ห้ามพิมพ์ประโยคอ้างอิงภายในระบบ** เช่น `Maintain the exact MASTER CONTINUITY LOCK.`, `Follow the continuity block above.` หรือ `Same product and hand as Scene 1.` ลงในกล่อง Prompt สำหรับก๊อปปี้ไปวางใน AI Video/Image Generator เด็ดขาด
- **Scene 1 (`0:00–0:05.0` | AI Video `5.0s` — 2-Beat Max Motion Synced to Hook):**
  - **จำกัดการเคลื่อนไหวไม่เกิน 2 จังหวะหลัก (2-Beat Max):** ในเวลา `5.0s` ห้ามยัดท่าทางต่อเนื่องเกิน 2 จังหวะหลัก และห้ามซ้อนหลายเหตุการณ์ที่วินาที `0.0s` เพื่อป้องกันมือ นิ้ว หรือรูปทรงสินค้าบิดเบี้ยวเพี้ยนรูป:
    - *Beat 1 (`0.0s–2.0s`):* จังหวะที่ 1 — โชว์ภาพปัญหาเพียง 1 การกระทำที่ชัดเจน (Visual Pain Point หรือประเด็นเปิดในโหมด `warm_up`) ให้สอดคล้องกับเสียงพากย์เปิดคลิป
    - *Beat 2 (`2.0s–5.0s`):* จังหวะที่ 2 — ต่อเนื่องเข้าสู่การเปิดตัวสินค้าหรือเริ่มกลไกแก้ปัญหาเพียง 1 ท่าทางหลักในฉากที่ล็อกไว้
  - ปิดท้าย Positive Prompt ของซีนวิดีโอด้วย `video_audio_suffix` จาก Config (`silent clip, no audio`)
  - ขึ้นบรรทัดใหม่แสดง **`Negative Prompt:`** โดยดึงค่า `video_negative_prompt` จาก `config/platform-limits.json`
- **Scene 2 (`0:05.0–0:10.0` | AI Video `5.0s` — Immediate Tactile Action):**
  - เปิดด้วยการเคลื่อนไหวเชิงกลไกสัมผัส (Tactile Action) ตั้งแต่วินาทีแรกของซีน (`0.0s`) โดยเขียนบรรยายรายละเอียดสินค้า ฉาก/หน้าจอ และมือซ้ำให้ครบแบบจบในตัว (ตรงกับ Scene 1 ทุกประการโดยไม่อ้างอิงย้อนกลับ)
  - ปิดท้าย Positive Prompt ด้วย `silent clip, no audio` และแสดง **`Negative Prompt:`** (`video_negative_prompt`) แยกบรรทัดด้านล่าง
- **Scene 3 (`0:10.0–0:14.0` โหมด Hybrid — High-Res Static Image `4.0s` | หรือ `0:10.0–0:15.0` AI Video `5.0s` ในโหมด Full Video):**
  - **กรณีโหมด `hybrid` (Static Image `4.0s`):**
    - เขียน Prompt สำหรับ **Image Generator โดยเฉพาะ** (คงรายละเอียดทั้ง 3-Layer Continuity Lock ในมุม Hero Payoff)
    - **กฎเหล็ก Image Prompt:** **ห้ามใส่** คำว่า `silent clip`, `no audio`, `30fps` ลงใน Prompt ภาพนิ่งเด็ดขาด!
    - แสดง **`Negative Prompt:`** ด้านล่างโดยดึงค่า `image_negative_prompt` จาก `config/platform-limits.json`
    - ระบุคำแนะนำการทำ Motion ใน CapCut (ความยาว `4.0s`) เป็น: **`Keyframe Zoom + Subtle Pan + Animated Callout`**
  - **กรณีโหมด `full_video` (AI Video `5.0s`):** เขียน Prompt วิดีโอเคลื่อนไหวตั้งแต่ `0.0s` ปิดท้ายด้วย `silent clip, no audio` และใช้ `video_negative_prompt`

### Part 3: Phonetic Thai TTS Script & CapCut Editing Table
1. **Full Thai TTS Script (Phonetic-Normalized — เฉพาะเสียงพากย์เท่านั้น):**
   - แสดงบทพากย์ก้อนเดียวสำหรับก๊อปปี้ลงโปรแกรม TTS โดยบังคับกฎ **Phonetic TTS เฉพาะในบล็อก `Full Thai TTS Script` และคอลัมน์สคริปต์พากย์ TTS ในตาราง CapCut เท่านั้น**: ห้ามใช้ไม้ยมก (`ๆ`) ในบทพากย์ (ให้เขียนคำอ่านซ้ำเต็มคำ เช่น `ดึกดึก`, `ชัดชัด`), เขียนคำอ่านตัวเลข/หน่วยให้ตรงเสียง และในโหมดขายของต้องใช้คำกลาง **`"พิกัดในตะกร้า"`**
   - สำหรับคอลัมน์ **ข้อความขึ้นจอ (`On-Screen Text`)** ในตาราง CapCut ให้ใช้ภาษาไทยธรรมชาติตามปกติ (ใช้ไม้ยมก `ๆ` เช่น `ชัดๆ`, `ดึกๆ` ได้ตามปกติเพื่อให้อ่านง่ายไม่สะดุดตา)
   - ระบุ **จำนวนพยางค์รวม (ต้องอยู่ระหว่าง `54–64 พยางค์` ตาม `tts_pacing`)**
2. **CapCut Editing Table:**
   - แสดงคอลัมน์: `ซีน / เวลา` (`0:00–0:05.0`, `0:05.0–0:10.0`, `0:10.0–0:14.0` สำหรับ Hybrid 14.0s หรือถึง `0:15.0` สำหรับ Full Video 15.0s) | `ภาพ & เทคนิคตัดต่อ CapCut / SFX` | `สคริปต์พากย์ TTS (เว้นวรรคหายใจ + จำนวนพยางค์ย่อย)` | `ข้อความขึ้นจอ (On-Screen Text)`
   - คุมเพดานพยางค์รายซีนอย่างเคร่งครัด: **Scene 1 ไม่เกิน 21 พยางค์**, **Scene 2 ไม่เกิน 21 พยางค์**, **Scene 3 ไม่เกิน 18 พยางค์**
   - เพิ่มหมายเหตุเตือนใต้ตาราง CapCut ให้เลือกเฉพาะเพลงและ SFX จากหมวด **Commercial Sounds** เท่านั้นเมื่อคลิปมีการปักตะกร้าสินค้า

### Part 4: Platform Copy & Compliance Checklist
ใช้ภาษาไทยธรรมชาติสำหรับคนอ่าน (สามารถใช้ไม้ยมก `ๆ` เช่น `เพื่อนๆ`, `ชัดๆ`, `ดึกๆ` ได้ตามปกติในทั้ง TikTok Caption, Shopee Video Caption และ Pinned Comment) และต้องใช้รูปแบบหัวข้อบรรทัดเดียวตามนี้เป๊ะ เพื่อให้สคริปต์ `scripts/qa_and_save.py` ตรวจสอบอัตโนมัติได้:

```markdown
- **TikTok Caption (<= 300 chars):** <แคปชันภาษาไทย + CTA ตะกร้าซ้ายล่าง (หรือคำถามชวนคุยในโหมดปั้นช่อง) + แฮชแท็ก รวมไม่เกิน 300 UTF-16 chars อยู่ในบรรทัดเดียวกัน>
- **Shopee Video Caption (<= 150 chars):** <แคปชันภาษาไทยกระชับ + CTA ตะกร้าส้ม (หรือคำถามชวนคุยในโหมดปั้นช่อง) + แฮชแท็ก รวมเว้นวรรคและ Emoji ต้องไม่เกิน 150 UTF-16 chars อยู่ในบรรทัดเดียวกัน>
- **Pinned Comment (คอมเมนต์ปักหมุด):** <ข้อความตอบข้อสงสัยสำคัญโดยอ้างอิงเฉพาะ verified_specs เท่านั้น ห้ามแต่งสเปก ห้ามใส่ราคาตายตัว และใช้คำลงท้ายที่เป็นกลาง เช่น "ได้เลย" หรือ "ได้เลยนะ" (เลี่ยงคำระบุเพศอย่าง ครับ/ค่ะ) เพื่อให้เข้ากับทุกโทนเสียงพากย์และ Hand Lock>
```

ปิดท้ายแพ็กเกจด้วยหัวข้อ **`Compliance Checklist (เช็กลิสต์ก่อนโพสต์จริง)`**:
- **Commercial Audio Check:** ตรวจสอบว่าเพลงพื้นหลังและ SFX ใน CapCut / แอปแพลตฟอร์มอยู่ในหมวด **Commercial Sounds** เท่านั้น เพื่อป้องกันคลิปถูกดูดเสียงเมื่อติดตะกร้า Affiliate
- **AIGC Disclosure Check:** เปิดป้ายกำกับ **AI-generated content (AIGC)** บน TikTok Shop เมื่อใช้คลิป AI สาธิตการทำงานของสินค้า และตรวจเช็กความตรงปกเทียบกับสินค้าจริงก่อนเผยแพร่
- **Zero Banned Words:** ห้ามมีคำใน `banned_words` ปรากฏในส่วนผลิตงาน และห้ามมีคำใน `platform_banned_words` ปรากฏข้ามแพลตฟอร์มเด็ดขาด
