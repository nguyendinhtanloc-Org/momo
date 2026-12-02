# Cẩm Nang Demo Đầy Đủ — SafePay Pulse (MoMo SafePay Guard)

> **Tuyên ngôn Bảo mật & Ranh giới Prototype:** Khách hàng kiểm tra hóa đơn, hợp đồng, tin nhắn và mã QR **trước khi chạm vào tiền thật** — không kết nối tài khoản ngân hàng thật, không xin mật khẩu/OTP và không lưu tệp gốc lên máy chủ.

---

## 1. Khởi chạy Demo (1 lệnh duy nhất)

```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
Mở trình duyệt tại **`http://127.0.0.1:8000`**.

**Kiến trúc Multi-Model AI chạy thật (có Smart Cooldown 60s & Rule Fallback):**
- **Đọc ảnh PNG/JPG (Vision):** OpenRouter Free Vision Waterfall (`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` → `google/gemma-4-31b-it:free` → `google/gemma-4-26b-a4b-it:free` → `openrouter/free`).
- **Phân tích ngữ nghĩa văn bản (Text):** Groq Free Waterfall (`qwen/qwen3.8-27b` → `openai/gpt-oss-120b` → `openai/gpt-oss-20b`) → OpenRouter Free Text.

---

## 2. Bộ 3 Màn Trình Diễn cho Ban Giám Khảo

### Màn 1 — AI hiểu câu lừa đảo "nói vòng né từ khóa" (Rule cứng bó tay)
- **Thao tác:**
  1. Ở **Ứng dụng Ví**, bấm **`Chuyển tiền`** → chọn **`Cửa hàng Xanh`** → nhập **`8000000`** (`8.000.000 ₫`) → **`Tiếp tục`**.
  2. Ở bước **Xác nhận**, chọn dropdown chứng từ: **`Tin nhắn nói vòng né từ khóa (Test AI)`** → bấm **`Xác nhận chuyển`**.
- **Điều gì xảy ra:** Tin nhắn cố tình không dùng chữ *"lừa đảo"*, *"chuyển gấp"*, *"công an"* và ghi số tiền bằng chữ *"5 triệu"*. **Groq Qwen 3.8** vẫn đọc hiểu ý định thao túng bí mật, quy đổi `"5 triệu"` lệch với `8.000.000 ₫` và bắt lệch tên **`Nguyễn Văn Tùng`** vs **`Cửa hàng Xanh`** → **Risk Console tô đỏ cả 3 dòng** trên Bảng đối chiếu 2 cột và chặn cứng (`Tạm giữ chờ thẩm định`).

### Màn 2 — Upload ảnh hóa đơn PNG thật cho AI Vision đọc trực tiếp (chứng minh không hardcode)
- **Ảnh mẫu chuẩn bị sẵn trong `docs/demo/samples/`:**
  1. **`docs/demo/samples/bill-lua-dao-lech-tien.png`** *(ảnh thông báo đặt cọc giả ghi 5.000.000 VNĐ cho Nguyễn Văn Tùng, ép chuyển trong 5 phút)*:
     - Vào **Chuyển tiền** → chọn **`Cửa hàng Xanh`** (`8.000.000 ₫`) → bấm **`Tải file (≤5MB)`** chọn file trên → **`Xác nhận chuyển`**.
     - **OpenRouter Vision** đọc trực tiếp chữ trong ảnh → báo lệch tiền + lệch tên + ngôn ngữ khẩn cấp, hiện hộp **"Trợ lý AI đọc chứng từ (AI trực tiếp)"** ngay trên Ví và badge **`AI: openrouter:...`** trên Risk Console.
  2. **`docs/demo/samples/bill-hop-le-minh.png`** *(ảnh hóa đơn hợp lệ 200.000 VNĐ cho Trần Tuấn Minh)*:
     - Vào **Chuyển tiền** → chọn **`Minh (Bạn thân)`** (`200.000 ₫`) → tải file trên → **`Xác nhận chuyển`**.
     - AI đọc ảnh và xác nhận **An toàn / Không lệch thông tin**, chứng minh hệ thống **không bịa lỗi và không chặn nhầm giao dịch hợp lệ**.

### Màn 3 — Lừa đảo tam giác & Quy trình CSKH 5 bước (Bảo vệ cả người mua lẫn người bán hợp lệ)
- **Thao tác:** Bấm **`Mẫu giao dịch hợp lệ`** trên thanh điều khiển tối → chuyển sang **`CSKH Workspace`** → bấm lần lượt **Stepper 5 bước** (*Tiếp nhận & Mở hồ sơ → Gửi yêu cầu chứng từ → Xác nhận đã nộp → Chuyển Thẩm định → Phê duyệt Hoàn tiền / Giải phóng*).
- **Ý nghĩa cho BGK MoMo:** Trong lừa đảo tam giác, Shop bán hàng cũng là nạn nhân. SafePay Pulse xử lý tranh chấp **ở cấp từng giao dịch**, tuyệt đối không khóa toàn bộ tài khoản người bán.

---

## 3. Bảng tra cứu TẤT CẢ kịch bản & nút bấm trên Web

| Nút / Mục trên giao diện | Vị trí | Kịch bản & Dữ liệu | Chính sách đầu ra |
|---|---|---|---|
| **Chạy demo bảo vệ người dùng** | Thanh trên cùng (nút hồng) | Golden Path 1 chạm: `8.000.000 ₫`, QR xác minh tài khoản giả (ghi `5.000.000 ₫` + ép chuyển 5 phút), người nhận mới | **Tạm giữ chờ thẩm định** (`held_for_review`), khóa dispute |
| **Mẫu giao dịch hợp lệ** | Thanh trên cùng | `200.000 ₫` cho `Trần Tuấn Minh` (bạn thân đã lưu), không có tín hiệu rủi ro | **Hoàn tất** (`payment_completed`), mở khóa CSKH 5 bước |
| **Kịch bản khác → Người nhận mới** | Dropdown thanh trên | `500.000 ₫` cho `Cửa hàng Xanh`, chỉ có 1 tín hiệu `NEW_RECIPIENT` (`18đ`) | **Cho phép thực hiện** (`low_risk`) — chứng minh không chặn oan người nhận mới |
| **Kịch bản khác → QR ngoài luồng** | Dropdown thanh trên | `3.000.000 ₫` cho `Gia Dụng Nhật Nội Địa`, người nhận mới + QR lạ (`34đ`) | **Tạm hoãn 15 phút** (`cooling_off`), khóa dispute |
| **Kịch bản khác → Tài khoản trung gian** | Dropdown thanh trên | `5.000.000 ₫` cho `Lê Hoàng Nam`, người nhận mới + dòng tiền dồn dập + rút nhanh (`70đ`) | **Tạm giữ chờ thẩm định** (`held_for_review`), khóa dispute |
| **5 Mẫu chứng từ dropdown** | Bước 3 Xác nhận | `QR xác minh giả`, `Bill lệch số tiền`, `Hợp đồng không khớp người nhận`, `Tin nhắn nói vòng né từ khóa (Test AI)`, `Hóa đơn khớp thông tin` | Kết hợp AI trích xuất + cộng điểm Policy Engine + sinh Counterfactual |
| **Tải file từ máy (≤ 5MB)** | Bước 3 Xác nhận | Hỗ trợ `.png`, `.jpg`, `.pdf`, `.txt`; chặn file sai định dạng / >5MB | Ảnh → OpenRouter Vision; Text → Groq Qwen 3.8; tự fallback rule khi offline |
| **Chế độ ngoại tuyến (Fallback)** | Khi tắt `uvicorn` | Mở qua static server `:5173` lúc backend tắt | Hiện cảnh báo ngoại tuyến an toàn, **không tạo transaction**, **khóa toàn bộ dispute** |

---

## 4. Cơ sở tham chiếu & Gợi ý trả lời Q&A Ban Giám Khảo

- **Cơ sở khoa học & pháp lý cho các nhóm tín hiệu:**
  - **FATF (*Money Mule & Cyber-Enabled Fraud*):** Xác nhận 2 dấu hiệu lõi của tài khoản trung gian là *High Inflow Velocity* (nhận dồn dập từ nhiều nguồn lạ) và *Rapid Withdrawal* (rút/chuyển tiếp tức thì).
  - **UK PSR (*APP Fraud & Confirmation of Payee*, 10/2024):** Chỉ ra hiện tượng *Warning Fatigue* khi cảnh báo chung chung; khuyến nghị *Contextual & Dynamic Friction* (chỉ tạm hoãn/chặn có mục tiêu dựa trên ngữ cảnh).
  - **Quyết định 2345/QĐ-NHNN (01/07/2024):** Siết sinh trắc học cho giao dịch > 10 triệu đồng; SafePay Pulse bổ trợ khoảng trống khi nạn nhân bị thao túng tự xác thực hoặc giao dịch bị chia nhỏ dưới 10 triệu (như kịch bản `8.000.000 ₫`).
- **Câu trả lời 15 giây nếu BGK hỏi *"Các trọng số 18, 28, 24, 16 lấy từ đâu?"*:**
  > *"Các loại tín hiệu hành vi và cơ chế can thiệp phân tầng được thiết kế dựa trên khung FATF về tài khoản mule, quy định APP Fraud/Smart Friction của UK PSR và khoảng trống dưới 10 triệu sau QĐ 2345 của NHNN. Riêng bộ trọng số `18/28/24/16` trong prototype là cấu hình khởi điểm `v0.1.0` có phiên bản — tách rời hoàn toàn để đội Risk Ops hiệu chỉnh trên dữ liệu thật của MoMo khi triển khai Pilot."*
