# Frontend — SafePay Pulse

Giao diện Web đơn trang viết bằng HTML/CSS/JavaScript thuần (không cần bước build), thiết kế theo ngôn ngữ Fintech sạch với **Thanh điều khiển Demo** tách biệt và **3 góc nhìn chuyên biệt**:

1. **Ứng dụng Ví (Khách hàng):** Khung điện thoại di động mô phỏng (`390px`) gồm số dư mô phỏng `12.500.000 ₫`, chọn người nhận / quét QR mẫu, nhập số tiền, biên lai xác nhận kèm đính kèm/tải chứng từ (`.pdf/.png/.jpg/.txt ≤ 5MB`), hoạt ảnh kiểm tra 4 bước và màn hình cảnh báo tiếng Việt tự nhiên (không lộ tên biến kỹ thuật Backend).
2. **Risk Console (Vận hành rủi ro):** Bố cục 2 cột gồm thang đo điểm rủi ro, danh sách tín hiệu nghiệp vụ, phân tích giả định (**Counterfactual**), **Sơ đồ liên kết thực thể SVG**, **Bảng đối chiếu 2 cột** (*Trên lệnh chuyển* vs *Trên chứng từ*) và Nhật ký kiểm toán tiếng Việt.
3. **CSKH Workspace (Xử lý khiếu nại):** Tóm tắt hồ sơ khách hàng tự động + **Stepper tiến trình 5 bước** chỉ hiển thị đúng nút nghiệp vụ kế tiếp. Toàn bộ nút dispute bị khóa khi giao dịch chưa `payment_completed` hoặc khi đang ở chế độ offline fallback.

## Cách chạy

### Cách 1 (Khuyên dùng — 1 lệnh duy nhất, không cần cấu hình CORS)
Backend FastAPI đã tích hợp sẵn thư mục `frontend/` tại đường dẫn gốc `/`:
```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
Mở `http://127.0.0.1:8000`.

### Cách 2 (Chạy độc lập bằng static server — tự fallback khi tắt Backend)
```bash
python3 -m http.server 5173 --directory frontend --bind 127.0.0.1
```
Mở `http://127.0.0.1:5173`. Nếu Backend đang chạy ở cổng `8000`, giao diện tự gọi API thật; nếu Backend tắt, giao diện chuyển sang chế độ trình diễn ngoại tuyến an toàn và khóa toàn bộ thao tác dispute.

## Kiểm tra cú pháp & invariant
```bash
node --check frontend/mock/scenarios.js
pytest -q scripts/test_frontend_dispute.py
```
