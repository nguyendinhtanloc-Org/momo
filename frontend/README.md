# Bản mẫu giao diện

Giao diện HTML/JavaScript thuần cho công việc Người B ngày 28/11. Giao diện có ba tab: Người dùng, Risk Operations và CSKH/Resolution Center.

## Chạy độc lập bằng mock data

Không cần backend:

```bash
python3 -m http.server 5173 --directory frontend  # macOS/Linux
python -m http.server 5173 --directory frontend   # Windows
```

Mở `http://localhost:5173`, sau đó chọn một trong bốn kịch bản. Frontend sẽ tự fallback về mock nếu backend chưa chạy.

## Chạy với backend

Terminal 1:

```bash
uvicorn backend.main:app --reload --port 8000
```

Terminal 2:

```bash
python3 -m http.server 5173 --directory frontend  # macOS/Linux
python -m http.server 5173 --directory frontend   # Windows
```

Khi backend chạy, frontend gọi simulator, risk API và transaction execute API thật. Chỉ giao dịch có status `payment_completed` mới được mở dispute; `cooling_off` và `held_for_review` sẽ bị khóa nút mở dispute. Nếu risk API lỗi, giao diện quay về mock để demo không bị gián đoạn; dispute không dùng mock khi API lỗi.

## Các scenario

- Giao dịch hợp lệ.
- Người nhận mới.
- Tài khoản trung gian.
- Tranh chấp tam giác.

Giao diện hiện không dùng thư viện ngoài; không chuyển React/Vite trong critical path.
