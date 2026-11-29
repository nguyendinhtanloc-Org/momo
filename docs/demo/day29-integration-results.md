# Kết quả tích hợp ngày 29/11 — 3 scenario chạy thật

Chạy ngày 29/11 trên backend thật (uvicorn, port 8000), frontend gọi API thật qua adapter có timeout 10s và fallback mock.

## Cách tái hiện

```bash
# Terminal 1
uvicorn backend.main:app --reload --port 8000

# Terminal 2
python3 -m http.server 5173 --directory frontend
```

Mở `http://localhost:5173`, chọn từng scenario. Kết quả khớp với curl trực tiếp dưới đây.

## 1. Giao dịch hợp lệ

Request:

```json
{
  "sender_id": "user_001",
  "recipient_id": "friend_001",
  "amount": 200000,
  "signals": {"new_recipient": false, "high_inflow_velocity": false, "rapid_withdrawal": false, "external_qr_or_link": false}
}
```

Decision:

```json
{
  "risk_score": 0,
  "risk_band": "low_risk",
  "policy_action": "low_risk",
  "reasons": []
}
```

## 2. Tài khoản trung gian (mule)

Request:

```json
{
  "sender_id": "user_001",
  "recipient_id": "recipient_001",
  "amount": 5000000,
  "signals": {"new_recipient": true, "high_inflow_velocity": true, "rapid_withdrawal": true, "external_qr_or_link": false}
}
```

Decision:

```json
{
  "risk_score": 70,
  "risk_band": "high_risk",
  "policy_action": "hold_for_review",
  "reasons": [
    {"code": "NEW_RECIPIENT", "weight": 18},
    {"code": "HIGH_INFLOW_VELOCITY", "weight": 28},
    {"code": "RAPID_WITHDRAWAL", "weight": 24}
  ]
}
```

## 3. Tranh chấp tam giác (triangular)

Request:

```json
{
  "sender_id": "user_002",
  "recipient_id": "shop_002",
  "amount": 3000000,
  "signals": {"new_recipient": true, "high_inflow_velocity": false, "rapid_withdrawal": false, "external_qr_or_link": true}
}
```

Decision:

```json
{
  "risk_score": 34,
  "risk_band": "low_risk",
  "policy_action": "cooling_off",
  "reasons": [
    {"code": "NEW_RECIPIENT", "weight": 18},
    {"code": "EXTERNAL_QR_OR_LINK", "weight": 16}
  ]
}
```

## Kiểm tra ba tab

- **Người dùng**: thấy transaction ID, số tiền, risk score, band, action và reasons.
- **Risk Operations**: thấy event `payment.created`, decision, policy version và audit timeline.
- **CSKH**: thấy transaction ID để mở dispute mock; tranh chấp xử lý ở cấp giao dịch.

## Kiểm tra fallback

Tắt backend, bấm scenario: giao diện báo "API lỗi... đang hiển thị dữ liệu mô phỏng thay thế" và các tab vẫn render bằng `frontend/mock/scenarios.js`. Timeout 10 giây được đặt bằng `AbortController`.

## Giới hạn

- Dữ liệu mô phỏng, không phải MoMo production data.
- Không có tiền thật bị giữ, giải phóng hoặc hoàn.
- Audit lưu in-memory, mất khi backend khởi động lại.
