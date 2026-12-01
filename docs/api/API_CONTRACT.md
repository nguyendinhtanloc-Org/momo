# Hợp đồng API — Bản mẫu MoMo SafePay Guard

> Hợp đồng giữa backend mô phỏng rủi ro và giao diện frontend. Đây là bản mẫu dùng dữ liệu mô phỏng; không cho phép giữ, giải phóng, hoàn tiền thật hoặc truy cập hệ thống nội bộ MoMo.

**Địa chỉ cục bộ:** `http://localhost:8000`

## 1. Giá trị dùng chung

### Hành động chính sách

```text
low_risk | review_required | cooling_off | hold_for_review
```

### Nhóm rủi ro

```text
low_risk | review_required | high_risk
```

### Trạng thái tranh chấp

```text
payment_completed | dispute_opened | evidence_requested | evidence_received | review_pending | released | refunded
```

Luồng chuyển trạng thái:

```text
payment_completed (transaction)
→ dispute_opened
→ evidence_requested
→ evidence_received
→ review_pending
→ released hoặc refunded
```

### Thời gian

Dùng định dạng ISO-8601 UTC.

## 2. Đối tượng giao dịch đầu vào

### Sự kiện `PaymentCreatedEvent`

```json
{
  "event": "payment.created",
  "transaction_id": "tx_001",
  "sender_id": "user_001",
  "recipient_id": "shop_001",
  "amount": 5000000,
  "created_at": "2026-11-27T10:00:00Z",
  "signals": {
    "new_recipient": true,
    "high_inflow_velocity": true,
    "rapid_withdrawal": false,
    "external_qr_or_link": true
  }
}
```

Các tín hiệu boolean là đầu vào của simulator. Khi tích hợp production, chúng phải đến từ các dịch vụ payment, recipient, context hoặc device-risk được cấp phép.

Mỗi tín hiệu trong `signals` là `StrictBool`: chỉ nhận `true`/`false` hợp lệ. Giá trị dạng string (`"yes"`, `"true"`) trả `422`.

## 3. Kiểm tra hoạt động

`GET /health`

```json
{
  "status": "ok",
  "mode": "prototype"
}
```

## 4. Tạo giao dịch mô phỏng

`POST /api/simulator/transactions`

Request:

```json
{
  "sender_id": "user-1",
  "recipient_id": "shop-1",
  "amount": 5000000,
  "signals": {
    "new_recipient": true,
    "high_inflow_velocity": true,
    "rapid_withdrawal": false,
    "external_qr_or_link": true
  }
}
```

Response `200`: một `PaymentCreatedEvent` có `transaction_id` và `created_at` mới.

`sender_id` và `recipient_id` không được rỗng; `amount` phải lớn hơn 0. Payload sai schema trả `422`.
## 5. Nhận webhook giao dịch

`POST /api/webhooks/payment-created`

Endpoint kiểm tra và tiếp nhận event `payment.created`. Ở bản mẫu, endpoint trả trạng thái đã tiếp nhận; việc lưu audit và gọi các module tiếp theo được mở rộng trong các ngày sau.

Response:

```json
{
  "status": "accepted",
  "transaction_id": "tx_001"
}
```

## 6. Chạy giao dịch từ đầu đến cuối

`POST /api/simulator/transactions/execute`

Request: dùng `TransactionCreate` gồm `sender_id`, `recipient_id`, `amount` và `signals`.

Response:

```json
{
  "event": {"event": "payment.created", "transaction_id": "tx_001"},
  "decision": {"transaction_id": "tx_001", "risk_score": 62, "policy_action": "review_required"}
}
```

Endpoint này mô phỏng toàn bộ luồng: tạo event → tính rủi ro → chọn policy → ghi audit. Dữ liệu audit chỉ lưu trong bộ nhớ của process ở bản mẫu và sẽ mất khi backend khởi động lại. Cùng `transaction_id` với payload giống nhau là thao tác lặp an toàn; cùng `transaction_id` nhưng payload khác sẽ trả `409 Conflict`.

### Execute transaction theo ID

`POST /api/simulator/transactions/{transaction_id}/execute?policy_action=...`

Request body: `TransactionConfirm` (`action` là `confirm` hoặc `cancel`). Query parameter `policy_action` chỉ nhận bốn giá trị `low_risk | review_required | cooling_off | hold_for_review`; giá trị khác trả `422`.

Hành vi và mã lỗi:

- Transaction không tồn tại → `400`.
- Transaction đã được execute (không còn ở `created`) → `400`.
- `policy_action` không hợp lệ → `422`.
- `action` không hợp lệ → `422`.

Mapping trạng thái khi `action = confirm`:

```text
low_risk        → payment_completed
review_required → payment_completed
cooling_off     → cooling_off
hold_for_review → held_for_review
```

Khi `action = cancel`, trạng thái cuối là `rejected`.

## 7. Audit log

- `GET /api/audit/{transaction_id}`: Trả về các event của một giao dịch (`payment.created`, `risk.evaluation.started`, `risk.decision.created`, `document.analyzed` nếu có đối chiếu chứng từ, và event policy). Không tìm thấy trả `404`.
- `GET /api/risk/audit-logs`: Trả danh sách quyết định rủi ro đã ghi nhận trong phiên chạy hiện tại.

Audit hiện lưu trong memory và không tồn tại sau khi process restart.

## 8. Tính điểm rủi ro

`POST /api/risk/score`

Request: dùng toàn bộ `PaymentCreatedEvent`.

Response `200`:

```json
{
  "transaction_id": "tx_001",
  "risk_score": 62,
  "risk_band": "review_required",
  "policy_action": "review_required",
  "reasons": [
    {
      "code": "NEW_RECIPIENT",
      "weight": 18,
      "evidence": "Người nhận chưa từng giao dịch với người gửi"
    }
  ],
  "policy_version": "v0.1.0",
  "prototype": true
}
```

Quy tắc của bản mẫu hiện tại:

- Điểm là tổng trọng số của các lý do, tối đa 100.
- `0–19` → `low_risk`.
- `20–39` → `cooling_off`.
- `40–69` → `review_required`.
- `70–100` → `hold_for_review`.

## 9. Document Analysis & Counterfactual API

Các route hỗ trợ đối chiếu chứng từ (fixture mẫu hoặc file tải lên `.pdf`, `.png`, `.jpg`, `.jpeg`, `.txt` tối đa **5 MB** — prototype rule-based extraction, chưa phải OCR production):

```text
GET  /api/documents/fixtures
POST /api/documents/analyze
GET  /api/documents/{transaction_id}
```

- `GET /api/documents/fixtures`: Trả danh sách 4 chứng từ mẫu an toàn (`qr_verify_fake`, `bill_amount_mismatch`, `contract_recipient_mismatch`, `clean_invoice`).
- `POST /api/documents/analyze` (`multipart/form-data`): Nhận `document_type` (`qr | bill | contract | message`), `transaction_id`, `expected_amount`, `expected_recipient`, `base_risk_score`, `base_reasons_json`, cùng một trong các đầu vào `fixture_id`, `file`, hoặc `context_text`.
  - Trả về `extracted_fields`, `signals`, `reasons` (tối đa 3 mã: `DOCUMENT_AMOUNT_MISMATCH` +24, `DOCUMENT_RECIPIENT_MISMATCH` +22, `URGENT_PAYMENT_LANGUAGE` +20), `document_risk_score`, `combined_risk_score`, `combined_risk_band`, `combined_policy_action`, và `counterfactuals`.
  - File sai định dạng hoặc vượt quá 5 MB trả `400`. Không lưu raw bytes hay thông tin đăng nhập/ngân hàng thật.
- `GET /api/documents/{transaction_id}`: Trả danh sách kết quả đối chiếu tài liệu gắn với giao dịch.

## 10. Tra cứu giao dịch mô phỏng

```text
GET /api/simulator/transactions
GET /api/simulator/transactions/{transaction_id}
```

## 11. Ranh giới production

Bản mẫu không:

- chuyển, giữ, giải phóng hoặc hoàn tiền thật;
- truy cập sổ cái thanh toán thật;
- kiểm tra đầy đủ Accessibility, RAT hoặc screen mirroring từ trình duyệt;
- tuyên bố Face Liveness chứng minh người dùng không bị lừa;
- tuyên bố OCR/LLM production hoặc độ chính xác fraud production.

Hợp đồng production trong tương lai cần bổ sung quyền truy cập, idempotency, lưu audit, phân quyền, version policy, rollback, quyền xử lý dispute và nguồn của từng tín hiệu trước khi cho phép tác động lên giao dịch thật.

## 12. Dispute API

Các route hiện có:

```text
GET  /api/disputes
POST /api/disputes
GET  /api/disputes/{dispute_id}
POST /api/disputes/{dispute_id}/request-evidence
POST /api/disputes/{dispute_id}/evidence
POST /api/disputes/{dispute_id}/submit-review
POST /api/disputes/{dispute_id}/resolve
```

- `POST /api/disputes`: tạo dispute cho transaction đang ở `payment_completed`; trạng thái ban đầu là `dispute_opened`.
- `POST /api/disputes/{dispute_id}/request-evidence`: `dispute_opened` → `evidence_requested`.
- `POST /api/disputes/{dispute_id}/evidence`: `evidence_requested` → `evidence_received`.
- `POST /api/disputes/{dispute_id}/submit-review`: `evidence_received` → `review_pending`.
- `POST /api/disputes/{dispute_id}/resolve`: `review_pending` → `released` hoặc `refunded`.

Transaction không tồn tại trả `404`; transaction chưa `payment_completed` và chuyển trạng thái không hợp lệ trả `400`.

Chỉ transaction có status `payment_completed` mới được mở dispute. Policy action được map như sau:

```text
low_risk        → payment_completed
review_required → payment_completed
cooling_off     → cooling_off
hold_for_review → held_for_review
cancel          → rejected
```
