# Bản mẫu giao diện

Đây là giao diện trình duyệt tối giản của ngày 27/11 cho API tính rủi ro SafePay Guard.

Chạy backend trước:

```bash
uvicorn backend.main:app --reload --port 8000
```

Sau đó mở terminal khác tại thư mục gốc:

```bash
python3 -m http.server 5173 --directory frontend  # macOS/Linux
python -m http.server 5173 --directory frontend   # Windows
```

Mở `http://localhost:5173`. Nút demo gọi API cục bộ `/api/risk/score` và hiển thị quyết định có giải thích. Giao diện hiện không dùng thư viện ngoài; giao diện React/Vite đầy đủ chỉ làm sau khi hợp đồng API và luồng backend ổn định.
