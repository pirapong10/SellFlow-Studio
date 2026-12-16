#!/usr/bin/env python3
"""
SellFlow Studio — Quality Gate & Auto-Saver v2.0
- รองรับ Python 3.9+ (from __future__ import annotations)
- Auto-normalize ภาษาไทย: แก้สระอำแยกส่วน (U+0E4D + วรรณยุกต์ + U+0E32 -> U+0E33) และลบ Zero-width chars อัตโนมัติ
- นับความยาวแคปชันแบบ UTF-16 Code Units ให้ตรงกับตัวนับของแอป Shopee และ TikTok (รองรับ Emoji)
- บังคับตรวจทั้ง Shopee Video Caption และ TikTok Caption (รองรับ **Label:**, **Label**: และหลายบรรทัด)
- แยกตรวจ platform_banned_words รายแพลตฟอร์ม และตัด <details> ของ Step 1 ก่อนตรวจ banned_words ร่วมกับ allowed_compound_exceptions
- ตรวจจังหวะเสียงพากย์ TTS (Thai base chars & ไม้ยมก 'ๆ') แบบไม่บล็อกการบันทึก (แจ้งใน warnings)
- ป้องกันการเขียนทับไฟล์เดิมรายวันด้วยการเติม -v2.md, -v3.md อัตโนมัติ เว้นแต่ระบุ --overwrite
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import unicodedata
from pathlib import Path

# บังคับ UTF-8 สำหรับ stdout/stdin เพื่อกันปัญหาภาษาไทยเพี้ยนบน Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "platform-limits.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"

# จับ Zero-width space/BOM ทุกจุด และจับ ZWNJ/ZWJ เฉพาะที่ติดกับอักษรไทย (เพื่อไม่ให้ทำลาย ZWJ Emoji)
ZW_CHAR_PATTERN = re.compile(
    r"[\u200b\ufeff]|(?<=[\u0e00-\u0e7f])[\u200c\u200d]|[\u200c\u200d](?=[\u0e00-\u0e7f])"
)
# จับสระอำแยกส่วน: นิคหิต (\u0e4d) + วรรณยุกต์ถ้ามี (\u0e48-\u0e4b) + สระอา (\u0e32)
DECOMPOSED_SARA_AM_PATTERN = re.compile(r"\u0e4d([\u0e48-\u0e4b]?)\u0e32")


def normalize_thai_text(text: str) -> tuple[str, int, int]:
    """
    ทำความสะอาดและจัดรูปแบบมาตรฐานภาษาไทย:
    1. ลบอักขระ Zero-width ที่แทรกในข้อความ
    2. จัด NFC และรวมสระอำแยกส่วน (\u0e4d + วรรณยุกต์ + \u0e32) ให้เป็น \u0e33 มาตรฐาน
    คืนค่า: (normalized_text, sara_am_fix_count, zero_width_fix_count)
    """
    text_lf = text.replace("\r\n", "\n").replace("\r", "\n")
    zw_fixes = len(ZW_CHAR_PATTERN.findall(text_lf))
    cleaned = ZW_CHAR_PATTERN.sub("", text_lf)

    nfc_text = unicodedata.normalize("NFC", cleaned)
    sara_am_fixes = len(DECOMPOSED_SARA_AM_PATTERN.findall(nfc_text))
    normalized = DECOMPOSED_SARA_AM_PATTERN.sub(lambda m: f"{m.group(1)}\u0e33", nfc_text)
    normalized = unicodedata.normalize("NFC", normalized)
    return normalized, sara_am_fixes, zw_fixes


def utf16_length(text: str) -> int:
    """นับความยาวข้อความหน่วย UTF-16 Code Units ให้ตรงกับแอป Shopee / TikTok เมื่อมี Emoji"""
    return len(text.encode("utf-16-le")) // 2


def thai_base_char_count(text: str) -> int:
    """นับจำนวนตัวอักษรหลัก (ไม่นับเว้นวรรค เครื่องหมายตกแต่ง และสระบน-ล่าง/วรรณยุกต์กลุ่ม Mn)"""
    ignored_punct = set("`\"'*_~()[]<>|.,!?-—–:/\\")
    return sum(
        1
        for ch in text
        if not ch.isspace()
        and unicodedata.category(ch) != "Mn"
        and ch not in ignored_punct
    )


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def sanitize_slug(raw_slug: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", raw_slug.lower()).strip("-")
    return slug or "product-package"


def extract_caption(markdown_text: str, label_pattern: str) -> str | None:
    """
    ดึงข้อความแคปชันจาก Markdown รองรับทั้ง:
    - **Label (...):** ข้อความ
    - **Label (...)**: ข้อความ
    และรองรับแคปชันที่ขึ้นบรรทัดใหม่ต่อเนื่องกันจนกว่าจะเจอหัวข้อถัดไปหรือบรรทัดว่าง
    """
    pattern = (
        rf"(?im)^[\-\*\s]*\*\*{label_pattern}[^*\n]*?(?::\*\*|\*\*\s*:)[ \t]*"
        rf"(.+?)"
        rf"(?=\n[ \t]*[\-\*][ \t]+\*\*|\n[ \t]*\*\*(?:TikTok|Shopee|Pinned|Post-Upload)|\n[ \t]*(?:#{{1,6}}\s|---+\s*$)|\n[ \t]*\n|\Z)"
    )
    match = re.search(pattern, markdown_text, flags=re.DOTALL)
    if not match:
        return None
    lines = [line.strip() for line in match.group(1).strip().splitlines() if line.strip()]
    if not lines:
        return None
    caption = "\n".join(lines)
    return caption.strip("`\"' ")


def extract_tts_script(markdown_text: str) -> str | None:
    """ดึงสคริปต์พากย์ไทยฉบับเต็มจาก Part 3"""
    pattern = (
        r"(?is)(?:###|\*\*)\s*[^\n*]*?(?:สคริปต์พากย์ไทยฉบับเต็ม|Full Thai TTS Script)[^\n]*\n+"
        r"(?:[ \t]*>[ \t]*)?`?([^`\n]+)`?"
    )
    match = re.search(pattern, markdown_text)
    if not match:
        return None
    candidate = match.group(1).strip().strip("`\"' ")
    return candidate or None


def strip_step1_details(markdown_text: str) -> str:
    """ตัดบล็อก <details>...</details> ของ Step 1 ออกก่อนตรวจคำต้องห้าม"""
    return re.sub(r"(?is)<details\b.*?</details>", "", markdown_text)


def find_banned_words(
    text: str,
    banned_words: list[str],
    allowed_exceptions: list[str],
) -> list[str]:
    """ตรวจคำต้องห้ามหลังจาก Mask คำประสมที่อนุญาตออกแล้ว (รองรับ Case-insensitive สำหรับคำภาษาอังกฤษ)"""
    masked, _, _ = normalize_thai_text(text)
    normalized_exceptions = [normalize_thai_text(exc)[0] for exc in allowed_exceptions if exc]
    for exc in sorted(normalized_exceptions, key=len, reverse=True):
        masked = re.sub(re.escape(exc), lambda m: " " * len(m.group(0)), masked, flags=re.IGNORECASE)

    masked_lower = masked.lower()
    found: list[str] = []
    for raw_word in banned_words:
        if not raw_word:
            continue
        norm_word, _, _ = normalize_thai_text(raw_word)
        if norm_word.lower() in masked_lower and raw_word not in found:
            found.append(raw_word)
    return found


def resolve_output_path(output_dir: Path, slug: str, overwrite: bool) -> Path:
    """คืนค่า Path ไฟล์ที่จะบันทึก หากมีไฟล์วันเดียวกันอยู่แล้วให้ต่อท้าย -v2, -v3 เว้นแต่ระบุ --overwrite"""
    today = datetime.date.today().strftime("%Y-%m-%d")
    base_name = f"{today}_{sanitize_slug(slug)}"
    primary = output_dir / f"{base_name}.md"
    if overwrite or not primary.exists():
        return primary

    version = 2
    while True:
        candidate = output_dir / f"{base_name}-v{version}.md"
        if not candidate.exists():
            return candidate
        version += 1


def run_qa(
    content: str,
    config: dict,
    shopee_override: str | None = None,
) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    if not content.strip():
        errors.append("Markdown content is empty.")
        return errors, warnings, {}

    platforms = config.get("platforms", {})
    shopee_cfg = platforms.get("shopee_video", {})
    tiktok_cfg = platforms.get("tiktok_shop", {})

    max_shopee = shopee_cfg.get("max_caption_utf16", shopee_cfg.get("max_caption_chars", 150))
    max_tiktok = tiktok_cfg.get("max_caption_utf16", tiktok_cfg.get("max_caption_chars", 300))

    banned_words = config.get("banned_words", [])
    allowed_exceptions = config.get("allowed_compound_exceptions", [])

    # 1. บังคับตรวจแคปชัน Shopee Video (<= 150 UTF-16 units)
    shopee_caption = (
        normalize_thai_text(shopee_override.strip())[0]
        if shopee_override is not None
        else extract_caption(content, r"Shopee Video Caption")
    )
    shopee_len = utf16_length(shopee_caption) if shopee_caption else None

    if not shopee_caption:
        errors.append(
            "Shopee Video Caption not found. Ensure Part 4 includes "
            "'- **Shopee Video Caption (<= 150 chars):** <text>' or pass --shopee-caption."
        )
    elif shopee_len is not None and shopee_len > max_shopee:
        errors.append(
            f"Shopee caption too long: {shopee_len} UTF-16 chars (limit: {max_shopee}, "
            f"over by {shopee_len - max_shopee})."
        )

    # 2. บังคับตรวจแคปชัน TikTok Shop (<= 300 UTF-16 units)
    tiktok_caption = extract_caption(content, r"TikTok Caption")
    tiktok_len = utf16_length(tiktok_caption) if tiktok_caption else None

    if not tiktok_caption and shopee_override is None:
        errors.append(
            "TikTok Caption not found. Ensure Part 4 includes "
            "'- **TikTok Caption (<= 300 chars):** <text>'."
        )
    elif tiktok_len is not None and tiktok_len > max_tiktok:
        errors.append(
            f"TikTok caption too long: {tiktok_len} UTF-16 chars (limit: {max_tiktok}, "
            f"over by {tiktok_len - max_tiktok})."
        )

    # 3. ตรวจคำต้องห้ามหลัก (ตัดบล็อก <details> ของ Step 1 ออกก่อนตรวจ และยกเว้น allowed_compound_exceptions)
    body_without_step1 = strip_step1_details(content)
    found_banned = find_banned_words(body_without_step1, banned_words, allowed_exceptions)
    if found_banned:
        errors.append(f"Found banned words: {', '.join(found_banned)}")

    # 4. ตรวจคำต้องห้ามเฉพาะแพลตฟอร์ม (Cross-platform banned words)
    found_tiktok_banned: list[str] = []
    if tiktok_caption:
        found_tiktok_banned = find_banned_words(
            tiktok_caption,
            tiktok_cfg.get("platform_banned_words", []),
            allowed_exceptions,
        )
        if found_tiktok_banned:
            errors.append(
                f"TikTok caption contains platform-banned words: {', '.join(found_tiktok_banned)}"
            )

    found_shopee_banned: list[str] = []
    if shopee_caption:
        found_shopee_banned = find_banned_words(
            shopee_caption,
            shopee_cfg.get("platform_banned_words", []),
            allowed_exceptions,
        )
        if found_shopee_banned:
            errors.append(
                f"Shopee caption contains platform-banned words: {', '.join(found_shopee_banned)}"
            )

    # 5. ตรวจจังหวะเสียงพากย์ TTS แบบไม่บล็อกการบันทึก (Warnings เท่านั้น)
    pipeline_cfg = config.get("pipeline", {})
    tts_pacing_cfg = pipeline_cfg.get("tts_pacing", {})
    tts_char_range = tts_pacing_cfg.get(
        "thai_base_char_range",
        pipeline_cfg.get("tts_base_char_range", {"min": 125, "max": 160}),
    )
    min_tts_chars = tts_char_range.get("min", 125)
    max_tts_chars = tts_char_range.get("max", 160)

    tts_script = extract_tts_script(body_without_step1)
    tts_base_chars: int | None = None
    tts_breath_groups: int | None = None

    if tts_script:
        tts_base_chars = thai_base_char_count(tts_script)
        tts_breath_groups = len(tts_script.split())
        if not (min_tts_chars <= tts_base_chars <= max_tts_chars):
            warnings.append(
                f"TTS pacing notice: script has {tts_base_chars} Thai base chars "
                f"(recommended range for 14-15s / 54-64 syllables: {min_tts_chars}-{max_tts_chars})."
            )
        if "ๆ" in tts_script:
            warnings.append(
                "Phonetic TTS rule notice: found 'ๆ' (ไม้ยมก) in Full Thai TTS Script; "
                "spell out repeated words (e.g. 'ดึกดึก') per brand-voice.md."
            )
    elif shopee_override is None:
        warnings.append("Full Thai TTS Script block not detected in Part 3; skipped TTS pacing check.")

    # 6. แจ้งเตือนเบาๆ หากลืมคำสั่งปิดเสียงในซีนวิดีโอ หรือเผลอใส่คำสั่งวิดีโอในซีน Static Image
    lowered = body_without_step1.lower()
    if "no audio" not in lowered and "silent clip" not in lowered:
        warnings.append("No explicit audio suppression ('no audio' / 'silent clip') detected in video prompts.")

    scene3_static_match = re.search(
        r"(?is)###\s*Scene 3[^\n]*Static Image[^\n]*\n+```[^\n]*\n(.*?)```",
        body_without_step1,
    )
    if scene3_static_match:
        s3_prompt_lower = scene3_static_match.group(1).lower()
        polluted_tokens = [tok for tok in ("silent clip", "no audio", "30fps") if tok in s3_prompt_lower]
        if polluted_tokens:
            warnings.append(
                f"Scene 3 Static Image prompt contains video/audio tokens ({', '.join(polluted_tokens)}); "
                "remove them for clean image generation."
            )

    metrics = {
        "shopee_caption_utf16_length": shopee_len,
        "shopee_caption_limit": max_shopee,
        "tiktok_caption_utf16_length": tiktok_len,
        "tiktok_caption_limit": max_tiktok,
        "tts_thai_base_chars": tts_base_chars,
        "tts_breath_groups": tts_breath_groups,
        "banned_words_found": found_banned,
        "tiktok_platform_banned_found": found_tiktok_banned,
        "shopee_platform_banned_found": found_shopee_banned,
    }
    return errors, warnings, metrics


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate SellFlow Studio output (v2.0) against platform-limits.json and save to outputs/."
    )
    parser.add_argument(
        "--slug",
        required=True,
        help="Short English product slug (e.g., 'magnetic-cable-clip')",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Path to draft Markdown file. If omitted, reads content from stdin.",
    )
    parser.add_argument(
        "--shopee-caption",
        default=None,
        help="Optional explicit Shopee caption string to validate instead of auto-extracting.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help="Path to platform-limits.json",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory to save validated Markdown files",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing same-day file instead of creating -v2, -v3",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run QA checks only without writing the output file",
    )
    args = parser.parse_args()

    try:
        config = load_config(args.config)
    except Exception as exc:
        print(json.dumps({"status": "ERROR", "message": str(exc)}, ensure_ascii=False))
        sys.exit(2)

    if args.input:
        if not args.input.exists():
            print(
                json.dumps(
                    {"status": "ERROR", "message": f"Input file not found: {args.input}"},
                    ensure_ascii=False,
                )
            )
            sys.exit(2)
        raw_content = args.input.read_text(encoding="utf-8")
    else:
        raw_content = sys.stdin.read()

    normalized_content, sara_am_fixes, zw_fixes = normalize_thai_text(raw_content)

    errors, warnings, metrics = run_qa(
        content=normalized_content,
        config=config,
        shopee_override=args.shopee_caption,
    )

    if sara_am_fixes > 0:
        warnings.insert(
            0,
            f"Auto-normalized {sara_am_fixes} decomposed Thai Sara Am sequence(s) (U+0E4D+U+0E32 -> U+0E33).",
        )
    if zw_fixes > 0:
        warnings.insert(
            0,
            f"Removed {zw_fixes} zero-width character(s) from text.",
        )

    metrics["auto_normalized_sara_am_count"] = sara_am_fixes
    metrics["removed_zero_width_count"] = zw_fixes

    if errors:
        result = {
            "status": "FAIL",
            "errors": errors,
            "warnings": warnings,
            "metrics": metrics,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(1)

    saved_path = None
    if not args.dry_run:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        target_file = resolve_output_path(args.output_dir, args.slug, args.overwrite)
        target_file.write_text(normalized_content.strip() + "\n", encoding="utf-8")
        try:
            saved_path = str(target_file.relative_to(PROJECT_ROOT))
        except ValueError:
            saved_path = str(target_file)

    result = {
        "status": "PASS",
        "saved_path": saved_path,
        "dry_run": args.dry_run,
        "warnings": warnings,
        "metrics": metrics,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0)


if __name__ == "__main__":
    main()
