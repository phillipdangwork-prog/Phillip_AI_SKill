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
    └── fb-ads-shopee-aff/             # Skill độc lập: Facebook Ads cho Shopee Affiliate
        ├── SKILL.md                   # Hướng dẫn lõi & điều phối luồng làm việc
        └── references/                # Tài liệu chuyên sâu (chỉ nạp khi cần)
            ├── audit-checks-scoring.md
            ├── shopee-aff-tracking.md
            ├── copy-creative-policy.md
            └── mcp-playbook.md
```

---

## Danh sách Skill hiện có

| Skill | Mục đích | Đường dẫn | Trạng thái |
|---|---|---|---|
| **`fb-ads-shopee-aff`** | Tạo, kiểm toán (46 check + Health Score), tối ưu ngân sách/creative, viết Ad Copy + kịch bản Video 9:16 + lọc chính sách Meta, và chạy chiến dịch trực tiếp qua **Meta Ads MCP** cho **Shopee Affiliate** | [`skills/fb-ads-shopee-aff/SKILL.md`](skills/fb-ads-shopee-aff/SKILL.md) | Sẵn sàng |

---

## Lộ trình Skill gợi ý bổ sung (Cho hệ sinh thái AFF Shopee + Tự làm Video)

Khi bạn muốn mở rộng thêm các skill độc lập trong `skills/`, có thể thêm theo thứ tự ưu tiên sau:

1. `shopee-product-research` — Lọc & chọn sản phẩm thắng trên Shopee (hoa hồng XTRA cao, Shop Mall/Yêu Thích+, đánh giá tốt, có hiệu ứng hình ảnh mạnh để quay video, tính sẵn biên hòa vốn).
2. `short-video-script-factory` — Chuyên sản xuất hàng loạt kịch bản video ngắn 9:16 (3–5 biến thể Hook 0–3s cho cùng 1 sản phẩm, shotlist quay tại nhà, checklist dựng CapCut/Reels) giúp thay creative nhanh khi gặp Ad Fatigue.
3. `bridge-page-builder` — Tạo trang đệm (Pre-lander / Review Page / Mini-store 1 màn hình) tốc độ cao có gắn sẵn Meta Pixel + CAPI + nút chuyển tiếp tự động mang theo UTM & Shopee SubID.
4. `shopee-aff-pnl-tracker` — Đối chiếu tự động chi phí Ads Manager vs báo cáo đơn hàng theo SubID từ Shopee Affiliate Portal để tính lãi/lỗ ròng thực tế (có trừ tỷ lệ hủy/hoàn đơn).
5. `meta-fanpage-warmup-ops` — Quy trình nuôi Fanpage, quản trị comment seeding, thiết lập kịch bản tự động trả lời comment/inbox gửi link Shopee và phòng tránh hạn chế tài khoản cho người mới.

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
