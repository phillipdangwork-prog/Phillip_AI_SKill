---
name: executive-report-gdocs
description: >-
  Chuyển số liệu lãi/lỗ thực tế (P&L từ shopee-aff-pnl-tracker), kết quả test
  sản phẩm (shopee-product-research) và kết quả kiểm tra quảng cáo
  (fb-ads-shopee-aff) thành báo cáo Google Docs chuẩn điều hành mà Sếp hoặc
  người không chuyên đọc trong 2 phút là nắm được ngay. Tự động dựng đủ 8 phần
  gồm Tóm tắt nhanh, Đèn tín hiệu Xanh/Vàng/Đỏ, Bảng chỉ số chính, Bảng chi
  tiết tô màu, mục Giải thích cho Sếp bằng lời thường, Kế hoạch hành động 3
  mốc, Rủi ro độ tin cậy dữ liệu và Từ điển thuật ngữ. Hỗ trợ tạo mới, cập
  nhật theo tab hằng tuần trên cùng 1 file Google Docs, tạo nhanh từ số liệu
  chat, và xuất PDF hoặc chia sẻ link bảo mật. Dùng skill này khi người dùng
  muốn viết báo cáo Google Docs, báo cáo Sếp, tổng hợp kết quả chạy Ads AFF
  Shopee, xuất báo cáo tuần/tháng hoặc biến JSON P&L thành tài liệu trình bày.
metadata:
  version: 1.0.0
  category: reporting-executive
  domain: shopee-affiliate-executive-reporting
  language: vi
  sources: "Phillip_AI_SKill/shopee-aff-pnl-tracker, Phillip_AI_SKill/shopee-product-research, Phillip_AI_SKill/fb-ads-shopee-aff"
---

# Executive Report Google Docs (Báo Cáo Điều Hành 2 Phút Cho Sếp)

Chuyển đổi số liệu lãi/lỗ thực tế, kết quả test sản phẩm và kết quả kiểm tra quảng cáo thành **báo cáo Google Docs** rõ ràng, thống nhất giao diện và dễ hiểu ngay cả với người không rành thuật ngữ Ads hay Affiliate.

## Khi nào sử dụng

- Khi cần tạo báo cáo ngày, tuần hoặc tháng về hiệu quả chạy Facebook Ads cho Shopee Affiliate.
- Khi có file JSON đầu ra từ `shopee-aff-pnl-tracker` (`scripts/reconcile_pnl.py`) và cần dựng thành báo cáo Google Docs hoàn chỉnh.
- Khi cần tổng hợp kết quả test sản phẩm mới hoặc kết quả kiểm tra (audit) tài khoản quảng cáo để trình Sếp duyệt ngân sách.
- Khi cần cập nhật báo cáo định kỳ hằng tuần bằng cách thêm tab mới trong cùng một file Google Docs tổng.
- Khi cần xuất PDF hoặc chia sẻ link báo cáo nội bộ an toàn.

## Nguyên tắc cốt lõi (Hard Rules)

1. **Nguyên tắc 2 phút (Executive First)**:
   - Ba câu hỏi quan trọng nhất phải được trả lời ngay trong 3-5 dòng đầu tiên: **Lãi hay lỗ? Bao nhiêu tiền thật? Nên làm gì tiếp theo?**
   - Mọi thuật ngữ chuyên môn (ROAS, CPC, EPC, SubID, Pending) khi xuất hiện trong phần quyết định đều phải kèm giải thích bằng tiền thật. Ví dụ: *"Bỏ 100.000đ tiền quảng cáo thu về 148.000đ hoa hồng ròng, nên tăng ngân sách."*

2. **Không bao giờ báo "Lãi ảo"**:
   - Luôn dùng số liệu **Lãi/Lỗ ròng thực tế (`True Net Profit`)** đã trừ dự phòng hủy/hoàn cho đơn chờ duyệt (`Pending`), thuế VAT/phí tài khoản Ads và thuế TNCN Shopee.
   - Bắt buộc ghi rõ tỷ lệ đơn đang chờ duyệt và cảnh báo độ trễ ghi nhận đơn Shopee 24-48h nếu kỳ báo cáo sát ngày hiện tại.

3. **Đủ 8 phần chuẩn trên mọi báo cáo**:
   - **Phần 1 - Tóm tắt nhanh**: 3-5 dòng trả lời Lãi hay lỗ, Bao nhiêu, Làm gì tiếp.
   - **Phần 2 - Đèn tín hiệu tổng thể**: 🟢 Lãi tốt, nên tăng tiền / 🟡 Lãi mỏng hoặc hòa vốn, theo dõi thêm / 🔴 Đang lỗ tiền mặt, cần cắt lỗ.
   - **Phần 3 - Bảng chỉ số chính**: Chi phí Ads thực trả, Hoa hồng thực nhận dự kiến, Lãi/Lỗ ròng, True Net ROAS (kèm Net ROI %, True CPC, Net EPC nếu có click).
   - **Phần 4 - Bảng chi tiết**: Từng chiến dịch (`sub_id1`), nhóm QC (`sub_id2`), video/hook (`sub_id3`) hoặc sản phẩm (`sub_id5`), tô màu nền Xanh / Vàng / Đỏ theo quyết định.
   - **Phần 5 - Giải thích cho Sếp**: Mỗi quyết định tăng tiền, giữ theo dõi hay cắt lỗ đều kèm 1 câu lý do bằng ngôn ngữ đời thường.
   - **Phần 6 - Kế hoạch hành động**: Chia 3 mốc rõ ràng gồm **Làm ngay (24h)**, **Trong tuần (7 ngày)** và **Trong tháng (30 ngày)**.
   - **Phần 7 - Rủi ro và độ tin cậy của số liệu**: Tỷ lệ đơn chờ duyệt (`Pending`), độ trễ số liệu Shopee 24-48h, tỷ lệ đơn trống SubID (`Empty SubID`) và tỷ lệ hủy đơn quan sát được.
   - **Phần 8 - Từ điển thuật ngữ**: ROAS, ROI, CPC, EPC, CPA, CTR, CVR, SubID, Đơn chờ duyệt, Đơn gián tiếp - mỗi từ giải thích đúng 1 câu ngắn gọn.

4. **Bảo mật chia sẻ tuyệt đối**:
   - **Không bao giờ** bật chế độ chia sẻ công khai (*Bất kỳ ai có đường liên kết / Anyone with the link*) cho báo cáo tài chính và hiệu suất Ads.
   - Chỉ chia sẻ trực tiếp tới địa chỉ email nội bộ được chỉ định (quyền `reader` hoặc `commenter`), hoặc xuất file PDF để gửi riêng.

5. **Kết nối Google Docs**:
   - Sử dụng tài khoản Google Docs đã đăng nhập (`phillipdang.work@gmail.com`) thông qua công cụ Google Docs / Google Drive được kết nối hoặc Google Docs API `batchUpdate` do script sinh ra.

## Tài liệu tham chiếu (Progressive Disclosure)

Chỉ mở đúng tài liệu cần cho bước hiện tại:

- Mẫu cấu trúc báo cáo Ngày/Tuần/Tháng, mẫu Test sản phẩm, mẫu Kiểm tra Ads và quy tắc viết cho người không chuyên: [references/report-templates-and-tone.md](references/report-templates-and-tone.md)
- Quy chuẩn font, bảng màu Xanh/Vàng/Đỏ, kích thước chữ, bảng KPI và khung Callout đồng nhất trên Google Docs: [references/gdocs-styling-playbook.md](references/gdocs-styling-playbook.md)
- Script Python chuẩn (không cần cài thư viện ngoài) đọc JSON từ `shopee-aff-pnl-tracker` để dựng Markdown, HTML và Google Docs API `batchUpdate` payload: `scripts/build_report_batch.py`

## Quy trình 4 chế độ làm việc (Workflow Router)

Xác định nhu cầu người dùng và chạy đúng luồng:

### Luồng A - Tạo báo cáo mới trên Google Docs

Dùng khi có file JSON từ Skill 1 (`shopee-aff-pnl-tracker`) hoặc có đầy đủ số liệu test sản phẩm / audit quảng cáo:

1. Xác nhận loại báo cáo (**Báo cáo P&L Ngày/Tuần/Tháng**, **Báo cáo Test sản phẩm**, hay **Báo cáo Kiểm tra Ads**) và cách gọi người đọc (mặc định là **Sếp**, có thể đổi thành **Anh/Chị** hoặc **Ban Giám đốc** theo yêu cầu).
2. Chạy script để dựng sẵn nội dung chuẩn 8 phần và payload `batchUpdate`:

   ```bash
   python3 skills/executive-report-gdocs/scripts/build_report_batch.py \
     --input /tmp/pnl_report_data.json \
     --audience "Sếp" \
     --report-type pnl \
     --data-reliability "Sơ bộ (còn độ trễ đơn 24-48h)" \
     --markdown-out /tmp/executive_report.md \
     --gdocs-batch-out /tmp/gdocs_batch_update.json
   ```

3. Đọc [references/gdocs-styling-playbook.md](references/gdocs-styling-playbook.md) khi định dạng tài liệu trên Google Docs.
4. Tạo file Google Docs mới trong tài khoản `phillipdang.work@gmail.com` với tên chuẩn: `[Báo Cáo AFF] <Loại báo cáo> - <Kỳ báo cáo>`, nạp nội dung và áp dụng định dạng bảng màu Xanh/Vàng/Đỏ.
5. Kiểm tra lại hình thức (không vỡ cột, số tiền canh phải, đèn tín hiệu hiển thị rõ, đủ 8 phần) rồi gửi link Google Docs cho người dùng.

### Luồng B - Cập nhật báo cáo định kỳ hằng tuần (Thêm Tab mới trong cùng 1 file)

Dùng khi theo dõi liên tục theo tuần để Sếp chỉ cần mở **một link duy nhất** xem được lịch sử cả quý/năm:

1. Xác định `document_id` (hoặc tên file) của file Google Docs tổng, ví dụ: `[Master] Báo Cáo Hiệu Quả AFF Shopee - 2026`.
2. Tạo **tab mới** trong file đó với tên theo định dạng `Tuần <Số tuần> (<DD/MM>-<DD/MM>)`, ví dụ `Tuần 52 (22/12-28/12)`.
3. Chạy `scripts/build_report_batch.py` kèm `--tab-id <TAB_ID>` để toàn bộ request ghi đúng vào tab mới mà không đụng tới dữ liệu các tuần trước.
4. Thêm 1 dòng so sánh nhanh với tuần trước ngay trong Phần 1 (Tóm tắt nhanh): chi phí tăng/giảm bao nhiêu %, lãi ròng tăng/giảm bao nhiêu tiền, True Net ROAS cải thiện hay giảm.

### Luồng C - Làm báo cáo nhanh từ số liệu gõ trong chat

Dùng khi người dùng gửi vài con số rời trong tin nhắn (ví dụ: *"Tuần này chạy 6,2 triệu ads, hoa hồng hoàn thành 2,1 triệu, chờ duyệt 9,5 triệu, hủy 1,4 triệu, 385 đơn hợp lệ, 7.400 click - làm báo cáo gửi Sếp"*):

1. Nếu chưa có JSON từ `shopee-aff-pnl-tracker`, chạy trực tiếp chế độ `--quick` của `build_report_batch.py` (hoặc chạy `reconcile_pnl.py --quick --json-out /tmp/pnl_quick.json` trước):

   ```bash
   python3 skills/executive-report-gdocs/scripts/build_report_batch.py --quick \
     --period "Tuần 52 (22/12 - 28/12/2026)" \
     --ad-spend 6200000 \
     --clicks 7400 \
     --completed-comm 2100000 \
     --pending-comm 9500000 \
     --cancelled-comm 1400000 \
     --orders-valid 385 \
     --orders-cancelled 48 \
     --ads-fee-pct 5 \
     --pending-cancel-pct 15 \
     --shopee-tax-pct 10 \
     --audience "Sếp" \
     --markdown-out /tmp/executive_report_quick.md \
     --gdocs-batch-out /tmp/gdocs_batch_quick.json
   ```

2. Ghi rõ các giả định mặc định đang áp dụng (`5%` VAT/phí Ads, `15%` dự phòng hoàn đơn Pending, `10%` thuế TNCN Shopee) trong Phần 7 để Sếp biết số liệu đã được tính thận trọng.
3. Dựng báo cáo trên Google Docs theo đúng 8 phần và trả link.

### Luồng D - Xuất PDF hoặc gửi link cho Sếp (An toàn bảo mật)

Dùng khi báo cáo đã duyệt xong hình thức và cần gửi đi:

1. **Kiểm tra trước khi gửi**:
   - Đã xóa toàn bộ dòng ghi chú nội bộ, đường dẫn kỹ thuật (`/tmp/...`), và placeholder chưa điền.
   - Các bảng không bị cắt ngang tiêu đề khi sang trang PDF.
2. **Chia sẻ link nội bộ**:
   - Tuyệt đối **không bật** quyền công khai (*Anyone with the link*).
   - Chỉ thêm email cụ thể của Sếp / người nhận với quyền `Xem (Viewer)` hoặc `Nhận xét (Commenter)`.
3. **Xuất PDF (nếu gửi qua Zalo / Email / Chat)**:
   - Xuất file PDF từ Google Docs với tên sạch: `Bao_Cao_AFF_Shopee_<Ky_Bao_Cao>.pdf`.
   - Kèm sẵn 1 tin nhắn tóm tắt 3 dòng (Đèn tín hiệu + Lãi/Lỗ ròng + Đề xuất chính) để người dùng copy gửi kèm link hoặc file PDF.

## Lưu ý tránh lỗi thường gặp (Gotchas)

- **Không trộn số liệu gộp với số liệu ròng**: Nếu nhắc tới hoa hồng hiển thị trên Shopee (Gross), luôn đặt cạnh số **Hoa hồng thực nhận (Net Payout)** và giải thích phần chênh lệch là do trừ đơn hủy, dự phòng hoàn và thuế.
- **Không tô màu quá dày**: Chỉ tô màu nền nhạt (pastel) cho ô Đèn tín hiệu và cột Quyết định trong bảng chi tiết; giữ phần văn bản còn lại trên nền trắng để dễ đọc và in PDF không tốn mực.
- **Không bỏ qua đơn trống SubID**: Khi tỷ lệ đơn trống SubID vượt 15%, bắt buộc đưa vào Phần 7 (Rủi ro) và Phần 6 (Làm ngay trong 24h) để kiểm tra lại link `an_redir` trên Bridge Page.
- **Luôn giữ nhất quán cách xưng hô**: Nếu người dùng chọn đổi "Sếp" thành "Anh/Chị" hoặc tên riêng, truyền `--audience "<Tên gọi>"` vào script để cập nhật đồng bộ toàn bộ tiêu đề và mục giải thích.
