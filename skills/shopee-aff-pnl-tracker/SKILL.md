---
name: shopee-aff-pnl-tracker
description: >-
  Đối chiếu tự động chi phí quảng cáo Facebook/Meta Ads Manager với báo cáo đơn
  hàng & hoa hồng từ Shopee Affiliate Portal theo hệ thống sub_id1..5 (hoặc
  Google Sheets / số liệu nhập nhanh) để tính Lãi/Lỗ ròng thực tế (True Net
  Profit & True Net ROAS) — tự động tách đơn Hoàn thành vs Chờ xử lý vs Đã hủy,
  khấu trừ dự phòng hủy/hoàn đơn, thuế VAT quảng cáo / phí thuê tài khoản và
  thuế TNCN Shopee, bắt bệnh rò rỉ đơn không có SubID, gắn nhãn quyết định
  SCALE / THEO DÕI / CẮT LỖ ở từng cấp Chiến dịch / Nhóm QC / Video Hook / Sản
  phẩm, và đóng gói dữ liệu chuẩn bàn giao sang skill báo cáo Google Docs
  (executive-report-gdocs). Dùng skill này khi người dùng muốn tính lãi lỗ chạy
  Ads AFF Shopee, đối soát CSV Meta Ads với Shopee Affiliate, kiểm tra video hay
  camp nào đang lãi/lỗ, hoặc chuẩn bị số liệu tài chính để làm báo cáo.
metadata:
  version: 1.0.0
  category: analytics-finance
  domain: shopee-affiliate-pnl-reconciliation
  language: vi
  sources: "Phillip_AI_SKill/fb-ads-shopee-aff, Phillip_AI_SKill/bridge-page-builder, Phillip_AI_SKill/shopee-product-research"
---

# Shopee Affiliate P&L Tracker (Đối Soát Meta Ads × Shopee SubID · Lãi/Lỗ Thực Tế)

Skill tài chính & đối soát dữ liệu giúp bạn nối liền **Chi phí đã tiêu trên Meta Ads Manager** với **Hoa hồng thực nhận trên Shopee Affiliate Portal** theo từng `sub_id1..5` — trả lời chính xác câu hỏi: **"Thực chất bỏ túi bao nhiêu tiền? Video/Chiến dịch nào nên bơm thêm tiền, cái nào phải cắt ngay?"** và xuất gói số liệu sạch cho skill làm báo cáo Google Docs.

## Nguyên tắc cốt lõi (Hard Rules — Không bao giờ vi phạm)

1. **Cấm báo "Lãi ảo" từ Hoa hồng tổng chưa duyệt (No Gross-Pending Illusion)**:
   - Tuyệt đối không lấy *Tổng hoa hồng phát sinh* trừ ngang *Tiền Ads hiển thị* rồi kết luận có lãi.
   - Bắt buộc tách bạch 3 rổ trạng thái đơn Shopee:
     - **Đã hoàn thành (`Completed`)**: Ghi nhận `100%`.
     - **Đang chờ xử lý (`Pending` / `Đang chờ`)**: Nhân với `(1 - tỷ_lệ_dự_phòng_hủy_hoàn)` (mặc định trừ **12%–15%** dự phòng hủy/hoàn nếu chưa có lịch sử ngành; thời trang trừ **20%–25%**).
     - **Đã hủy / Không hợp lệ / Gian lận (`Cancelled` / `Invalid`)**: Ghi nhận `0đ` (nhưng phải thống kê tỷ lệ hủy để cảnh báo chất lượng Shop/Traffic).
2. **Tính đủ Chi phí thực trả & Thuế khấu trừ (True Pocket Economics)**:
   - **Tổng chi phí Ads thực chi (`Total Ad Cost`)** = `Số tiền chi tiêu trên Ads Manager × (1 + %_VAT_Meta + %_Phí_thuê_TK_hoặc_thẻ)`. *(Mặc định hỏi hoặc ghi rõ giả định: VAT Meta tại VN `5%`–`10%` tùy loại tài khoản, phí thuê TK `0%` nếu TK cá nhân/BM tự chạy)*.
   - **Hoa hồng thực nhận bỏ túi (`Net Payout`)** = `Hoa hồng kỳ vọng sau hủy/hoàn × (1 - %_Thuế_TNCN_Shopee)`. *(Mặc định Shopee khấu trừ **10% thuế TNCN** tại nguồn với kỳ thanh toán cá nhân ≥ 2.000.000đ; cho phép chỉnh `0%` nếu dưới ngưỡng hoặc xuất hóa đơn DN)*.
   - **Lãi/Lỗ ròng thực tế (`True Net Profit`)** = `Net Payout - Total Ad Cost`.
   - **True Net ROAS** = `Net Payout / Total Ad Cost` *(ROAS < 1.0x là đang lỗ tiền mặt thực tế)*.
3. **Tôn trọng độ trễ ghi nhận đơn Shopee (24–48h Attribution Lag)**:
   - Đơn Shopee Affiliate thường đổ báo cáo trễ **12h–36h** so với tiền tiêu realtime trên Meta Ads. Khi đối soát dữ liệu **Hôm nay (`Today`)** hoặc **Hôm qua (`Yesterday`)**, bắt buộc gắn nhãn **`SỐ LIỆU SƠ BỘ (CHƯA ĐỦ ĐƠN TRỄ)`** và **cấm xúi người dùng tắt vội camp mới chạy < 48h** trừ khi chỉ số dẫn đường trên Meta (CPC cực đắt, CTR < 0.5%) đã vi phạm ngưỡng dừng lỗ rõ ràng.
4. **Truy vết đơn không có SubID (Unattributed / Tracking Leak Check)**:
   - Luôn kiểm tra tỷ lệ hoa hồng rơi vào dòng **`Không có SubID (Empty SubID)`**. Nếu nhóm không có `SubID` chiếm **> 15% tổng hoa hồng** trong khi không đăng kênh Organic nào, phải cảnh báo ngay lỗi **rò rỉ tracking** (thường do dùng link rút gọn tĩnh `s.shopee.vn` thay vì `an_redir`, hoặc khách mở in-app rồi thoát ra vào lại app Shopee).
5. **Ưu tiên chạy script đối soát tự động**:
   - Mọi phép tính từ file CSV hoặc nhiều chiến dịch trở lên **bắt buộc chạy `scripts/reconcile_pnl.py`** để đảm bảo khớp chuỗi `UTM ↔ SubID` chính xác 100% và không sai số học.

---

## Khi nào đọc file tham chiếu nào? (Progressive Disclosure)

Chỉ mở file liên quan trong `references/` đúng bước đang thực hiện:

| Nhu cầu / Bước làm việc | Tài liệu / Công cụ cần dùng |
|---|---|
| Quy ước ánh xạ `UTM ↔ sub_id1..5`, cách xuất CSV chuẩn từ Meta Ads & Shopee Affiliate Portal, giải mã trạng thái đơn, Đơn trực tiếp vs Gián tiếp & công thức P&L chi tiết | [references/subid-reconciliation-and-formulas.md](references/subid-reconciliation-and-formulas.md) |
| Ngưỡng ra quyết định **SCALE / HOLD / KILL**, phân tích rò rỉ `SubID`, cách xử lý khi đơn Gián tiếp (chéo shop) gánh lãi cho đơn Trực tiếp | [references/scale-kill-decision-rules.md](references/scale-kill-decision-rules.md) |
| Đối soát tự động 2 file CSV (Meta Ads + Shopee) hoặc tính P&L nhanh & xuất JSON cho báo cáo Google Docs | `scripts/reconcile_pnl.py` |

---

## Quy trình 4 chế độ làm việc (Workflow Router)

Xác định người dùng đang có dữ liệu gì và chạy đúng luồng:

### Luồng A — Đối soát tự động từ File CSV / Google Sheets (Full Reconciliation)

Khi người dùng cung cấp 2 file CSV (1 file xuất từ **Meta Ads Manager**, 1 file **Báo cáo chuyển đổi Shopee Affiliate**) hoặc link Google Sheets có 2 tab tương ứng:
1. Nếu dữ liệu nằm trên **Google Sheets**, dùng CLI `gsheets readonly export SPREADSHEET_ID /tmp/ads.csv --format csv --sheet "<Tab_Ads>"` và tương tự cho `<Tab_Shopee>`.
2. Kiểm tra/hỏi nhanh 3 tham số cấu hình phí nếu người dùng chưa nói (hoặc dùng mức chuẩn mặc định và ghi chú minh bạch):
   - `% VAT / phí thẻ Meta Ads` (mặc định: `5%` hoặc theo cài đặt người dùng).
   - `% Dự phòng hủy/hoàn cho đơn Pending` (mặc định: `15%`).
   - `% Thuế TNCN Shopee khấu trừ` (mặc định: `10%`).
3. Chạy script đối soát:
   ```bash
   python3 skills/shopee-aff-pnl-tracker/scripts/reconcile_pnl.py \
     --ads-csv <meta_ads.csv> \
     --shopee-csv <shopee_conversions.csv> \
     --group-by sub_id1 \
     --ads-fee-pct 5 \
     --pending-cancel-pct 15 \
     --shopee-tax-pct 10 \
     --json-out /tmp/pnl_report_data.json
   ```
   *(Chạy thêm `--group-by sub_id3` nếu muốn soi sâu tới từng Video/Hook cụ thể).*
4. Đọc [references/scale-kill-decision-rules.md](references/scale-kill-decision-rules.md) để diễn giải bảng kết quả thành:
   - **Tổng kết bỏ túi (Lãi/Lỗ ròng, True Net ROAS, Biên lợi nhuận ròng %)**.
   - **Bảng xếp hạng Chiến dịch / Video Hook** kèm lệnh `SCALE` / `THEO DÕI` / `CẮT LỖ`.
   - **Chẩn đoán rò rỉ SubID & Tỷ lệ đơn Trực tiếp vs Gián tiếp**.

### Luồng B — Tính nhanh P&L từ số liệu chat (Quick Pocket Check)

Khi người dùng nhắn nhanh trên chat (VD: *"Tuần này tiêu 6,2 triệu tiền ads, trên Shopee thấy hoa hồng chờ duyệt 9,5 triệu, đã hoàn thành 2,1 triệu, hủy 1,4 triệu — tính giúp anh xem lãi thật bao nhiêu"*):
1. Chạy `scripts/reconcile_pnl.py --quick ...` với các con số người dùng đưa.
2. Trình bày bảng bóc tách từng lớp từ **Hoa hồng nhìn thấy trên màn hình → Trừ đơn hủy & dự phòng hoàn → Trừ thuế TNCN 10% → Trừ chi phí Ads + VAT → Tiền lãi thật sự đút túi**, kèm **Điểm hòa vốn** để người dùng nhìn thấy ngay bức tranh thật.

### Luồng C — Soi hiệu quả từng Video / Hook (`sub_id3`) & Sản phẩm (`sub_id5`)

Khi tổng tài khoản đang lãi nhẹ hoặc hòa vốn và người dùng muốn biết nên giữ video nào, tắt video nào:
1. Chạy `scripts/reconcile_pnl.py` với `--group-by sub_id3` (cấp Quảng cáo / Hook) và `--group-by sub_id5` (cấp Sản phẩm + Vị trí nút CTA trên Bridge Page).
2. Chỉ ra:
   - **Top 20% Video gánh 80% hoa hồng ròng** → Đề xuất nhân ngân sách hoặc tách sang chiến dịch CBO Scale trong `fb-ads-shopee-aff`.
   - **Video "hút click rẻ nhưng không ra đơn"** (CPC rất rẻ, CTR cao nhưng `EPC` thấp, lỗ ròng) → Đề xuất tắt để dồn tiền cho video ra đơn thật.
   - **Hiệu quả Đơn Gián Tiếp (Halo Effect)**: Đánh giá xem sản phẩm phễu nào tuy ít đơn trực tiếp nhưng kéo khách vào giỏ hàng mua chéo nhiều món giá trị cao.

### Luồng D — Đóng gói P&L Data Pack bàn giao sang Báo cáo Google Docs & Tối ưu Ads (Handoff)

Sau mỗi lần đối soát xong, luôn xuất gói tóm tắt chuẩn này để nối thẳng sang **`executive-report-gdocs`** (xuất báo cáo Google Docs cho Bạn/Sếp) hoặc **`fb-ads-shopee-aff`** (chỉnh chiến dịch):

```markdown
## P&L Executive Handoff — Sẵn sàng xuất Báo cáo Google Docs / Tối ưu Ads
- **Kỳ đối soát**: [Từ ngày ... đến ngày ...] | **Độ tin cậy dữ liệu**: [Chốt sổ (>48h) / Sơ bộ (còn độ trễ đơn 24–48h)]
- **Bức tranh tài chính thực tế (Đã trừ phí, thuế & dự phòng hoàn)**:
  - Tổng chi phí Ads thực trả (gồm [X]% VAT/phí): **[A]đ**
  - Hoa hồng thực nhận dự kiến (đã trừ [Y]% dự phòng hoàn Pending & [Z]% thuế TNCN): **[B]đ**
  - **Lãi / Lỗ ròng bỏ túi (`True Net Profit`)**: **[+/- C]đ** | **True Net ROAS**: **[D]x**
- **Sức khỏe đơn hàng & Tracking**:
  - Tổng đơn hợp lệ: [N] đơn ([Trực tiếp]% / [Gián tiếp]%) | Tỷ lệ hủy quan sát được: [H]%
  - Tỷ lệ đơn khớp SubID: **[M]%** *(Đơn trống SubID: [U]% — [Bình thường / Cảnh báo rò rỉ link])*
- **Quyết định hành động ngay**:
  - **TĂNG NGÂN SÁCH (`SCALE`)**: [Danh sách camp / video `sub_id3` có True Net ROAS ≥ 1.4x]
  - **GIỮ THEO DÕI (`HOLD`)**: [Danh sách camp / video True Net ROAS 1.0x – 1.39x hoặc chưa đủ mẫu]
  - **TẮT CẮT LỖ (`KILL`)**: [Danh sách camp / video True Net ROAS < 0.9x sau khi đủ click]
- **File JSON dữ liệu sạch cho `executive-report-gdocs`**: `/tmp/pnl_report_data.json`
```

---

## Bảng chuẩn đánh giá sức khỏe Tài chính AFF Shopee (Paid Ads)

| Chỉ số thực tế (Đã trừ phí & thuế) | Ngưỡng Cắt Lỗ (Đỏ) | Ngưỡng Hòa Vốn / Theo Dõi (Vàng) | Ngưỡng Có Lãi Tốt / Scale (Xanh) |
|---|---|---|---|
| **True Net ROAS** (`Net Payout / Total Ad Cost`) | **< 0.90x** (Đang bù lỗ tiền túi) | **0.90x – 1.29x** (Lãi mỏng, tối ưu thêm) | **≥ 1.30x – 2.0x+** (Lãi ròng khỏe, sẵn sàng Scale) |
| **Biên lợi nhuận ròng trên chi phí (`Net ROI %`)** | **< -10%** | **-10% đến +29%** | **≥ +30% đến +100%+** |
| **Tỷ lệ hủy / không hợp lệ của đơn hàng** | **> 22%** (Kiểm tra lại Shop / kỳ vọng sai trong video) | **12% – 22%** (Mức trung bình sàn) | **< 12%** (Shop Mall uy tín, tệp khách chuẩn) |
| **Tỷ lệ hoa hồng rơi vào `Empty SubID` (Chỉ chạy Ads)** | **> 20%** (Đứt gãy truyền SubID nghiêm trọng) | **10% – 20%** (Hao hụt tự nhiên in-app/cross-session) | **< 10%** (Tracking Bridge Page / `an_redir` rất sạch) |

---

## Sử dụng nhanh script hỗ trợ (`scripts/reconcile_pnl.py`)

```bash
# 1. Tính nhanh Lãi/Lỗ thực tế từ vài con số tổng trong ngày/tuần
python3 skills/shopee-aff-pnl-tracker/scripts/reconcile_pnl.py --quick \
  --period "Tuần 52 (22/12 - 28/12/2026)" \
  --ad-spend 6200000 \
  --clicks 7400 \
  --completed-comm 2100000 \
  --pending-comm 9500000 \
  --cancelled-comm 1400000 \
  --orders-valid 385 \
  --ads-fee-pct 5 \
  --pending-cancel-pct 15 \
  --shopee-tax-pct 10 \
  --json-out /tmp/pnl_quick.json

# 2. Đối soát tự động từ 2 file CSV xuất trên Meta Ads Manager & Shopee Affiliate Portal
python3 skills/shopee-aff-pnl-tracker/scripts/reconcile_pnl.py \
  --ads-csv ./meta_ads_export.csv \
  --shopee-csv ./shopee_conversion_report.csv \
  --group-by sub_id1 \
  --ads-fee-pct 5 \
  --pending-cancel-pct 15 \
  --shopee-tax-pct 10 \
  --json-out /tmp/pnl_full.json
```
