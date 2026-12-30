# Phillip AI Skills

Kho lưu trữ cá nhân các **AI Skills** dạng module độc lập — gọn gàng, dễ mở rộng, tương thích trực tiếp với **Antigravity**, **Claude Code**, **Cursor** và các agent hỗ trợ chuẩn `SKILL.md`.

---

## Cấu trúc thư mục

Mỗi skill nằm trong **một thư mục độc lập** dưới `skills/<ten-skill>/`. Khi thêm skill mới, chỉ cần tạo thêm 1 thư mục riêng mà không ảnh hưởng hay làm rối các skill đã có.

```text
Phillip_AI_SKill/
├── README.md                          # Mục lục skill & hướng dẫn thêm skill mới
├── .agents/
│   └── skills.json                    # Tự động đăng ký toàn bộ skills/* cho Antigravity
└── skills/
    ├── fb-ads-shopee-aff/             # Skill độc lập: Facebook Ads cho Shopee Affiliate
    │   ├── SKILL.md                   # Hướng dẫn lõi & điều phối luồng làm việc
    │   └── references/                # Tài liệu chuyên sâu (chỉ nạp khi cần)
    │       ├── audit-checks-scoring.md
    │       ├── shopee-aff-tracking.md
    │       ├── copy-creative-policy.md
    │       └── mcp-playbook.md
    ├── shopee-product-research/       # Skill độc lập: Nghiên cứu & chọn sản phẩm thắng Shopee
    │   ├── SKILL.md                   # Nguyên tắc cứng (luôn hỏi ngành hàng), router 4 luồng
    │   ├── references/                # Tài liệu chuyên sâu (chỉ nạp khi cần)
    │   │   ├── shopeeanalytics-playbook.md
    │   │   ├── scoring-and-filters.md
    │   │   └── breakeven-unit-economics.md
    │   └── scripts/
    │       └── score_products.py      # Script chấm điểm & tính biên hòa vốn (Paid Ads & Organic)
    ├── shopee-aff-pnl-tracker/        # Skill độc lập: Đối soát lãi/lỗ ròng theo SubID
    │   ├── SKILL.md
    │   ├── references/
    │   └── scripts/reconcile_pnl.py
    ├── meta-fanpage-warmup-ops/       # Skill độc lập: Nuôi Fanpage, Botcake, chống hạn chế
    │   ├── SKILL.md
    │   └── references/
    ├── executive-report-gdocs/        # Skill độc lập: Báo cáo Google Docs 2 phút cho Sếp
    │   ├── SKILL.md                   # Quy tắc viết 8 phần, bảo mật chia sẻ & router 4 luồng
    │   ├── references/                # Tài liệu chuyên sâu (chỉ nạp khi cần)
    │   │   ├── report-templates-and-tone.md
    │   │   └── gdocs-styling-playbook.md
    │   └── scripts/
    │       └── build_report_batch.py  # Script đọc JSON từ Skill 1 & dựng Markdown/HTML/Docs batchUpdate
    ├── bridge-page-builder/           # Skill độc lập: Tạo trang đệm AFF Shopee tốc độ cao
    │   ├── SKILL.md                   # Nguyên tắc 1 chạm, Meta Policy, router 4 luồng & Handoff
    │   ├── references/                # Tài liệu chuyên sâu (chỉ nạp khi cần)
    │   │   ├── page-archetypes-cro.md
    │   │   ├── tracking-pixel-capi-subid.md
    │   │   └── deploy-and-qa-checklist.md
    │   ├── assets/                    # Code lõi tracking client & Cloudflare Pages Function
    │   │   ├── tracking-core.js
    │   │   └── capi-cloudflare.js
    │   └── scripts/
    │       └── build_bridge_page.py   # Script sinh trang deploy-ready & audit trước khi chạy Ads
    └── short-video-script-factory/    # Skill độc lập: Sản xuất kịch bản video ngắn 9:16 hàng loạt
        ├── SKILL.md                   # Nguyên tắc Modular Lego, POV/UGC, Giọng thật/TTS, router 4 luồng
        ├── references/                # Tài liệu chuyên sâu (chỉ nạp khi cần)
        │   ├── hook-matrix-and-frameworks.md
        │   ├── home-filming-shotlist.md
        │   └── capcut-editing-and-policy-qa.md
        └── scripts/
            └── script_pack_helper.py  # Script kiểm tra nhịp đọc, chuẩn hóa TTS, lọc chính sách & xuất Shotlist
```

---

## Danh sách Skill hiện có

| Skill | Mục đích | Đường dẫn | Trạng thái |
|---|---|---|---|
| **`fb-ads-shopee-aff`** | Tạo, kiểm toán (46 check + Health Score), tối ưu ngân sách/creative, viết Ad Copy + kịch bản Video 9:16 + lọc chính sách Meta, và chạy chiến dịch trực tiếp qua **Meta Ads MCP** cho **Shopee Affiliate** | [`skills/fb-ads-shopee-aff/SKILL.md`](skills/fb-ads-shopee-aff/SKILL.md) | Sẵn sàng |
| **`shopee-product-research`** | Lọc, chấm điểm (0–100) & chọn sản phẩm thắng trên Shopee cho cả **Paid Ads (FB Ads)** và **Organic (Reels / Shopee Video)** — khai thác **ShopeeAnalytics.com**, lọc Shop Mall/Yêu Thích+, chống buff đơn ảo, chấm điểm hiệu ứng hình ảnh quay Video 9:16, tính sẵn biên hòa vốn bằng script Python và bàn giao Brief sang `fb-ads-shopee-aff` | [`skills/shopee-product-research/SKILL.md`](skills/shopee-product-research/SKILL.md) | Sẵn sàng |
| **`bridge-page-builder`** | Tạo trang đệm (**Pre-lander 1 màn hình / Review Page / Mini-store**) tốc độ cao (<50KB) mặc định **1 chạm chuyển thẳng Shopee** (tùy chọn mini-form voucher), gắn sẵn **Meta Pixel + CAPI** song song (dedup `event_id`, EMQ ≥ 8.0) + tự động truyền **UTM → Shopee SubID**, tối ưu deploy miễn phí lên **Cloudflare Pages** kèm script sinh code & audit trước khi chạy Ads | [`skills/bridge-page-builder/SKILL.md`](skills/bridge-page-builder/SKILL.md) | Sẵn sàng |
| **`short-video-script-factory`** | Sản xuất hàng loạt kịch bản video ngắn `9:16` (**3–5 biến thể Hook 0–3s** chuẩn Meta Andromeda ghép chung thân bài) trị **Ad Fatigue** — hỗ trợ quay **POV giấu mặt (tay + sản phẩm)** & **UGC lộ mặt**, tối ưu nhịp đọc **Giọng thật & AI TTS/CapCut Voice**, gom Shotlist quay 1 buổi, checklist dựng CapCut + Safe Zone và lọc chính sách **FB/IG Reels · Shopee Video · TikTok** kèm mã `sub_id3` | [`skills/short-video-script-factory/SKILL.md`](skills/short-video-script-factory/SKILL.md) | Sẵn sàng |
| **`shopee-aff-pnl-tracker`** | Đối chiếu chi phí Meta Ads với đơn/hoa hồng Shopee Affiliate theo **SubID** để tính **Lãi/Lỗ ròng thực tế** (trừ dự phòng hủy/hoàn, VAT Ads, thuế TNCN), gắn nhãn SCALE / THEO DÕI / CẮT LỖ, bắt rò rỉ đơn không SubID; kèm script `reconcile_pnl.py` | [`skills/shopee-aff-pnl-tracker/SKILL.md`](skills/shopee-aff-pnl-tracker/SKILL.md) | Sẵn sàng |
| **`meta-fanpage-warmup-ops`** | Lập & nuôi ấm Fanpage 7 ngày, seeding comment, chatbot miễn phí **Botcake.io** (trả lời comment xoay vòng + Inbox gửi link Bridge Page gắn SubID), vệ sinh tài khoản 3 tầng chống hạn chế quảng cáo | [`skills/meta-fanpage-warmup-ops/SKILL.md`](skills/meta-fanpage-warmup-ops/SKILL.md) | Sẵn sàng |
| **`executive-report-gdocs`** | Chuyển số liệu P&L (`shopee-aff-pnl-tracker`), kết quả test sản phẩm và audit quảng cáo thành **báo cáo Google Docs 2 phút cho Sếp** đủ 8 phần (Tóm tắt nhanh, Đèn tín hiệu 🟢/🟡/🔴, Bảng KPI, Bảng chi tiết tô màu, Giải thích bằng lời thường, Kế hoạch 3 mốc, Rủi ro dữ liệu, Từ điển thuật ngữ); hỗ trợ cập nhật tab hằng tuần, bảo mật không share công khai; kèm script `build_report_batch.py` | [`skills/executive-report-gdocs/SKILL.md`](skills/executive-report-gdocs/SKILL.md) | Sẵn sàng |

---

## Lộ trình Skill gợi ý bổ sung (Cho hệ sinh thái AFF Shopee + Tự làm Video)

Khi bạn muốn mở rộng thêm các skill độc lập trong `skills/`, có thể thêm theo thứ tự ưu tiên sau:

1. ~~`shopee-product-research`~~ *(Đã hoàn thành — xem bảng trên)*
2. ~~`short-video-script-factory`~~ *(Đã hoàn thành — xem bảng trên)*
3. ~~`bridge-page-builder`~~ *(Đã hoàn thành — xem bảng trên)*
4. ~~`shopee-aff-pnl-tracker`~~ *(Đã hoàn thành — xem bảng trên)*
5. ~~`meta-fanpage-warmup-ops`~~ *(Đã hoàn thành — xem bảng trên)*
6. ~~`executive-report-gdocs`~~ *(Đã hoàn thành — xem bảng trên)*

---

## Cách thêm một Skill mới (Không bị rối)

1. Tạo thư mục mới theo định dạng chữ thường có gạch nối: `skills/<ten-skill-moi>/`.
2. Tạo file `skills/<ten-skill-moi>/SKILL.md` với YAML frontmatter chuẩn:
   ```markdown
   ---
   name: ten-skill-moi
   description: Mô tả rõ skill làm gì và khi nào AI cần kích hoạt.
   ---

   # Tên Skill
   ...
   ```
3. Nếu tài liệu dài, tách phần chi tiết vào `skills/<ten-skill-moi>/references/*.md` và dẫn link tương đối từ `SKILL.md` (giữ `SKILL.md` gọn để tiết kiệm ngữ cảnh).
4. Cập nhật thêm 1 dòng vào bảng **Danh sách Skill hiện có** trong `README.md`. File `.agents/skills.json` sẽ tự động nhận diện skill mới trong `skills/`.
