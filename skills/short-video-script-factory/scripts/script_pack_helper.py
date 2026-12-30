#!/usr/bin/env python3
"""Short Video Script Factory Helper — Pacing Linter, TTS Normalizer, Policy Checker & Shotlist Exporter.

Zero external dependencies (Python 3.9+ standard library only).

Subcommands:
  1. lint          Validate Vietnamese word count / speaking duration (Real Voice & AI TTS),
                   Text Overlay length, Meta Ads / Shopee Video / TikTok policy compliance,
                   and TTS-unfriendly tokens.
  2. tts-normalize Convert raw Vietnamese voiceover copy (199k, 249.000đ, 3in1, 25m², freeship...)
                   into smooth, natural Vietnamese text ready for CapCut Voice / AI TTS.
  3. plan          Generate sub_id3-compliant Creative IDs (underscore-only, <=40 chars, synced
                   with bridge-page-builder & fb-ads-shopee-aff) plus a grouped Home Filming
                   Shotlist (Markdown & CSV).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Vietnamese text normalization & SubID3 Creative ID generator
# ---------------------------------------------------------------------------

def strip_accents(text: str) -> str:
    """Lowercase and strip Vietnamese diacritics."""
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower().strip()


def sanitize_subid_token(text: str, max_len: int = 40) -> str:
    """Sanitize a string for Shopee sub_id3 / utm_content.

    CRITICAL: Shopee separates sub_id1..5 with hyphens ('-'), so individual fields
    MUST ONLY use underscores ('_') and lowercase ASCII alphanumeric characters.
    """
    clean = strip_accents(text)
    clean = re.sub(r"[^a-z0-9]+", "_", clean).strip("_")
    clean = re.sub(r"_+", "_", clean)
    if len(clean) > max_len:
        clean = clean[:max_len].rstrip("_")
    return clean or "vid01"


def count_vietnamese_words(text: str) -> int:
    """Count spoken Vietnamese syllables/words (ignoring markdown/brackets/punctuation)."""
    # Strip bracketed stage directions like [Cận cảnh...] or (SFX: pop)
    cleaned = re.sub(r"\[[^\]]*\]", " ", text)
    cleaned = re.sub(r"\([^)]*\)", " ", cleaned)
    tokens = re.findall(r"[0-9A-Za-zÀ-ỹ]+", cleaned)
    return len(tokens)


# ---------------------------------------------------------------------------
# Vietnamese Number & Unit Expander for AI TTS (CapCut Voice / ElevenLabs)
# ---------------------------------------------------------------------------

VN_DIGITS = {
    0: "không",
    1: "một",
    2: "hai",
    3: "ba",
    4: "bốn",
    5: "năm",
    6: "sáu",
    7: "bảy",
    8: "tám",
    9: "chín",
}


def read_int_under_1000(n: int) -> str:
    """Convert 0..999 into natural spoken Vietnamese."""
    if n < 10:
        return VN_DIGITS[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        tens_str = "mười" if tens == 1 else f"{VN_DIGITS[tens]} mươi"
        if ones == 0:
            return tens_str
        if ones == 1 and tens > 1:
            return f"{tens_str} mốt"
        if ones == 4 and tens > 1:
            return f"{tens_str} tư"
        if ones == 5:
            return f"{tens_str} lăm"
        return f"{tens_str} {VN_DIGITS[ones]}"

    hundreds, rem = divmod(n, 100)
    h_str = f"{VN_DIGITS[hundreds]} trăm"
    if rem == 0:
        return h_str
    if rem < 10:
        return f"{h_str} lẻ {VN_DIGITS[rem]}"
    return f"{h_str} {read_int_under_1000(rem)}"


def read_compact_number(n: int) -> str:
    """Convert integers up to millions into natural spoken Vietnamese."""
    if n < 1000:
        return read_int_under_1000(n)
    if n < 1_000_000:
        thousands, rem = divmod(n, 1000)
        if rem == 0:
            return f"{read_int_under_1000(thousands)} nghìn"
        if rem < 100:
            return f"{read_int_under_1000(thousands)} nghìn không trăm {read_int_under_1000(rem)}"
        return f"{read_int_under_1000(thousands)} nghìn {read_int_under_1000(rem)}"
    millions, rem = divmod(n, 1_000_000)
    if rem == 0:
        return f"{read_int_under_1000(millions)} triệu"
    thousands = rem // 1000
    if thousands > 0 and rem % 1000 == 0:
        return f"{read_int_under_1000(millions)} triệu {read_int_under_1000(thousands)} nghìn"
    return str(n)


TTS_LOANWORD_MAP = [
    (r"\bfreeship\b", "miễn phí giao hàng"),
    (r"\bfree\s+ship\b", "miễn phí giao hàng"),
    (r"\bvoucher\b", "mã giảm giá"),
    (r"\bunbox\b", "mở hộp"),
    (r"\bunboxing\b", "mở hộp"),
    (r"\breview\b", "đánh giá thực tế"),
    (r"\btest\b", "thử trực tiếp"),
    (r"\bfeedback\b", "phản hồi"),
    (r"\bshop\s+mall\b", "gian hàng chính hãng"),
    (r"\bcombo\b", "trọn bộ"),
    (r"\b3\s*in\s*1\b", "ba trong một"),
    (r"\b2\s*in\s*1\b", "hai trong một"),
    (r"\b4\s*in\s*1\b", "bốn trong một"),
]


def normalize_for_tts(text: str) -> str:
    """Transform raw Vietnamese voiceover copy into smooth AI TTS / CapCut Voice input."""
    out = text.strip()

    # 1. Price patterns like "249.000đ", "1.250.000 vnđ", "199.000d"
    def _replace_full_vnd(match: re.Match[str]) -> str:
        raw_num = re.sub(r"[.,]", "", match.group(1))
        try:
            val = int(raw_num)
            if val >= 1000 and val % 1000 == 0:
                return f"{read_compact_number(val)} đồng"
            return f"{val} đồng"
        except ValueError:
            return match.group(0)

    out = re.sub(
        r"\b(\d{1,3}(?:[.,]\d{3})+)\s*(?:đ|vnđ|vnd|d)\b",
        _replace_full_vnd,
        out,
        flags=re.IGNORECASE,
    )

    # 2. Shorthand "199k", "89K", "1xxk"
    def _replace_k_price(match: re.Match[str]) -> str:
        num_part = match.group(1).lower()
        if "x" in num_part:
            lead = num_part[0]
            if lead.isdigit() and int(lead) > 0:
                return f"hơn {VN_DIGITS[int(lead)]} trăm cành"
            return "vài trăm cành"
        try:
            val = int(num_part)
            return f"{read_compact_number(val)} nghìn"
        except ValueError:
            return match.group(0)

    out = re.sub(r"\b(\d[\dxX]{0,3})\s*[kK]\b", _replace_k_price, out)

    # 3. Common units: m2 / m², ml, kg, cm, mm, W
    def _replace_unit(match: re.Match[str]) -> str:
        num_str, unit = match.group(1), match.group(2).lower()
        unit_map = {
            "m2": "mét vuông",
            "m²": "mét vuông",
            "ml": "mi li",
            "kg": "ki lô",
            "cm": "xăng ti",
            "mm": "mi li mét",
            "w": "oát",
        }
        spoken_num = num_str
        if num_str.isdigit() and int(num_str) < 1000:
            spoken_num = read_int_under_1000(int(num_str))
        return f"{spoken_num} {unit_map.get(unit, unit)}"

    out = re.sub(r"\b(\d+)\s*(m2|m²|ml|kg|cm|mm|w)\b", _replace_unit, out, flags=re.IGNORECASE)

    # 4. Percentages: "50%" -> "năm mươi phần trăm"
    def _replace_pct(match: re.Match[str]) -> str:
        n = int(match.group(1))
        spoken = read_int_under_1000(n) if n < 1000 else str(n)
        return f"{spoken} phần trăm"

    out = re.sub(r"\b(\d{1,3})\s*%", _replace_pct, out)

    # 5. Loanwords that Vietnamese TTS often mispronounces
    for pattern, repl in TTS_LOANWORD_MAP:
        out = re.sub(pattern, repl, out, flags=re.IGNORECASE)

    # 6. Replace slashes or em-dashes with commas for natural 0.2s TTS breathing pause
    out = re.sub(r"\s*[—–/]\s*", ", ", out)
    out = re.sub(r"\s+,", ",", out)
    out = re.sub(r",\s*,+", ",", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip()


# ---------------------------------------------------------------------------
# Multi-Platform Policy & Pacing Linter
# ---------------------------------------------------------------------------

@dataclass
class LintIssue:
    severity: str  # "CRITICAL", "WARNING", "TIP"
    category: str
    message: str
    suggestion: str = ""


META_PERSONAL_ATTR_PATTERNS: List[Tuple[str, str, str]] = [
    (
        r"\bbạn\s+(?:đang\s+)?(?:bị|gặp|mắc|khổ\s+sở|tự\s+ti)\b",
        "Meta Personal Attributes: Hỏi/ám chỉ trực tiếp vấn đề hoặc khuyết điểm của người xem.",
        "Đổi sang góc nhìn bản thân hoặc câu chuyện chung: 'Ai hay gặp cảnh... giống mình' hoặc 'Trước đây mình từng khổ sở vì...'",
    ),
    (
        r"\b(?:da|tóc|bụng|răng|mặt|cơ\s+thể|lưng)\s+(?:của\s+)?bạn\s+(?:bị|đang|xỉn|mụn|rụng|mỡ|ố|đau)\b",
        "Meta Personal Attributes: Nhắm trực tiếp vào đặc điểm cơ thể/sức khỏe cá nhân.",
        "Chuyển sang mô tả trải nghiệm cá nhân: 'Từ ngày đổi sang cách này, mình thấy đỡ hẳn...'",
    ),
    (
        r"\bbạn\s+(?:nghèo|thiếu\s+tiền|nợ\s+nần|thừa\s+cân|béo|hói)\b",
        "Meta Personal Attributes: Ám chỉ tình trạng tài chính hoặc ngoại hình nhạy cảm.",
        "Xoay sang lợi ích tiết kiệm thông minh: 'Mẹo tiết kiệm chi phí sinh hoạt tại nhà...'",
    ),
]

ABSOLUTE_CLAIM_PATTERNS: List[Tuple[str, str, str]] = [
    (
        r"\b(?:trị\s+dứt\s+điểm|trị\s+tận\s+gốc|khỏi\s+hoàn\s+toàn|khỏi\s+100%|cam\s+kết\s+100%|hiệu\s+quả\s+100%|vĩnh\s+viễn)\b",
        "Cam kết tuyệt đối / Y tế quá đà (Meta, Shopee Video & TikTok đều dễ từ chối).",
        "Dùng ngôn từ mô tả trải nghiệm thực tế: 'Hỗ trợ cải thiện rõ rệt', 'Xử lý gọn ngay lần đầu thử'.",
    ),
    (
        r"\bgiảm\s+\d+\s*(?:kg|ký|cm)\s+(?:trong|sau|chỉ)\s+\d+\s*(?:ngày|tuần)\b",
        "Cam kết giảm cân/số đo cấp tốc — nguy cơ khóa tài khoản Meta & TikTok rất cao.",
        "Không nêu con số giảm cân theo ngày; tập trung vào sự tiện lợi của thói quen tập luyện/ăn uống.",
    ),
    (
        r"\bbefore\s*[-–/]\s*after\b|\btrước\s+và\s+sau\s+khi\s+(?:bôi|uống|dùng\s+lên\s+da)\b",
        "Rủi ro khung hình Before–After cơ thể/làn da nhạy cảm.",
        "Chỉ quay thao tác kết cấu sản phẩm trên mu bàn tay hoặc đối chứng trên ĐỒ VẬT / BỀ MẶT NHÀ CỬA.",
    ),
]

FAKE_UI_AND_SCARCITY_PATTERNS: List[Tuple[str, str, str]] = [
    (
        r"\b(?:chỉ\s+còn\s+\d+\s+phút\s+cuối|bấm\s+ngay\s+kẻo\s+xóa|duy\s+nhất\s+cho\s+10\s+người)\b",
        "Khan hiếm giả / Giật gân quá mức (Misleading Scarcity).",
        "Nêu ưu đãi thực tế: 'Gian hàng chính hãng đang có mã trợ giá hôm nay, bấm kiểm tra xem còn lượt không nhé'.",
    ),
    (
        r"\bvẽ\s+nút\s+giả|\bnút\s+play\s+giả\b",
        "Không được chèn nút Play hoặc nút giao diện giả lên khung hình video.",
        "Sử dụng nút CTA thật của nền tảng và chỉ hướng dẫn nhẹ bằng lời thoại.",
    ),
]

TIKTOK_FORBIDDEN_REDIRECT_PATTERNS: List[Tuple[str, str, str]] = [
    (
        r"\b(?:shopee|sàn\s+cam|giỏ\s+cam|s\.shopee\.vn|shopee\s+mall|link\s+shopee)\b",
        "Vi phạm điều hướng nền tảng ngoài trên TikTok (nhắc trực tiếp Shopee / sàn cam sẽ bị bóp 0 view hoặc dính gậy).",
        "Tách riêng 4 giây CTA cuối cho bản xuất TikTok: bỏ toàn bộ từ 'Shopee / sàn cam', đổi thành 'Xem thông tin ở phần trưng bày / hồ sơ kênh'.",
    ),
]

TTS_RAW_TOKEN_PATTERNS: List[Tuple[str, str]] = [
    (r"\b\d[\dxX]{0,3}\s*[kK]\b", "Số tiền viết tắt kiểu '199k/1xxk' dễ bị AI TTS đọc là 'một chín chín ca'"),
    (r"\b\d{1,3}(?:[.,]\d{3})+\s*(?:đ|vnđ|vnd)\b", "Số tiền có dấu chấm '249.000đ' dễ bị AI TTS ngắt nhịp hoặc đọc sai"),
    (r"\b[234]\s*in\s*1\b", "Cụm '3in1 / 2in1' dễ bị AI TTS tiếng Việt đọc lơ lớ tiếng Anh"),
    (r"\b\d+\s*(?:m2|m²|ml)\b", "Đơn vị viết tắt 'm2 / ml' nên viết bung thành 'mét vuông / mi li' cho bản nạp TTS"),
]


def lint_script_text(
    hook_text: str,
    body_text: str,
    cta_text: str,
    overlays: Optional[List[str]] = None,
    platforms: Optional[List[str]] = None,
    target_seconds: float = 25.0,
    voice_mode: str = "both",
) -> Dict[str, Any]:
    """Run pacing, overlay, TTS, and multi-platform policy checks on a script."""
    platforms_set = set(platforms or ["meta_ads", "fb_reels", "shopee_video", "tiktok"])
    if "all" in platforms_set:
        platforms_set = {"meta_ads", "fb_reels", "shopee_video", "tiktok"}

    issues: List[LintIssue] = []

    hook_words = count_vietnamese_words(hook_text)
    body_words = count_vietnamese_words(body_text)
    cta_words = count_vietnamese_words(cta_text)
    total_words = hook_words + body_words + cta_words

    # Speaking rate benchmarks: Real voice ~3.9 words/s, TTS @1.15x ~4.2 words/s
    est_real_sec = round(total_words / 3.9, 1) if total_words else 0.0
    est_tts_sec = round(total_words / 4.2, 1) if total_words else 0.0
    est_hook_sec = round(hook_words / 4.0, 1) if hook_words else 0.0

    # 1. Hook pacing check (0-3s golden window)
    if hook_words > 15:
        issues.append(
            LintIssue(
                severity="WARNING",
                category="Nhịp đọc Hook (0–3s)",
                message=f"Câu Hook dài {hook_words} từ (~{est_hook_sec}s), vượt ngưỡng vàng 3 giây đầu (10–13 từ).",
                suggestion="Cắt gọn từ thừa để câu mở đầu dứt điểm trong ≤ 13 từ, đẩy chuyển động mạnh lên 0.1s đầu.",
            )
        )
    elif 0 < hook_words < 6:
        issues.append(
            LintIssue(
                severity="TIP",
                category="Nhịp đọc Hook (0–3s)",
                message=f"Câu Hook khá ngắn ({hook_words} từ). Đảm bảo đã kèm Text Overlay to rõ khóa ngữ cảnh sản phẩm.",
            )
        )

    # 2. Total duration check
    max_words_allowed = int(round(target_seconds * 4.3))
    min_words_expected = int(round(target_seconds * 2.5))
    if total_words > max_words_allowed:
        issues.append(
            LintIssue(
                severity="WARNING",
                category="Tổng thời lượng lời thoại",
                message=(
                    f"Tổng kịch bản {total_words} từ (ước tính đọc thật ~{est_real_sec}s, TTS 1.15x ~{est_tts_sec}s) "
                    f"dài hơn mục tiêu {target_seconds:.0f}s (tối đa nên ≤ {max_words_allowed} từ)."
                ),
                suggestion="Lược bớt tính từ hoa mỹ ở phần Body, ưu tiên câu đơn ≤ 12 từ để giữ nhịp cắt 1.5–2.5s.",
            )
        )
    elif 0 < total_words < min_words_expected and body_text.strip():
        issues.append(
            LintIssue(
                severity="TIP",
                category="Tổng thời lượng lời thoại",
                message=(
                    f"Tổng lời thoại {total_words} từ (~{est_real_sec}s) ngắn hơn khung {target_seconds:.0f}s — "
                    "rất hợp nếu bạn chủ định để khoảng thở nghe tiếng ASMR / thao tác sản phẩm thật."
                ),
            )
        )

    # 3. Text Overlay checks
    for idx, ov in enumerate(overlays or [], start=1):
        ov_words = count_vietnamese_words(ov)
        if ov_words > 9:
            issues.append(
                LintIssue(
                    severity="WARNING",
                    category="Text Overlay & Safe Zone",
                    message=f"Thẻ chữ #{idx} ('{ov[:40]}...') dài {ov_words} từ (> 9 từ) khiến người xem tắt tiếng không đọc kịp.",
                    suggestion="Rút gọn còn 4–8 từ/thẻ chữ, chia tối đa 2 dòng ngắn đặt trong vùng an toàn giữa màn hình.",
                )
            )

    # 4. Policy checks on combined text + overlays
    combined = "\n".join([hook_text, body_text, cta_text] + (overlays or []))

    if "meta_ads" in platforms_set or "fb_reels" in platforms_set:
        for pat, msg, sug in META_PERSONAL_ATTR_PATTERNS:
            if re.search(pat, combined, flags=re.IGNORECASE):
                issues.append(LintIssue("CRITICAL", "Chính sách Meta Ads", msg, sug))

    for pat, msg, sug in ABSOLUTE_CLAIM_PATTERNS + FAKE_UI_AND_SCARCITY_PATTERNS:
        if re.search(pat, combined, flags=re.IGNORECASE):
            issues.append(LintIssue("CRITICAL", "Chính sách Quảng cáo & Nội dung", msg, sug))

    if "tiktok" in platforms_set:
        for pat, msg, sug in TIKTOK_FORBIDDEN_REDIRECT_PATTERNS:
            if re.search(pat, combined, flags=re.IGNORECASE):
                issues.append(LintIssue("WARNING", "Quy chuẩn riêng TikTok", msg, sug))

    # 5. TTS compatibility checks
    if voice_mode in {"tts", "both"}:
        spoken_only = " ".join([hook_text, body_text, cta_text])
        for pat, msg in TTS_RAW_TOKEN_PATTERNS:
            if re.search(pat, spoken_only, flags=re.IGNORECASE):
                issues.append(
                    LintIssue(
                        severity="TIP",
                        category="Chuẩn hóa AI TTS / CapCut Voice",
                        message=msg,
                        suggestion="Dùng bản 'TTS-Ready' bên dưới (hoặc lệnh `tts-normalize`) khi dán vào CapCut Voice.",
                    )
                )
        # Check overly long clauses without comma/period (> 16 words continuously)
        clauses = re.split(r"[.,!?;:\n]+", spoken_only)
        long_clauses = [c.strip() for c in clauses if count_vietnamese_words(c) > 16]
        if long_clauses:
            issues.append(
                LintIssue(
                    severity="TIP",
                    category="Nhịp nghỉ AI TTS",
                    message=f"Có {len(long_clauses)} câu dài > 16 từ không có dấu phẩy ngắt hơi (VD: '{long_clauses[0][:48]}...').",
                    suggestion="Thêm dấu phẩy ',' sau mỗi 6–10 từ để giọng AI nghỉ tự nhiên 0.2s không bị đều đều.",
                )
            )

    critical_count = sum(1 for i in issues if i.severity == "CRITICAL")
    warning_count = sum(1 for i in issues if i.severity == "WARNING")
    if critical_count > 0:
        status = "CẦN SỬA NGAY TRƯỚC KHI QUAY / LÊN CAM (CÓ LỖI CHÍNH SÁCH)"
    elif warning_count > 0:
        status = "ĐẠT CƠ BẢN — NÊN TINH CHỈNH CẢNH BÁO ĐỂ TỐI ƯU HIỆU SUẤT"
    else:
        status = "AN TOÀN & CHUẨN NHỊP (SẴN SÀNG QUAY / DỰNG)"

    return {
        "status": status,
        "metrics": {
            "hook_words": hook_words,
            "body_words": body_words,
            "cta_words": cta_words,
            "total_words": total_words,
            "target_seconds": target_seconds,
            "estimated_hook_seconds": est_hook_sec,
            "estimated_real_voice_seconds": est_real_sec,
            "estimated_tts_115x_seconds": est_tts_sec,
        },
        "tts_ready_preview": {
            "hook": normalize_for_tts(hook_text) if hook_text else "",
            "body": normalize_for_tts(body_text) if body_text else "",
            "cta": normalize_for_tts(cta_text) if cta_text else "",
        },
        "issues": [
            {
                "severity": i.severity,
                "category": i.category,
                "message": i.message,
                "suggestion": i.suggestion,
            }
            for i in issues
        ],
    }


def parse_markdown_script(raw_text: str) -> Tuple[str, str, str, List[str]]:
    """Extract Hook, Body, CTA, and Text Overlays heuristically from a markdown/plain script."""
    overlays: List[str] = []
    for m in re.finditer(r"(?:\[TEXT\]|Text\s*Overlay)\s*[:\-]\s*(.+)", raw_text, flags=re.IGNORECASE):
        overlays.append(m.group(1).strip().strip('"“”*`'))

    # Remove overlay lines before splitting spoken text if tagged explicitly
    lines = [
        ln for ln in raw_text.splitlines()
        if not re.match(r"^\s*(?:[-*]\s*)?(?:\[TEXT\]|Text\s*Overlay)\s*[:\-]", ln, flags=re.IGNORECASE)
    ]

    section = "body"
    buckets = {"hook": [], "body": [], "cta": []}
    for ln in lines:
        stripped = ln.strip()
        if not stripped or stripped.startswith("```"):
            continue
        lower = strip_accents(stripped)
        if re.match(r"^(?:#+\s*|[-*]\s*\**)?(?:hook|0\s*[-–]\s*3\s*s|mo\s+dau)\b", lower):
            section = "hook"
            after = re.sub(r"^[^:]+:\s*", "", stripped)
            if after != stripped:
                buckets[section].append(after)
            continue
        if re.match(r"^(?:#+\s*|[-*]\s*\**)?(?:body|than\s+bai|demo|proof|3\s*[-–]\s*\d+\s*s)\b", lower):
            section = "body"
            after = re.sub(r"^[^:]+:\s*", "", stripped)
            if after != stripped:
                buckets[section].append(after)
            continue
        if re.match(r"^(?:#+\s*|[-*]\s*\**)?(?:cta|ket\s+bai|loi\s+keu\s+goi|\d+\s*[-–]\s*30\s*s)\b", lower):
            section = "cta"
            after = re.sub(r"^[^:]+:\s*", "", stripped)
            if after != stripped:
                buckets[section].append(after)
            continue
        if stripped.startswith("#") or stripped.startswith("|---"):
            continue
        buckets[section].append(stripped)

    # Fallback: if everything landed in body, treat first sentence as hook & last sentence as cta
    if not buckets["hook"] and not buckets["cta"] and buckets["body"]:
        full = " ".join(buckets["body"])
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", full) if s.strip()]
        if len(sentences) >= 3:
            return sentences[0], " ".join(sentences[1:-1]), sentences[-1], overlays

    return (
        " ".join(buckets["hook"]).strip(),
        " ".join(buckets["body"]).strip(),
        " ".join(buckets["cta"]).strip(),
        overlays,
    )


# ---------------------------------------------------------------------------
# Batch Creative ID & Grouped Home Filming Shotlist Planner
# ---------------------------------------------------------------------------

DEFAULT_HOOK_ARCHETYPES = [
    ("h1_pain", "H1 — Nỗi đau / Bất tiện trực diện", "Cận cảnh tình huống bất tiện thật ở nhà, tay gạt ra & đặt sản phẩm vào xử lý ngay ở giây 1.8"),
    ("h2_demo", "H2 — Demo cực hạn / ASMR trực quan", "Bấm nút / đổ thử / kéo 1 đường sắc nét ngay 0.1s đầu kèm âm thanh thật rõ nét"),
    ("h3_truth", "H3 — Bóc sự thật / Kiểm chứng sau 7 ngày", "Rạch hộp / lật soi cận cảnh khớp nối & chất liệu thật dưới ánh sáng thường"),
    ("h4_value", "H4 — Neo giá & Trải đủ bộ phụ kiện", "Flat-lay trải nhanh toàn bộ sản phẩm + phụ kiện đi kèm ngay ngắn trên bàn"),
    ("h5_ab", "H5 — Đối chứng trực quan Cách cũ vs Mới", "Đặt song song món cũ cồng kềnh (trái) và sản phẩm mới gọn nhẹ (phải), thao tác so tốc độ"),
]


def build_production_plan(
    product_name: str,
    slug: Optional[str],
    filming_mode: str,
    voice_mode: str,
    dest_mode: str,
    platforms: List[str],
    num_hooks: int,
    usps: List[str],
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """Generate standardized sub_id3 Creative IDs and grouped Home Filming Shotlist rows."""
    prod_token = sanitize_subid_token(slug or product_name, max_len=14)
    mode_token = "pov" if filming_mode == "pov" else "ugc"
    hooks_selected = DEFAULT_HOOK_ARCHETYPES[: max(1, min(num_hooks, len(DEFAULT_HOOK_ARCHETYPES)))]

    creatives: List[Dict[str, str]] = []
    for idx, (h_code, h_label, h_visual) in enumerate(hooks_selected, start=1):
        # Strictly underscore-only, <= 40 chars for Shopee sub_id3
        cid = sanitize_subid_token(f"{prod_token}_{h_code}_{mode_token}", max_len=40)
        creatives.append(
            {
                "index": f"V{idx:02d}",
                "creative_id_subid3": cid,
                "export_filename": f"{cid}.mp4",
                "hook_group": h_label,
                "hook_opener_0_3s": h_visual,
                "filming_mode": "POV Giấu mặt (Tay + Sản phẩm)" if filming_mode == "pov" else "UGC Lộ mặt + B-roll đè",
            }
        )

    usp1 = usps[0] if len(usps) > 0 else "Công năng chính giải quyết vấn đề nhanh gọn"
    usp2 = usps[1] if len(usps) > 1 else "Thiết kế thông minh / chất liệu chắc chắn dễ vệ sinh"

    # Grouped by Camera Setup (Lượt bấm máy) so user films once in ~35-45 mins
    shotlist: List[Dict[str, str]] = [
        {
            "batch_order": "Lượt 1 — Bàn phẳng (Top-down / 45° cố định)",
            "shot_code": "S01_FLATLAY",
            "used_in": "Hook H3, Hook H4 & Proof P1",
            "camera_angle": "Top-down 90° hoặc POV 45° trên bàn sáng",
            "action": f"Rạch hộp & trải đều toàn bộ bộ sản phẩm '{product_name}' + phụ kiện đi kèm",
            "raw_duration": "5–6s",
            "done": "[ ]",
        },
        {
            "batch_order": "Lượt 1 — Bàn phẳng (Top-down / 45° cố định)",
            "shot_code": "S02_COMPARE_AB",
            "used_in": "Hook H5 (So sánh A vs B)",
            "camera_angle": "POV 45° trên bàn",
            "action": "Đặt món đồ cũ bất tiện bên trái, đặt sản phẩm mới bên phải rồi gạt món cũ ra ngoài khung",
            "raw_duration": "4–5s",
            "done": "[ ]",
        },
        {
            "batch_order": "Lượt 1 — Bàn phẳng (Top-down / 45° cố định)",
            "shot_code": "S03_CTA_CLEAN",
            "used_in": "Đoạn kết CTA (Dùng chung FB Ads / Shopee Video / TikTok)",
            "camera_angle": "POV 45° giữ sản phẩm ở chính giữa vùng an toàn",
            "action": "Tay cầm sản phẩm xoay nhẹ khoe tổng thể đẹp nhất (chừa trống 29% đáy màn hình cho chữ & nút CTA)",
            "raw_duration": "5–6s",
            "done": "[ ]",
        },
        {
            "batch_order": "Lượt 2 — Cận cảnh Macro 15cm (Khóa AE/AF)",
            "shot_code": "S04_MACRO_DETAIL",
            "used_in": "Body Demo & Proof độ hoàn thiện",
            "camera_angle": "Macro cách 12–18cm, khóa nét AE/AF",
            "action": f"Soi cận chất liệu, khớp nối, nút bấm / chi tiết ăn tiền ({usp2})",
            "raw_duration": "6–8s",
            "done": "[ ]",
        },
        {
            "batch_order": "Lượt 3 — Góc thực chiến (QUAY CẢNH BẨN/LỖI TRƯỚC!)",
            "shot_code": "S05_PROBLEM_BEFORE",
            "used_in": "Hook H1 (Nỗi đau trực diện)",
            "camera_angle": "POV cầm tay tại vị trí dùng thật (bếp / sàn / bàn làm việc)",
            "action": "Quay cận tình huống bừa bộn / vết bẩn / bất tiện TRƯỚC KHI dọn, tay đặt mạnh sản phẩm vào ở giây thứ 2",
            "raw_duration": "4–5s",
            "done": "[ ]",
        },
        {
            "batch_order": "Lượt 3 — Góc thực chiến (QUAY CẢNH BẨN/LỖI TRƯỚC!)",
            "shot_code": "S06_HERO_ACTION",
            "used_in": "Hook H2 (ASMR Demo) & Body Demo USP #1",
            "camera_angle": "POV 45° góc thực chiến (tắt quạt để thu tiếng thật ASMR)",
            "action": f"Thao tác trực tiếp xử lý gọn trong 1 đường kéo / 1 lần bấm ({usp1}) — quay cả góc vừa và góc cận",
            "raw_duration": "8–10s",
            "done": "[ ]",
        },
        {
            "batch_order": "Lượt 3 — Góc thực chiến (QUAY CẢNH BẨN/LỖI TRƯỚC!)",
            "shot_code": "S07_AFTER_RESULT",
            "used_in": "Proof P2 (Kết quả thực tế)",
            "camera_angle": "POV lia nhẹ ngang góc vừa xử lý xong",
            "action": "Cho thấy góc nhà / kết quả sạch đẹp, gọn gàng ngay sau khi dùng sản phẩm",
            "raw_duration": "4–5s",
            "done": "[ ]",
        },
    ]

    if filming_mode == "ugc":
        shotlist.append(
            {
                "batch_order": "Lượt 4 — Góc Selfie Lộ Mặt (Cạnh cửa sổ 45°)",
                "shot_code": "S08_UGC_HOOKS_CTA",
                "used_in": "5 câu mở đầu Hook (0–3s) + 2 câu kết CTA",
                "camera_angle": "Tripod ngang tầm mắt cạnh cửa sổ, cầm sản phẩm ngang vai",
                "action": (
                    "Đọc liên tiếp từng câu Hook 1..5 (mỗi câu 10–13 từ, nghỉ 2s giữa các câu) + "
                    "1 câu CTA cho FB Ads/Shopee + 1 câu CTA sạch chữ sàn cho TikTok"
                ),
                "raw_duration": "35–45s (cắt tách trên CapCut)",
                "done": "[ ]",
            }
        )

    return creatives, shotlist


def render_plan_markdown(
    product_name: str,
    filming_mode: str,
    voice_mode: str,
    dest_mode: str,
    platforms: List[str],
    creatives: List[Dict[str, str]],
    shotlist: List[Dict[str, str]],
) -> str:
    """Format the production plan & grouped shotlist as clean Markdown."""
    mode_label = "POV Giấu mặt (Tay + Sản phẩm)" if filming_mode == "pov" else "UGC Lộ mặt + B-roll đè"
    voice_label = {
        "real": "Thu âm giọng thật bằng điện thoại",
        "tts": "Giọng đọc AI (TTS / CapCut Voice @ 1.12x–1.20x)",
        "both": "Linh hoạt Giọng thật + Bản chuẩn hóa AI TTS / CapCut Voice",
    }.get(voice_mode, voice_mode)
    dest_label = "Bridge Page (Nút Tìm hiểu thêm / InitiateCheckout)" if dest_mode == "bridge" else "Direct Link Shopee (Nút Mua ngay + SubID)"

    lines = [
        f"# Kế Hoạch Sản Xuất Lô Video 9:16 — {product_name}",
        "",
        f"- **Chế độ quay tại nhà**: `{mode_label}`",
        f"- **Chế độ giọng đọc**: `{voice_label}`",
        f"- **Đích Paid Ads**: `{dest_label}`",
        f"- **Nền tảng xuất bản**: `{', '.join(platforms)}`",
        "",
        "## 1. Bảng Mã Định Danh Creative (Chuẩn `sub_id3` / `utm_content` — Không dấu gạch ngang)",
        "",
        "| Biến thể | Mã `ad.name` / `sub_id3` | Tên file xuất CapCut | Nhóm Hook (0–3s) | Khung hình 0.1s đầu tiên |",
        "|---|---|---|---|---|",
    ]
    for c in creatives:
        lines.append(
            f"| `{c['index']}` | `{c['creative_id_subid3']}` | `{c['export_filename']}` | {c['hook_group']} | {c['hook_opener_0_3s']} |"
        )

    lines.extend(
        [
            "",
            "## 2. Shotlist Gom Cảnh Quay 1 Buổi Tại Nhà (~35–45 phút)",
            "",
            "| Lượt bấm máy | Mã cảnh | Dùng cho đoạn | Góc máy | Hành động cần quay | Thời lượng gốc | Đã quay |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for s in shotlist:
        lines.append(
            f"| {s['batch_order']} | `{s['shot_code']}` | {s['used_in']} | {s['camera_angle']} | {s['action']} | {s['raw_duration']} | {s['done']} |"
        )

    if "tiktok" in platforms:
        lines.extend(
            [
                "",
                "> **Lưu ý xuất đa nền tảng (TikTok Safe Export)**: Khi xuất bản đăng TikTok, hãy bật track âm thanh & chữ `CTA-TikTok` (4 giây cuối không nhắc chữ *Shopee / sàn cam / giỏ cam*) để không bị bóp hiển thị hoặc vi phạm điều hướng nền tảng ngoài.",
            ]
        )

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def cmd_lint(args: argparse.Namespace) -> int:
    hook, body, cta = args.hook or "", args.body or "", args.cta or ""
    overlays: List[str] = list(args.overlay or [])

    if args.input:
        in_path = Path(args.input)
        raw = in_path.read_text(encoding="utf-8")
        if in_path.suffix.lower() == ".json":
            data = json.loads(raw)
            hook = data.get("hook", hook)
            body = data.get("body", body)
            cta = data.get("cta", cta)
            overlays.extend(data.get("overlays", []))
        else:
            p_hook, p_body, p_cta, p_ov = parse_markdown_script(raw)
            hook = hook or p_hook
            body = body or p_body
            cta = cta or p_cta
            overlays.extend(p_ov)

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]
    report = lint_script_text(
        hook_text=hook,
        body_text=body,
        cta_text=cta,
        overlays=overlays,
        platforms=platforms,
        target_seconds=args.target_seconds,
        voice_mode=args.voice,
    )

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        m = report["metrics"]
        print(f"=== KẾT QUẢ KIỂM TRA KỊCH BẢN VIDEO 9:16 ===")
        print(f"Trạng thái : {report['status']}")
        print(
            f"Độ dài từ  : Tổng {m['total_words']} từ "
            f"(Hook: {m['hook_words']} | Body: {m['body_words']} | CTA: {m['cta_words']})"
        )
        print(
            f"Thời lượng : Hook ~{m['estimated_hook_seconds']}s | "
            f"Giọng thật ~{m['estimated_real_voice_seconds']}s | "
            f"AI TTS (1.15x) ~{m['estimated_tts_115x_seconds']}s (Mục tiêu: {m['target_seconds']:.0f}s)"
        )
        if report["issues"]:
            print("\n--- Các điểm cần lưu ý ---")
            for idx, iss in enumerate(report["issues"], start=1):
                print(f"{idx}. [{iss['severity']}] ({iss['category']}) {iss['message']}")
                if iss["suggestion"]:
                    print(f"   -> Gợi ý: {iss['suggestion']}")
        else:
            print("\nKhông phát hiện lỗi nhịp đọc hay vi phạm chính sách nền tảng.")

        if args.voice in {"tts", "both"} and m["total_words"] > 0:
            print("\n--- Bản chuẩn hóa nạp AI TTS / CapCut Voice ---")
            if report["tts_ready_preview"]["hook"]:
                print(f"[HOOK TTS]: {report['tts_ready_preview']['hook']}")
            if report["tts_ready_preview"]["body"]:
                print(f"[BODY TTS]: {report['tts_ready_preview']['body']}")
            if report["tts_ready_preview"]["cta"]:
                print(f"[CTA TTS] : {report['tts_ready_preview']['cta']}")

    has_critical = any(i["severity"] == "CRITICAL" for i in report["issues"])
    return 2 if (args.strict and has_critical) else 0


def cmd_tts_normalize(args: argparse.Namespace) -> int:
    if args.input:
        raw = Path(args.input).read_text(encoding="utf-8")
    elif args.text:
        raw = args.text
    else:
        raw = sys.stdin.read()

    normalized = normalize_for_tts(raw)
    print(normalized)
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]
    usps = [u.strip() for u in (args.usps or "").split("|") if u.strip()]

    creatives, shotlist = build_production_plan(
        product_name=args.product,
        slug=args.slug,
        filming_mode=args.filming_mode,
        voice_mode=args.voice,
        dest_mode=args.dest,
        platforms=platforms,
        num_hooks=args.hooks,
        usps=usps,
    )

    md = render_plan_markdown(
        product_name=args.product,
        filming_mode=args.filming_mode,
        voice_mode=args.voice,
        dest_mode=args.dest,
        platforms=platforms,
        creatives=creatives,
        shotlist=shotlist,
    )

    if args.output_md:
        out_md = Path(args.output_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md, encoding="utf-8")
        print(f"Đã lưu kế hoạch sản xuất Markdown tại: {out_md}")
    else:
        print(md)

    if args.output_csv:
        out_csv = Path(args.output_csv)
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["batch_order", "shot_code", "used_in", "camera_angle", "action", "raw_duration", "done"],
            )
            writer.writeheader()
            writer.writerows(shotlist)
        print(f"Đã xuất bảng Shotlist CSV (mở tốt trên Excel / Google Sheets / Notion): {out_csv}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Short Video Script Factory Helper (Pacing, TTS Normalizer, Policy QA & Shotlist Planner)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. lint
    p_lint = sub.add_parser("lint", help="Kiểm tra số từ/giây, Text Overlay, AI TTS & Chính sách Meta/Shopee/TikTok")
    p_lint.add_argument("--input", "-i", help="Đường dẫn file kịch bản (.md, .txt, .json)")
    p_lint.add_argument("--hook", help="Lời thoại đoạn Hook (0–3s)")
    p_lint.add_argument("--body", help="Lời thoại đoạn Thân bài (Demo + Proof)")
    p_lint.add_argument("--cta", help="Lời thoại đoạn Kết (CTA)")
    p_lint.add_argument("--overlay", action="append", help="Các dòng chữ Text Overlay trên màn hình (lặp lại cờ này)")
    p_lint.add_argument(
        "--platforms",
        default="meta_ads,fb_reels,shopee_video,tiktok",
        help="Danh sách nền tảng kiểm tra, phân tách dấu phẩy (meta_ads,fb_reels,shopee_video,tiktok hoặc all)",
    )
    p_lint.add_argument("--target-seconds", type=float, default=25.0, help="Thời lượng video mục tiêu (giây, mặc định 25)")
    p_lint.add_argument("--voice", choices=["real", "tts", "both"], default="both", help="Chế độ thu âm giọng đọc")
    p_lint.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    p_lint.add_argument("--strict", action="store_true", help="Trả mã lỗi exit 2 nếu có vi phạm CRITICAL")
    p_lint.set_defaults(func=cmd_lint)

    # 2. tts-normalize
    p_tts = sub.add_parser("tts-normalize", help="Chuẩn hóa số tiền, đơn vị & dấu ngắt nhịp cho AI TTS / CapCut Voice")
    p_tts.add_argument("--text", "-t", help="Chuỗi văn bản lời thoại cần chuẩn hóa")
    p_tts.add_argument("--input", "-i", help="File văn bản lời thoại đầu vào")
    p_tts.set_defaults(func=cmd_tts_normalize)

    # 3. plan
    p_plan = sub.add_parser("plan", help="Sinh mã định danh Creative chuẩn sub_id3 & Shotlist gom cảnh quay 1 buổi")
    p_plan.add_argument("--product", required=True, help="Tên sản phẩm Shopee")
    p_plan.add_argument("--slug", help="Mã rút gọn sản phẩm (VD: sp01_caylaunha)")
    p_plan.add_argument(
        "--filming-mode",
        choices=["pov", "ugc"],
        default="pov",
        help="Chế độ quay tại nhà: pov (giấu mặt: tay + sản phẩm — mặc định) hoặc ugc (lộ mặt + B-roll)",
    )
    p_plan.add_argument("--voice", choices=["real", "tts", "both"], default="both", help="Chế độ giọng đọc")
    p_plan.add_argument("--dest", choices=["bridge", "direct"], default="bridge", help="Đích Paid Ads: bridge hoặc direct")
    p_plan.add_argument(
        "--platforms",
        default="meta_ads,fb_reels,shopee_video,tiktok",
        help="Các kênh phân phối mục tiêu",
    )
    p_plan.add_argument("--hooks", type=int, default=5, help="Số lượng biến thể Hook 0–3s (3–5, mặc định 5)")
    p_plan.add_argument("--usps", help="Các USP chính ngăn cách bởi dấu '|' (VD: 'Tự vắt khô 95%|Khớp xoay 360 độ')")
    p_plan.add_argument("--output-md", help="Lưu bảng kế hoạch sản xuất ra file Markdown")
    p_plan.add_argument("--output-csv", help="Xuất bảng Shotlist gom cảnh ra file CSV")
    p_plan.set_defaults(func=cmd_plan)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
