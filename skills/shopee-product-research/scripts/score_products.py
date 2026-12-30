#!/usr/bin/env python3
"""Shopee Affiliate Product Scoring & Break-even Calculator.

Supports both Paid Ads (Facebook Ads) and Organic (Reels / Shopee Video) modes,
single-product audit via CLI flags, and batch CSV/JSON ranking (compatible with
Vietnamese exports from ShopeeAnalytics.com and Shopee Affiliate Portal).

Zero external dependencies (Python 3.9+ standard library only).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Normalization & Vietnamese format parsers
# ---------------------------------------------------------------------------

def strip_accents(text: str) -> str:
    """Lowercase and strip Vietnamese diacritics for flexible header/keyword matching."""
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower().strip()


def parse_vnd(value: Any) -> Optional[float]:
    """Parse Vietnamese currency strings like '179.000đ', '250k', '1,2 tr', '249000'."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return None if math.isnan(value) else float(value)
    raw = str(value).strip()
    if not raw or raw in {"-", "—", "…", "N/A", "n/a", "null", "None", "UNKNOWN"}:
        return None

    s = strip_accents(raw)
    # Remove currency labels and whitespace noise
    s = re.sub(r"(vnd|vnđ|d\b|đ)", "", s).strip()

    # Handle range like "150.000 - 250.000" -> take first price (note: caller may inspect)
    if " - " in s:
        s = s.split(" - ")[0].strip()

    # Multiplier suffixes: tr / trieu / m / k
    mult = 1.0
    if re.search(r"(trieu|tr|m)\b", s):
        mult = 1_000_000.0
        s = re.sub(r"(trieu|tr|m)\b", "", s).strip()
    elif re.search(r"k\b", s):
        mult = 1_000.0
        s = re.sub(r"k\b", "", s).strip()

    # Extract first numeric token (ignore trailing discount like "-30%")
    m = re.search(r"[0-9][0-9.,]*", s)
    if not m:
        return None
    num_str = m.group(0)

    if mult > 1.0:
        # e.g., "1,2 tr" or "1.5k" -> comma or dot is decimal separator
        num_str = num_str.replace(",", ".")
        try:
            return float(num_str) * mult
        except ValueError:
            return None

    # Standard VND integer formatting: dots as thousand separators (e.g. 179.000 or 1.100.000)
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", num_str):
        num_str = num_str.replace(".", "")
    elif re.fullmatch(r"\d{1,3}(,\d{3})+", num_str):
        num_str = num_str.replace(",", "")
    else:
        num_str = num_str.replace(",", ".")

    try:
        return float(num_str)
    except ValueError:
        return None


def parse_percent(value: Any) -> Optional[float]:
    """Parse percentage strings like '12,5%', '12.5', '10%'."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return None if math.isnan(value) else float(value)
    raw = str(value).strip()
    if not raw or raw in {"-", "—", "…", "N/A", "n/a", "null", "None", "UNKNOWN"}:
        return None
    m = re.search(r"-?\d+(?:[.,]\d+)?", raw)
    if not m:
        return None
    try:
        return float(m.group(0).replace(",", "."))
    except ValueError:
        return None


def parse_int_count(value: Any) -> Optional[int]:
    """Parse sales count strings like '+767', '10.000', '1 tr', '400k', 'tổng 20.000'."""
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return None if math.isnan(value) else int(round(value))
    raw = str(value).strip()
    if not raw or raw in {"-", "—", "…", "N/A", "n/a", "null", "None", "UNKNOWN"}:
        return None
    s = strip_accents(raw)
    s = s.replace("+", " ")
    # Match number with optional unit
    m = re.search(r"(\d+(?:[.,]\d+)*)\s*(trieu|tr|k|m)?", s)
    if not m:
        return None
    num_str, unit = m.group(1), m.group(2)
    if unit in {"trieu", "tr", "m"}:
        val = float(num_str.replace(",", ".")) * 1_000_000
        return int(round(val))
    if unit == "k":
        val = float(num_str.replace(",", ".")) * 1_000
        return int(round(val))
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", num_str):
        return int(num_str.replace(".", ""))
    if re.fullmatch(r"\d{1,3}(,\d{3})+", num_str):
        return int(num_str.replace(",", ""))
    try:
        return int(round(float(num_str.replace(",", "."))))
    except ValueError:
        return None


def parse_rating(value: Any) -> Optional[float]:
    """Parse rating strings like '★ 4.9', '4,8', '5.0/5'."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return None if math.isnan(value) else float(value)
    raw = str(value).strip()
    if not raw or raw in {"-", "—", "…", "N/A", "n/a", "null", "None", "UNKNOWN"}:
        return None
    m = re.search(r"([0-5](?:[.,]\d+)?)", raw)
    if not m:
        return None
    val = float(m.group(1).replace(",", "."))
    return val if 0.0 <= val <= 5.0 else None


def parse_bool(value: Any) -> Optional[bool]:
    """Parse boolean strings like 'true', 'có', 'yes', '1', 'false', 'không'."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    s = strip_accents(str(value))
    if s in {"1", "true", "yes", "co", "y", "x"}:
        return True
    if s in {"0", "false", "no", "khong", "n"}:
        return False
    return None


def detect_shop_type(shop_type_raw: Any, shop_name: str = "", product_name: str = "") -> str:
    """Normalize shop type into: mall | preferred_plus | preferred | normal | unknown."""
    combined_explicit = strip_accents(str(shop_type_raw or ""))
    if combined_explicit:
        if "mall" in combined_explicit or "official" in combined_explicit:
            return "mall"
        if "yeu thich+" in combined_explicit or "preferred+" in combined_explicit or "preferred_plus" in combined_explicit or "yt+" in combined_explicit:
            return "preferred_plus"
        if "yeu thich" in combined_explicit or "preferred" in combined_explicit or "yt" == combined_explicit:
            return "preferred"
        if "thuong" in combined_explicit or "normal" in combined_explicit:
            return "normal"

    # Fallback heuristic from shop_name / product_name (common in ShopeeAnalytics tables)
    combined_name = strip_accents(f"{shop_name} {product_name}")
    if re.search(r"\bmall\b", combined_name) or "official store" in combined_name or "flagship" in combined_name:
        return "mall"
    if "yeu thich+" in combined_name or "preferred+" in combined_name:
        return "preferred_plus"
    if "yeu thich" in combined_name:
        return "preferred"
    return "unknown"


def normalize_price_position(raw: Any) -> str:
    """Normalize 90-day price position into: low | mid | high | unknown."""
    if raw is None:
        return "unknown"
    s = strip_accents(str(raw))
    if not s or s in {"-", "—", "…", "n/a", "unknown"}:
        return "unknown"
    if any(k in s for k in ("thap", "day", "low", "tot", "re")):
        return "low"
    if any(k in s for k in ("trung", "mid", "tb", "on")):
        return "mid"
    if any(k in s for k in ("cao", "dinh", "high", "dat")):
        return "high"
    # If numeric discount like "-35%" is supplied in price position
    pct = parse_percent(s)
    if pct is not None:
        if pct <= -25:
            return "low"
        if pct <= -10:
            return "mid"
        return "high"
    return "unknown"


def default_return_rate(category: str) -> float:
    """Return category-based cancellation/return reserve rate (0.10 to 0.22)."""
    c = strip_accents(category or "")
    if any(k in c for k in ("thoi trang", "quan ao", "giay dep", "fashion", "vay", "ao")):
        return 0.22
    if any(k in c for k in ("dien tu", "laptop", "may tinh", "dien thoai", "camera", "flycam", "gaming", "de vo")):
        return 0.18
    if any(k in c for k in ("thuc pham", "do uong", "food", "me & be", "me va be", "van phong pham", "sach")):
        return 0.10
    return 0.15


def normalize_policy_risk(raw: Any, name: str = "", category: str = "") -> str:
    """Return low | medium | high. Uses explicit value if given, else light heuristic."""
    s = strip_accents(str(raw or ""))
    if s in {"low", "thap", "an toan", "safe"}:
        return "low"
    if s in {"medium", "med", "trung binh", "can sua", "warning"}:
        return "medium"
    if s in {"high", "cao", "nguy hiem", "block"}:
        return "high"

    text = strip_accents(f"{name} {category}")
    high_terms = (
        "giam can", "tan mo", "tri dut diem", "chua benh", "thuoc ", "replica",
        "super fake", "rep 1:1", "tang chieu cao", "sinh ly", "kich duc",
    )
    if any(t in text for t in high_terms):
        return "high"
    med_terms = (
        "tri mun", "tri nam", "trang da cap toc", "thuc pham chuc nang",
        "vien uong", "chong gu", "hut mun", "retinol",
    )
    if any(t in text for t in med_terms):
        return "medium"
    return "low"


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class ProductInput:
    name: str
    category: str = ""
    shop_name: str = ""
    shop_type: str = "unknown"
    price: Optional[float] = None
    commission_pct: Optional[float] = None
    max_commission_vnd: Optional[float] = None
    return_rate: Optional[float] = None
    rating: Optional[float] = None
    sold_30d: Optional[int] = None
    sold_24h: Optional[int] = None
    sold_total: Optional[int] = None
    price_position_90d: str = "unknown"
    has_video: Optional[bool] = None
    visual_score: Optional[int] = None  # 1..5
    policy_risk: str = "low"            # low | medium | high
    url: str = ""


@dataclass
class ModeEvaluation:
    mode: str
    score: float
    verdict: str  # GO | TEST THẬN TRỌNG | NO-GO
    provisional: bool
    evidence_coverage_pct: float
    hard_kills: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    pillar_scores: Dict[str, float] = field(default_factory=dict)
    tracking_recommendation: str = ""


@dataclass
class ProductReport:
    product: ProductInput
    return_rate_used: float
    gross_theoretical: Optional[float]
    gross_actual: Optional[float]
    cap_applied: bool
    cap_loss_pct: float
    net_commission: Optional[float]
    paid_cpc_table: Dict[str, Dict[str, float]]  # cvr_label -> {breakeven_cpc, target_cpc}
    organic_metrics: Dict[str, Dict[str, float]]  # cvr_label -> {epc, rev_1k_clicks, rev_10k_views}
    missing_fields: List[str]
    paid: Optional[ModeEvaluation] = None
    organic: Optional[ModeEvaluation] = None
    cross_mode_note: str = ""


# ---------------------------------------------------------------------------
# Scoring & Unit Economics Engine
# ---------------------------------------------------------------------------

def evaluate_product(
    p: ProductInput,
    mode: str = "both",
    target_roas: float = 1.8,
    min_net_commission_paid: float = 15_000.0,
) -> ProductReport:
    ret_rate = p.return_rate if p.return_rate is not None else default_return_rate(p.category)

    gross_theoretical: Optional[float] = None
    gross_actual: Optional[float] = None
    cap_applied = False
    cap_loss_pct = 0.0
    net_comm: Optional[float] = None

    if p.price is not None and p.commission_pct is not None:
        gross_theoretical = p.price * (p.commission_pct / 100.0)
        if p.max_commission_vnd is not None and gross_theoretical > p.max_commission_vnd:
            gross_actual = p.max_commission_vnd
            cap_applied = True
            cap_loss_pct = ((gross_theoretical - gross_actual) / gross_theoretical) * 100.0 if gross_theoretical > 0 else 0.0
        else:
            gross_actual = gross_theoretical
        net_comm = gross_actual * (1.0 - ret_rate)

    paid_cpc_table: Dict[str, Dict[str, float]] = {}
    organic_metrics: Dict[str, Dict[str, float]] = {}

    if net_comm is not None:
        for cvr in (0.02, 0.03, 0.05, 0.08):
            label = f"{int(cvr * 100)}%"
            be_cpc = net_comm * cvr
            tgt_cpc = be_cpc / target_roas if target_roas > 0 else be_cpc
            paid_cpc_table[label] = {
                "breakeven_cpc": round(be_cpc, 1),
                "target_cpc": round(tgt_cpc, 1),
            }
        for cvr in (0.03, 0.05, 0.08):
            label = f"{int(cvr * 100)}%"
            epc = net_comm * cvr
            rev_1k = epc * 1000.0
            rev_10k_views = rev_1k * 0.3  # assumes 3% click-through rate to product link/cart
            organic_metrics[label] = {
                "epc": round(epc, 1),
                "rev_1k_clicks": round(rev_1k, 0),
                "rev_10k_views": round(rev_10k_views, 0),
            }

    # Evidence coverage across 6 core dimensions
    missing: List[str] = []
    if p.price is None:
        missing.append("price")
    if p.commission_pct is None:
        missing.append("commission_pct")
    if p.rating is None:
        missing.append("rating")
    if p.sold_30d is None:
        missing.append("sold_30d")
    if p.shop_type == "unknown":
        missing.append("shop_type")
    if p.visual_score is None:
        missing.append("visual_score")

    coverage = round(((6 - len(missing)) / 6.0) * 100.0, 1)
    provisional = coverage < 65.0

    # Shared anomaly checks
    common_kills: List[str] = []
    common_warnings: List[str] = []

    if p.rating is not None and p.rating < 4.7:
        common_kills.append(f"K1: Đánh giá thấp ({p.rating:.1f}★ < 4.7★)")
    if p.price is not None and p.price < 15_000:
        common_kills.append(f"K2: Giá quá thấp ({fmt_vnd(p.price)} < 15.000đ — nghi hàng quà tặng/mồi)")

    if p.sold_24h is not None and p.sold_24h >= 150:
        if p.sold_total is not None and p.sold_total > 0 and p.sold_24h > p.sold_total and (p.rating is None or p.rating < 4.7):
            common_kills.append(
                f"K2: Nghi buff đơn ảo (bán 24h +{p.sold_24h} > tổng bán {p.sold_total}, sao thấp)"
            )
        elif p.sold_30d is not None and p.sold_24h > p.sold_30d * 1.2:
            common_warnings.append(
                f"Cảnh báo đột biến đơn 24h (+{p.sold_24h} vs bán 30 ngày {p.sold_30d}) — kiểm tra review có ảnh thật để loại trừ buff đơn"
            )

    if p.commission_pct is not None and p.price is not None and p.price >= 500_000 and p.max_commission_vnd is None:
        common_warnings.append(
            "Giá ≥ 500k chưa nhập trần hoa hồng — bắt buộc kiểm tra trần hoa hồng/đơn trong Shopee Affiliate Portal"
        )
    if cap_applied and cap_loss_pct > 20.0:
        common_warnings.append(
            f"Dính trần hoa hồng Shopee (mất {cap_loss_pct:.0f}% so với hoa hồng lý thuyết)"
        )
    if p.price_position_90d == "high":
        common_warnings.append("Vị thế giá 90 ngày ở mức CAO — nguy cơ tụt CVR khi khách so giá")

    paid_eval: Optional[ModeEvaluation] = None
    organic_eval: Optional[ModeEvaluation] = None

    if mode in ("paid", "both"):
        paid_eval = _score_paid(
            p, net_comm, cap_applied, cap_loss_pct, ret_rate,
            coverage, provisional, common_kills, common_warnings, min_net_commission_paid,
        )
    if mode in ("organic", "both"):
        organic_eval = _score_organic(
            p, net_comm, coverage, provisional, common_kills, common_warnings,
        )

    # Cross-mode salvage recommendation
    cross_note = ""
    if paid_eval and paid_eval.verdict == "NO-GO":
        only_margin_kill = any(k.startswith("K3:") for k in paid_eval.hard_kills) and not any(
            k.startswith(("K1:", "K2:")) for k in paid_eval.hard_kills
        )
        org_check = organic_eval or _score_organic(
            p, net_comm, coverage, provisional, common_kills, common_warnings,
        )
        if only_margin_kill and org_check.score >= 70 and not org_check.hard_kills:
            cross_note = (
                f"Không đủ biên chạy FB Ads nhưng RẤT HỢP đẩy Organic "
                f"(điểm Organic: {org_check.score:.1f}/100 — {org_check.verdict})."
            )

    return ProductReport(
        product=p,
        return_rate_used=ret_rate,
        gross_theoretical=gross_theoretical,
        gross_actual=gross_actual,
        cap_applied=cap_applied,
        cap_loss_pct=cap_loss_pct,
        net_commission=net_comm,
        paid_cpc_table=paid_cpc_table,
        organic_metrics=organic_metrics,
        missing_fields=missing,
        paid=paid_eval,
        organic=organic_eval,
        cross_mode_note=cross_note,
    )


def _score_shop_trust(p: ProductInput) -> float:
    """Pillar 3 (20 pts) — shared by Paid Ads and Organic."""
    shop_pts = {
        "mall": 7.0,
        "preferred_plus": 6.0,
        "preferred": 4.0,
        "normal": 2.0,
        "unknown": 3.0,  # neutral conservative placeholder when unknown
    }[p.shop_type]

    if p.rating is None:
        rating_pts = 2.5
    elif p.rating >= 4.9:
        rating_pts = 5.0
    elif p.rating >= 4.8:
        rating_pts = 4.0
    elif p.rating >= 4.7:
        rating_pts = 2.0
    else:
        rating_pts = 0.0

    if p.sold_30d is None:
        sold_pts = 2.0
    elif p.sold_30d >= 1000:
        sold_pts = 5.0
    elif p.sold_30d >= 300:
        sold_pts = 4.0
    elif p.sold_30d >= 100:
        sold_pts = 3.0
    elif p.sold_30d >= 30:
        sold_pts = 2.0
    else:
        sold_pts = 1.0

    price_pos_pts = {"low": 3.0, "mid": 2.0, "unknown": 1.5, "high": 0.0}[p.price_position_90d]
    return min(20.0, shop_pts + rating_pts + sold_pts + price_pos_pts)


def _score_demand(p: ProductInput, max_pts: float) -> float:
    """Pillar 4 — Demand & Trend momentum scaled to max_pts (15 for Paid, 20 for Organic)."""
    ratio = 0.5  # neutral baseline if data missing
    if p.sold_24h is not None and p.sold_30d is not None:
        if p.sold_24h >= 100 and p.sold_30d >= 500:
            ratio = 1.0
        elif p.sold_24h >= 50 and p.sold_30d >= 200:
            ratio = 0.85
        elif p.sold_24h >= 20 or p.sold_30d >= 500:
            ratio = 0.7
        elif p.sold_30d >= 100:
            ratio = 0.55
        else:
            ratio = 0.35
    elif p.sold_30d is not None:
        if p.sold_30d >= 1000:
            ratio = 0.85
        elif p.sold_30d >= 300:
            ratio = 0.7
        elif p.sold_30d >= 100:
            ratio = 0.55
        else:
            ratio = 0.35
    elif p.sold_24h is not None:
        if p.sold_24h >= 100:
            ratio = 0.85
        elif p.sold_24h >= 40:
            ratio = 0.65
        else:
            ratio = 0.4
    return round(ratio * max_pts, 1)


def _score_visual(p: ProductInput, max_pts: float) -> float:
    """Pillar 2 — Visual & 9:16 Video hook potential (25 Paid, 35 Organic)."""
    if p.visual_score is not None:
        vs = max(1, min(5, int(p.visual_score)))
        paid_map = {5: 25.0, 4: 20.0, 3: 14.0, 2: 8.0, 1: 3.0}
        org_map = {5: 35.0, 4: 28.0, 3: 20.0, 2: 10.0, 1: 4.0}
        return paid_map[vs] if max_pts == 25.0 else org_map[vs]
    # Fallback when CSV has no manual visual_score yet: use has_video hint conservatively
    if p.has_video is True:
        return round(max_pts * 0.64, 1)
    if p.has_video is False:
        return round(max_pts * 0.48, 1)
    return round(max_pts * 0.56, 1)


def _score_paid(
    p: ProductInput,
    net_comm: Optional[float],
    cap_applied: bool,
    cap_loss_pct: float,
    ret_rate: float,
    coverage: float,
    provisional: bool,
    common_kills: List[str],
    common_warnings: List[str],
    min_net_commission_paid: float,
) -> ModeEvaluation:
    kills = list(common_kills)
    warnings = list(common_warnings)

    if net_comm is not None and net_comm < min_net_commission_paid:
        kills.append(
            f"K3: Hoa hồng ròng thấp ({fmt_vnd(net_comm)}/đơn < ngưỡng Paid Ads {fmt_vnd(min_net_commission_paid)})"
        )
    if p.policy_risk == "high":
        kills.append("K4: Rủi ro chính sách Meta CAO (dễ bị từ chối ads / khóa tài khoản)")

    # Pillar 1: Margin & AOV (30 pts)
    if net_comm is None:
        margin_pts = 15.0
        warnings.append("Thiếu giá hoặc % hoa hồng — chưa tính được biên hòa vốn Paid Ads")
    elif net_comm >= 40_000:
        margin_pts = 28.0
    elif net_comm >= 25_000:
        margin_pts = 24.0
    elif net_comm >= 20_000:
        margin_pts = 20.0
    elif net_comm >= 15_000:
        margin_pts = 14.0
    else:
        margin_pts = max(0.0, round((net_comm / 15_000.0) * 10.0, 1))

    if p.commission_pct is not None and p.commission_pct >= 12.0 and not cap_applied:
        margin_pts = min(30.0, margin_pts + 2.0)
    if cap_applied and cap_loss_pct > 20.0:
        margin_pts = max(0.0, margin_pts - 3.0)

    visual_pts = _score_visual(p, 25.0)
    trust_pts = _score_shop_trust(p)
    demand_pts = _score_demand(p, 15.0)

    # Pillar 5: Policy & Return safety (10 pts)
    policy_base = {"low": 7.0, "medium": 4.0, "high": 0.0}[p.policy_risk]
    ops_pts = 3.0 if ret_rate <= 0.15 else (2.0 if ret_rate <= 0.18 else 1.0)
    safety_pts = policy_base + ops_pts

    if p.policy_risk == "medium":
        warnings.append("Chính sách Meta mức TRUNG BÌNH — tránh câu từ thuộc tính cá nhân & Before–After nhạy cảm")

    total = round(margin_pts + visual_pts + trust_pts + demand_pts + safety_pts, 1)

    if kills:
        verdict = "NO-GO"
    elif total >= 75.0:
        verdict = "GO"
    elif total >= 60.0:
        verdict = "TEST THẬN TRỌNG"
    else:
        verdict = "NO-GO"

    if kills or net_comm is None or net_comm < min_net_commission_paid:
        tracking = "Không khuyến nghị chạy Paid Ads"
    elif net_comm >= 35_000:
        tracking = "Bridge Page + Meta Pixel & CAPI (tối ưu InitiateCheckout / OutboundClick)"
    else:
        tracking = "Direct Link + Shopee SubID (test đầu) → lên Bridge Page khi ra đơn đều"

    return ModeEvaluation(
        mode="paid",
        score=total,
        verdict=verdict,
        provisional=provisional,
        evidence_coverage_pct=coverage,
        hard_kills=kills,
        warnings=warnings,
        pillar_scores={
            "margin_aov_30": margin_pts,
            "visual_video_25": visual_pts,
            "shop_trust_20": trust_pts,
            "demand_trend_15": demand_pts,
            "policy_ops_10": safety_pts,
        },
        tracking_recommendation=tracking,
    )


def _score_organic(
    p: ProductInput,
    net_comm: Optional[float],
    coverage: float,
    provisional: bool,
    common_kills: List[str],
    common_warnings: List[str],
) -> ModeEvaluation:
    kills = list(common_kills)
    warnings = list(common_warnings)

    if p.commission_pct is not None and p.commission_pct < 3.0:
        kills.append(f"K6: % Hoa hồng quá thấp cho Organic ({p.commission_pct:.1f}% < 3%)")
    if net_comm is not None and net_comm < 3_000:
        kills.append(f"K6: Hoa hồng ròng quá thấp ({fmt_vnd(net_comm)}/đơn < 3.000đ)")

    # Pillar 1: Impulse Price + Commission % (20 pts)
    if p.price is None:
        price_pts = 4.0
    elif 50_000 <= p.price <= 220_000:
        price_pts = 8.0
    elif 30_000 <= p.price < 50_000 or 220_000 < p.price <= 400_000:
        price_pts = 6.5
    elif p.price > 400_000:
        price_pts = 4.5
    else:
        price_pts = 2.0

    if p.commission_pct is None:
        comm_pts = 4.0
    elif p.commission_pct >= 12.0:
        comm_pts = 8.0
    elif p.commission_pct >= 8.0:
        comm_pts = 6.0
    elif p.commission_pct >= 5.0:
        comm_pts = 4.0
    else:
        comm_pts = 2.0

    if net_comm is None:
        bonus_pts = 2.0
    elif net_comm >= 10_000:
        bonus_pts = 4.0
    elif net_comm >= 5_000:
        bonus_pts = 2.5
    else:
        bonus_pts = 1.0

    margin_pts = min(20.0, price_pts + comm_pts + bonus_pts)
    visual_pts = _score_visual(p, 35.0)
    trust_pts = _score_shop_trust(p)
    demand_pts = _score_demand(p, 20.0)
    safety_pts = {"low": 5.0, "medium": 3.5, "high": 1.0}[p.policy_risk]
    if p.policy_risk == "high":
        warnings.append(
            "Rủi ro chính sách nền tảng CAO — dễ bị bóp phân phối hoặc gỡ video trên Reels / Shopee Video"
        )

    total = round(margin_pts + visual_pts + trust_pts + demand_pts + safety_pts, 1)

    if kills:
        verdict = "NO-GO"
    elif total >= 75.0:
        verdict = "GO"
    elif total >= 60.0:
        verdict = "TEST THẬN TRỌNG"
    else:
        verdict = "NO-GO"

    tracking = "Gắn giỏ hàng Shopee Video / Link Reels Bio + SubID theo từng video"
    return ModeEvaluation(
        mode="organic",
        score=total,
        verdict=verdict,
        provisional=provisional,
        evidence_coverage_pct=coverage,
        hard_kills=kills,
        warnings=warnings,
        pillar_scores={
            "impulse_comm_20": margin_pts,
            "visual_video_35": visual_pts,
            "shop_trust_20": trust_pts,
            "demand_trend_20": demand_pts,
            "policy_ops_5": safety_pts,
        },
        tracking_recommendation=tracking,
    )


# ---------------------------------------------------------------------------
# CSV / JSON Loader
# ---------------------------------------------------------------------------

COLUMN_ALIASES: Dict[str, Tuple[str, ...]] = {
    "name": ("san pham", "ten san pham", "name", "product_name", "product", "title"),
    "category": ("nganh", "nganh hang", "danh muc", "category", "niche"),
    "shop_name": ("shop", "ten shop", "cua hang", "shop_name", "store"),
    "shop_type": ("loai shop", "shop_type", "mall", "badge"),
    "price": ("gia", "gia ban", "price", "aov", "gia_ban"),
    "commission_pct": ("hoa hong", "hoa hong affiliate", "commission", "commission_pct", "comm_pct", "xtra"),
    "max_commission_vnd": ("tran hoa hong", "max_commission", "max_commission_vnd", "cap"),
    "return_rate": ("ty le hoan", "return_rate", "cancel_rate"),
    "rating": ("danh gia", "sao", "rating", "stars"),
    "sold_30d": ("ban 30 ngay", "da ban 30 ngay", "sold_30d", "sales_30d", "luot ban 30 ngay"),
    "sold_24h": ("ban tang", "ban 24h", "sold_24h", "sales_24h", "tang 24h"),
    "sold_total": ("tong da ban", "tong ban", "sold_total", "historical_sold"),
    "price_position_90d": ("vi the gia 90 ngay", "vi the gia", "price_position_90d", "price_pos"),
    "has_video": ("co video", "has_video", "video"),
    "visual_score": ("visual_score", "diem visual", "visual"),
    "policy_risk": ("policy_risk", "rui ro policy", "meta_policy", "policy"),
    "url": ("url", "link", "link san pham", "product_url"),
}


def _map_row(raw_row: Dict[str, Any]) -> ProductInput:
    normalized_map: Dict[str, Any] = {strip_accents(str(k)): v for k, v in raw_row.items() if k is not None}

    def pick(field_name: str) -> Any:
        for alias in COLUMN_ALIASES[field_name]:
            if alias in normalized_map and str(normalized_map[alias]).strip() != "":
                return normalized_map[alias]
        # Partial substring match fallback for messy CSV headers
        for alias in COLUMN_ALIASES[field_name]:
            for col_k, col_v in normalized_map.items():
                if alias in col_k and str(col_v).strip() != "":
                    return col_v
        return None

    name = str(pick("name") or "Chưa có tên").strip()
    category = str(pick("category") or "").strip()
    shop_name = str(pick("shop_name") or "").strip()
    shop_type = detect_shop_type(pick("shop_type"), shop_name, name)
    price = parse_vnd(pick("price"))
    comm_pct = parse_percent(pick("commission_pct"))
    max_comm = parse_vnd(pick("max_commission_vnd"))
    ret_raw = parse_percent(pick("return_rate"))
    ret_rate = (ret_raw / 100.0) if (ret_raw is not None and ret_raw > 1.0) else ret_raw
    rating = parse_rating(pick("rating"))
    sold_30d = parse_int_count(pick("sold_30d"))
    sold_24h = parse_int_count(pick("sold_24h"))
    sold_total = parse_int_count(pick("sold_total"))
    price_pos = normalize_price_position(pick("price_position_90d"))
    has_video = parse_bool(pick("has_video"))
    vs_raw = parse_int_count(pick("visual_score"))
    visual_score = vs_raw if (vs_raw is not None and 1 <= vs_raw <= 5) else None
    policy_risk = normalize_policy_risk(pick("policy_risk"), name, category)
    url = str(pick("url") or "").strip()

    return ProductInput(
        name=name,
        category=category,
        shop_name=shop_name,
        shop_type=shop_type,
        price=price,
        commission_pct=comm_pct,
        max_commission_vnd=max_comm,
        return_rate=ret_rate,
        rating=rating,
        sold_30d=sold_30d,
        sold_24h=sold_24h,
        sold_total=sold_total,
        price_position_90d=price_pos,
        has_video=has_video,
        visual_score=visual_score,
        policy_risk=policy_risk,
        url=url,
    )


def load_products_from_file(path: Path) -> List[ProductInput]:
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {path}")
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        items = data.get("products", data) if isinstance(data, dict) else data
        return [_map_row(item) for item in items if isinstance(item, dict)]

    # CSV with delimiter sniffing
    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    return [_map_row(row) for row in reader if any(str(v or "").strip() for v in row.values())]


# ---------------------------------------------------------------------------
# Output formatters
# ---------------------------------------------------------------------------

def fmt_vnd(val: Optional[float]) -> str:
    if val is None:
        return "UNKNOWN"
    return f"{int(round(val)):,}đ".replace(",", ".")


def format_single_markdown(r: ProductReport, target_roas: float) -> str:
    p = r.product
    lines: List[str] = []
    lines.append(f"## Kết quả thẩm định: {p.name}")
    shop_label = p.shop_type.upper() if p.shop_type != "unknown" else "UNKNOWN"
    lines.append(
        f"- **Ngành**: {p.category or 'UNKNOWN'} | **Shop**: {p.shop_name or 'UNKNOWN'} (`{shop_label}`) | "
        f"**Sao**: {f'{p.rating:.1f}★' if p.rating is not None else 'UNKNOWN'} | "
        f"**Bán 30d**: {p.sold_30d if p.sold_30d is not None else 'UNKNOWN'} | "
        f"**Bán 24h**: {f'+{p.sold_24h}' if p.sold_24h is not None else 'UNKNOWN'}"
    )
    lines.append(
        f"- **Giá bán (AOV)**: {fmt_vnd(p.price)} | **Hoa hồng**: "
        f"{f'{p.commission_pct:.1f}%' if p.commission_pct is not None else 'UNKNOWN'} | "
        f"**Dự phòng hủy/hoàn**: {r.return_rate_used * 100:.0f}% | "
        f"**Hoa hồng ròng (Break-even CPA)**: **{fmt_vnd(r.net_commission)}**"
    )
    if r.cap_applied:
        lines.append(
            f"- **Trần hoa hồng**: ĐÃ ÁP DỤNG (Lý thuyết {fmt_vnd(r.gross_theoretical)} → Thực tế {fmt_vnd(r.gross_actual)}, mất {r.cap_loss_pct:.0f}%)"
        )
    if r.missing_fields:
        lines.append(f"- **Trường còn thiếu (`UNKNOWN`)**: `{', '.join(r.missing_fields)}`")

    if r.paid:
        prov = " *(TẠM TÍNH)*" if r.paid.provisional else ""
        lines.append("")
        lines.append(f"### 1. Chế độ Paid Ads (Facebook Ads): **{r.paid.score:.1f}/100 — {r.paid.verdict}**{prov}")
        lines.append(f"- **Đề xuất Tracking**: {r.paid.tracking_recommendation}")
        if r.paid.hard_kills:
            lines.append("- **Lỗi loại thẳng (Hard Kill)**:")
            for k in r.paid.hard_kills:
                lines.append(f"  - ❌ {k}")
        if r.paid.warnings:
            lines.append("- **Cảnh báo cần kiểm tra**:")
            for w in r.paid.warnings:
                lines.append(f"  - ⚠️ {w}")
        if r.paid_cpc_table:
            lines.append("")
            lines.append(f"| CVR trên Shopee | Break-even CPC | Target CPC (ROAS AFF ≥ {target_roas:.1f}x) |")
            lines.append("|---|---:|---:|")
            for cvr_label, vals in r.paid_cpc_table.items():
                lines.append(
                    f"| {cvr_label} | {fmt_vnd(vals['breakeven_cpc'])} | {fmt_vnd(vals['target_cpc'])} |"
                )

    if r.organic:
        prov = " *(TẠM TÍNH)*" if r.organic.provisional else ""
        lines.append("")
        lines.append(f"### 2. Chế độ Organic (Reels / Shopee Video): **{r.organic.score:.1f}/100 — {r.organic.verdict}**{prov}")
        lines.append(f"- **Đề xuất Triển khai**: {r.organic.tracking_recommendation}")
        if r.organic.hard_kills:
            lines.append("- **Lỗi loại thẳng (Hard Kill)**:")
            for k in r.organic.hard_kills:
                lines.append(f"  - ❌ {k}")
        if r.organic_metrics:
            lines.append("")
            lines.append("| CVR trên Shopee | EPC (Thu nhập / click) | Ước tính / 1.000 click | Ước tính / 10k view (CTR 3%) |")
            lines.append("|---|---:|---:|---:|")
            for cvr_label, vals in r.organic_metrics.items():
                lines.append(
                    f"| {cvr_label} | {fmt_vnd(vals['epc'])} | {fmt_vnd(vals['rev_1k_clicks'])} | {fmt_vnd(vals['rev_10k_views'])} |"
                )

    if r.cross_mode_note:
        lines.append("")
        lines.append(f"> 💡 **Gợi ý chuyển luồng**: {r.cross_mode_note}")

    return "\n".join(lines)


def format_batch_markdown(reports: List[ProductReport], mode: str, target_roas: float, top_n: int) -> str:
    def sort_key(rep: ProductReport) -> Tuple[int, float]:
        ev = rep.paid if mode == "paid" else (rep.organic if mode == "organic" else (rep.paid or rep.organic))
        if mode == "both" and rep.paid and rep.organic:
            best_score = max(rep.paid.score, rep.organic.score)
            best_pass = 1 if (not rep.paid.hard_kills or not rep.organic.hard_kills) else 0
            return (best_pass, best_score)
        assert ev is not None
        return (0 if ev.hard_kills else 1, ev.score)

    ranked = sorted(reports, key=sort_key, reverse=True)[:top_n]
    lines: List[str] = []
    lines.append(f"## Bảng xếp hạng Top {len(ranked)}/{len(reports)} sản phẩm (Chế độ: `{mode}` | ROAS mục tiêu: {target_roas:.1f}x)")
    lines.append("")

    if mode == "both":
        lines.append("| # | Sản phẩm | Giá | HH% | HH Ròng (BE CPA) | Target CPC (CVR 3%) | Paid Ads | Organic | Ghi chú |")
        lines.append("|---:|---|---:|---:|---:|---:|---|---|---|")
        for idx, r in enumerate(ranked, 1):
            p = r.product
            tgt_cpc = r.paid_cpc_table.get("3%", {}).get("target_cpc")
            paid_str = f"{r.paid.score:.0f} ({r.paid.verdict})" if r.paid else "-"
            org_str = f"{r.organic.score:.0f} ({r.organic.verdict})" if r.organic else "-"
            note = r.cross_mode_note or (r.paid.hard_kills[0] if (r.paid and r.paid.hard_kills) else (r.paid.warnings[0] if (r.paid and r.paid.warnings) else "OK"))
            lines.append(
                f"| {idx} | {p.name[:48]} | {fmt_vnd(p.price)} | "
                f"{f'{p.commission_pct:.1f}%' if p.commission_pct is not None else 'UNKNOWN'} | "
                f"{fmt_vnd(r.net_commission)} | {fmt_vnd(tgt_cpc)} | {paid_str} | {org_str} | {note} |"
            )
    elif mode == "paid":
        lines.append("| # | Sản phẩm | Shop | ★ | Giá | HH% | HH Ròng | BE CPC (3%) | Target CPC (3%) | Điểm | Kết luận |")
        lines.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
        for idx, r in enumerate(ranked, 1):
            p = r.product
            assert r.paid is not None
            be_cpc = r.paid_cpc_table.get("3%", {}).get("breakeven_cpc")
            tgt_cpc = r.paid_cpc_table.get("3%", {}).get("target_cpc")
            lines.append(
                f"| {idx} | {p.name[:48]} | {p.shop_type} | "
                f"{f'{p.rating:.1f}' if p.rating is not None else '-'} | {fmt_vnd(p.price)} | "
                f"{f'{p.commission_pct:.1f}%' if p.commission_pct is not None else '-'} | "
                f"{fmt_vnd(r.net_commission)} | {fmt_vnd(be_cpc)} | {fmt_vnd(tgt_cpc)} | "
                f"{r.paid.score:.1f} | {r.paid.verdict} |"
            )
    else:
        lines.append("| # | Sản phẩm | Shop | ★ | Giá | HH% | HH Ròng | Ước tính/1k click (CVR 5%) | Điểm | Kết luận |")
        lines.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---|")
        for idx, r in enumerate(ranked, 1):
            p = r.product
            assert r.organic is not None
            rev_1k = r.organic_metrics.get("5%", {}).get("rev_1k_clicks")
            lines.append(
                f"| {idx} | {p.name[:48]} | {p.shop_type} | "
                f"{f'{p.rating:.1f}' if p.rating is not None else '-'} | {fmt_vnd(p.price)} | "
                f"{f'{p.commission_pct:.1f}%' if p.commission_pct is not None else '-'} | "
                f"{fmt_vnd(r.net_commission)} | {fmt_vnd(rev_1k)} | {r.organic.score:.1f} | {r.organic.verdict} |"
            )

    return "\n".join(lines)


def report_to_dict(r: ProductReport) -> Dict[str, Any]:
    return {
        "product": r.product.__dict__,
        "return_rate_used": r.return_rate_used,
        "gross_theoretical": r.gross_theoretical,
        "gross_actual": r.gross_actual,
        "cap_applied": r.cap_applied,
        "cap_loss_pct": round(r.cap_loss_pct, 2),
        "net_commission": round(r.net_commission, 1) if r.net_commission is not None else None,
        "paid_cpc_table": r.paid_cpc_table,
        "organic_metrics": r.organic_metrics,
        "missing_fields": r.missing_fields,
        "paid": r.paid.__dict__ if r.paid else None,
        "organic": r.organic.__dict__ if r.organic else None,
        "cross_mode_note": r.cross_mode_note,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Chấm điểm sản phẩm thắng & tính biên hòa vốn Shopee Affiliate (Paid Ads & Organic)."
    )
    parser.add_argument("--mode", choices=["paid", "organic", "both"], default="both", help="Chế độ đánh giá")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Định dạng đầu ra")
    parser.add_argument("--target-roas", type=float, default=1.8, help="ROAS AFF mục tiêu cho Paid Ads (mặc định: 1.8)")
    parser.add_argument(
        "--min-net-commission",
        type=float,
        default=15_000.0,
        help="Ngưỡng hoa hồng ròng tối thiểu/đơn cho Paid Ads (mặc định: 15000đ)",
    )

    # Batch input
    parser.add_argument("--input", type=str, help="Đường dẫn file CSV hoặc JSON (từ ShopeeAnalytics / Shopee Portal)")
    parser.add_argument("--category-filter", type=str, default="", help="Lọc theo tên ngành hàng trong batch")
    parser.add_argument("--top", type=int, default=15, help="Số lượng sản phẩm top hiển thị (mặc định: 15)")

    # Single-product flags
    parser.add_argument("--single", action="store_true", help="Chế độ thẩm định nhanh 1 sản phẩm qua tham số CLI")
    parser.add_argument("--name", type=str, default="Sản phẩm chưa đặt tên")
    parser.add_argument("--category", type=str, default="")
    parser.add_argument("--shop-name", type=str, default="")
    parser.add_argument("--shop-type", type=str, default="unknown", help="mall | preferred_plus | preferred | normal")
    parser.add_argument("--price", type=str, default=None)
    parser.add_argument("--commission", type=str, default=None, help="Tổng % hoa hồng (cơ bản + XTRA)")
    parser.add_argument("--cap", type=str, default=None, help="Trần hoa hồng tối đa/đơn (VND)")
    parser.add_argument("--return-rate", type=float, default=None, help="Tỷ lệ hủy/hoàn (0..1 hoặc %)")
    parser.add_argument("--rating", type=str, default=None)
    parser.add_argument("--sold-30d", type=str, default=None)
    parser.add_argument("--sold-24h", type=str, default=None)
    parser.add_argument("--sold-total", type=str, default=None)
    parser.add_argument("--price-pos", type=str, default="unknown", help="Vị thế giá 90 ngày: low | mid | high")
    parser.add_argument("--has-video", action="store_true", default=None)
    parser.add_argument("--visual-score", type=int, default=None, help="Điểm hiệu ứng hình ảnh quay video 9:16 (1..5)")
    parser.add_argument("--policy-risk", type=str, default="", help="low | medium | high")
    parser.add_argument("--url", type=str, default="")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    normalized_argv: List[str] = []
    i = 0
    while i < len(raw_argv):
        tok = raw_argv[i]
        if tok == "--price-pos" and i + 1 < len(raw_argv) and re.match(r"^-\d", raw_argv[i + 1]):
            normalized_argv.append(f"--price-pos={raw_argv[i + 1]}")
            i += 2
            continue
        normalized_argv.append(tok)
        i += 1
    args = parser.parse_args(normalized_argv)

    if not args.single and not args.input:
        parser.error("Cần truyền --single (1 sản phẩm) hoặc --input <file.csv|json> (hàng loạt).")

    if args.single:
        ret = args.return_rate
        if ret is not None and ret > 1.0:
            ret = ret / 100.0
        p = ProductInput(
            name=args.name,
            category=args.category,
            shop_name=args.shop_name,
            shop_type=detect_shop_type(args.shop_type, args.shop_name, args.name),
            price=parse_vnd(args.price),
            commission_pct=parse_percent(args.commission),
            max_commission_vnd=parse_vnd(args.cap),
            return_rate=ret,
            rating=parse_rating(args.rating),
            sold_30d=parse_int_count(args.sold_30d),
            sold_24h=parse_int_count(args.sold_24h),
            sold_total=parse_int_count(args.sold_total),
            price_position_90d=normalize_price_position(args.price_pos),
            has_video=args.has_video,
            visual_score=args.visual_score,
            policy_risk=normalize_policy_risk(args.policy_risk, args.name, args.category),
            url=args.url,
        )
        report = evaluate_product(
            p,
            mode=args.mode,
            target_roas=args.target_roas,
            min_net_commission_paid=args.min_net_commission,
        )
        if args.format == "json":
            print(json.dumps(report_to_dict(report), ensure_ascii=False, indent=2))
        else:
            print(format_single_markdown(report, args.target_roas))
        return 0

    # Batch mode
    products = load_products_from_file(Path(args.input))
    if args.category_filter:
        needle = strip_accents(args.category_filter)
        products = [p for p in products if needle in strip_accents(p.category)]

    reports = [
        evaluate_product(
            p,
            mode=args.mode,
            target_roas=args.target_roas,
            min_net_commission_paid=args.min_net_commission,
        )
        for p in products
    ]

    if args.format == "json":
        print(json.dumps([report_to_dict(r) for r in reports], ensure_ascii=False, indent=2))
    else:
        print(format_batch_markdown(reports, args.mode, args.target_roas, args.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
