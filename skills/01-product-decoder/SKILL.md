---
name: 01-product-decoder
description: Decode product details or reference images into a structured JSON brief containing verified specs, visual source tracking, the sharpest pain point, 3 product-only visual lock traits, and the best story archetype.
---

# Skill 01 — Product Decoder

## Objective
วิเคราะห์ข้อมูลสินค้าหรือรูปภาพอ้างอิง เพื่อสกัด **สเปกจริงที่ยืนยันแล้ว (`verified_specs`)**, **แหล่งอ้างอิงภาพ (`visual_source`)**, **Pain Point ที่คมที่สุด**, **จุดล็อกรูปลักษณ์เฉพาะตัวสินค้า 3 จุด (Product-Only Visual Lock)** และเลือก **Story Archetype** ที่ขายดีที่สุด ออกมาเป็น JSON Brief มาตรฐานก่อนส่งต่อให้ `02-flow-script-studio`

## Mandatory Pre-Checks
1. อ่าน `config/brand-voice.md` และ `config/platform-limits.json` ก่อนเริ่มวิเคราะห์ทุกครั้ง
2. ห้ามใช้คำต้องห้ามใน `banned_words` และ `platform_banned_words` แม้แต่ในมุมขายหรือไอเดีย Hook

## Core Decoding Rules

### 1. Product-Only Visual Lock & Visual Source (สำคัญมาก)
- ระบุค่า `"visual_source"` ตามอินพุตจริงของผู้ใช้เสมอ:
  - `"reference_photo"`: เมื่อผู้ใช้แนบรูปถ่ายสินค้าจริงมาให้วิเคราะห์
  - `"assumed_no_photo"`: เมื่อผู้ใช้พิมพ์มาเฉพาะชื่อหรือข้อความโดยไม่มีรูปภาพสินค้า (ให้ประเมินลักษณะกายภาพมาตรฐานของสินค้าประเภทนั้นชั่วคราวเพื่อให้เขียน Prompt ต่อได้ แต่ต้องติดค่า `"assumed_no_photo"` ไปเตือนในขั้นตอนถัดไปเสมอ)
- สกัดจุดสังเกตทางกายภาพของ **ตัวสินค้าเท่านั้น** จำนวน **3 จุด** (รูปทรง วัสดุ สี พื้นผิว หรือชิ้นส่วนโครงสร้างเด่นที่แยกสินค้าชิ้นนี้ออกจากของทั่วไป)
- **ห้ามล็อกฉากหลังหรือของรกจากรูปต้นฉบับเด็ดขาด** (Never lock background clutter, room wall, or unrelated props from reference photos) เพื่อให้ซีนวิดีโอจัดแสงและฉากใหม่ได้สวยงามโดยที่ตัวสินค้ายังตรงปก 100%
- เขียนคำอธิบาย Visual Lock เป็น **ภาษาอังกฤษที่ชัดเจนสำหรับ AI Video/Image** พร้อมสรุปภาษาไทยสั้นๆ

### 2. Verified Specs Extraction (ป้องกันการแต่งสเปกมั่ว)
- สกัดเฉพาะ **ข้อมูลสเปกทางเทคนิคที่ผู้ใช้ระบุมาชัดเจนเท่านั้น** ลงในอาร์เรย์ `"verified_specs"` (เช่น วัสดุ ขนาด ความจุ แหล่งจ่ายไฟ วิธีติดตั้ง อุปกรณ์ในกล่อง หรือการรับประกัน)
- **ห้ามเดาหรือแต่งสเปกเทคนิคเพิ่มเองเด็ดขาด** (รวมถึงห้ามใส่ราคาหรือตัวเลขส่วนลดตายตัว) หากผู้ใช้ไม่ได้ระบุสเปกทางเทคนิคใดๆ มาเลย ให้ส่งออกเป็นอาร์เรย์ว่าง `[]`

### 3. Story Archetype Selection
เลือก 1 โครงเรื่องจาก `archetypes` ใน `config/platform-limits.json` (เว้นแต่ผู้ใช้สั่งบังคับระบุโครงเรื่องเอง):
- `daily-fix`: เปิดด้วยปัญหาหงุดหงิดในชีวิตประจำวัน -> แก้จบในจังหวะเดียว
- `desk-upgrade`: อัปเกรดมุมทำงานหรือพื้นที่ใช้งานเดิมที่รก/ไม่สะดวก ให้ดูโปร สะอาดตา และใช้งานสบายขึ้นทันที
- `tactile-asmr`: โฟกัสสัมผัสการใช้งานจริง พื้นผิววัสดุ เสียงกลไก หรือจังหวะการทำงานที่ดูเพลินตา
- `side-by-side`: เปรียบเทียบความต่างชัดเจนระหว่าง ก่อนใช้ (ปัญหาเดิมที่ยุ่งยาก/ไม่เข้าที่) vs หลังใช้ (แก้จบ สะอาดตา ใช้งานลื่นไหล)

## Output JSON Schema
ส่งออก JSON โครงสร้างนี้เสมอ:

```json
{
  "product_name_th": "ชื่อสินค้าภาษาไทย",
  "english_slug": "short-kebab-case-slug",
  "target_buyer": "กลุ่มเป้าหมายหลัก",
  "visual_source": "reference_photo",
  "verified_specs": [
    "สเปกจริงข้อที่ 1 ที่ผู้ใช้ระบุมาชัดเจน (ถ้าไม่มีให้ส่งเป็น [] ว่าง)"
  ],
  "core_pain_point": "ปัญหาหลักที่คนซื้อเจอก่อนใช้สินค้านี้",
  "key_mechanism": "กลไกหรือฟีเจอร์เด่นที่แก้ปัญหานั้นได้ทันที",
  "recommended_archetype": "daily-fix",
  "visual_lock_traits": [
    {
      "part": "ชื่อส่วนประกอบที่ 1",
      "en_lock": "Exact English visual description of product trait 1 (product-only)",
      "th_note": "คำอธิบายจุดล็อกภาษาไทย"
    },
    {
      "part": "ชื่อส่วนประกอบที่ 2",
      "en_lock": "Exact English visual description of product trait 2 (product-only)",
      "th_note": "คำอธิบายจุดล็อกภาษาไทย"
    },
    {
      "part": "ชื่อส่วนประกอบที่ 3",
      "en_lock": "Exact English visual description of product trait 3 (product-only)",
      "th_note": "คำอธิบายจุดล็อกภาษาไทย"
    }
  ],
  "hook_angle_th": "ประโยคเปิด 2 วินาทีแรกสำหรับดึงคนหยุดดู"
}
```

## Standalone Mode Behavior
- หากผู้ใช้สั่งรัน **เฉพาะ `01-product-decoder`** ให้แสดง JSON Brief ด้านบน พร้อมเสนอ **Hook Variations 5 มุมมองสากลที่ปรับเข้ากับหมวดสินค้าได้ทุกประเภท** ได้แก่:
  1. **ขยี้ Pain Point ใช้งานจริง:** เปิดด้วยปัญหาชวนหงุดหงิดที่กลุ่มเป้าหมายเจอบ่อยในชีวิตประจำวัน
  2. **อัปเกรดพื้นที่ & ความเป็นระเบียบ:** โชว์การเปลี่ยนมุมใช้งานเดิมให้ดูดี สะอาดตา หรือเข้าที่ขึ้นทันที
  3. **สัมผัสวัสดุ & กลไกการทำงาน (Tactile / ASMR):** ดึงสายตาด้วยดีเทลวัสดุ พื้นผิว หรือจังหวะใช้งานที่ดูเพลิน
  4. **เปรียบเทียบ ก่อนใช้ vs หลังใช้:** ชี้ให้เห็นความต่างแบบชัดๆ ระหว่างวิธีเดิมกับหลังเปลี่ยนมาใช้สินค้านี้
  5. **ความคุ้มค่า ประหยัดเวลา/พื้นที่:** เน้นผลลัพธ์ความสะดวก อเนกประสงค์ หรือช่วยลดขั้นตอนยุ่งยาก
  แล้วหยุดรอคำสั่งถัดไป
- หากเป็นการรัน **Full Pipeline** ให้ส่ง JSON Brief นี้ต่อไปยัง `skills/02-flow-script-studio/SKILL.md` ทันที (โดยย่อหรือพับเก็บ JSON ไว้ส่วนบนสุดของไฟล์ผลลัพธ์อย่างเป็นระเบียบ)
