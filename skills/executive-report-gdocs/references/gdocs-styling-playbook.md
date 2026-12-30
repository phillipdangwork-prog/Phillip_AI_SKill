# Google Docs Styling Playbook (Quy Chuẩn Giao Diện Báo Cáo)

Tài liệu này khóa cứng font chữ, bảng màu, kích thước, bố cục bảng và khung nổi bật (Callout Box) để mọi báo cáo xuất từ `executive-report-gdocs` đều đồng nhất, gọn gàng và đẹp ngay cả khi xuất PDF gửi Sếp.

---

## 1. Thiết lập trang (Page Setup)

| Thuộc tính | Giá trị chuẩn | Ghi chú |
|---|---|---|
| Khổ giấy | **A4** (`210mm x 297mm`) | Phù hợp đọc trên màn hình lẫn in/xuất PDF tại Việt Nam |
| Lề trên / dưới | **0.65 inch** (`46.8 pt`) | Tối ưu không gian hiển thị bảng 7-8 cột |
| Lề trái / phải | **0.60 inch** (`43.2 pt`) | Tránh chữ trong bảng bị bẻ dòng quá nhiều |
| Hướng trang | **Dọc (Portrait)** | Chỉ đổi sang Ngang (Landscape) nếu bảng chi tiết > 8 cột |

---

## 2. Hệ thống chữ (Typography)

Ưu tiên font **`Be Vietnam Pro`** (hỗ trợ dấu tiếng Việt sắc nét, có sẵn trên Google Docs). Font dự phòng: **`Roboto`** hoặc **`Arial`**.

| Thành phần | Font & Trọng lượng | Cỡ chữ | Màu chữ (HEX) | Giãn dòng / Khoảng cách đoạn |
|---|---|---|---|---|
| **Tiêu đề báo cáo (Title)** | Be Vietnam Pro Bold | `20 pt` | `#1B365D` (Navy) | Line spacing `1.15`, After `4 pt` |
| **Phụ đề / Kỳ báo cáo (Subtitle)** | Be Vietnam Pro Regular | `10 pt` | `#64748B` (Muted Slate) | Line spacing `1.15`, After `10 pt` |
| **Tiêu đề mục (Heading 1 - Phần 1..8)** | Be Vietnam Pro Bold | `13 pt` | `#1B365D` (Navy) | Before `12 pt`, After `4 pt`, Keep with next `true` |
| **Tiêu đề phụ (Heading 2)** | Be Vietnam Pro SemiBold | `11 pt` | `#334155` (Dark Slate) | Before `8 pt`, After `3 pt`, Keep with next `true` |
| **Nội dung chính (Body)** | Be Vietnam Pro Regular | `10 pt` | `#1E293B` (Ink) | Line spacing `1.20`, After `4 pt` |
| **Tiêu đề cột bảng (Table Header)** | Be Vietnam Pro Bold | `9 pt` | `#FFFFFF` (White) | Nền `#1B365D`, căn giữa hoặc căn phải cho cột số |
| **Nội dung ô bảng (Table Cell)** | Be Vietnam Pro Regular | `9 pt` | `#1E293B` (Ink) | Padding trên/dưới `4 pt`, trái/phải `6 pt` |
| **Chú thích / Nguồn (Caption)** | Be Vietnam Pro Italic | `8.5 pt` | `#64748B` (Muted Slate) | Line spacing `1.15` |

---

## 3. Bảng màu chuẩn (Color Palette)

Mọi màu nền trạng thái đều dùng tông **pastel nhẹ** để chữ đọc rõ trên cả màn hình sáng và bản in PDF.

### Màu thương hiệu & trung tính
- **Primary Navy**: `#1B365D` (RGB `0.106, 0.212, 0.365`) - Tiêu đề lớn, header bảng.
- **Secondary Slate**: `#334155` (RGB `0.200, 0.255, 0.333`) - Heading phụ, nhãn KPI.
- **Body Ink**: `#1E293B` (RGB `0.118, 0.161, 0.231`) - Văn bản thường.
- **Muted Gray**: `#64748B` (RGB `0.392, 0.455, 0.545`) - Ghi chú, ngày tạo, đơn vị phụ.
- **Zebra Row Fill**: `#F8FAFC` (RGB `0.973, 0.980, 0.988`) - Tô xen kẽ dòng chẵn của bảng.
- **Border Gray**: `#CBD5E1` (RGB `0.796, 0.835, 0.882`) - Viền bảng `0.5 pt`.

### Màu đèn tín hiệu (Traffic Light Semantic Colors)

| Trạng thái | Nền ô / Callout (HEX) | RGB (Google Docs API) | Chữ / Viền nhấn (HEX) | RGB (Google Docs API) |
|---|---|---|---|---|
| 🟢 **Xanh (Lãi tốt / Scale)** | `#E6F4EA` | `0.902, 0.957, 0.918` | `#137333` | `0.075, 0.451, 0.200` |
| 🟡 **Vàng (Theo dõi / Tối ưu)** | `#FEF7E0` | `0.996, 0.969, 0.878` | `#B06000` | `0.690, 0.376, 0.000` |
| 🔴 **Đỏ (Cắt lỗ / Cảnh báo)** | `#FCE8E6` | `0.988, 0.910, 0.902` | `#C5221F` | `0.773, 0.133, 0.122` |
| ⚪ **Trung tính (Chưa phân loại)** | `#F1F5F9` | `0.945, 0.961, 0.976` | `#475569` | `0.278, 0.333, 0.412` |

---

## 4. Quy chuẩn các khối giao diện (Components)

### 4.1. Khung Tóm tắt nhanh & Đèn tín hiệu (Executive Callout Box)
- Dùng **bảng 1 hàng × 1 cột** (`1x1 table`).
- Nền ô lấy theo màu đèn tín hiệu tổng thể (`#E6F4EA` / `#FEF7E0` / `#FCE8E6`).
- Viền trên, phải, dưới: `0 pt` (ẩn).
- Viền trái: **`4 pt` màu đậm tương ứng** (`#137333` / `#B06000` / `#C5221F`).
- Padding trong ô: `10 pt` đều 4 phía.

### 4.2. Lưới 4 thẻ chỉ số chính (KPI Scorecard Strip)
- Dùng **bảng 2 hàng × 4 cột** (hoặc 1 hàng × 4 cột với 2 dòng chữ trong mỗi ô):
  - Cột 1: **Chi phí Ads thực trả**
  - Cột 2: **Hoa hồng thực nhận**
  - Cột 3: **Lãi / Lỗ ròng** (tô chữ Xanh nếu dương, Đỏ nếu âm)
  - Cột 4: **True Net ROAS** (kèm dòng phụ *"Bỏ 100k thu về ...k"*)
- Nhãn trên: `8.5 pt` chữ in hoa màu `#64748B`.
- Số chính: `15 pt` Bold màu `#1B365D` (riêng Lãi/Lỗ dùng Xanh/Đỏ).
- Nền thẻ: `#F8FAFC`, viền mảnh `0.75 pt` màu `#CBD5E1`.

### 4.3. Bảng chi tiết chiến dịch / video / sản phẩm
- Hàng tiêu đề (Header): nền `#1B365D`, chữ trắng Bold `9 pt`, bật thuộc tính lặp lại tiêu đề nếu tràn trang (`tableHeader: true`).
- Các cột số (Chi phí, Click, Đơn, Hoa hồng, Lãi/Lỗ, ROAS): **căn phải (`END`)** để dễ so sánh hàng dọc.
- Cột **Quyết định**: tô màu nền pastel Xanh/Vàng/Đỏ và in đậm chữ màu đậm tương ứng.
- Dòng **Tổng cộng** ở cuối bảng: nền `#E2E8F0`, chữ in đậm `9.5 pt`.

### 4.4. Khung Cảnh báo rủi ro (Data Reliability Callout)
- Nếu `Empty SubID > 15%` hoặc dữ liệu là `Sơ bộ (<48h)`: dùng Callout Box `1x1` nền `#FEF7E0`, viền trái `3 pt` màu `#B06000`.
- Nếu số liệu đã chốt sổ sạch (`Completed` cao, `Empty SubID < 10%`): dùng Callout Box nền `#F8FAFC`, viền trái `3 pt` màu `#1B365D`.

### 4.5. Bảng Từ điển thuật ngữ (Glossary)
- Bảng 2 cột (Thuật ngữ `22%` chiều rộng | Giải thích 1 câu `78%` chiều rộng).
- Cỡ chữ `8.5 pt`, giãn dòng gọn để vừa trọn nửa trang cuối mà không làm báo cáo bị dài lê thê.

---

## 5. Checklist kiểm tra hình thức trước khi gửi Sếp

1. Mở chế độ xem **Print Layout** (hoặc xuất thử PDF) kiểm tra xem có bảng nào bị rớt chữ 1 từ sang dòng mới không.
2. Kiểm tra phần **Tóm tắt nhanh + Đèn tín hiệu + 4 thẻ KPI** phải nằm trọn trong **nửa đầu trang 1** (đọc 30 giây đầu là nắm được toàn cảnh).
3. Xác nhận mọi con số tiền tệ đều định dạng dấu chấm ngăn cách hàng nghìn theo chuẩn Việt Nam (ví dụ: `6.510.000đ`, `+2.651.250đ`).
4. Kiểm tra quyền chia sẻ Google Docs: **Restricted (Hạn chế)** — tuyệt đối không bật *Anyone with the link*.
