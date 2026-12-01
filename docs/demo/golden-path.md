# Kịch Bản Thuyết Trình & Quay Video 3 Phút — SafePay Pulse

> **Ranh giới bắt buộc:** Đây là **ví và giao dịch mô phỏng** — không kết nối ngân hàng thật, không trừ/giữ/hoàn tiền thật, không lưu file chứng từ gốc.

---

## Chuẩn bị (30 giây)
1. Chạy 1 lệnh duy nhất:
   ```bash
   source .venv/bin/activate
   uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```
2. Mở **`http://127.0.0.1:8000`** và mở sẵn thư mục `docs/demo/samples/` (chứa `bill-lua-dao-lech-tien.png` và `bill-hop-le-minh.png`).

---

## Kịch bản 3 màn có cao trào (tổng ~2 phút 50 giây)

### 0:00 – 0:25 · Mở bài & Trải nghiệm Ví sạch (Tuyên ngôn Bảo mật)
- Đứng ở góc nhìn **`Ứng dụng Ví`**: giới thiệu **Ví SafePay Demo** (`12.500.000 ₫`), nhấn mạnh người dùng kiểm tra hóa đơn/hợp đồng **trước khi chuyển tiền** mà không cần cấp quyền ngân hàng thật hay lưu trữ dữ liệu nhạy cảm.

### 0:25 – 1:15 · Màn 1: AI bóc trần lừa đảo "nói vòng né từ khóa" (Golden Path / Test AI)
- **Cách nhanh (1 chạm):** Bấm **`Chạy demo bảo vệ người dùng`** (QR xác minh tài khoản ghi 5 triệu nhưng gài lệnh chuyển 8 triệu + hối thúc 5 phút).
- **Hoặc khoe AI né từ khóa trực tiếp:** Bấm **`Chuyển tiền`** → **`Cửa hàng Xanh`** (`8.000.000 ₫`) → chọn **`Tin nhắn nói vòng né từ khóa (Test AI)`** → **`Xác nhận chuyển`**.
- Chỉ vào **Khiên cảnh báo ĐỎ** (*"Khoan chuyển tiền"*) + khung **"Trợ lý AI đọc chứng từ (AI trực tiếp)"** hoàn toàn bằng tiếng Việt đời thường, không lộ thuật ngữ kỹ thuật.
- Mở **`Risk Console`**: chỉ **Sơ đồ liên kết thực thể**, **Bảng đối chiếu 2 cột tô đỏ dòng lệch tiền & lệch tên**, badge model AI đang chạy thật và **Phân tích giả định (Counterfactual)**.

### 1:15 – 2:05 · Màn 2: Upload ảnh hóa đơn PNG thật cho AI Vision đọc trực tiếp
- Bấm **`Đặt lại demo`** → **`Chuyển tiền`** → **`Cửa hàng Xanh`** (`8.000.000 ₫`) → bấm **`Tải file (≤5MB)`** chọn **`docs/demo/samples/bill-lua-dao-lech-tien.png`** → **`Xác nhận chuyển`**.
- Khoe **OpenRouter Vision** đọc trực tiếp chữ trong ảnh PNG (không hardcode, tự nhận ra `5.000.000 VNĐ` cho `Nguyễn Văn Tùng` + lời ép 5 phút).
- *(Tùy chọn 15 giây nếu còn dư thời gian)*: thử nhanh `bill-hop-le-minh.png` với lệnh `200.000 ₫` cho `Trần Tuấn Minh` → AI xác nhận **An toàn**, không báo động giả.

### 2:05 – 2:50 · Màn 3: Lừa đảo tam giác & Stepper CSKH 5 bước
- Bấm **`Mẫu giao dịch hợp lệ`** → sang **`CSKH Workspace`**.
- Bấm nhanh qua **Stepper 5 bước** (*Mở hồ sơ → Yêu cầu chứng từ → Nhận chứng từ → Thẩm định → Hoàn tiền / Giải phóng*).
- Chốt: *"SafePay Pulse kết hợp AI đa phương thức đọc hiểu chứng từ với Policy Engine giải trình được — vừa chặn lừa đảo trước khi mất tiền, vừa bảo vệ người bán hợp lệ ở cấp từng giao dịch."*
