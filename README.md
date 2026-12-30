# Phillip AI Skills

Kho lưu trữ cá nhân các **AI Skills** dạng module độc lập — gọn gàng, dễ mở rộng, tương thích trực tiếp với **Antigravity**, **Claude Code**, **Cursor** và các agent hỗ trợ chuẩn `SKILL.md`.

---

## Cấu trúc thư mục

Mỗi skill nằm trong **một thư mục độc lập** dưới `skills/<ten-skill>/`. Các tài liệu hướng dẫn thực chiến bổ trợ nằm riêng trong thư mục `guides/`.

```text
Phillip_AI_SKill/
├── README.md                          # Mục lục skill, workflow phối hợp & hướng dẫn thêm skill mới
├── .agents/
│   └── skills.json                    # Tự động đăng ký toàn bộ skills/* cho Antigravity
├── guides/                            # Mục hướng dẫn thực chiến bổ trợ (tách riêng khỏi skills/)
│   ├── paid-ads-test-vs-scale-bridge-page.md
│   └── shopee-voucher-sources.md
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

## Hướng dẫn thực chiến (Guides)

Các tài liệu hướng dẫn áp dụng thực tế tách riêng khỏi mã nguồn skill để tiện tra cứu nhanh:

| Hướng dẫn | Nội dung chính | Đường dẫn |
|---|---|---|
| **Chọn luồng Paid Ads: Test nhanh vs Scale với Bridge Page** | Khi nào đi tắt qua **Botcake Inbox** hoặc **Direct Link `an_redir`** để test sản phẩm mới (200k–500k), và khi nào bật **`bridge-page-builder` + Cloudflare Pages** (Pixel/CAPI + SubID) để scale ngân sách | [`guides/paid-ads-test-vs-scale-bridge-page.md`](guides/paid-ads-test-vs-scale-bridge-page.md) |
| **Cách lấy mã giảm giá Shopee Affiliate hợp lệ** | 4 nguồn lấy mã (Portal, Voucher Shop, xin mã độc quyền/MCN, Shopee Video) để gắn vào Botcake Inbox hoặc Bridge Page kèm 2 lưu ý tránh mất cookie và lỗi Ads | [`guides/shopee-voucher-sources.md`](guides/shopee-voucher-sources.md) |

---

## Workflow Phối Hợp 7 Skill & Quy Trình Làm Shopee Affiliate (A–Z)

Toàn bộ 7 skill trong kho được thiết kế như một **dây chuyền khép kín** theo chuẩn **dữ liệu đầu ra của bước trước bàn giao trực tiếp (Handoff) cho bước sau**, dùng chung một quy ước mã theo dõi `UTM ↔ sub_id1..5` (chỉ dùng dấu gạch dưới `_`, không dùng `-`).

### Sơ đồ luồng phối hợp tổng thể

```mermaid
flowchart TD
    S1["1. shopee-product-research<br/>Chọn SP thắng & tính hòa vốn"]
    S2A["2A. bridge-page-builder<br/>Trang đệm 1 chạm + Pixel/CAPI + SubID"]
    S2B["2B. meta-fanpage-warmup-ops<br/>Nuôi Page 7 ngày + Seeding + Botcake"]
    S3["3. short-video-script-factory<br/>3-5 Hook 9:16 + Shotlist + mã sub_id3"]
    S4["4. fb-ads-shopee-aff<br/>Viết Ad Copy + Audit 46 check + Lên Cam PAUSED"]
    S5["5. shopee-aff-pnl-tracker<br/>Đối soát CSV Meta x Shopee theo SubID"]
    S6["6. executive-report-gdocs<br/>Báo cáo Google Docs 8 phần gửi Sếp"]

    S1 -->|"Product Brief + Trần CPC/CPA"| S2A
    S1 -->|"Product Brief + USP 3s"| S3
    S2A -->|"Link Bridge Page + UTM->SubID"| S4
    S2A -->|"Link Bridge Page gắn SubID"| S2B
    S2B -->|"Fanpage sạch + Auto-Inbox"| S4
    S3 -->|"Lô Video 9:16 + mã sub_id3"| S4
    S4 -->|"CSV Chi phí & Click Meta Ads"| S5
    S5 -->|"JSON P&L sạch + Đèn Xanh/Vàng/Đỏ"| S6
    S5 -.->|"🟢 Scale / 🔴 Kill"| S4
    S5 -.->|"🟡 Ad Fatigue -> Thay 3-5 Hook"| S3
    S5 -.->|"⚠️ Empty SubID > 15% -> Vá Tracking"| S2A
    S5 -.->|"🔴 SP không ra đơn -> Tuyển SP mới"| S1
```

### Quy chuẩn bàn giao mã theo dõi dùng chung (`UTM ↔ Shopee SubID`)

Để 7 skill khớp số liệu tự động 100% từ lúc quay video đến lúc xuất báo cáo Google Docs:

| Cấp theo dõi | Tham số Meta Ads (UTM) | Cột Shopee Affiliate | Skill tạo ra | Ví dụ chuẩn (chỉ dùng `_`) |
|---|---|---|---|---|
| Chiến dịch | `utm_campaign` | `sub_id1` | `fb-ads-shopee-aff` | `conv_giadung_t12` |
| Nhóm quảng cáo | `utm_medium` | `sub_id2` | `fb-ads-shopee-aff` | `broad_nu_25_44` |
| Video / Biến thể Hook | `utm_content` | `sub_id3` | `short-video-script-factory` | `caylaunha_h1_pain_pov` |
| Nguồn kênh / Chatbot | `utm_source` | `sub_id4` | `bridge-page-builder` / `meta-fanpage-warmup-ops` | `fb_ads` hoặc `botcake_inbox` |
| Sản phẩm & vị trí nút | `utm_term` | `sub_id5` | `bridge-page-builder` | `caylaunha_cta_sticky` |

---

### Quy trình triển khai Shopee Affiliate thực chiến từng bước

#### Giai đoạn 1 — Chọn sản phẩm thắng & tính biên hòa vốn (`shopee-product-research`)
- **Mục tiêu:** Tránh chạy Ads vào sản phẩm hoa hồng thấp, shop ảo hoặc không có hiệu ứng hình ảnh để quay video.
- **Cách làm:**
  1. Cung cấp ngành hàng mục tiêu và dữ liệu từ **ShopeeAnalytics.com** (hoặc danh sách link sản phẩm).
  2. Chạy `scripts/score_products.py` để lọc Shop Mall / Yêu Thích+, loại sản phẩm buff đơn ảo, chấm điểm Winning Product (0–100) và tính sẵn **Break-even CPC / CPA** cho Paid Ads.
- **Đầu ra bàn giao (Handoff):** `Product Brief` (thông số sản phẩm, mức hoa hồng XTRA, 3 nỗi đau/USP quay 3 giây đầu, ngưỡng giá click hòa vốn).

#### Giai đoạn 2 — Dựng hạ tầng nhận traffic (chạy song song 2 skill)

- **2A. Dựng Trang đệm tốc độ cao & Tracking (`bridge-page-builder`)** *(tùy chọn bỏ qua khi test nhanh — xem [Hướng dẫn Test vs Scale](guides/paid-ads-test-vs-scale-bridge-page.md))*
  - **Mục tiêu:** Đo lường chuẩn Meta Pixel + CAPI (`InitiateCheckout`, EMQ ≥ 8.0), truyền đủ `UTM → Shopee SubID` bằng link `an_redir` / Universal Link, không dính lỗi chính sách chuyển hướng tự động.
  - **Cách làm:** Nạp `Product Brief`, chạy `scripts/build_bridge_page.py` để sinh trang `<50KB` (mặc định 1 chạm chuyển thẳng Shopee), kèm Cloudflare Pages Function (`/functions/api/capi.js`) giấu token bảo mật, rồi deploy miễn phí lên **Cloudflare Pages** và kiểm tra qua Meta Test Events.
  - **Handoff:** Link trang đệm đã xác minh + cấu trúc `UTM → sub_id1..5`.

- **2B. Nuôi ấm Fanpage & cài Chatbot chốt đơn comment (`meta-fanpage-warmup-ops`)**
  - **Mục tiêu:** Giữ Page sống khỏe khi cắn tiền Ads, không để đối thủ cướp khách dưới phần bình luận.
  - **Cách làm:** Đặt tên Page theo ngách Reviewer/Săn Deal (tuyệt đối không mạo danh Shopee), chạy lịch nuôi ấm 7 ngày, chuẩn bị bộ comment seeding tự nhiên, cài **Botcake.io** (gói Free 500k tin/tháng) để tự động trả lời comment xoay vòng + nhắn Inbox thẻ nút bấm chứa link Bridge Page (`sub_id4=botcake_inbox`) + tự ẩn comment rác/đối thủ.
  - **Handoff:** Fanpage đã ấm, sạch chính sách và có sẵn kịch bản Botcake hoạt động.

#### Giai đoạn 3 — Sản xuất hàng loạt Video ngắn 9:16 (`short-video-script-factory`)
- **Mục tiêu:** Quay 1 buổi 45 phút tại nhà (ưu tiên `POV Tay + Sản phẩm` hoặc `UGC`) nhưng xuất ra 5–10 video khác nhau ở 3 giây đầu để chống Ad Fatigue theo thuật toán Meta Andromeda.
- **Cách làm:**
  1. Nạp `Product Brief` để tạo kiến trúc **Modular Lego**: `3–5 biến thể Hook rời (0–3s)` × `1 Thân bài Demo dùng chung (3–21s)` × `2–3 Đuôi CTA theo nền tảng` (FB/IG Reels Paid, Shopee Video giỏ cam, TikTok sạch chữ sàn).
  2. Chạy `scripts/script_pack_helper.py` để kiểm tra nhịp đọc 3.6–4.3 từ/giây, xuất bản đọc **Giọng thật** + bản chuẩn hóa **AI TTS / CapCut Voice**, lọc từ cấm chính sách và gom **Shotlist quay 1 buổi**.
- **Handoff:** Bộ video 9:16 đã dựng CapCut (đúng Safe Zone) gắn mã **`sub_id3`** chuẩn.

#### Giai đoạn 4 — Lên chiến dịch, lọc chính sách & chạy Ads (`fb-ads-shopee-aff`)
- **Mục tiêu:** Đẩy chiến dịch sạch chính sách, đúng cấu trúc chống Learning Limited & Audience Overlap, tối ưu sự kiện `InitiateCheckout`.
- **Cách làm:**
  1. Viết Ad Copy sạch (không lỗi *Personal Attributes*, không cam kết quá đà) khớp với từng biến thể video `sub_id3`.
  2. Gắn đầy đủ bộ `URL Parameters` dẫn về link `Bridge Page` từ Giai đoạn 2A (hoặc link `an_redir` / Botcake nếu đang test nhanh).
  3. Tạo chiến dịch trên Ads Manager (qua **Meta Ads MCP** hoặc tay) ở trạng thái mặc định **`PAUSED`**, chạy checklist kiểm tra trước khi bật phân phối.
- **Handoff:** Báo cáo CSV từ Meta Ads Manager (Chi phí, Hiển thị, Click, CTR, CPC, Frequency) theo từng chiến dịch / quảng cáo.

#### Giai đoạn 5 — Đối soát Lãi/Lỗ ròng thực tế theo SubID (`shopee-aff-pnl-tracker`)
- **Mục tiêu:** Tránh ảo giác "lãi ảo" từ hoa hồng tổng chưa duyệt, biết chính xác từng chiến dịch và từng video Hook (`sub_id3`) đang lãi thật hay đốt tiền.
- **Cách làm:**
  1. Xuất 2 file CSV: **Meta Ads Manager** và **Báo cáo chuyển đổi Shopee Affiliate** (hoặc nhập nhanh số liệu chat với `--quick`).
  2. Chạy `scripts/reconcile_pnl.py` để tự động ghép `UTM ↔ SubID`, khấu trừ **+5% VAT/phí Ads**, **-15% dự phòng hoàn cho đơn Pending**, **-10% thuế TNCN Shopee** và gắn nhãn **🟢 SCALE / 🟡 THEO DÕI / 🔴 CẮT LỖ**.
  3. Kiểm tra cảnh báo độ trễ đơn Shopee (24–48h) và tỷ lệ đơn trống SubID (`Empty SubID > 15%`).
- **Handoff:** File JSON sạch (`/tmp/pnl_report_data.json`) + `P&L Executive Handoff`.

#### Giai đoạn 6 — Xuất Báo cáo điều hành 2 phút cho Sếp (`executive-report-gdocs`)
- **Mục tiêu:** Biến bảng số liệu tài chính thành báo cáo Google Docs trực quan, đồng bộ giao diện, người không chuyên đọc 2 phút là chốt được ngân sách.
- **Cách làm:**
  1. Nạp file JSON từ Giai đoạn 5 vào `scripts/build_report_batch.py` để tự dựng đủ **8 phần** (Tóm tắt nhanh 3–5 dòng, Đèn tín hiệu 🟢/🟡/🔴, Bảng KPI, Bảng chi tiết tô màu, Giải thích bằng lời thường kiểu *"Bỏ 100k thu về 148k"*, Kế hoạch 3 mốc, Rủi ro dữ liệu, Từ điển thuật ngữ).
  2. Tạo file Google Docs mới hoặc thêm **tab tuần mới** vào file Google Docs tổng.
  3. Gửi link chia sẻ hạn chế cho email nội bộ hoặc xuất PDF (**tuyệt đối không bật chia sẻ công khai**).

---

### Nhịp vận hành & Vòng lặp tối ưu hằng ngày / hằng tuần

| Chu kỳ | Việc cần làm | Skill sử dụng | Quy tắc ra quyết định |
|---|---|---|---|
| **Hằng ngày** | Kiểm tra tốc độ cắn tiền, CPC, CTR, comment seeding & Botcake | `fb-ads-shopee-aff` · `meta-fanpage-warmup-ops` | Không tắt vội camp mới chạy `< 48h` (do Shopee ghi nhận đơn trễ 24–48h), trừ khi CPC vượt gấp đôi trần hòa vốn hoặc lỗi link. |
| **Mỗi 48–72 giờ** | Đối soát CSV Meta × Shopee theo `sub_id1` và `sub_id3` | `shopee-aff-pnl-tracker` | 🟢 `ROAS ≥ 1.35x`: tăng ngân sách +20–30%. 🟡 `0.95x–1.34x`: giữ tối ưu Hook/Bridge Page. 🔴 `< 0.95x` (đủ mẫu): tắt cắt lỗ. |
| **Khi Frequency > 2.5 hoặc CTR tụt** | Thay máu Creative trị Ad Fatigue | `short-video-script-factory` | Chỉ quay thêm 3–5 Hook 3 giây mới ghép vào thân bài CapCut cũ, cấp mã `sub_id3` mới và nạp lại vào `fb-ads-shopee-aff`. |
| **Hằng tuần** | Audit sức khỏe tài khoản (46 check) & lập báo cáo tuần gửi Sếp | `fb-ads-shopee-aff` · `executive-report-gdocs` | Thêm 1 tab mới vào file Google Docs tổng, so sánh với tuần trước và chốt kế hoạch test lứa sản phẩm mới ở `shopee-product-research`. |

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
