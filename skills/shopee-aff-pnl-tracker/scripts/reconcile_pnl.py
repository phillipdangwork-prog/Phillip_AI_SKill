#!/usr/bin/env python3
"""Shopee Affiliate P&L Reconciler (Meta Ads CSV x Shopee Conversion CSV).

Reconciles Meta Ads Manager spend exports against Shopee Affiliate Portal
conversion reports using sub_id1..5 / normalized campaign-adset-ad names, OR
computes an instant True Net Pocket P&L breakdown via --quick mode.

Outputs clean Markdown tables + plain-language diagnostics + optional structured
JSON (--json-out) ready to feed directly into `executive-report-gdocs`.

Zero external dependencies (Python 3.9+ standard library only).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# String & Number Normalization Helpers (VN + EN friendly)
# ---------------------------------------------------------------------------

def strip_accents(text: str) -> str:
    """Strip Vietnamese accents and lowercase for header & key matching."""
    if text is None:
        return ""
    text = str(text).replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower().strip()


def slugify_subid(value: str, max_len: int = 50) -> str:
    """Normalize campaign/adset/ad or SubID identically to bridge-page-builder."""
    if not value:
        return ""
    s = strip_accents(value)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s[:max_len].strip("_")


def parse_number(value: Any) -> float:
    """Parse Vietnamese or English formatted currency/numeric cells safely."""
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return 0.0 if math.isnan(value) else float(value)
    raw = str(value).strip()
    if not raw or raw in {"-", "—", "N/A", "n/a", "null", "None", ""}:
        return 0.0

    s = strip_accents(raw)
    neg = s.startswith("-") or (s.startswith("(") and s.endswith(")"))
    s = re.sub(r"(vnd|vnđ|₫|%|d\b)", "", s)
    s = re.sub(r"[^0-9.,]", "", s)
    if not s:
        return 0.0

    # Distinguish thousand separators vs decimal separators
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            # 1.234.567,89 -> 1234567.89
            s = s.replace(".", "").replace(",", ".")
        else:
            # 1,234,567.89 -> 1234567.89
            s = s.replace(",", "")
    elif "." in s:
        parts = s.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) >= 1):
            # Likely VND thousands e.g. 249.000 or 1.250.000
            s = s.replace(".", "")
    elif "," in s:
        parts = s.split(",")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) >= 1):
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")

    try:
        num = float(s)
        return -num if neg else num
    except ValueError:
        return 0.0


def fmt_vnd(amount: float, signed: bool = False) -> str:
    """Format VND cleanly using Vietnamese dot thousands separator."""
    rounded = int(round(amount))
    sign = ""
    if rounded < 0:
        sign = "-"
    elif signed and rounded > 0:
        sign = "+"
    formatted = f"{abs(rounded):,}".replace(",", ".")
    return f"{sign}{formatted}đ"


# ---------------------------------------------------------------------------
# Column Detection for Meta Ads & Shopee Affiliate CSVs
# ---------------------------------------------------------------------------

def read_csv_rows(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    """Read CSV handling UTF-8-SIG BOM, UTF-16 tab-separated exports, and delimiters."""
    raw_bytes = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16", "utf-8", "cp1258", "latin-1"):
        try:
            text = raw_bytes.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = raw_bytes.decode("utf-8", errors="replace")

    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return [], []

    sample = "\n".join(lines[:5])
    delimiter = "\t" if sample.count("\t") > sample.count(",") else ","
    if delimiter == "," and sample.count(";") > sample.count(","):
        delimiter = ";"

    reader = csv.DictReader(lines, delimiter=delimiter)
    headers = list(reader.fieldnames or [])
    rows = [dict(r) for r in reader]
    return headers, rows


def find_col(headers: List[str], candidates: List[str]) -> Optional[str]:
    """Find best matching header from normalized substring candidates."""
    norm_map = {h: strip_accents(h) for h in headers if h}
    # Exact match first
    for cand in candidates:
        c_norm = strip_accents(cand)
        for orig, h_norm in norm_map.items():
            if h_norm == c_norm:
                return orig
    # Substring match second
    for cand in candidates:
        c_norm = strip_accents(cand)
        for orig, h_norm in norm_map.items():
            if c_norm in h_norm:
                return orig
    return None


def classify_shopee_status(raw_status: str) -> str:
    """Classify Shopee order status into completed | pending | cancelled."""
    s = strip_accents(raw_status)
    if not s:
        return "pending"
    if any(k in s for k in ("huy", "cancel", "invalid", "khong hop le", "tra hang", "hoan tien", "refund", "fraud", "tu choi")):
        return "cancelled"
    if any(k in s for k in ("hoan thanh", "completed", "approved", "da duyet", "da thanh toan", "paid")):
        return "completed"
    return "pending"


def classify_order_type(raw_type: str) -> str:
    """Classify Shopee attribution into direct | indirect."""
    s = strip_accents(raw_type)
    if any(k in s for k in ("gian tiep", "indirect", "cross", "cheo")):
        return "indirect"
    return "direct"


# ---------------------------------------------------------------------------
# Data Structures & Core Reconciliation Logic
# ---------------------------------------------------------------------------

@dataclass
class BucketMetrics:
    key: str
    display_name: str
    raw_ad_spend: float = 0.0
    impressions: int = 0
    clicks: int = 0
    orders_completed: int = 0
    orders_pending: int = 0
    orders_cancelled: int = 0
    orders_direct: int = 0
    orders_indirect: int = 0
    gmv_valid: float = 0.0
    comm_completed: float = 0.0
    comm_pending: float = 0.0
    comm_cancelled: float = 0.0

    def compute(
        self,
        ads_fee_pct: float,
        pending_cancel_pct: float,
        shopee_tax_pct: float,
    ) -> Dict[str, Any]:
        total_ad_cost = self.raw_ad_spend * (1.0 + ads_fee_pct / 100.0)
        gross_comm = self.comm_completed + self.comm_pending + self.comm_cancelled
        expected_valid_comm = self.comm_completed + self.comm_pending * (
            1.0 - pending_cancel_pct / 100.0
        )
        net_payout = expected_valid_comm * (1.0 - shopee_tax_pct / 100.0)
        true_net_profit = net_payout - total_ad_cost

        true_net_roas = (net_payout / total_ad_cost) if total_ad_cost > 0 else None
        net_roi_pct = (
            (true_net_profit / total_ad_cost) * 100.0 if total_ad_cost > 0 else None
        )
        true_cpc = (total_ad_cost / self.clicks) if self.clicks > 0 else None
        net_epc = (net_payout / self.clicks) if self.clicks > 0 else None

        valid_orders = self.orders_completed + self.orders_pending
        total_orders = valid_orders + self.orders_cancelled
        observed_cancel_rate = (
            (self.orders_cancelled / total_orders) * 100.0 if total_orders > 0 else 0.0
        )
        click_to_order_cvr = (
            (valid_orders / self.clicks) * 100.0 if self.clicks > 0 else None
        )

        # Action & traffic light classification
        if self.key == "__unattributed__":
            decision = "KIỂM TRA TRACKING"
            status_color = "yellow" if net_payout > 0 else "neutral"
        elif total_ad_cost == 0 and net_payout > 0:
            decision = "DOANH THU TỰ NHIÊN / ĐƠN TRỄ"
            status_color = "green"
        elif total_ad_cost < 100_000 and self.clicks < 50:
            decision = "CHƯA ĐỦ MẪU"
            status_color = "yellow"
        elif true_net_roas is not None and true_net_roas >= 1.35:
            decision = "SCALE (TĂNG NGÂN SÁCH)"
            status_color = "green"
        elif true_net_roas is not None and true_net_roas >= 0.95:
            decision = "THEO DÕI / TỐI ƯU"
            status_color = "yellow"
        else:
            decision = "CẮT LỖ (KILL)"
            status_color = "red"

        return {
            "key": self.key,
            "display_name": self.display_name,
            "raw_ad_spend": round(self.raw_ad_spend),
            "total_ad_cost": round(total_ad_cost),
            "impressions": self.impressions,
            "clicks": self.clicks,
            "orders_valid": valid_orders,
            "orders_completed": self.orders_completed,
            "orders_pending": self.orders_pending,
            "orders_cancelled": self.orders_cancelled,
            "orders_direct": self.orders_direct,
            "orders_indirect": self.orders_indirect,
            "observed_cancel_rate_pct": round(observed_cancel_rate, 1),
            "gmv_valid": round(self.gmv_valid),
            "gross_comm": round(gross_comm),
            "comm_completed": round(self.comm_completed),
            "comm_pending": round(self.comm_pending),
            "comm_cancelled": round(self.comm_cancelled),
            "expected_valid_comm": round(expected_valid_comm),
            "net_payout": round(net_payout),
            "true_net_profit": round(true_net_profit),
            "true_net_roas": round(true_net_roas, 2) if true_net_roas is not None else None,
            "net_roi_pct": round(net_roi_pct, 1) if net_roi_pct is not None else None,
            "true_cpc": round(true_cpc) if true_cpc is not None else None,
            "net_epc": round(net_epc) if net_epc is not None else None,
            "click_to_order_cvr_pct": round(click_to_order_cvr, 2)
            if click_to_order_cvr is not None
            else None,
            "decision": decision,
            "status_color": status_color,
        }


def reconcile_csvs(
    ads_path: Path,
    shopee_path: Path,
    group_by: str,
    ads_fee_pct: float,
    pending_cancel_pct: float,
    shopee_tax_pct: float,
    period_label: str,
) -> Dict[str, Any]:
    ads_headers, ads_rows = read_csv_rows(ads_path)
    sh_headers, sh_rows = read_csv_rows(shopee_path)

    # Detect Meta Ads columns
    col_campaign = find_col(ads_headers, ["Tên chiến dịch", "Campaign name", "Campaign"])
    col_adset = find_col(ads_headers, ["Tên nhóm quảng cáo", "Ad set name", "AdSet"])
    col_ad = find_col(ads_headers, ["Tên quảng cáo", "Ad name", "Ad"])
    col_spend = find_col(
        ads_headers,
        ["Số tiền đã chi tiêu", "Amount spent", "Chi phí", "Spend", "Cost"],
    )
    col_clicks = find_col(
        ads_headers,
        [
            "Số lần nhấp vào liên kết",
            "Lượt nhấp vào liên kết",
            "Outbound clicks",
            "Link clicks",
            "Clicks",
        ],
    )
    col_impr = find_col(ads_headers, ["Lượt hiển thị", "Impressions"])

    if not col_spend:
        raise ValueError(
            f"Không tìm thấy cột chi tiêu trong file Meta Ads ({ads_headers})."
        )

    # Choose grouping column on Ads side
    if group_by == "sub_id2" and col_adset:
        ads_key_col = col_adset
    elif group_by == "sub_id3" and col_ad:
        ads_key_col = col_ad
    else:
        ads_key_col = col_campaign or col_adset or col_ad

    buckets: Dict[str, BucketMetrics] = {}

    for row in ads_rows:
        raw_name = (row.get(ads_key_col) or "").strip() if ads_key_col else ""
        spend_val = parse_number(row.get(col_spend))
        clicks_val = int(round(parse_number(row.get(col_clicks)))) if col_clicks else 0
        impr_val = int(round(parse_number(row.get(col_impr)))) if col_impr else 0

        # Skip summary/total rows in Meta CSV exports where name is empty
        if not raw_name:
            continue
        if strip_accents(raw_name) in {"tong", "total", "ket qua", "results"}:
            continue

        norm_key = slugify_subid(raw_name) if group_by != "sub_id5" else "__all_ads__"
        display = raw_name if group_by != "sub_id5" else "Tổng Chi Phí Ads (Chưa tách theo SP)"
        if norm_key not in buckets:
            buckets[norm_key] = BucketMetrics(key=norm_key, display_name=display)
        b = buckets[norm_key]
        b.raw_ad_spend += spend_val
        b.clicks += clicks_val
        b.impressions += impr_val

    # Detect Shopee Conversion columns
    sh_sub_map = {
        "sub_id1": find_col(sh_headers, ["Sub_id1", "Sub ID 1", "sub_id1", "SubId1"]),
        "sub_id2": find_col(sh_headers, ["Sub_id2", "Sub ID 2", "sub_id2", "SubId2"]),
        "sub_id3": find_col(sh_headers, ["Sub_id3", "Sub ID 3", "sub_id3", "SubId3"]),
        "sub_id4": find_col(sh_headers, ["Sub_id4", "Sub ID 4", "sub_id4", "SubId4"]),
        "sub_id5": find_col(sh_headers, ["Sub_id5", "Sub ID 5", "sub_id5", "SubId5"]),
    }
    col_sh_key = sh_sub_map.get(group_by) or sh_sub_map["sub_id1"]
    col_status = find_col(
        sh_headers,
        ["Trạng thái đơn hàng", "Trạng thái", "Order Status", "Conversion Status", "Status"],
    )
    col_comm = find_col(
        sh_headers,
        [
            "Tổng hoa hồng đơn hàng",
            "Tổng hoa hồng",
            "Hoa hồng ước tính",
            "Hoa hồng ròng",
            "Total Commission",
            "Estimated Commission",
            "Commission",
        ],
    )
    col_gmv = find_col(
        sh_headers,
        ["Giá trị đơn hàng", "Tổng giá trị đơn", "Order Value", "Purchase Value", "GMV"],
    )
    col_type = find_col(
        sh_headers,
        ["Loại đơn hàng", "Loại chuyển đổi", "Attribution Type", "Order Type", "Direct"],
    )

    if not col_comm:
        raise ValueError(
            f"Không tìm thấy cột Hoa hồng trong file Shopee Affiliate ({sh_headers})."
        )

    for row in sh_rows:
        raw_sub = (row.get(col_sh_key) or "").strip() if col_sh_key else ""
        comm_val = parse_number(row.get(col_comm))
        gmv_val = parse_number(row.get(col_gmv)) if col_gmv else 0.0
        status_cls = classify_shopee_status(row.get(col_status, "") if col_status else "")
        order_type = classify_order_type(row.get(col_type, "") if col_type else "")

        if raw_sub:
            norm_key = slugify_subid(raw_sub)
            # Fuzzy prefix match if Shopee truncated or Ads had longer name
            if norm_key not in buckets:
                matched = None
                for existing_k in buckets:
                    if existing_k.startswith(norm_key) or norm_key.startswith(existing_k):
                        if min(len(existing_k), len(norm_key)) >= 10:
                            matched = existing_k
                            break
                if matched:
                    norm_key = matched
                else:
                    buckets[norm_key] = BucketMetrics(key=norm_key, display_name=raw_sub)
        else:
            norm_key = "__unattributed__"
            if norm_key not in buckets:
                buckets[norm_key] = BucketMetrics(
                    key=norm_key,
                    display_name="Đơn trống SubID (Chưa gắn mã / Organic / Lệch phiên)",
                )

        b = buckets[norm_key]
        if status_cls == "completed":
            b.orders_completed += 1
            b.comm_completed += comm_val
            b.gmv_valid += gmv_val
            if order_type == "indirect":
                b.orders_indirect += 1
            else:
                b.orders_direct += 1
        elif status_cls == "pending":
            b.orders_pending += 1
            b.comm_pending += comm_val
            b.gmv_valid += gmv_val
            if order_type == "indirect":
                b.orders_indirect += 1
            else:
                b.orders_direct += 1
        else:
            b.orders_cancelled += 1
            b.comm_cancelled += comm_val

    # Aggregate portfolio total
    total_bucket = BucketMetrics(key="__total__", display_name="TỔNG TOÀN TÀI KHOẢN")
    for b in buckets.values():
        total_bucket.raw_ad_spend += b.raw_ad_spend
        total_bucket.impressions += b.impressions
        total_bucket.clicks += b.clicks
        total_bucket.orders_completed += b.orders_completed
        total_bucket.orders_pending += b.orders_pending
        total_bucket.orders_cancelled += b.orders_cancelled
        total_bucket.orders_direct += b.orders_direct
        total_bucket.orders_indirect += b.orders_indirect
        total_bucket.gmv_valid += b.gmv_valid
        total_bucket.comm_completed += b.comm_completed
        total_bucket.comm_pending += b.comm_pending
        total_bucket.comm_cancelled += b.comm_cancelled

    summary = total_bucket.compute(ads_fee_pct, pending_cancel_pct, shopee_tax_pct)
    items = [
        b.compute(ads_fee_pct, pending_cancel_pct, shopee_tax_pct)
        for b in sorted(
            buckets.values(),
            key=lambda x: (x.key == "__unattributed__", -x.raw_ad_spend, -(x.comm_completed + x.comm_pending)),
        )
    ]

    unattr = next((i for i in items if i["key"] == "__unattributed__"), None)
    unattr_share_pct = (
        round((unattr["net_payout"] / summary["net_payout"]) * 100.0, 1)
        if unattr and summary["net_payout"] > 0
        else 0.0
    )

    return build_report_payload(
        period_label=period_label,
        group_by=group_by,
        ads_fee_pct=ads_fee_pct,
        pending_cancel_pct=pending_cancel_pct,
        shopee_tax_pct=shopee_tax_pct,
        summary=summary,
        items=items,
        unattributed_share_pct=unattr_share_pct,
    )


def build_report_payload(
    period_label: str,
    group_by: str,
    ads_fee_pct: float,
    pending_cancel_pct: float,
    shopee_tax_pct: float,
    summary: Dict[str, Any],
    items: List[Dict[str, Any]],
    unattributed_share_pct: float,
) -> Dict[str, Any]:
    roas = summary["true_net_roas"]
    profit = summary["true_net_profit"]
    if profit > 0 and (roas is None or roas >= 1.30):
        headline_verdict = "ĐANG CÓ LÃI TỐT — SẴN SÀNG MỞ RỘNG (SCALE)"
        overall_color = "green"
    elif profit >= 0:
        headline_verdict = "LÃI MỎNG / HÒA VỐN — CẦN TỐI ƯU THÊM"
        overall_color = "yellow"
    else:
        headline_verdict = "ĐANG LỖ TIỀN MẶT — CẦN CẮT NHÓM ĐỐT TIỀN NGAY"
        overall_color = "red"

    insights: List[str] = []
    if roas is not None:
        ret_per_1k = fmt_vnd(roas * 1000.0)
        insights.append(
            f"Cứ mỗi 1.000đ chi phí quảng cáo thực trả (đã tính {ads_fee_pct:g}% VAT/phí), "
            f"hệ thống thu về {ret_per_1k} hoa hồng ròng bỏ túi "
            f"(đã trừ {pending_cancel_pct:g}% dự phòng hoàn đơn chờ duyệt và {shopee_tax_pct:g}% thuế TNCN)."
        )
    if summary["orders_valid"] > 0:
        indirect_pct = round(
            (summary["orders_indirect"] / summary["orders_valid"]) * 100.0, 1
        )
        if indirect_pct > 0:
            insights.append(
                f"Đơn gián tiếp (khách bấm quảng cáo rồi mua thêm món khác trên Shopee) chiếm {indirect_pct}% tổng đơn hợp lệ."
            )
    if unattributed_share_pct > 15.0:
        insights.append(
            f"CẢNH BÁO TRACKING: Có {unattributed_share_pct}% hoa hồng rơi vào đơn trống SubID (>15%). "
            "Cần kiểm tra lại link an_redir trên Bridge Page hoặc URL Parameters trên Meta Ads."
        )

    return {
        "period": period_label,
        "group_by": group_by,
        "assumptions": {
            "ads_fee_pct": ads_fee_pct,
            "pending_cancel_pct": pending_cancel_pct,
            "shopee_tax_pct": shopee_tax_pct,
        },
        "headline_verdict": headline_verdict,
        "overall_color": overall_color,
        "summary": summary,
        "unattributed_share_pct": unattributed_share_pct,
        "plain_language_insights": insights,
        "breakdown": items,
    }


def render_markdown(payload: Dict[str, Any]) -> str:
    s = payload["summary"]
    a = payload["assumptions"]
    lines: List[str] = []
    lines.append(f"# Báo Cáo Đối Soát P&L Thực Tế — {payload['period']}")
    lines.append(f"**Kết luận nhanh**: **{payload['headline_verdict']}**\n")

    lines.append("## 1. Bóc tách Tiền thật bỏ túi (True Pocket Economics)")
    lines.append("| Hạng mục tài chính | Số tiền / Chỉ số | Giải thích dễ hiểu |")
    lines.append("|---|---:|---|")
    lines.append(
        f"| Hoa hồng gộp hiển thị trên Shopee | {fmt_vnd(s['gross_comm'])} | Tổng hoa hồng nhìn thấy ban đầu (gồm cả đơn hủy & chờ duyệt) |"
    )
    lines.append(
        f"| └─ Đơn đã hoàn thành (`100%`) | {fmt_vnd(s['comm_completed'])} | {s['orders_completed']} đơn đã chốt chắc chắn |"
    )
    lines.append(
        f"| └─ Đơn chờ xử lý (chưa trừ dự phòng) | {fmt_vnd(s['comm_pending'])} | {s['orders_pending']} đơn đang giao / chờ người mua bấm nhận |"
    )
    lines.append(
        f"| └─ Đơn đã hủy / không hợp lệ (`0đ`) | {fmt_vnd(s['comm_cancelled'])} | {s['orders_cancelled']} đơn hủy ({s['observed_cancel_rate_pct']}% tổng đơn) |"
    )
    lines.append(
        f"| Hoa hồng kỳ vọng sau dự phòng hoàn (`-{a['pending_cancel_pct']:g}%` Pending) | {fmt_vnd(s['expected_valid_comm'])} | Trừ sẵn rủi ro khách bom hàng / trả hàng của giỏ chờ duyệt |"
    )
    lines.append(
        f"| **Hoa hồng thực nhận về ví (`Net Payout`, `-{a['shopee_tax_pct']:g}%` thuế TNCN)** | **{fmt_vnd(s['net_payout'])}** | **Số tiền mặt thực sự Shopee chuyển về tài khoản ngân hàng** |"
    )
    lines.append(
        f"| **Tổng chi phí Ads thực trả (`+{a['ads_fee_pct']:g}%` VAT/phí)** | **{fmt_vnd(s['total_ad_cost'])}** | Tiền hiển thị trên Meta ({fmt_vnd(s['raw_ad_spend'])}) cộng thuế/phí thẻ |"
    )
    roas_str = f"{s['true_net_roas']:.2f}x" if s["true_net_roas"] is not None else "N/A"
    roi_str = f"{s['net_roi_pct']:+.1f}%" if s["net_roi_pct"] is not None else "N/A"
    lines.append(
        f"| **LÃI / LỖ RÒNG BỎ TÚI (`True Net Profit`)** | **{fmt_vnd(s['true_net_profit'], signed=True)}** | **True Net ROAS: `{roas_str}` \\| Tỷ suất lợi nhuận trên vốn Ads: `{roi_str}`** |"
    )
    if s["clicks"] > 0:
        lines.append(
            f"| Kinh tế trên mỗi lượt bấm (`Net EPC` vs `True CPC`) | {fmt_vnd(s['net_epc'] or 0)} vs {fmt_vnd(s['true_cpc'] or 0)} | Mỗi 1 click mang về {fmt_vnd(s['net_epc'] or 0)} hoa hồng ròng so với giá mua {fmt_vnd(s['true_cpc'] or 0)} |"
        )

    if payload["plain_language_insights"]:
        lines.append("\n## 2. Nhận định nhanh")
        for item in payload["plain_language_insights"]:
            lines.append(f"- {item}")

    if payload["breakdown"]:
        lines.append(f"\n## 3. Chi tiết theo `{payload['group_by']}` & Lệnh hành động")
        lines.append(
            "| Nhóm / Chiến dịch / SubID | Chi phí Ads thực | Clicks | Đơn hợp lệ | Hoa hồng thực nhận | Lãi / Lỗ ròng | True ROAS | Quyết định |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for row in payload["breakdown"]:
            r_str = (
                f"{row['true_net_roas']:.2f}x"
                if row["true_net_roas"] is not None
                else "—"
            )
            lines.append(
                f"| `{row['display_name']}` | {fmt_vnd(row['total_ad_cost'])} | {row['clicks']} | "
                f"{row['orders_valid']} | {fmt_vnd(row['net_payout'])} | "
                f"**{fmt_vnd(row['true_net_profit'], signed=True)}** | `{r_str}` | **{row['decision']}** |"
            )

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Shopee Affiliate P&L Reconciler (Meta Ads x Shopee SubID)"
    )
    parser.add_argument("--ads-csv", type=Path, help="Path to Meta Ads Manager CSV export")
    parser.add_argument("--shopee-csv", type=Path, help="Path to Shopee Affiliate Conversion CSV")
    parser.add_argument(
        "--group-by",
        choices=["sub_id1", "sub_id2", "sub_id3", "sub_id5"],
        default="sub_id1",
        help="Reconciliation level: sub_id1 (Campaign), sub_id2 (AdSet), sub_id3 (Ad/Hook), sub_id5 (Product/CTA)",
    )
    parser.add_argument(
        "--period",
        default="Kỳ đối soát hiện tại",
        help="Human-readable period label (e.g. 'Tuần 52: 22/12 - 28/12/2026')",
    )
    parser.add_argument(
        "--ads-fee-pct",
        type=float,
        default=5.0,
        help="Meta VAT + agency/card fee percentage added on top of raw ad spend (default: 5%%)",
    )
    parser.add_argument(
        "--pending-cancel-pct",
        type=float,
        default=15.0,
        help="Expected cancellation/return reserve applied to Pending commissions (default: 15%%)",
    )
    parser.add_argument(
        "--shopee-tax-pct",
        type=float,
        default=10.0,
        help="Shopee PIT withholding tax percentage deducted at payout (default: 10%%)",
    )

    # Quick mode arguments
    parser.add_argument("--quick", action="store_true", help="Run quick summary calculation from CLI numbers")
    parser.add_argument("--ad-spend", type=float, default=0.0, help="Raw Meta ad spend in VND")
    parser.add_argument("--clicks", type=int, default=0, help="Total link/outbound clicks")
    parser.add_argument("--completed-comm", type=float, default=0.0, help="Completed commission in VND")
    parser.add_argument("--pending-comm", type=float, default=0.0, help="Pending commission in VND")
    parser.add_argument("--cancelled-comm", type=float, default=0.0, help="Cancelled/invalid commission in VND")
    parser.add_argument("--orders-valid", type=int, default=0, help="Number of valid orders (completed + pending)")
    parser.add_argument("--orders-cancelled", type=int, default=0, help="Number of cancelled orders")

    parser.add_argument("--json-out", type=Path, help="Optional path to save structured JSON for executive-report-gdocs")
    args = parser.parse_args()

    if args.quick:
        b = BucketMetrics(
            key="__total__",
            display_name="TỔNG KỲ BÁO CÁO",
            raw_ad_spend=args.ad_spend,
            clicks=args.clicks,
            orders_completed=0,
            orders_pending=args.orders_valid,
            orders_cancelled=args.orders_cancelled,
            orders_direct=args.orders_valid,
            comm_completed=args.completed_comm,
            comm_pending=args.pending_comm,
            comm_cancelled=args.cancelled_comm,
        )
        # Split valid orders count proportionally if both completed & pending comm exist
        if args.orders_valid > 0 and (args.completed_comm + args.pending_comm) > 0:
            comp_ratio = args.completed_comm / (args.completed_comm + args.pending_comm)
            b.orders_completed = int(round(args.orders_valid * comp_ratio))
            b.orders_pending = max(0, args.orders_valid - b.orders_completed)
        summary = b.compute(args.ads_fee_pct, args.pending_cancel_pct, args.shopee_tax_pct)
        payload = build_report_payload(
            period_label=args.period,
            group_by="quick_summary",
            ads_fee_pct=args.ads_fee_pct,
            pending_cancel_pct=args.pending_cancel_pct,
            shopee_tax_pct=args.shopee_tax_pct,
            summary=summary,
            items=[],
            unattributed_share_pct=0.0,
        )
    else:
        if not args.ads_csv or not args.shopee_csv:
            parser.error("Cần truyền cả --ads-csv và --shopee-csv (hoặc bật --quick).")
        payload = reconcile_csvs(
            ads_path=args.ads_csv,
            shopee_path=args.shopee_csv,
            group_by=args.group_by,
            ads_fee_pct=args.ads_fee_pct,
            pending_cancel_pct=args.pending_cancel_pct,
            shopee_tax_pct=args.shopee_tax_pct,
            period_label=args.period,
        )

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print(render_markdown(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())
