#!/usr/bin/env python3
"""
Executive Report Builder for Google Docs (executive-report-gdocs).

Reads JSON output from `shopee-aff-pnl-tracker/scripts/reconcile_pnl.py`
(or runs in --quick mode from CLI numbers) and generates:
  1. Complete 8-section Vietnamese Executive Report in Markdown.
  2. Google Docs API `documents.batchUpdate` JSON payload (supports `tabId` for weekly tabs).
  3. Optional styled HTML preview matching `references/gdocs-styling-playbook.md`.

Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Color Palette (matches references/gdocs-styling-playbook.md)
# ---------------------------------------------------------------------------

COLORS_RGB: Dict[str, Dict[str, float]] = {
    "navy": {"red": 0.106, "green": 0.212, "blue": 0.365},
    "slate": {"red": 0.200, "green": 0.255, "blue": 0.333},
    "ink": {"red": 0.118, "green": 0.161, "blue": 0.231},
    "muted": {"red": 0.392, "green": 0.455, "blue": 0.545},
    "green_bg": {"red": 0.902, "green": 0.957, "blue": 0.918},
    "green_fg": {"red": 0.075, "green": 0.451, "blue": 0.200},
    "yellow_bg": {"red": 0.996, "green": 0.969, "blue": 0.878},
    "yellow_fg": {"red": 0.690, "green": 0.376, "blue": 0.000},
    "red_bg": {"red": 0.988, "green": 0.910, "blue": 0.902},
    "red_fg": {"red": 0.773, "green": 0.133, "blue": 0.122},
    "neutral_bg": {"red": 0.945, "green": 0.961, "blue": 0.976},
    "neutral_fg": {"red": 0.278, "green": 0.333, "blue": 0.412},
}

COLORS_HEX: Dict[str, Tuple[str, str]] = {
    "green": ("#E6F4EA", "#137333"),
    "yellow": ("#FEF7E0", "#B06000"),
    "red": ("#FCE8E6", "#C5221F"),
    "neutral": ("#F1F5F9", "#475569"),
}

GLOSSARY: List[Tuple[str, str]] = [
    ("ROAS (True Net ROAS)", "Tỷ số giữa hoa hồng thực nhận bỏ túi chia cho tổng chi phí quảng cáo thực trả; trên 1,0x là có lãi."),
    ("ROI ròng (Net ROI %)", "Phần trăm lãi hoặc lỗ thực tế tính trên số tiền quảng cáo đã bỏ ra."),
    ("CPC (True CPC)", "Chi phí quảng cáo thực trả trung bình cho mỗi 1 lượt khách bấm vào link."),
    ("EPC (Net EPC)", "Số tiền hoa hồng thực nhận trung bình mang về từ mỗi 1 lượt khách bấm; EPC cao hơn CPC là đang lãi."),
    ("CPA", "Chi phí quảng cáo thực trả trung bình để tạo ra 1 đơn hàng hợp lệ trên Shopee."),
    ("CTR", "Tỷ lệ phần trăm người nhìn thấy quảng cáo rồi bấm vào link."),
    ("CVR", "Tỷ lệ phần trăm người đã bấm link sau đó đặt đơn hàng hợp lệ trên Shopee."),
    ("SubID", "Mã gắn thêm vào link Shopee Affiliate để biết chính xác đơn hàng đến từ chiến dịch, video hay sản phẩm nào."),
    ("Đơn chờ duyệt (Pending)", "Đơn khách đã đặt nhưng đang giao hoặc chờ hết hạn đổi trả nên Shopee chưa chốt tiền cuối cùng."),
    ("Đơn gián tiếp (Indirect)", "Đơn phát sinh khi khách bấm quảng cáo món A nhưng lại mua thêm hoặc đổi sang mua món B của shop khác trên Shopee."),
]


# ---------------------------------------------------------------------------
# Formatting Helpers
# ---------------------------------------------------------------------------

def fmt_vnd(amount: Optional[float], signed: bool = False) -> str:
    if amount is None:
        return "N/A"
    rounded = int(round(amount))
    sign = ""
    if rounded < 0:
        sign = "-"
    elif signed and rounded > 0:
        sign = "+"
    formatted = f"{abs(rounded):,}".replace(",", ".")
    return f"{sign}{formatted}đ"


def fmt_k_vnd(amount: Optional[float]) -> str:
    """Format short readable VND for plain-language explanations (e.g., 148k or 1,48 triệu)."""
    if amount is None:
        return "N/A"
    val = abs(amount)
    if val >= 1_000_000:
        return f"{val / 1_000_000:.2f} triệu".replace(".", ",")
    if val >= 1_000:
        return f"{int(round(val / 1_000))}k"
    return f"{int(round(val))}đ"


def fmt_roas(roas: Optional[float]) -> str:
    if roas is None:
        return "N/A"
    return f"{roas:.2f}x"


def fmt_pct(pct: Optional[float], signed: bool = False) -> str:
    if pct is None:
        return "N/A"
    if signed:
        return f"{pct:+.1f}%"
    return f"{pct:.1f}%"


def traffic_light_meta(color: str) -> Tuple[str, str, str]:
    """Return (emoji, short_label, executive_action_summary) for green/yellow/red."""
    c = (color or "neutral").lower()
    if c == "green":
        return (
            "🟢",
            "LÃI TỐT - NÊN TĂNG TIỀN (SCALE)",
            "Hệ thống đang sinh lãi ròng khỏe, đề xuất tăng dần ngân sách (+20% đến +30%) vào các nhóm xanh.",
        )
    if c == "yellow":
        return (
            "🟡",
            "THEO DÕI THÊM / TỐI ƯU (HOLD)",
            "Đang lãi mỏng, hòa vốn hoặc chưa đủ dữ liệu; giữ nguyên ngân sách để tối ưu video/sản phẩm trước khi tăng tiền.",
        )
    if c == "red":
        return (
            "🔴",
            "ĐANG LỖ - CẦN CẮT LỖ NGAY (KILL)",
            "Đang âm tiền mặt thực tế; cần tắt ngay các nhóm đốt tiền và rà soát lại sản phẩm/video trước khi chạy tiếp.",
        )
    return (
        "⚪",
        "CHƯA ĐỦ DỮ LIỆU PHÂN LOẠI",
        "Cần bổ sung thêm dữ liệu chi phí Ads hoặc đơn hàng Shopee để đánh giá.",
    )


def plain_reason_for_row(row: Dict[str, Any]) -> str:
    """Generate a single plain-language Vietnamese explanation for a breakdown item."""
    name = row.get("display_name") or row.get("key") or "Nhóm"
    cost = float(row.get("total_ad_cost") or 0)
    payout = float(row.get("net_payout") or 0)
    roas = row.get("true_net_roas")
    color = (row.get("status_color") or "neutral").lower()
    key = row.get("key") or ""

    if key == "__unattributed__":
        return (
            f"{name}: ghi nhận {fmt_vnd(payout)} hoa hồng nhưng không có mã SubID, "
            "cần kiểm tra lại link chuyển hướng để đo lường chính xác."
        )
    if cost <= 0 and payout > 0:
        return (
            f"{name}: không phát sinh chi phí Ads trong kỳ nhưng vẫn mang về {fmt_vnd(payout)} "
            "(thường do đơn trễ từ kỳ trước hoặc lượt xem tự nhiên)."
        )
    if roas is not None:
        ret_100k = int(round(roas * 100))
        if color == "green":
            return (
                f"{name}: Bỏ 100k tiền quảng cáo thu về {ret_100k}k hoa hồng bỏ túi "
                f"(lãi ròng {fmt_vnd(row.get('true_net_profit'), signed=True)}) nên tăng tiền."
            )
        if color == "yellow":
            return (
                f"{name}: Bỏ 100k thu về {ret_100k}k, đang hòa vốn hoặc chưa đủ mẫu "
                "nên giữ nguyên để theo dõi thêm và tối ưu video mở đầu."
            )
        return (
            f"{name}: Bỏ 100k chỉ thu về {ret_100k}k "
            f"(lỗ ròng {fmt_vnd(row.get('true_net_profit'), signed=True)}) nên cắt lỗ sớm để tránh đốt tiền."
        )
    return f"{name}: Chi {fmt_vnd(cost)}, thu về {fmt_vnd(payout)} - cần theo dõi thêm."


# ---------------------------------------------------------------------------
# Quick Mode Payload Builder (Compatible with reconcile_pnl.py JSON schema)
# ---------------------------------------------------------------------------

def build_quick_payload(args: argparse.Namespace) -> Dict[str, Any]:
    ads_fee_pct = args.ads_fee_pct
    pending_cancel_pct = args.pending_cancel_pct
    shopee_tax_pct = args.shopee_tax_pct

    raw_ad_spend = float(args.ad_spend)
    total_ad_cost = raw_ad_spend * (1.0 + ads_fee_pct / 100.0)
    comm_completed = float(args.completed_comm)
    comm_pending = float(args.pending_comm)
    comm_cancelled = float(args.cancelled_comm)
    gross_comm = comm_completed + comm_pending + comm_cancelled
    expected_valid_comm = comm_completed + comm_pending * (1.0 - pending_cancel_pct / 100.0)
    net_payout = expected_valid_comm * (1.0 - shopee_tax_pct / 100.0)
    true_net_profit = net_payout - total_ad_cost
    true_net_roas = (net_payout / total_ad_cost) if total_ad_cost > 0 else None
    net_roi_pct = ((true_net_profit / total_ad_cost) * 100.0) if total_ad_cost > 0 else None

    clicks = int(args.clicks)
    true_cpc = (total_ad_cost / clicks) if clicks > 0 else None
    net_epc = (net_payout / clicks) if clicks > 0 else None

    valid_orders = int(args.orders_valid)
    cancelled_orders = int(args.orders_cancelled)
    total_orders = valid_orders + cancelled_orders
    observed_cancel_rate = ((cancelled_orders / total_orders) * 100.0) if total_orders > 0 else 0.0
    cvr = ((valid_orders / clicks) * 100.0) if clicks > 0 else None

    if valid_orders > 0 and (comm_completed + comm_pending) > 0:
        comp_ratio = comm_completed / (comm_completed + comm_pending)
        orders_completed = int(round(valid_orders * comp_ratio))
        orders_pending = max(0, valid_orders - orders_completed)
    else:
        orders_completed = 0
        orders_pending = valid_orders

    if true_net_profit > 0 and (true_net_roas is None or true_net_roas >= 1.30):
        headline_verdict = "ĐANG CÓ LÃI TỐT - SẴN SÀNG MỞ RỘNG (SCALE)"
        overall_color = "green"
    elif true_net_profit >= 0:
        headline_verdict = "LÃI MỎNG / HÒA VỐN - CẦN TỐI ƯU THÊM"
        overall_color = "yellow"
    else:
        headline_verdict = "ĐANG LỖ TIỀN MẶT - CẦN CẮT NHÓM ĐỐT TIỀN NGAY"
        overall_color = "red"

    summary = {
        "key": "__total__",
        "display_name": "TỔNG KỲ BÁO CÁO",
        "raw_ad_spend": round(raw_ad_spend),
        "total_ad_cost": round(total_ad_cost),
        "impressions": 0,
        "clicks": clicks,
        "orders_valid": valid_orders,
        "orders_completed": orders_completed,
        "orders_pending": orders_pending,
        "orders_cancelled": cancelled_orders,
        "orders_direct": valid_orders,
        "orders_indirect": 0,
        "observed_cancel_rate_pct": round(observed_cancel_rate, 1),
        "gmv_valid": 0,
        "gross_comm": round(gross_comm),
        "comm_completed": round(comm_completed),
        "comm_pending": round(comm_pending),
        "comm_cancelled": round(comm_cancelled),
        "expected_valid_comm": round(expected_valid_comm),
        "net_payout": round(net_payout),
        "true_net_profit": round(true_net_profit),
        "true_net_roas": round(true_net_roas, 2) if true_net_roas is not None else None,
        "net_roi_pct": round(net_roi_pct, 1) if net_roi_pct is not None else None,
        "true_cpc": round(true_cpc) if true_cpc is not None else None,
        "net_epc": round(net_epc) if net_epc is not None else None,
        "click_to_order_cvr_pct": round(cvr, 2) if cvr is not None else None,
        "decision": headline_verdict,
        "status_color": overall_color,
    }

    return {
        "period": args.period,
        "group_by": "quick_summary",
        "assumptions": {
            "ads_fee_pct": ads_fee_pct,
            "pending_cancel_pct": pending_cancel_pct,
            "shopee_tax_pct": shopee_tax_pct,
        },
        "headline_verdict": headline_verdict,
        "overall_color": overall_color,
        "summary": summary,
        "unattributed_share_pct": float(args.unattributed_share_pct or 0.0),
        "plain_language_insights": [],
        "breakdown": [],
    }


# ---------------------------------------------------------------------------
# Structured Report Model (8 Sections)
# ---------------------------------------------------------------------------

def build_executive_model(
    payload: Dict[str, Any],
    audience: str,
    report_type: str,
    data_reliability: str,
    prev_period_note: str = "",
) -> Dict[str, Any]:
    s = payload.get("summary", {})
    a = payload.get("assumptions", {})
    breakdown: List[Dict[str, Any]] = payload.get("breakdown", []) or []
    overall_color = payload.get("overall_color", s.get("status_color", "neutral"))
    emoji, light_label, light_summary = traffic_light_meta(overall_color)

    total_cost = float(s.get("total_ad_cost") or 0)
    net_payout = float(s.get("net_payout") or 0)
    net_profit = float(s.get("true_net_profit") or 0)
    roas = s.get("true_net_roas")
    roi_pct = s.get("net_roi_pct")
    orders_valid = int(s.get("orders_valid") or 0)
    clicks = int(s.get("clicks") or 0)
    cpa = (total_cost / orders_valid) if orders_valid > 0 and total_cost > 0 else None

    green_items = [r for r in breakdown if r.get("status_color") == "green" and r.get("key") != "__unattributed__"]
    yellow_items = [r for r in breakdown if r.get("status_color") == "yellow" and r.get("key") != "__unattributed__"]
    red_items = [r for r in breakdown if r.get("status_color") == "red" and r.get("key") != "__unattributed__"]
    unattr_pct = float(payload.get("unattributed_share_pct") or 0.0)

    # 1. Executive Summary (3-5 lines)
    if net_profit > 0:
        verdict_line = f"Kỳ {payload.get('period', 'hiện tại')} đang **CÓ LÃI RÒNG {fmt_vnd(net_profit, signed=True)}** ({emoji} {light_label})."
    elif net_profit == 0:
        verdict_line = f"Kỳ {payload.get('period', 'hiện tại')} đang **HÒA VỐN** ({emoji} {light_label})."
    else:
        verdict_line = f"Kỳ {payload.get('period', 'hiện tại')} đang **LỖ RÒNG {fmt_vnd(net_profit, signed=True)}** ({emoji} {light_label})."

    if roas is not None:
        ret_100k = int(round(roas * 100))
        money_line = (
            f"Tổng chi phí Ads thực trả là **{fmt_vnd(total_cost)}**, thu về **{fmt_vnd(net_payout)}** "
            f"hoa hồng thực nhận dự kiến — tương đương **bỏ 100k thu về {ret_100k}k** (True Net ROAS {fmt_roas(roas)})."
        )
    else:
        money_line = (
            f"Tổng chi phí Ads thực trả là **{fmt_vnd(total_cost)}**, thu về **{fmt_vnd(net_payout)}** "
            "hoa hồng thực nhận dự kiến."
        )

    if red_items and green_items:
        next_step_line = (
            f"Đề xuất hành động ngay: **tắt {len(red_items)} nhóm đang lỗ** và "
            f"**tăng dần ngân sách cho {len(green_items)} nhóm đang xanh** để tối ưu dòng tiền."
        )
    elif green_items:
        next_step_line = (
            f"Đề xuất hành động ngay: **tăng ngân sách +20% đến +30%** cho {len(green_items)} nhóm đang sinh lãi tốt "
            "và sản xuất thêm biến thể video mở đầu (Hook)."
        )
    elif red_items:
        next_step_line = (
            f"Đề xuất hành động ngay: **tạm dừng {len(red_items)} nhóm đang lỗ** để chặn đốt tiền, "
            "rà soát lại sản phẩm và video trước khi chạy lại."
        )
    else:
        next_step_line = f"Đề xuất hành động ngay: {light_summary}"

    exec_summary_lines = [verdict_line, money_line, next_step_line]
    if prev_period_note.strip():
        exec_summary_lines.append(f"So với kỳ trước: {prev_period_note.strip()}")

    # 5. Plain-language explanations for audience
    explanations: List[str] = []
    if breakdown:
        for row in breakdown:
            explanations.append(plain_reason_for_row(row))
    else:
        if roas is not None:
            ret_100k = int(round(roas * 100))
            explanations.append(
                f"Toàn tài khoản: Bỏ 100k tiền quảng cáo thực trả đang thu về {ret_100k}k hoa hồng bỏ túi "
                f"(đã trừ sẵn {a.get('pending_cancel_pct', 15):g}% dự phòng hoàn đơn chờ duyệt và "
                f"{a.get('shopee_tax_pct', 10):g}% thuế TNCN Shopee)."
            )
        if s.get("true_cpc") and s.get("net_epc"):
            explanations.append(
                f"Hiệu quả từng lượt bấm: Mỗi lượt khách bấm tốn {fmt_vnd(s['true_cpc'])} tiền quảng cáo "
                f"nhưng mang về {fmt_vnd(s['net_epc'])} hoa hồng thực nhận."
            )

    # 6. Action Plan (Now / Week / Month)
    now_actions: List[str] = []
    if red_items:
        names = ", ".join(r["display_name"] for r in red_items[:5])
        now_actions.append(f"Tắt ngay các nhóm đang đỏ để chặn lỗ: {names}.")
    if green_items:
        names = ", ".join(r["display_name"] for r in green_items[:5])
        now_actions.append(f"Tăng ngân sách từ tốn +20% đến +30% cho nhóm xanh: {names}.")
    if unattr_pct > 15.0:
        now_actions.append(
            f"Kiểm tra gấp lỗi rò rỉ SubID ({unattr_pct:.1f}% hoa hồng chưa gắn mã) trên Bridge Page và URL Parameters."
        )
    if not now_actions:
        now_actions.append("Giữ nguyên ngân sách hiện tại, theo dõi thêm đủ 48h để Shopee cập nhật hết đơn trễ.")

    week_actions = [
        "Sản xuất thêm 3-5 biến thể video mở đầu (Hook 3 giây) cho các sản phẩm/nhóm đang có lãi tốt để tránh bão hòa quảng cáo.",
        "Kiểm tra các nhóm đang ở mức Vàng: tối ưu lại nút kêu gọi hành động trên trang đệm hoặc đổi sản phẩm phễu.",
        "Đối soát lại tỷ lệ hủy đơn theo từng Shop Shopee; loại bỏ shop có tỷ lệ hủy trên 22%.",
    ]
    month_actions = [
        "Đối chiếu hoa hồng thực nhận đã chốt sổ (Completed) với số tiền Shopee chuyển về ngân hàng để hiệu chỉnh mức dự phòng hoàn.",
        "Tổng hợp Top 20% sản phẩm và video mang lại 80% lợi nhuận ròng làm danh mục chủ lực cho tháng sau.",
        "Cập nhật báo cáo định kỳ vào tab mới trên cùng file Google Docs tổng để theo dõi xu hướng dài hạn.",
    ]

    # 7. Risks & Data Reliability
    comm_completed = float(s.get("comm_completed") or 0)
    comm_pending = float(s.get("comm_pending") or 0)
    valid_comm_total = comm_completed + comm_pending
    pending_share_pct = (comm_pending / valid_comm_total * 100.0) if valid_comm_total > 0 else 0.0
    cancel_rate_pct = float(s.get("observed_cancel_rate_pct") or 0.0)

    risks = [
        f"**Trạng thái độ tin cậy dữ liệu**: {data_reliability}. Shopee thường ghi nhận đơn hàng trễ 24-48 giờ so với tiền quảng cáo tiêu thực tế trên Meta.",
        f"**Tỷ lệ hoa hồng còn chờ duyệt (Pending)**: {pending_share_pct:.1f}% ({fmt_vnd(comm_pending)}). Báo cáo đã khấu trừ trước {a.get('pending_cancel_pct', 15):g}% dự phòng hủy/hoàn cho phần chờ duyệt này.",
        f"**Tỷ lệ đơn không gắn SubID (Empty SubID)**: {unattr_pct:.1f}% tổng hoa hồng"
        + (" — CẢNH BÁO RÒ RỈ TRACKING (>15%), cần kiểm tra link ngay." if unattr_pct > 15.0 else " — nằm trong ngưỡng bình thường."),
        f"**Tỷ lệ hủy đơn quan sát được**: {cancel_rate_pct:.1f}% ({int(s.get('orders_cancelled') or 0)} đơn hủy)"
        + (" — CAO (>22%), cần rà soát lại uy tín shop và nội dung video." if cancel_rate_pct > 22.0 else " — ở mức kiểm soát được."),
        f"**Giả định tài chính áp dụng**: VAT/phí Ads +{a.get('ads_fee_pct', 5):g}%, dự phòng hoàn đơn Pending -{a.get('pending_cancel_pct', 15):g}%, thuế TNCN Shopee -{a.get('shopee_tax_pct', 10):g}%.",
    ]

    title_map = {
        "pnl": f"Báo Cáo Hiệu Quả Kinh Doanh AFF Shopee — {payload.get('period', 'Kỳ hiện tại')}",
        "product-test": f"Báo Cáo Kết Quả Test Sản Phẩm Shopee — {payload.get('period', 'Kỳ hiện tại')}",
        "ads-audit": f"Báo Cáo Kiểm Tra Sức Khỏe Quảng Cáo — {payload.get('period', 'Kỳ hiện tại')}",
    }

    return {
        "title": title_map.get(report_type, title_map["pnl"]),
        "subtitle": (
            f"Người nhận: {audience} | Ngày lập: {datetime.now().strftime('%d/%m/%Y')} | "
            f"Độ tin cậy: {data_reliability}"
        ),
        "audience": audience,
        "period": payload.get("period", "Kỳ hiện tại"),
        "overall_color": overall_color,
        "emoji": emoji,
        "light_label": light_label,
        "light_summary": light_summary,
        "exec_summary_lines": exec_summary_lines,
        "kpis": {
            "total_ad_cost": total_cost,
            "raw_ad_spend": float(s.get("raw_ad_spend") or 0),
            "net_payout": net_payout,
            "true_net_profit": net_profit,
            "true_net_roas": roas,
            "net_roi_pct": roi_pct,
            "clicks": clicks,
            "orders_valid": orders_valid,
            "true_cpc": s.get("true_cpc"),
            "net_epc": s.get("net_epc"),
            "cpa": round(cpa) if cpa is not None else None,
            "gross_comm": float(s.get("gross_comm") or 0),
            "comm_completed": comm_completed,
            "comm_pending": comm_pending,
            "comm_cancelled": float(s.get("comm_cancelled") or 0),
            "expected_valid_comm": float(s.get("expected_valid_comm") or 0),
        },
        "counts": {
            "green": len(green_items),
            "yellow": len(yellow_items),
            "red": len(red_items),
        },
        "breakdown": breakdown,
        "explanations": explanations,
        "action_plan": {
            "now": now_actions,
            "week": week_actions,
            "month": month_actions,
        },
        "risks": risks,
        "glossary": GLOSSARY,
    }


# ---------------------------------------------------------------------------
# Renderers: Markdown, HTML, and Google Docs API batchUpdate JSON
# ---------------------------------------------------------------------------

def render_markdown(model: Dict[str, Any]) -> str:
    k = model["kpis"]
    c = model["counts"]
    lines: List[str] = []

    lines.append(f"# {model['title']}")
    lines.append(f"*{model['subtitle']}*\n")

    lines.append("## 1. Tóm tắt nhanh")
    for ln in model["exec_summary_lines"]:
        lines.append(f"- {ln}")

    lines.append("\n## 2. Đèn tín hiệu")
    lines.append(f"**{model['emoji']} {model['light_label']}**")
    lines.append(f"{model['light_summary']}")
    if model["breakdown"]:
        lines.append(
            f"- Phân bổ nhóm theo dõi: 🟢 **{c['green']} nhóm tăng tiền** | "
            f"🟡 **{c['yellow']} nhóm theo dõi** | 🔴 **{c['red']} nhóm cắt lỗ**"
        )

    lines.append("\n## 3. Bảng chỉ số chính")
    lines.append("| Chỉ số chính | Giá trị thực tế | Ý nghĩa nhanh |")
    lines.append("|---|---:|---|")
    lines.append(f"| **Chi phí Ads thực trả** | **{fmt_vnd(k['total_ad_cost'])}** | Đã gồm tiền chạy Meta ({fmt_vnd(k['raw_ad_spend'])}) + VAT/phí |")
    lines.append(f"| **Hoa hồng thực nhận dự kiến** | **{fmt_vnd(k['net_payout'])}** | Đã trừ đơn hủy, dự phòng hoàn đơn chờ duyệt và thuế TNCN |")
    lines.append(f"| **Lãi / Lỗ ròng bỏ túi** | **{fmt_vnd(k['true_net_profit'], signed=True)}** | Tỷ suất lợi nhuận trên vốn Ads: {fmt_pct(k['net_roi_pct'], signed=True)} |")
    roas_note = (
        f"Bỏ 100k thu về {int(round(k['true_net_roas'] * 100))}k"
        if k["true_net_roas"] is not None
        else "Chưa có chi phí Ads"
    )
    lines.append(f"| **True Net ROAS** | **{fmt_roas(k['true_net_roas'])}** | {roas_note} |")
    if k["clicks"] > 0:
        lines.append(f"| Lượt bấm / Đơn hợp lệ | {k['clicks']:,} / {k['orders_valid']:,} | True CPC: {fmt_vnd(k['true_cpc'])} · Net EPC: {fmt_vnd(k['net_epc'])} · CPA: {fmt_vnd(k['cpa'])} |")

    lines.append("\n## 4. Bảng chi tiết theo chiến dịch / video / sản phẩm")
    if model["breakdown"]:
        lines.append("| Nhóm / SubID | Chi phí Ads thực | Clicks | Đơn hợp lệ | Hoa hồng thực nhận | Lãi / Lỗ ròng | ROAS | Quyết định |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for row in model["breakdown"]:
            row_emoji, _, _ = traffic_light_meta(row.get("status_color", "neutral"))
            lines.append(
                f"| {row['display_name']} | {fmt_vnd(row['total_ad_cost'])} | {row['clicks']} | "
                f"{row['orders_valid']} | {fmt_vnd(row['net_payout'])} | "
                f"**{fmt_vnd(row['true_net_profit'], signed=True)}** | {fmt_roas(row['true_net_roas'])} | "
                f"{row_emoji} {row['decision']} |"
            )
    else:
        lines.append("*Báo cáo ở chế độ tổng hợp nhanh (chưa tách chi tiết từng chiến dịch/video). Xuất thêm file CSV Meta Ads + Shopee để xem bảng chi tiết theo SubID.*")

    lines.append(f"\n## 5. Giải thích cho {model['audience']}")
    for exp in model["explanations"]:
        lines.append(f"- {exp}")

    lines.append("\n## 6. Kế hoạch hành động")
    lines.append("### Làm ngay (trong 24h)")
    for item in model["action_plan"]["now"]:
        lines.append(f"- {item}")
    lines.append("\n### Trong tuần (7 ngày)")
    for item in model["action_plan"]["week"]:
        lines.append(f"- {item}")
    lines.append("\n### Trong tháng (30 ngày)")
    for item in model["action_plan"]["month"]:
        lines.append(f"- {item}")

    lines.append("\n## 7. Rủi ro và độ tin cậy của số liệu")
    for r in model["risks"]:
        lines.append(f"- {r}")

    lines.append("\n## 8. Từ điển thuật ngữ")
    lines.append("| Thuật ngữ | Giải thích ngắn gọn |")
    lines.append("|---|---|")
    for term, desc in model["glossary"]:
        lines.append(f"| **{term}** | {desc} |")

    return "\n".join(lines) + "\n"


def render_html(model: Dict[str, Any]) -> str:
    k = model["kpis"]
    bg, fg = COLORS_HEX.get(model["overall_color"], COLORS_HEX["neutral"])
    e = html.escape

    summary_li = "".join(f"<li>{e(ln.replace('**', ''))}</li>" for ln in model["exec_summary_lines"])
    exp_li = "".join(f"<li>{e(x)}</li>" for x in model["explanations"])
    now_li = "".join(f"<li>{e(x)}</li>" for x in model["action_plan"]["now"])
    week_li = "".join(f"<li>{e(x)}</li>" for x in model["action_plan"]["week"])
    month_li = "".join(f"<li>{e(x)}</li>" for x in model["action_plan"]["month"])
    risk_li = "".join(f"<li>{e(x.replace('**', ''))}</li>" for x in model["risks"])
    gloss_rows = "".join(
        f"<tr><td><strong>{e(t)}</strong></td><td>{e(d)}</td></tr>"
        for t, d in model["glossary"]
    )

    if model["breakdown"]:
        b_rows = []
        for row in model["breakdown"]:
            r_bg, r_fg = COLORS_HEX.get(row.get("status_color", "neutral"), COLORS_HEX["neutral"])
            r_emoji, _, _ = traffic_light_meta(row.get("status_color", "neutral"))
            b_rows.append(
                f"<tr>"
                f"<td>{e(str(row['display_name']))}</td>"
                f"<td class='num'>{e(fmt_vnd(row['total_ad_cost']))}</td>"
                f"<td class='num'>{int(row['clicks']):,}</td>"
                f"<td class='num'>{int(row['orders_valid']):,}</td>"
                f"<td class='num'>{e(fmt_vnd(row['net_payout']))}</td>"
                f"<td class='num'><strong>{e(fmt_vnd(row['true_net_profit'], signed=True))}</strong></td>"
                f"<td class='num'>{e(fmt_roas(row['true_net_roas']))}</td>"
                f"<td style='background:{r_bg};color:{r_fg};font-weight:700;'>{r_emoji} {e(str(row['decision']))}</td>"
                f"</tr>"
            )
        breakdown_html = (
            "<table><thead><tr>"
            "<th>Nhóm / SubID</th><th class='num'>Chi phí Ads</th><th class='num'>Clicks</th>"
            "<th class='num'>Đơn hợp lệ</th><th class='num'>Hoa hồng ròng</th>"
            "<th class='num'>Lãi / Lỗ ròng</th><th class='num'>ROAS</th><th>Quyết định</th>"
            "</tr></thead><tbody>" + "".join(b_rows) + "</tbody></table>"
        )
    else:
        breakdown_html = "<p class='muted'>Báo cáo ở chế độ tổng hợp nhanh (chưa tách chi tiết theo SubID).</p>"

    profit_color = "#137333" if k["true_net_profit"] >= 0 else "#C5221F"
    roas_sub = (
        f"Bỏ 100k thu về {int(round(k['true_net_roas'] * 100))}k"
        if k["true_net_roas"] is not None
        else "Chưa có chi phí Ads"
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>{e(model['title'])}</title>
<style>
  body {{ font-family: 'Be Vietnam Pro', Roboto, Arial, sans-serif; color: #1E293B; max-width: 820px; margin: 24px auto; line-height: 1.45; font-size: 13px; }}
  h1 {{ color: #1B365D; font-size: 22px; margin-bottom: 4px; }}
  .subtitle {{ color: #64748B; font-size: 12px; margin-bottom: 16px; }}
  h2 {{ color: #1B365D; font-size: 15px; margin-top: 20px; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }}
  h3 {{ color: #334155; font-size: 13px; margin-bottom: 4px; }}
  .callout {{ background: {bg}; border-left: 4px solid {fg}; padding: 12px 14px; border-radius: 4px; margin: 12px 0; }}
  .callout-title {{ color: {fg}; font-weight: 700; font-size: 14px; margin-bottom: 6px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 12px 0; }}
  .kpi-card {{ background: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 6px; padding: 10px; }}
  .kpi-label {{ color: #64748B; font-size: 11px; text-transform: uppercase; font-weight: 600; }}
  .kpi-val {{ color: #1B365D; font-size: 17px; font-weight: 700; margin-top: 4px; }}
  .kpi-sub {{ color: #64748B; font-size: 11px; margin-top: 2px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 12px; }}
  th {{ background: #1B365D; color: #FFFFFF; padding: 7px 8px; text-align: left; }}
  td {{ border: 1px solid #CBD5E1; padding: 6px 8px; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  .num {{ text-align: right; }}
  .muted {{ color: #64748B; font-style: italic; }}
  .risk-box {{ background: #FEF7E0; border-left: 4px solid #B06000; padding: 10px 14px; border-radius: 4px; }}
</style>
</head>
<body>
  <h1>{e(model['title'])}</h1>
  <div class="subtitle">{e(model['subtitle'])}</div>

  <div class="callout">
    <div class="callout-title">{model['emoji']} {e(model['light_label'])}</div>
    <ul>{summary_li}</ul>
  </div>

  <h2>3. Bảng chỉ số chính</h2>
  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Chi phí Ads thực trả</div>
      <div class="kpi-val">{e(fmt_vnd(k['total_ad_cost']))}</div>
      <div class="kpi-sub">Meta: {e(fmt_vnd(k['raw_ad_spend']))}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Hoa hồng thực nhận</div>
      <div class="kpi-val">{e(fmt_vnd(k['net_payout']))}</div>
      <div class="kpi-sub">Đã trừ dự phòng &amp; thuế</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Lãi / Lỗ ròng</div>
      <div class="kpi-val" style="color:{profit_color};">{e(fmt_vnd(k['true_net_profit'], signed=True))}</div>
      <div class="kpi-sub">ROI: {e(fmt_pct(k['net_roi_pct'], signed=True))}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">True Net ROAS</div>
      <div class="kpi-val">{e(fmt_roas(k['true_net_roas']))}</div>
      <div class="kpi-sub">{e(roas_sub)}</div>
    </div>
  </div>

  <h2>4. Bảng chi tiết</h2>
  {breakdown_html}

  <h2>5. Giải thích cho {e(model['audience'])}</h2>
  <ul>{exp_li}</ul>

  <h2>6. Kế hoạch hành động</h2>
  <h3>Làm ngay (trong 24h)</h3><ul>{now_li}</ul>
  <h3>Trong tuần (7 ngày)</h3><ul>{week_li}</ul>
  <h3>Trong tháng (30 ngày)</h3><ul>{month_li}</ul>

  <h2>7. Rủi ro và độ tin cậy của số liệu</h2>
  <div class="risk-box"><ul>{risk_li}</ul></div>

  <h2>8. Từ điển thuật ngữ</h2>
  <table><thead><tr><th style="width:24%;">Thuật ngữ</th><th>Giải thích ngắn gọn</th></tr></thead><tbody>{gloss_rows}</tbody></table>
</body>
</html>
"""


def build_gdocs_batch_update(model: Dict[str, Any], tab_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Build a deterministic Google Docs API `documents.batchUpdate` payload
    inserting the complete 8-section structured report with styles and semantic colors.
    """
    requests: List[Dict[str, Any]] = []
    cursor = 1  # Google Docs body content starts at index 1

    def loc(idx: int) -> Dict[str, Any]:
        d: Dict[str, Any] = {"index": idx}
        if tab_id:
            d["tabId"] = tab_id
        return d

    def rng(start: int, end: int) -> Dict[str, Any]:
        d: Dict[str, Any] = {"startIndex": start, "endIndex": end}
        if tab_id:
            d["tabId"] = tab_id
        return d

    def append_para(
        text: str,
        named_style: str = "NORMAL_TEXT",
        font_size_pt: float = 10.0,
        bold: bool = False,
        italic: bool = False,
        fg_color_key: str = "ink",
        bg_color_key: Optional[str] = None,
        bullet: bool = False,
    ) -> None:
        nonlocal cursor
        line = text.rstrip("\n") + "\n"
        start = cursor
        end = start + len(line)

        requests.append({"insertText": {"location": loc(start), "text": line}})
        requests.append({
            "updateParagraphStyle": {
                "range": rng(start, end),
                "paragraphStyle": {"namedStyleType": named_style},
                "fields": "namedStyleType",
            }
        })

        text_style: Dict[str, Any] = {
            "weightedFontFamily": {"fontFamily": "Be Vietnam Pro"},
            "fontSize": {"magnitude": font_size_pt, "unit": "PT"},
            "bold": bold,
            "italic": italic,
            "foregroundColor": {"color": {"rgbColor": COLORS_RGB[fg_color_key]}},
        }
        fields = ["weightedFontFamily", "fontSize", "bold", "italic", "foregroundColor"]
        if bg_color_key:
            text_style["backgroundColor"] = {"color": {"rgbColor": COLORS_RGB[bg_color_key]}}
            fields.append("backgroundColor")

        requests.append({
            "updateTextStyle": {
                "range": rng(start, end - 1),
                "textStyle": text_style,
                "fields": ",".join(fields),
            }
        })

        if bullet:
            requests.append({
                "createParagraphBullets": {
                    "range": rng(start, end),
                    "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE",
                }
            })

        cursor = end

    # Title & Subtitle
    append_para(model["title"], named_style="TITLE", font_size_pt=20.0, bold=True, fg_color_key="navy")
    append_para(model["subtitle"], named_style="SUBTITLE", font_size_pt=9.5, italic=True, fg_color_key="muted")

    # 1. Tóm tắt nhanh
    append_para("1. Tóm tắt nhanh", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    for ln in model["exec_summary_lines"]:
        append_para(ln.replace("**", ""), font_size_pt=10.0, bullet=True)

    # 2. Đèn tín hiệu
    c_key = model["overall_color"] if model["overall_color"] in ("green", "yellow", "red") else "neutral"
    append_para("2. Đèn tín hiệu", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    append_para(
        f" {model['emoji']} {model['light_label']} ",
        font_size_pt=11.0,
        bold=True,
        fg_color_key=f"{c_key}_fg",
        bg_color_key=f"{c_key}_bg",
    )
    append_para(model["light_summary"], font_size_pt=10.0)

    # 3. Bảng chỉ số chính
    k = model["kpis"]
    append_para("3. Bảng chỉ số chính", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    append_para(f"Chi phí Ads thực trả: {fmt_vnd(k['total_ad_cost'])} (Tiền chạy Meta: {fmt_vnd(k['raw_ad_spend'])})", bullet=True)
    append_para(f"Hoa hồng thực nhận dự kiến: {fmt_vnd(k['net_payout'])} (Đã trừ đơn hủy, dự phòng hoàn và thuế TNCN)", bullet=True)
    profit_fg = "green_fg" if k["true_net_profit"] >= 0 else "red_fg"
    append_para(
        f"Lãi / Lỗ ròng bỏ túi: {fmt_vnd(k['true_net_profit'], signed=True)} (Net ROI: {fmt_pct(k['net_roi_pct'], signed=True)})",
        bold=True,
        fg_color_key=profit_fg,
        bullet=True,
    )
    append_para(f"True Net ROAS: {fmt_roas(k['true_net_roas'])}", bold=True, fg_color_key="navy", bullet=True)
    if k["clicks"] > 0:
        append_para(
            f"Lượt bấm: {k['clicks']:,} | Đơn hợp lệ: {k['orders_valid']:,} | True CPC: {fmt_vnd(k['true_cpc'])} | Net EPC: {fmt_vnd(k['net_epc'])}",
            bullet=True,
        )

    # 4. Bảng chi tiết
    append_para("4. Bảng chi tiết theo chiến dịch / video / sản phẩm", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    if model["breakdown"]:
        for row in model["breakdown"]:
            rc = row.get("status_color") if row.get("status_color") in ("green", "yellow", "red") else "neutral"
            r_emoji, _, _ = traffic_light_meta(rc)
            append_para(
                f"{r_emoji} [{row['decision']}] {row['display_name']} | Ads: {fmt_vnd(row['total_ad_cost'])} | "
                f"Hoa hồng ròng: {fmt_vnd(row['net_payout'])} | Lãi/Lỗ: {fmt_vnd(row['true_net_profit'], signed=True)} | "
                f"ROAS: {fmt_roas(row['true_net_roas'])}",
                font_size_pt=9.5,
                fg_color_key=f"{rc}_fg",
                bg_color_key=f"{rc}_bg",
            )
    else:
        append_para("Báo cáo ở chế độ tổng hợp nhanh (chưa tách chi tiết theo SubID).", italic=True, fg_color_key="muted")

    # 5. Giải thích cho Sếp
    append_para(f"5. Giải thích cho {model['audience']}", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    for exp in model["explanations"]:
        append_para(exp, bullet=True)

    # 6. Kế hoạch hành động
    append_para("6. Kế hoạch hành động", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    append_para("Làm ngay (trong 24h)", named_style="HEADING_2", font_size_pt=11.0, bold=True, fg_color_key="slate")
    for item in model["action_plan"]["now"]:
        append_para(item, bullet=True)
    append_para("Trong tuần (7 ngày)", named_style="HEADING_2", font_size_pt=11.0, bold=True, fg_color_key="slate")
    for item in model["action_plan"]["week"]:
        append_para(item, bullet=True)
    append_para("Trong tháng (30 ngày)", named_style="HEADING_2", font_size_pt=11.0, bold=True, fg_color_key="slate")
    for item in model["action_plan"]["month"]:
        append_para(item, bullet=True)

    # 7. Rủi ro và độ tin cậy của số liệu
    append_para("7. Rủi ro và độ tin cậy của số liệu", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    for r in model["risks"]:
        append_para(r.replace("**", ""), font_size_pt=9.5, fg_color_key="yellow_fg", bg_color_key="yellow_bg", bullet=True)

    # 8. Từ điển thuật ngữ
    append_para("8. Từ điển thuật ngữ", named_style="HEADING_1", font_size_pt=13.0, bold=True, fg_color_key="navy")
    for term, desc in model["glossary"]:
        append_para(f"{term}: {desc}", font_size_pt=9.0, fg_color_key="slate", bullet=True)

    return {
        "metadata": {
            "title": model["title"],
            "period": model["period"],
            "audience": model["audience"],
            "overall_color": model["overall_color"],
            "tab_id": tab_id,
            "sharing_policy": "RESTRICTED_ONLY_NO_PUBLIC_LINK",
        },
        "requests": requests,
    }


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build 8-section Executive Report (Markdown / HTML / Google Docs batchUpdate JSON)"
    )
    parser.add_argument("--input", type=Path, help="Path to JSON output from shopee-aff-pnl-tracker/scripts/reconcile_pnl.py")
    parser.add_argument("--audience", default="Sếp", help="Target reader label (default: 'Sếp')")
    parser.add_argument("--report-type", choices=["pnl", "product-test", "ads-audit"], default="pnl")
    parser.add_argument(
        "--data-reliability",
        default="Sơ bộ (Shopee cập nhật đơn trễ 24-48h)",
        help="Data freshness/reliability note",
    )
    parser.add_argument("--prev-period-note", default="", help="Optional 1-line comparison vs previous period")
    parser.add_argument("--tab-id", default=None, help="Optional Google Docs tabId for weekly tab updates")

    # Quick mode flags
    parser.add_argument("--quick", action="store_true", help="Compute directly from CLI numbers without an input JSON")
    parser.add_argument("--period", default="Kỳ báo cáo hiện tại")
    parser.add_argument("--ad-spend", type=float, default=0.0)
    parser.add_argument("--clicks", type=int, default=0)
    parser.add_argument("--completed-comm", type=float, default=0.0)
    parser.add_argument("--pending-comm", type=float, default=0.0)
    parser.add_argument("--cancelled-comm", type=float, default=0.0)
    parser.add_argument("--orders-valid", type=int, default=0)
    parser.add_argument("--orders-cancelled", type=int, default=0)
    parser.add_argument("--ads-fee-pct", type=float, default=5.0)
    parser.add_argument("--pending-cancel-pct", type=float, default=15.0)
    parser.add_argument("--shopee-tax-pct", type=float, default=10.0)
    parser.add_argument("--unattributed-share-pct", type=float, default=0.0)

    # Outputs
    parser.add_argument("--markdown-out", type=Path, help="Write 8-section Markdown report to path")
    parser.add_argument("--html-out", type=Path, help="Write styled HTML report to path")
    parser.add_argument("--gdocs-batch-out", type=Path, help="Write Google Docs API batchUpdate JSON to path")

    args = parser.parse_args()

    if args.quick:
        payload = build_quick_payload(args)
    else:
        if not args.input or not args.input.exists():
            parser.error("Cần truyền --input <pnl_report_data.json> (từ Skill 1) hoặc bật --quick.")
        payload = json.loads(args.input.read_text(encoding="utf-8"))

    model = build_executive_model(
        payload=payload,
        audience=args.audience,
        report_type=args.report_type,
        data_reliability=args.data_reliability,
        prev_period_note=args.prev_period_note,
    )

    md_text = render_markdown(model)
    if args.markdown_out:
        args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_out.write_text(md_text, encoding="utf-8")

    if args.html_out:
        args.html_out.parent.mkdir(parents=True, exist_ok=True)
        args.html_out.write_text(render_html(model), encoding="utf-8")

    if args.gdocs_batch_out:
        args.gdocs_batch_out.parent.mkdir(parents=True, exist_ok=True)
        batch_payload = build_gdocs_batch_update(model, tab_id=args.tab_id)
        args.gdocs_batch_out.write_text(
            json.dumps(batch_payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print(md_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
