#!/usr/bin/env python3
"""Shopee Affiliate Bridge Page Scaffolder & Pre-Launch Auditor (Cloudflare Pages).

Generates ultra-fast (<50KB), mobile-first Bridge Pages for Shopee Affiliate:
  - prelander : Single-product 1-screen high-CTR pre-lander (default for Paid Ads)
  - review    : Short honest review / advertorial pre-lander (for higher-ticket items)
  - ministore : 1-screen multi-product curated hub with instant search & category filter

Includes dual Meta Pixel + Cloudflare Pages CAPI (/functions/api/capi.js) with
shared event_id deduplication, EMQ >= 8.0 enrichment, automatic UTM -> Shopee
SubID (s1-s2-s3-s4-s5) propagation, Meta Policy compliance (disclosure + privacy.html),
default 1-tap Shopee redirect UX (with optional voucher mini-form toggle), and
a built-in `audit` command to verify pages before spending ad budget.

Zero external dependencies (Python 3.9+ standard library only).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
import unicodedata
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
ASSETS_DIR = SKILL_ROOT / "assets"


# ---------------------------------------------------------------------------
# Helpers & formatting
# ---------------------------------------------------------------------------

def esc(val: Any) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def slugify(text: str, max_len: int = 28) -> str:
    s = str(text or "").replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return (s[:max_len].strip("_") or "sp01")


def format_vnd(amount: Any) -> str:
    try:
        n = int(round(float(amount)))
        if n <= 0:
            return ""
        return f"{n:,}".replace(",", ".") + "đ"
    except (TypeError, ValueError):
        return str(amount or "")


def compute_discount_pct(price: Any, original_price: Any) -> Optional[int]:
    try:
        p = float(price)
        op = float(original_price)
        if p > 0 and op > p:
            return int(round((op - p) / op * 100))
    except (TypeError, ValueError):
        pass
    return None


def safe_json_for_script(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")


def placeholder_svg_data_uri(label: str) -> str:
    short = esc((label or "Ảnh sản phẩm")[:36])
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600">'
        '<rect width="800" height="600" fill="#f1f5f9"/>'
        '<rect x="24" y="24" width="752" height="552" rx="24" fill="#ffffff" stroke="#e2e8f0" stroke-width="3"/>'
        '<text x="400" y="285" text-anchor="middle" font-family="sans-serif" font-size="26" font-weight="700" fill="#334155">'
        f"{short}</text>"
        '<text x="400" y="330" text-anchor="middle" font-family="sans-serif" font-size="18" fill="#64748b">'
        'Thay bằng ảnh sản phẩm WebP (&lt; 80KB)</text></svg>'
    )
    from urllib.parse import quote
    return "data:image/svg+xml;charset=utf-8," + quote(svg)


def shop_badge_label(shop_type: str) -> str:
    t = str(shop_type or "").strip().lower()
    if t in {"mall", "shopee_mall", "shopee mall"}:
        return "Gian hàng chính hãng Mall"
    if t in {"yeuthich+", "yeu_thich_plus", "preferred+", "preferred_plus", "yêu thích+"}:
        return "Shop Yêu Thích+"
    if t in {"yeuthich", "yeu_thich", "preferred", "yêu thích"}:
        return "Shop Yêu Thích"
    return "Shop uy tín trên Shopee"


# ---------------------------------------------------------------------------
# Shared HTML fragments (CSS, Head, Optional Voucher Form, Footer)
# ---------------------------------------------------------------------------

BASE_CSS = """
:root{--bg:#f8fafc;--card:#ffffff;--ink:#0f172a;--muted:#475569;--line:#e2e8f0;--brand:#ea580c;--brand-dark:#c2410c;--ok:#15803d;--ok-bg:#dcfce7;--warn-bg:#fff7ed;--radius:14px}
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;min-height:100dvh;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5;padding-bottom:calc(86px + env(safe-area-inset-bottom))}
a{color:inherit}
img{max-width:100%;height:auto;display:block}
.wrap{max-width:560px;margin:0 auto;padding:12px 14px 24px}
.wrap-wide{max-width:860px;margin:0 auto;padding:12px 14px 28px}
.topbar{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px;color:var(--muted);padding:6px 2px 10px}
.pill{display:inline-flex;align-items:center;gap:5px;background:var(--ok-bg);color:var(--ok);font-weight:700;padding:4px 10px;border-radius:999px;font-size:12px}
.pill-soft{background:#f1f5f9;color:#334155;font-weight:600}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:14px;box-shadow:0 1px 2px rgba(15,23,42,.04);margin-bottom:12px}
.hero-img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;background:#f1f5f9;margin-bottom:12px}
h1{font-size:21px;line-height:1.3;margin:0 0 8px;letter-spacing:-.01em}
h2{font-size:16px;line-height:1.35;margin:0 0 10px}
.sub{margin:0 0 12px;font-size:14px;color:var(--muted)}
.price-row{display:flex;align-items:baseline;flex-wrap:wrap;gap:8px;margin:10px 0 6px}
.price-now{font-size:26px;font-weight:800;color:var(--brand)}
.price-old{font-size:14px;color:#94a3b8;text-decoration:line-through}
.discount{font-size:12px;font-weight:700;background:#ffedd5;color:var(--brand-dark);padding:2px 8px;border-radius:6px}
.voucher-note{font-size:12.5px;color:#9a3412;background:var(--warn-bg);border:1px dashed #fdba74;border-radius:10px;padding:8px 10px;margin:8px 0 12px}
.cta-btn{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;background:var(--brand);color:#fff;text-decoration:none;font-weight:800;font-size:16px;padding:14px 16px;border-radius:12px;border:0;cursor:pointer;text-align:center;box-shadow:0 4px 12px rgba(234,88,12,.25);transition:background .15s ease,transform .1s ease}
.cta-btn:active{transform:scale(.99)}
.cta-btn:hover{background:var(--brand-dark)}
.cta-sub{display:block;text-align:center;font-size:11.5px;color:var(--muted);margin-top:6px}
.usp-list{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.usp-list li{display:flex;align-items:flex-start;gap:8px;font-size:14px}
.usp-check{flex:0 0 auto;width:20px;height:20px;border-radius:999px;background:var(--ok-bg);color:var(--ok);display:inline-flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;margin-top:2px}
.pros-cons{display:grid;gap:10px}
@media(min-width:520px){.pros-cons{grid-template-columns:1fr 1fr}}
.box-pro{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:10px 12px;font-size:13.5px}
.box-con{background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:10px 12px;font-size:13.5px}
.box-pro h3,.box-con h3{margin:0 0 6px;font-size:14px}
.box-pro ul,.box-con ul{margin:0;padding-left:18px}
details.faq{border-top:1px solid var(--line);padding:9px 0}
details.faq:first-of-type{border-top:0;padding-top:0}
details.faq summary{font-weight:600;font-size:14px;cursor:pointer;list-style:none}
details.faq p{margin:6px 0 0;font-size:13.5px;color:var(--muted)}
.sticky-bar{position:fixed;left:0;right:0;bottom:0;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-top:1px solid var(--line);padding:10px 14px calc(10px + env(safe-area-inset-bottom));z-index:50}
.sticky-inner{max-width:560px;margin:0 auto;display:flex;align-items:center;gap:10px}
.sticky-price{flex:0 0 auto;line-height:1.2}
.sticky-price strong{display:block;font-size:17px;color:var(--brand)}
.sticky-price span{font-size:11px;color:var(--muted)}
.sticky-bar .cta-btn{padding:12px 14px;font-size:15px}
.voucher-box{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:12px}
.voucher-form{display:flex;gap:8px;margin-top:8px}
.voucher-form input{flex:1;min-width:0;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:14px}
.voucher-form button{flex:0 0 auto;padding:10px 14px;border:0;border-radius:10px;background:#0f172a;color:#fff;font-weight:700;font-size:13px;cursor:pointer}
.voucher-result{margin-top:8px;padding:9px 10px;border-radius:8px;background:var(--ok-bg);color:var(--ok);font-size:13px;font-weight:600}
.search-row{display:flex;gap:8px;margin-bottom:10px}
.search-input{width:100%;padding:11px 13px;border:1px solid #cbd5e1;border-radius:12px;font-size:14px;background:#fff}
.chips{display:flex;gap:6px;overflow-x:auto;padding-bottom:6px;margin-bottom:10px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;border:1px solid var(--line);background:#fff;color:var(--ink);padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;cursor:pointer}
.chip.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
@media(min-width:680px){.grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}}
.p-card{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.p-card img{width:100%;aspect-ratio:1/1;object-fit:cover;background:#f1f5f9}
.p-body{padding:10px;display:flex;flex-direction:column;gap:6px;flex:1}
.p-badge{font-size:11px;font-weight:700;color:var(--ok)}
.p-title{font-size:13.5px;font-weight:700;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin:0}
.p-price{font-size:15px;font-weight:800;color:var(--brand);margin-top:auto}
.p-cta{display:block;width:100%;text-align:center;background:var(--brand);color:#fff;text-decoration:none;font-size:13px;font-weight:700;padding:9px 10px;border-radius:9px}
.p-cta:hover{background:var(--brand-dark)}
footer{margin-top:16px;padding:12px 4px;border-top:1px solid var(--line);font-size:12px;color:var(--muted);line-height:1.55}
footer a{text-decoration:underline}
""".strip()


def render_head(cfg: Dict[str, Any], page_title: str, meta_desc: str) -> str:
    domain_verif = (cfg.get("domainVerification") or "").strip()
    verif_tag = (
        f'  <meta name="facebook-domain-verification" content="{esc(domain_verif)}" />\n'
        if domain_verif
        else '  <!-- Thêm mã xác minh tên miền Meta tại đây: <meta name="facebook-domain-verification" content="..." /> -->\n'
    )
    bridge_config = {
        "pageType": cfg.get("type", "prelander"),
        "pixelId": cfg.get("pixelId") or "YOUR_PIXEL_ID",
        "capiEndpoint": cfg.get("capiEndpoint") or "/api/capi",
        "enableCapi": cfg.get("enableCapi", True),
        "currency": "VND",
        "redirectDelayMs": cfg.get("redirectDelayMs", 180),
        "fireCustomOutbound": bool(cfg.get("fireCustomOutbound", False)),
        "affiliateId": cfg.get("affiliateId") or "",
        "defaultSubIds": cfg.get("defaultSubIds")
        or {
            "sub_id1": "direct",
            "sub_id2": "broad",
            "sub_id3": "main",
            "sub_id4": "bridge",
        },
        "defaultProduct": {
            "id": cfg.get("productId") or slugify(cfg.get("title", "sp01")),
            "name": cfg.get("title") or "Sản phẩm Shopee",
            "value": cfg.get("price") or 0,
        },
    }
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="robots" content="noindex,nofollow" />
{verif_tag}  <style>{BASE_CSS}</style>
  <script>window.BRIDGE_CONFIG = {safe_json_for_script(bridge_config)};</script>
  <script src="/assets/tracking-core.js" defer></script>
</head>"""


def render_cta_attrs(
    shopee_url: str,
    affiliate_id: str,
    product_id: str,
    product_name: str,
    price: Any,
    cta_slot: str,
) -> str:
    clean_url = (shopee_url or "").strip()
    is_origin_shopee = (
        bool(affiliate_id)
        and bool(clean_url)
        and "an_redir" not in clean_url
        and "s.shopee.vn/" not in clean_url
    )
    attrs = [
        f'href="{esc(clean_url or "#")}"',
        'data-shopee-cta="1"',
        f'data-cta-slot="{esc(cta_slot)}"',
        f'data-product-id="{esc(product_id)}"',
        f'data-product-name="{esc(product_name)}"',
        f'data-product-value="{esc(price or 0)}"',
        'rel="nofollow sponsored noopener"',
    ]
    if is_origin_shopee:
        attrs.append(f'data-origin-url="{esc(clean_url)}"')
        attrs.append(f'data-affiliate-id="{esc(affiliate_id)}"')
    else:
        attrs.append(f'data-shopee-url="{esc(clean_url)}"')
    return " ".join(attrs)


def render_optional_voucher_form(cfg: Dict[str, Any]) -> str:
    if not cfg.get("enableVoucherForm"):
        return ""
    voucher_hint = cfg.get("voucherResultText") or (
        "Mẹo: Bấm nút sang Shopee bên trên → vào mục Voucher của Shop + Mã Freeship Extra để áp cùng lúc."
    )
    return f"""
    <section class="voucher-box" aria-label="Nhận gợi ý mã ưu đãi tùy chọn">
      <div style="font-size:13.5px;font-weight:700">Tùy chọn: Nhận thông báo mã giảm giá mới (không bắt buộc)</div>
      <div style="font-size:12px;color:var(--muted);margin-top:2px">Bạn vẫn có thể bấm nút mua trực tiếp phía trên ngay lập tức.</div>
      <form class="voucher-form" data-voucher-form="1">
        <input type="text" data-voucher-contact="1" placeholder="Nhập SĐT hoặc Email..." autocomplete="email" required />
        <button type="submit">Nhận gợi ý</button>
      </form>
      <div class="voucher-result" data-voucher-result="1" hidden>{esc(voucher_hint)}</div>
    </section>"""


def render_footer(cfg: Dict[str, Any]) -> str:
    site_name = cfg.get("siteName") or "Góc Review & Săn Deal"
    return f"""
    <footer>
      <div><strong>Công bố minh bạch (Affiliate Disclosure):</strong> {esc(site_name)} là trang tổng hợp đánh giá độc lập, không phải trang web chính thức của Shopee. Khi bạn bấm nút chuyển sang Shopee và phát sinh đơn hàng hợp lệ, chúng tôi có thể nhận một khoản hoa hồng tiếp thị liên kết nhỏ mà không làm tăng giá sản phẩm của bạn.</div>
      <div style="margin-top:6px">Giá bán, tình trạng tồn kho và mã giảm giá có thể thay đổi trực tiếp trên Shopee. Xem thêm <a href="/privacy.html">Chính sách bảo mật &amp; Điều khoản sử dụng</a>.</div>
    </footer>"""


# ---------------------------------------------------------------------------
# Archetype 1: Pre-lander 1 màn hình (Default for Paid Ads)
# ---------------------------------------------------------------------------

def render_prelander(cfg: Dict[str, Any]) -> str:
    title = cfg.get("title") or "Sản phẩm nổi bật trên Shopee"
    headline = cfg.get("headline") or title
    subheadline = cfg.get("subheadline") or "Xem nhanh thông tin nổi bật và bấm chuyển thẳng sang gian hàng Shopee để kiểm tra giá ưu đãi mới nhất."
    price = cfg.get("price") or 0
    original_price = cfg.get("originalPrice") or 0
    price_str = format_vnd(price)
    old_price_str = format_vnd(original_price)
    disc = compute_discount_pct(price, original_price)
    shop_name = cfg.get("shopName") or "Gian hàng uy tín"
    badge = shop_badge_label(cfg.get("shopType") or "mall")
    rating = cfg.get("rating") or "4.9"
    sold = cfg.get("sold") or "1k+ đã bán"
    voucher_note = cfg.get("voucherNote") or "Gợi ý: Kiểm tra mục Voucher của Shop & Freeship Extra trực tiếp trên trang Shopee trước khi thanh toán."
    cta_text = cfg.get("ctaText") or "Xem giá ưu đãi & Mua trên Shopee →"
    image_url = (cfg.get("imageUrl") or "").strip() or placeholder_svg_data_uri(title)
    product_id = cfg.get("productId") or slugify(title)
    shopee_url = cfg.get("shopeeUrl") or ""
    affiliate_id = cfg.get("affiliateId") or ""

    usps = cfg.get("usps") or [
        "Gian hàng uy tín, nhiều đánh giá thực tế từ người mua trước.",
        "Hỗ trợ kiểm tra thông số, đánh giá sao và phí vận chuyển minh bạch trên Shopee.",
        "Áp dụng đồng thời mã giảm giá của Shop và voucher sàn Shopee (nếu còn lượt).",
    ]
    faqs = cfg.get("faqs") or [
        {
            "q": "Mua hàng có đảm bảo đúng gian hàng không?",
            "a": "Nút bấm chuyển thẳng bạn sang trang sản phẩm gốc trên ứng dụng/website Shopee để tự kiểm tra đánh giá, hình ảnh thực tế và chính sách đổi trả.",
        },
        {
            "q": "Chính sách giao hàng & đổi trả thế nào?",
            "a": "Mọi đơn hàng được đặt và bảo vệ trực tiếp theo chính sách giao nhận, đồng kiểm và Trả hàng/Hoàn tiền của Shopee.",
        },
    ]

    usp_html = "\n".join(
        f'        <li><span class="usp-check" aria-hidden="true">✓</span><span>{esc(u)}</span></li>'
        for u in usps
    )
    faq_html = "\n".join(
        f'      <details class="faq"><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>'
        for f in faqs
    )

    hero_cta_attrs = render_cta_attrs(shopee_url, affiliate_id, product_id, title, price, "hero_cta")
    sticky_cta_attrs = render_cta_attrs(shopee_url, affiliate_id, product_id, title, price, "sticky_cta")

    price_block = ""
    if price_str:
        old_html = f'<span class="price-old">{esc(old_price_str)}</span>' if old_price_str else ""
        disc_html = f'<span class="discount">-{disc}%</span>' if disc else ""
        price_block = f'<div class="price-row"><span class="price-now">{esc(price_str)}</span>{old_html}{disc_html}</div>'

    sticky_price_html = (
        f'<div class="sticky-price"><strong>{esc(price_str)}</strong><span>Giá tham khảo</span></div>'
        if price_str
        else ""
    )

    head = render_head(cfg, f"{title} — Xem nhanh & Mua trên Shopee", subheadline)
    return f"""{head}
<body>
  <main class="wrap">
    <div class="topbar">
      <span class="pill">{esc(badge)}</span>
      <span>★ {esc(rating)} · {esc(sold)}</span>
    </div>

    <article class="card">
      <img class="hero-img" src="{esc(image_url)}" alt="{esc(title)}" width="800" height="600" fetchpriority="high" decoding="async" />
      <div style="font-size:12.5px;color:var(--muted);margin-bottom:4px">Gian hàng: <strong>{esc(shop_name)}</strong></div>
      <h1>{esc(headline)}</h1>
      <p class="sub">{esc(subheadline)}</p>
      {price_block}
      <div class="voucher-note">{esc(voucher_note)}</div>
      <a class="cta-btn" {hero_cta_attrs}>{esc(cta_text)}</a>
      <span class="cta-sub">1 chạm mở trực tiếp trên Shopee · Không cần đăng ký tài khoản tại đây</span>
    </article>

    <section class="card" aria-label="Điểm nổi bật">
      <h2>Điểm nổi bật đáng chú ý</h2>
      <ul class="usp-list">
{usp_html}
      </ul>
    </section>
{render_optional_voucher_form(cfg)}
    <section class="card" aria-label="Câu hỏi thường gặp">
      <h2>Câu hỏi thường gặp</h2>
{faq_html}
    </section>
{render_footer(cfg)}
  </main>

  <div class="sticky-bar" role="region" aria-label="Chuyển nhanh sang Shopee">
    <div class="sticky-inner">
      {sticky_price_html}
      <a class="cta-btn" {sticky_cta_attrs}>{esc(cta_text)}</a>
    </div>
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Archetype 2: Review Page / Advertorial ngắn
# ---------------------------------------------------------------------------

def render_review(cfg: Dict[str, Any]) -> str:
    title = cfg.get("title") or "Sản phẩm nổi bật trên Shopee"
    headline = cfg.get("headline") or f"Đánh giá nhanh {title}: Trải nghiệm thực tế có đáng tiền?"
    subheadline = cfg.get("subheadline") or "Tổng hợp ưu điểm, hạn chế thực tế và lưu ý trước khi đặt mua trên Shopee."
    author = cfg.get("author") or "Góc Trải Nghiệm Thực Tế"
    updated = cfg.get("updatedDate") or date.today().strftime("%d/%m/%Y")
    price = cfg.get("price") or 0
    original_price = cfg.get("originalPrice") or 0
    price_str = format_vnd(price)
    old_price_str = format_vnd(original_price)
    disc = compute_discount_pct(price, original_price)
    shop_name = cfg.get("shopName") or "Gian hàng uy tín"
    badge = shop_badge_label(cfg.get("shopType") or "mall")
    rating = cfg.get("rating") or "4.9"
    sold = cfg.get("sold") or "1k+ đã bán"
    cta_text = cfg.get("ctaText") or "Kiểm tra giá & Đánh giá thật trên Shopee →"
    image_url = (cfg.get("imageUrl") or "").strip() or placeholder_svg_data_uri(title)
    product_id = cfg.get("productId") or slugify(title)
    shopee_url = cfg.get("shopeeUrl") or ""
    affiliate_id = cfg.get("affiliateId") or ""

    highlights = cfg.get("usps") or [
        "Hoàn thiện chắc chắn trong tầm giá, thao tác sử dụng hàng ngày đơn giản.",
        "Gian hàng phản hồi nhanh, đóng gói cẩn thận và có nhiều phản hồi ảnh thật.",
        "Dễ tối ưu chi phí hơn khi áp kèm voucher sàn Shopee trong khung giờ ưu đãi.",
    ]
    pros = cfg.get("pros") or [
        "Người cần sản phẩm tiện dụng, dễ dùng ngay từ lần đầu.",
        "Người ưu tiên mua từ gian hàng uy tín có chính sách đổi trả rõ ràng.",
    ]
    cons = cfg.get("cons") or [
        "Giá có thể dao động theo từng đợt Flash Sale trên Shopee.",
        "Nên xem kỹ phân loại/kích thước trong giỏ hàng trước khi bấm đặt.",
    ]
    faqs = cfg.get("faqs") or [
        {
            "q": "Làm sao để mua được giá tốt nhất?",
            "a": "Bấm sang Shopee, lưu trước Voucher của Shop và chọn thêm mã Freeship Extra tại bước thanh toán.",
        },
        {
            "q": "Có được kiểm tra chính sách bảo hành không?",
            "a": "Bạn có thể xem chi tiết thời gian bảo hành và nhắn trực tiếp cho gian hàng ngay trên ứng dụng Shopee.",
        },
    ]

    hl_html = "\n".join(
        f'        <li><span class="usp-check" aria-hidden="true">✓</span><span>{esc(u)}</span></li>'
        for u in highlights
    )
    pros_html = "\n".join(f"            <li>{esc(p)}</li>" for p in pros)
    cons_html = "\n".join(f"            <li>{esc(c)}</li>" for c in cons)
    faq_html = "\n".join(
        f'      <details class="faq"><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>'
        for f in faqs
    )

    top_cta_attrs = render_cta_attrs(shopee_url, affiliate_id, product_id, title, price, "tldr_cta")
    bottom_cta_attrs = render_cta_attrs(shopee_url, affiliate_id, product_id, title, price, "verdict_cta")
    sticky_cta_attrs = render_cta_attrs(shopee_url, affiliate_id, product_id, title, price, "sticky_cta")

    price_block = ""
    if price_str:
        old_html = f'<span class="price-old">{esc(old_price_str)}</span>' if old_price_str else ""
        disc_html = f'<span class="discount">-{disc}%</span>' if disc else ""
        price_block = f'<div class="price-row"><span class="price-now">{esc(price_str)}</span>{old_html}{disc_html}</div>'

    sticky_price_html = (
        f'<div class="sticky-price"><strong>{esc(price_str)}</strong><span>{esc(badge)}</span></div>'
        if price_str
        else ""
    )

    head = render_head(cfg, headline, subheadline)
    return f"""{head}
<body>
  <main class="wrap">
    <div class="topbar">
      <span class="pill pill-soft">Bài đánh giá nhanh</span>
      <span>Cập nhật {esc(updated)}</span>
    </div>

    <article class="card">
      <h1>{esc(headline)}</h1>
      <div style="font-size:12.5px;color:var(--muted);margin-bottom:10px">Thực hiện: <strong>{esc(author)}</strong> · Gian hàng tham khảo: <strong>{esc(shop_name)}</strong> (★ {esc(rating)} · {esc(sold)})</div>
      <img class="hero-img" src="{esc(image_url)}" alt="{esc(title)}" width="800" height="600" fetchpriority="high" decoding="async" />
      <p class="sub">{esc(subheadline)}</p>
      {price_block}
      <a class="cta-btn" {top_cta_attrs}>{esc(cta_text)}</a>
      <span class="cta-sub">Tóm tắt nhanh 30 giây · Chuyển thẳng sang trang sản phẩm Shopee</span>
    </article>

    <section class="card">
      <h2>3 điểm đáng chú ý sau khi tìm hiểu &amp; trải nghiệm</h2>
      <ul class="usp-list">
{hl_html}
      </ul>
    </section>

    <section class="card">
      <h2>Góc nhìn thẳng thắn: Ai nên mua &amp; cần lưu ý gì?</h2>
      <div class="pros-cons">
        <div class="box-pro">
          <h3>Phù hợp nếu bạn:</h3>
          <ul>
{pros_html}
          </ul>
        </div>
        <div class="box-con">
          <h3>Lưu ý trước khi mua:</h3>
          <ul>
{cons_html}
          </ul>
        </div>
      </div>
    </section>

    <section class="card">
      <h2>Kiểm tra giá &amp; Voucher thực tế hôm nay</h2>
      <div class="voucher-note">{esc(cfg.get("voucherNote") or "Kiểm tra mục Voucher của Shop + Mã Freeship Extra ngay trong giỏ hàng Shopee để có mức giá tốt nhất.")}</div>
      <a class="cta-btn" {bottom_cta_attrs}>{esc(cta_text)}</a>
    </section>
{render_optional_voucher_form(cfg)}
    <section class="card">
      <h2>Câu hỏi thường gặp</h2>
{faq_html}
    </section>
{render_footer(cfg)}
  </main>

  <div class="sticky-bar" role="region" aria-label="Chuyển nhanh sang Shopee">
    <div class="sticky-inner">
      {sticky_price_html}
      <a class="cta-btn" {sticky_cta_attrs}>Xem trên Shopee →</a>
    </div>
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Archetype 3: Mini-store 1 màn hình (Multi-Product Hub)
# ---------------------------------------------------------------------------

def render_ministore(cfg: Dict[str, Any]) -> str:
    store_title = cfg.get("siteName") or cfg.get("title") or "Tủ Đồ Tuyển Chọn Shopee"
    store_bio = cfg.get("subheadline") or "Tổng hợp các món đồ hay dùng, đánh giá cao từ Shop Mall / Yêu Thích+. Bấm từng món để mở thẳng trên Shopee."
    affiliate_id = cfg.get("affiliateId") or ""
    items: List[Dict[str, Any]] = cfg.get("items") or [
        {
            "id": "sp01",
            "name": cfg.get("title") or "Sản phẩm mẫu số 1",
            "category": "Nổi bật",
            "price": cfg.get("price") or 199000,
            "badge": shop_badge_label(cfg.get("shopType") or "mall"),
            "imageUrl": cfg.get("imageUrl") or "",
            "shopeeUrl": cfg.get("shopeeUrl") or "",
        }
    ]

    categories: List[str] = ["Tất cả"]
    for item in items:
        cat = str(item.get("category") or "Nổi bật").strip()
        if cat and cat not in categories:
            categories.append(cat)

    chips_html = "\n".join(
        f'      <button type="button" class="chip{" active" if i == 0 else ""}" data-cat="{esc(c)}">{esc(c)}</button>'
        for i, c in enumerate(categories)
    )

    cards_html_parts: List[str] = []
    for idx, item in enumerate(items, start=1):
        name = item.get("name") or f"Sản phẩm {idx}"
        pid = item.get("id") or slugify(f"sp{idx:02d}_{name}")
        cat = str(item.get("category") or "Nổi bật").strip()
        price = item.get("price") or 0
        price_str = format_vnd(price) or "Xem giá"
        badge = item.get("badge") or shop_badge_label(item.get("shopType") or "mall")
        img = (item.get("imageUrl") or "").strip() or placeholder_svg_data_uri(name)
        loading_attr = 'fetchpriority="high"' if idx <= 4 else 'loading="lazy"'
        url = item.get("shopeeUrl") or ""
        cta_attrs = render_cta_attrs(url, affiliate_id, pid, name, price, f"card_{idx:02d}")
        search_key = esc(f"{name} {cat} {badge}".lower())

        cards_html_parts.append(
            f"""      <article class="p-card" data-cat="{esc(cat)}" data-search="{search_key}">
        <img src="{esc(img)}" alt="{esc(name)}" width="400" height="400" {loading_attr} decoding="async" />
        <div class="p-body">
          <div class="p-badge">{esc(badge)}</div>
          <h2 class="p-title">{esc(name)}</h2>
          <div class="p-price">{esc(price_str)}</div>
          <a class="p-cta" {cta_attrs}>Xem trên Shopee →</a>
        </div>
      </article>"""
        )

    cards_html = "\n".join(cards_html_parts)
    head = render_head(cfg, store_title, store_bio)

    filter_script = """
  <script>
  (function(){
    var q = document.getElementById("ms-search");
    var chips = document.querySelectorAll(".chip");
    var cards = document.querySelectorAll(".p-card");
    var empty = document.getElementById("ms-empty");
    var activeCat = "Tất cả";
    function applyFilter(){
      var kw = (q && q.value ? q.value : "").trim().toLowerCase();
      var shown = 0;
      for(var i=0;i<cards.length;i++){
        var c = cards[i];
        var okCat = activeCat === "Tất cả" || c.getAttribute("data-cat") === activeCat;
        var okKw = !kw || (c.getAttribute("data-search") || "").indexOf(kw) > -1;
        var show = okCat && okKw;
        c.style.display = show ? "" : "none";
        if(show) shown++;
      }
      if(empty) empty.hidden = shown > 0;
    }
    if(q) q.addEventListener("input", applyFilter);
    for(var j=0;j<chips.length;j++){
      chips[j].addEventListener("click", function(){
        for(var k=0;k<chips.length;k++) chips[k].classList.remove("active");
        this.classList.add("active");
        activeCat = this.getAttribute("data-cat") || "Tất cả";
        applyFilter();
      });
    }
  })();
  </script>"""

    return f"""{head}
<body style="padding-bottom:24px">
  <main class="wrap-wide">
    <header class="card" style="text-align:center;padding:16px">
      <div class="pill" style="margin-bottom:8px">Tuyển chọn Shopee Affiliate</div>
      <h1 style="margin-bottom:6px">{esc(store_title)}</h1>
      <p class="sub" style="margin:0 auto;max-width:520px">{esc(store_bio)}</p>
    </header>

    <div class="search-row">
      <input id="ms-search" class="search-input" type="search" placeholder="Tìm nhanh tên sản phẩm..." aria-label="Tìm nhanh sản phẩm" />
    </div>

    <div class="chips" role="tablist" aria-label="Lọc danh mục">
{chips_html}
    </div>

    <section class="grid" aria-label="Danh sách sản phẩm">
{cards_html}
    </section>

    <div id="ms-empty" class="card" style="text-align:center;color:var(--muted)" hidden>Không tìm thấy sản phẩm phù hợp. Hãy thử từ khóa khác.</div>
{render_optional_voucher_form(cfg)}
{render_footer(cfg)}
  </main>
{filter_script}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Supporting files: privacy.html, _headers, .env.example, DEPLOY.md
# ---------------------------------------------------------------------------

def render_privacy_html(cfg: Dict[str, Any]) -> str:
    site_name = cfg.get("siteName") or "Góc Review & Săn Deal"
    contact = cfg.get("contactEmail") or "lienhe@tenmiencuaban.com"
    today = date.today().strftime("%d/%m/%Y")
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Chính sách bảo mật &amp; Điều khoản — {esc(site_name)}</title>
  <meta name="robots" content="noindex,nofollow" />
  <style>{BASE_CSS}</style>
</head>
<body style="padding-bottom:24px">
  <main class="wrap">
    <article class="card">
      <a href="/" style="font-size:13px;color:var(--brand);font-weight:700;text-decoration:none">← Quay lại trang sản phẩm</a>
      <h1 style="margin-top:10px">Chính sách bảo mật &amp; Công bố Affiliate</h1>
      <p class="sub">Cập nhật lần cuối: {esc(today)}</p>

      <h2>1. Công bố Tiếp thị liên kết (Affiliate Disclosure)</h2>
      <p style="font-size:14px;color:var(--muted)">{esc(site_name)} là trang thông tin đánh giá sản phẩm độc lập và không trực thuộc hay đại diện chính thức cho Shopee. Một số đường dẫn trên trang là liên kết tiếp thị liên kết (Shopee Affiliate); khi bạn nhấp vào liên kết và mua hàng hợp lệ trên Shopee, chúng tôi có thể nhận được hoa hồng giới thiệu mà bạn không phải trả thêm bất kỳ chi phí nào.</p>

      <h2>2. Dữ liệu đo lường &amp; Cookie</h2>
      <p style="font-size:14px;color:var(--muted)">Trang sử dụng cookie và công nghệ đo lường tiêu chuẩn (bao gồm Meta Pixel và Meta Conversions API) để thống kê lượt truy cập, đo hiệu quả quảng cáo và đảm bảo trải nghiệm chuyển hướng chính xác. Chúng tôi không bán dữ liệu cá nhân của bạn cho bên thứ ba.</p>

      <h2>3. Thông tin tự nguyện (nếu có)</h2>
      <p style="font-size:14px;color:var(--muted)">Nếu trang có biểu mẫu tùy chọn nhận thông báo ưu đãi và bạn chủ động cung cấp Email/SĐT, dữ liệu này được mã hóa một chiều (SHA-256) khi gửi phục vụ đo lường và chỉ sử dụng đúng mục đích bạn đã đồng ý.</p>

      <h2>4. Liên hệ</h2>
      <p style="font-size:14px;color:var(--muted)">Mọi thắc mắc về nội dung hoặc quyền riêng tư, vui lòng liên hệ: <strong>{esc(contact)}</strong>.</p>
    </article>
  </main>
</body>
</html>
"""


CLOUDFLARE_HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/assets/*
  Cache-Control: public, max-age=86400, stale-while-revalidate=604800

/api/*
  Cache-Control: no-store
"""


ENV_EXAMPLE = """# Biến môi trường khai báo trên Cloudflare Pages -> Settings -> Variables and Secrets
# TUYỆT ĐỐI KHÔNG đưa META_CAPI_ACCESS_TOKEN vào HTML/JS client hoặc commit lên Git công khai!

META_PIXEL_ID=123456789012345
META_CAPI_ACCESS_TOKEN=EAAxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# Chỉ điền khi test trong Events Manager -> Test Events, NHỚ XÓA trước khi chạy Ads thật:
META_TEST_EVENT_CODE=
# Khuyến nghị khóa đúng domain của bạn (ngăn cách bởi dấu phẩy):
ALLOWED_ORIGINS=https://deal.tenmiencuaban.com
META_GRAPH_VERSION=v21.0
"""


def render_deploy_md(cfg: Dict[str, Any], out_dir: Path) -> str:
    proj_slug = slugify(out_dir.name, max_len=40).replace("_", "-")
    return f"""# Hướng Dẫn Deploy Nhanh Lên Cloudflare Pages

Thư mục này đã đóng gói sẵn trang đệm (`index.html`), trang pháp lý (`privacy.html`), tracking client (`assets/tracking-core.js`) và Meta CAPI Serverless Function (`functions/api/capi.js`).

## Bước 1: Đưa lên Cloudflare Pages (chọn 1 trong 2 cách)

### Cách 1 — Qua GitHub (Khuyến nghị)
1. Push thư mục này lên repo GitHub (có thể để Private).
2. Vào **Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git**.
3. Chọn repo, đặt **Build command** để trống, **Build output directory** = `/` (hoặc thư mục chứa `index.html`).
4. Bấm **Save and Deploy**.

### Cách 2 — Deploy thẳng bằng Wrangler CLI
```bash
npx wrangler login
npx wrangler pages deploy . --project-name {proj_slug}
```

## Bước 2: Khai báo Environment Variables (Bắt buộc để CAPI chạy)
Vào dự án trên Cloudflare Pages → **Settings → Variables and Secrets** → thêm:
- `META_PIXEL_ID` (Plaintext): `{cfg.get("pixelId") or "YOUR_PIXEL_ID"}`
- `META_CAPI_ACCESS_TOKEN` (**Secret / Encrypt**): Access Token tạo trong Meta Events Manager
- `META_TEST_EVENT_CODE` (Plaintext): *Chỉ điền khi test dedup, XÓA trước khi chạy tiền thật*
- `ALLOWED_ORIGINS` (Plaintext): `https://<ten-mien-cua-ban>`

> Sau khi lưu biến môi trường, nhớ bấm **Retry deployment** để Function `/api/capi` nhận biến mới.

## Bước 3: Kiểm chứng sống trước khi bật Ads
1. Mở link kiểm tra giả lập click Facebook Ads:
   `https://<ten-mien-cua-ban>/?fbclid=IwAR_test01&utm_source=facebook&utm_medium=paid&utm_campaign=test_camp&utm_term=broad_vn&utm_content=vid01`
2. Mở **Meta Events Manager → Test Events** → xác nhận `PageView`, `ViewContent`, `InitiateCheckout` đều hiện **Browser + Server → Deduplicated**.
3. Muốn xem SubID sinh ra mà không nhảy trang, thêm `&debug_bridge=dryrun` vào cuối URL rồi mở Console trình duyệt.
4. Xóa `META_TEST_EVENT_CODE` trên Cloudflare Pages → Deploy lại → Chuyển URL sang `fb-ads-shopee-aff` để lên cam tối ưu **`InitiateCheckout`**.
"""


# ---------------------------------------------------------------------------
# Build command
# ---------------------------------------------------------------------------

def cmd_build(args: argparse.Namespace) -> int:
    cfg: Dict[str, Any] = {}
    if args.config:
        cfg_path = Path(args.config)
        if not cfg_path.exists():
            print(f"[ERROR] Không tìm thấy file config: {cfg_path}", file=sys.stderr)
            return 1
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    # CLI flags override JSON config when provided
    overrides = {
        "type": args.type,
        "title": args.title,
        "headline": args.headline,
        "subheadline": args.subheadline,
        "siteName": args.site_name,
        "price": args.price,
        "originalPrice": args.original_price,
        "shopName": args.shop_name,
        "shopType": args.shop_type,
        "rating": args.rating,
        "sold": args.sold,
        "imageUrl": args.image_url,
        "shopeeUrl": args.shopee_url,
        "affiliateId": args.affiliate_id,
        "pixelId": args.pixel_id,
        "domainVerification": args.domain_verification,
        "ctaText": args.cta_text,
        "voucherNote": args.voucher_note,
    }
    for k, v in overrides.items():
        if v is not None:
            cfg[k] = v
    if args.with_voucher_form:
        cfg["enableVoucherForm"] = True
    if args.usp:
        cfg["usps"] = args.usp

    page_type = str(cfg.get("type") or "prelander").strip().lower()
    if page_type not in {"prelander", "review", "ministore"}:
        print(f"[ERROR] Loại trang không hợp lệ: {page_type} (chọn: prelander | review | ministore)", file=sys.stderr)
        return 1
    cfg["type"] = page_type

    out_dir = Path(args.output).resolve()
    if args.output_clean and out_dir.exists():
        shutil.rmtree(out_dir)

    (out_dir / "assets").mkdir(parents=True, exist_ok=True)
    (out_dir / "functions" / "api").mkdir(parents=True, exist_ok=True)

    # Render HTML by archetype
    if page_type == "prelander":
        index_html = render_prelander(cfg)
    elif page_type == "review":
        index_html = render_review(cfg)
    else:
        index_html = render_ministore(cfg)

    (out_dir / "index.html").write_text(index_html, encoding="utf-8")
    (out_dir / "privacy.html").write_text(render_privacy_html(cfg), encoding="utf-8")
    (out_dir / "_headers").write_text(CLOUDFLARE_HEADERS, encoding="utf-8")
    (out_dir / ".env.example").write_text(ENV_EXAMPLE, encoding="utf-8")
    (out_dir / "DEPLOY.md").write_text(render_deploy_md(cfg, out_dir), encoding="utf-8")

    # Copy core tracking + Cloudflare Pages Function assets
    shutil.copy2(ASSETS_DIR / "tracking-core.js", out_dir / "assets" / "tracking-core.js")
    shutil.copy2(ASSETS_DIR / "capi-cloudflare.js", out_dir / "functions" / "api" / "capi.js")

    html_kb = (out_dir / "index.html").stat().st_size / 1024
    js_kb = (out_dir / "assets" / "tracking-core.js").stat().st_size / 1024

    print(f"✅ Đã tạo Bridge Page ({page_type}) tại: {out_dir}")
    print(f"   - Chế độ UX: {'Có tùy chọn mini-form voucher' if cfg.get('enableVoucherForm') else '1 chạm chuyển thẳng Shopee (mặc định)'}")
    print(f"   - Dung lượng mã nguồn: index.html ({html_kb:.1f} KB) + tracking-core.js ({js_kb:.1f} KB) = {html_kb + js_kb:.1f} KB")
    print(f"   - CAPI Cloudflare Pages Function: {out_dir / 'functions' / 'api' / 'capi.js'}")
    print("   - Bước tiếp theo: chạy lệnh audit để kiểm tra trước khi deploy lên Cloudflare Pages.")
    return 0


# ---------------------------------------------------------------------------
# Audit command (Pre-Launch QA)
# ---------------------------------------------------------------------------

META_POLICY_RED_FLAGS = [
    (r"trị\s+dứt\s+điểm", "Cam kết chữa bệnh tuyệt đối ('trị dứt điểm')"),
    (r"100%\s*(khỏi|hiệu\s*quả|hết)", "Cam kết tuyệt đối 100%"),
    (r"chữa\s+khỏi\s+hoàn\s+toàn", "Cam kết y tế bị cấm"),
    (r"giảm\s+cân\s+thần\s+tốc", "Ngôn từ giảm cân phản cảm theo chính sách Meta"),
    (r"trang\s+chính\s+thức\s+(của\s+)?shopee", "Nguy cơ giả mạo thương hiệu Shopee"),
    (r"cam\s+kết\s+hoàn\s+tiền\s+1000%", "Cam kết phóng đại"),
]


def cmd_audit(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"[ERROR] Không tìm thấy thư mục: {target_dir}", file=sys.stderr)
        return 1

    results: List[Tuple[str, str, str]] = []  # (status, check, detail)

    def add(status: str, check: str, detail: str) -> None:
        results.append((status, check, detail))

    index_path = target_dir / "index.html"
    privacy_path = target_dir / "privacy.html"
    tracking_path = target_dir / "assets" / "tracking-core.js"
    capi_path = target_dir / "functions" / "api" / "capi.js"

    if not index_path.exists():
        add("FAIL", "index.html", "Thiếu file index.html ở thư mục gốc.")
        _print_audit_report(target_dir, results)
        return 1

    index_text = index_path.read_text(encoding="utf-8", errors="ignore")
    tracking_text = tracking_path.read_text(encoding="utf-8", errors="ignore") if tracking_path.exists() else ""
    capi_text = capi_path.read_text(encoding="utf-8", errors="ignore") if capi_path.exists() else ""

    # 1. Security: No leaked Meta Access Token in client files
    client_blob = index_text + "\n" + tracking_text
    if re.search(r"EAA[A-Za-z0-9]{25,}", client_blob) or "META_CAPI_ACCESS_TOKEN" in client_blob:
        add("FAIL", "Bảo mật CAPI Token", "Phát hiện dấu hiệu Meta Access Token bị lộ trong code frontend (HTML/JS)! Hãy xóa ngay và chỉ lưu trong Environment Variables của Cloudflare Pages.")
    else:
        add("PASS", "Bảo mật CAPI Token", "Không phát hiện Access Token trong mã nguồn frontend.")

    # 2. Tracking & CAPI Deduplication
    if tracking_path.exists() and "tracking-core.js" in index_text:
        add("PASS", "Tracking Core JS", "Đã gắn assets/tracking-core.js vào index.html.")
    else:
        add("FAIL", "Tracking Core JS", "Thiếu assets/tracking-core.js hoặc chưa nhúng vào index.html.")

    if capi_path.exists() and "onRequestPost" in capi_text and "META_CAPI_ACCESS_TOKEN" in capi_text:
        add("PASS", "Cloudflare Pages CAPI", "Có sẵn functions/api/capi.js chuẩn Cloudflare Pages Functions.")
    else:
        add("FAIL", "Cloudflare Pages CAPI", "Thiếu functions/api/capi.js để chạy Meta CAPI phía server.")

    if "eventID" in tracking_text and "event_id" in tracking_text and "event_id" in capi_text:
        add("PASS", "Event Deduplication", "Đã đồng bộ eventID (Browser Pixel) & event_id (Server CAPI).")
    else:
        add("FAIL", "Event Deduplication", "Không thấy cặp eventID/event_id chống trùng lặp giữa Pixel và CAPI.")

    if "sendBeacon" in tracking_text and "keepalive" in tracking_text and "InitiateCheckout" in tracking_text:
        add("PASS", "Chống rớt sự kiện CTA", "Đã dùng sendBeacon + fetch(keepalive) cho sự kiện InitiateCheckout.")
    else:
        add("WARN", "Chống rớt sự kiện CTA", "Kiểm tra lại sendBeacon/keepalive để tránh rớt sự kiện khi bấm chuyển sang Shopee.")

    if '"pixelId": "YOUR_PIXEL_ID"' in index_text or '"pixelId": ""' in index_text:
        add("WARN", "Meta Pixel ID", "Đang dùng placeholder YOUR_PIXEL_ID — nhớ thay Pixel ID thật trước khi deploy.")
    else:
        add("PASS", "Meta Pixel ID", "Đã khai báo Pixel ID trong BRIDGE_CONFIG.")

    # 3. Shopee CTA & Dynamic SubID
    ctas = re.findall(r"<a\b[^>]*data-shopee-cta[^>]*>", index_text, flags=re.IGNORECASE)
    if not ctas:
        add("FAIL", "Nút CTA Shopee", "Không tìm thấy nút nào có thuộc tính data-shopee-cta.")
    else:
        has_dynamic = any("data-origin-url=" in c or "an_redir" in c or "universal-link" in c for c in ctas)
        has_static_short = any(re.search(r"s\.shopee\.vn/(?!an_redir)[A-Za-z0-9]+", c) for c in ctas)
        has_empty_href = any('href="#"' in c or 'href=""' in c for c in ctas)
        if has_empty_href:
            add("WARN", "Link Shopee đích", "Có nút CTA đang để href='#' — nhớ điền link sản phẩm Shopee thật.")
        elif has_static_short and not has_dynamic:
            add("WARN", "Shopee SubID động", "Đang dùng link rút gọn tĩnh s.shopee.vn/xxxx (có thể không nhận sub_id động theo từng Ad). Khuyến nghị truyền --shopee-url (link sản phẩm gốc) + --affiliate-id để dùng an_redir tự nối sub_id1..5.")
        else:
            add("PASS", "Shopee SubID động", f"Đã gắn {len(ctas)} nút CTA hỗ trợ truyền tự động UTM → sub_id1..5.")

    # 4. Meta Landing Page Policy
    if re.search(r'http-equiv\s*=\s*["\']refresh["\']', index_text, flags=re.IGNORECASE):
        add("FAIL", "Chống Auto-Redirect (Cloaking)", "Phát hiện <meta http-equiv='refresh'> — vi phạm nghiêm trọng chính sách Meta!")
    else:
        add("PASS", "Chống Auto-Redirect (Cloaking)", "Không có auto-redirect 0 giây; chỉ chuyển tiếp khi khách chủ động bấm CTA.")

    if privacy_path.exists() and "privacy.html" in index_text:
        add("PASS", "Trang Chính sách bảo mật", "Có privacy.html và đã gắn link ở footer.")
    else:
        add("FAIL", "Trang Chính sách bảo mật", "Thiếu privacy.html hoặc chưa dẫn link từ index.html.")

    if re.search(r"affiliate|tiếp thị liên kết", index_text, flags=re.IGNORECASE):
        add("PASS", "Công bố Affiliate", "Đã có dòng công bố Affiliate minh bạch.")
    else:
        add("WARN", "Công bố Affiliate", "Nên thêm công bố Affiliate rõ ràng ở footer để tăng điểm tin cậy trang đích.")

    # Strip footer disclosure disclaimer before checking brand impersonation phrase
    body_for_policy = re.sub(r"<footer[\s\S]*?</footer>", "", index_text, flags=re.IGNORECASE)
    matched_flags = [
        desc for pat, desc in META_POLICY_RED_FLAGS if re.search(pat, body_for_policy, flags=re.IGNORECASE)
    ]
    if matched_flags:
        add("FAIL", "Lọc từ ngữ chính sách Meta", "Phát hiện cụm từ rủi ro cao: " + "; ".join(matched_flags))
    else:
        add("PASS", "Lọc từ ngữ chính sách Meta", "Không phát hiện cụm từ cấm phổ biến trong nội dung trang.")

    # 5. Performance & Mobile UX
    total_kb = (index_path.stat().st_size + (tracking_path.stat().st_size if tracking_path.exists() else 0)) / 1024
    if total_kb <= 60:
        add("PASS", "Tốc độ & Dung lượng (<60KB)", f"Tổng mã nguồn HTML + JS = {total_kb:.1f} KB (rất nhẹ cho 4G VN).")
    else:
        add("WARN", "Tốc độ & Dung lượng (<60KB)", f"Tổng mã nguồn {total_kb:.1f} KB > 60 KB — nên rút gọn CSS/JS hoặc ảnh inline.")

    if "fonts.googleapis.com" in index_text or "cdn.tailwindcss.com" in index_text:
        add("WARN", "Tài nguyên ngoài chặn hiển thị", "Phát hiện Google Fonts/CDN nặng — nên dùng system font stack & CSS nội tuyến để giữ LCP < 1.2s.")
    else:
        add("PASS", "Tài nguyên ngoài chặn hiển thị", "Không tải font/framework ngoài gây chậm LCP trên FB In-App Browser.")

    if 'name="viewport"' in index_text:
        add("PASS", "Mobile Viewport", "Đã có thẻ meta viewport chuẩn mobile.")
    else:
        add("FAIL", "Mobile Viewport", "Thiếu thẻ <meta name='viewport'>.")

    if 'name="facebook-domain-verification"' in index_text and "<!-- Thêm mã xác minh" not in index_text:
        add("PASS", "Meta Domain Verification", "Đã gắn thẻ meta facebook-domain-verification.")
    else:
        add("WARN", "Meta Domain Verification", "Chưa gắn mã facebook-domain-verification (bổ sung khi xác minh tên miền trong BM).")

    _print_audit_report(target_dir, results)
    has_fail = any(status == "FAIL" for status, _, _ in results)
    return 1 if has_fail else 0


def _print_audit_report(target_dir: Path, results: List[Tuple[str, str, str]]) -> None:
    passes = sum(1 for s, _, _ in results if s == "PASS")
    warns = sum(1 for s, _, _ in results if s == "WARN")
    fails = sum(1 for s, _, _ in results if s == "FAIL")

    print(f"\n=== BÁO CÁO AUDIT BRIDGE PAGE: {target_dir} ===")
    print(f"Tổng kết: {passes} PASS | {warns} WARN | {fails} FAIL\n")
    for status, check, detail in results:
        icon = {"PASS": "✅", "WARN": "⚠️", "FAIL": "❌"}[status]
        print(f"{icon} [{status}] {check}: {detail}")
    print()
    if fails > 0:
        print("⛔ KẾT LUẬN: CHƯA SẴN SÀNG CHẠY ADS — Hãy sửa toàn bộ mục FAIL trước khi deploy.")
    elif warns > 0:
        print("🟡 KẾT LUẬN: ĐẠT CHUẨN CƠ BẢN — Kiểm tra các mục WARN (như Pixel ID / Domain Verification) trước khi bật tiền thật.")
    else:
        print("🚀 KẾT LUẬN: SẴN SÀNG DEPLOY LÊN CLOUDFLARE PAGES & TEST EVENTS!")


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sinh & kiểm toán Bridge Page Shopee Affiliate (Cloudflare Pages + Meta Pixel & CAPI + SubID)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Sinh trọn bộ thư mục Bridge Page deploy-ready")
    p_build.add_argument("--config", help="Đường dẫn file JSON cấu hình sản phẩm/mini-store")
    p_build.add_argument("--type", choices=["prelander", "review", "ministore"], help="Loại trang đệm")
    p_build.add_argument("--output", required=True, help="Thư mục đầu ra")
    p_build.add_argument("--output-clean", action="store_true", help="Xóa sạch thư mục đầu ra trước khi ghi mới")
    p_build.add_argument("--title", help="Tên sản phẩm / Tiêu đề trang")
    p_build.add_argument("--headline", help="Tiêu đề H1 tùy chỉnh")
    p_build.add_argument("--subheadline", help="Mô tả ngắn dưới H1")
    p_build.add_argument("--site-name", help="Tên trang / Kênh review")
    p_build.add_argument("--price", type=int, help="Giá bán hiện tại (VND)")
    p_build.add_argument("--original-price", type=int, help="Giá gốc tham khảo (VND)")
    p_build.add_argument("--shop-name", help="Tên gian hàng Shopee")
    p_build.add_argument("--shop-type", help="Loại shop: mall | yeuthich+ | yeuthich | normal")
    p_build.add_argument("--rating", help="Số sao đánh giá (VD: 4.9)")
    p_build.add_argument("--sold", help="Lượt bán hiển thị (VD: '8,2k đã bán')")
    p_build.add_argument("--image-url", help="URL ảnh sản phẩm (khuyến nghị WebP < 80KB)")
    p_build.add_argument("--shopee-url", help="URL sản phẩm Shopee gốc (hoặc link Shopee AFF)")
    p_build.add_argument("--affiliate-id", help="Shopee Affiliate ID để tự dựng link an_redir kèm sub_id động")
    p_build.add_argument("--pixel-id", help="Meta Pixel ID")
    p_build.add_argument("--domain-verification", help="Mã content của thẻ facebook-domain-verification")
    p_build.add_argument("--cta-text", help="Nhãn nút CTA")
    p_build.add_argument("--voucher-note", help="Dòng gợi ý mã giảm giá trung thực")
    p_build.add_argument("--usp", action="append", help="Thêm 1 gạch đầu dòng USP (có thể truyền nhiều lần)")
    p_build.add_argument(
        "--with-voucher-form",
        action="store_true",
        help="Bật tùy chọn mini-form nhận gợi ý mã giảm giá (mặc định TẮT để giữ 1 chạm chuyển thẳng Shopee)",
    )

    p_audit = sub.add_parser("audit", help="Kiểm toán (Audit) thư mục Bridge Page trước khi deploy")
    p_audit.add_argument("--dir", required=True, help="Thư mục Bridge Page cần kiểm tra")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "build":
        return cmd_build(args)
    if args.command == "audit":
        return cmd_audit(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
