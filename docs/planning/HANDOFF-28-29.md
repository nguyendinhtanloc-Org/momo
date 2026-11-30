# Bàn giao cho Người A (Backend) — Phần ngày 29/11 đã được làm thay

**Branch:** `test/eval-dataset`
**Người nhận:** Người A (scope backend: Simulator, Risk Engine, API, đánh giá)
**Lý do tồn tại doc này:** Ngày 29, phần backend (scope của Người A) đã được Người B nhờ AI làm thay. Doc này bàn giao lại toàn bộ khối backend đó để Người A **rà soát và xác nhận**, không phải làm lại. Việc frontend (scope Người B) xem tại `docs/planning/REPORT-28-29.md`.

## 1. Khối backend đã hoàn thành thay cho Người A

### Pipeline chính (sự kiện → rủi ro → quyết định → audit)

- `backend/main.py` — FastAPI app: CORS (localhost/127.0.0.1: 5173, 3000, cấu hình qua `ALLOWED_ORIGINS`), `execute_event()` chạy pipeline và ghi audit, toàn bộ route.
- `backend/risk/engine.py` — chấm điểm cộng dồn theo tín hiệu: `NEW_RECIPIENT +18`, `HIGH_INFLOW_VELOCITY +28`, `RAPID_WITHDRAWAL +24`, `EXTERNAL_QR_OR_LINK +16`, chặn trần 100.
- `backend/risk/policy.py` — `POLICY_VERSION = "v0.1.0"`, `choose_band()` (≥70 `high_risk`, ≥40 `review_required`, còn lại `low_risk`), `choose_action()` (≥70 `hold_for_review`, ≥40 `review_required`, ≥20 `cooling_off`, còn lại `low_risk`).
- `backend/risk/service.py` — `evaluate_event()` trả decision đầy đủ: score, band, action, `reasons[]` (code/weight/evidence), policy version.
- `backend/audit/service.py` — audit in-memory + **idempotency bằng SHA-256 fingerprint**: cùng payload lặp lại → trả decision cũ (không ghi trùng); cùng `transaction_id` nhưng payload khác → **409 Conflict**.
- `backend/simulator/` — schemas (`PaymentCreatedEvent`, `Transaction`, `TransactionCreate`, `RiskSignals`, ...) và service (create/get/list/execute, map policy_action → trạng thái giao dịch).
- `backend/dispute/` — module tranh chấp được **khôi phục từ commit `260cabd`** (trên branch active thiếu import `dispute_router` và cả thư mục, gây `NameError`): state machine `dispute_opened → evidence_requested → evidence_received → review_pending → released/refunded`, API `/api/disputes/*`.

### Endpoints hiện có

```text
GET  /health
POST /api/simulator/transactions                  (tạo PaymentCreatedEvent)
POST /api/simulator/transactions/execute          (tạo + chấm ngay)
GET  /api/simulator/transactions                  (list)
GET  /api/simulator/transactions/{id}
POST /api/simulator/transactions/{id}/execute
POST /api/webhooks/payment-created
POST /api/risk/score                              (chạy pipeline, idempotent)
GET  /api/risk/audit-logs
GET  /api/audit/{transaction_id}
/api/disputes/*                                   (định nghĩa trong backend/dispute/router.py)
```

### Bug đã sửa trong quá trình

- Thiếu import `dispute_router` + module `backend/dispute/` (CI fail `NameError`) — đã khôi phục, commit `5d429b3` trở đi.
- Replay payload khác trả decision cũ — đã chặn bằng fingerprint, 409 khi lệch.
- Logic threshold band/action viết trùng — đã rút thành `choose_band()` / `choose_action()`.
- `submit_evidence` cho phép nộp lại từ `evidence_received` — đã khóa chặt chỉ từ `evidence_requested`.

## 2. Bằng chứng kiểm chứng

- `pytest -q` → **15 passed** (gồm `backend/tests/test_integration.py`: execute→decision+audit, replay idempotent, 409 lệch payload, 404 audit, CORS).
- `python -m compileall backend` → pass.
- Chạy 3 scenario qua backend thật (uvicorn :8000): score 0/70/34 → `low_risk`/`hold_for_review`/`cooling_off`, khớp mock frontend — kết quả đầy đủ tại `docs/demo/day29-integration-results.md`.
- Contract docs cập nhật tại `docs/api/API_CONTRACT.md` (đủ /execute, /audit, hành vi 409).

## 3. Người A cần làm (chưa ai làm)

1. **Xác nhận block này đúng intent của A** — đặc biệt trọng số tín hiệu, ngưỡng band/action, và state machine dispute (A có quyền đổi, nhưng đổi trọng số/threshold là phải cập nhật `frontend/mock/scenarios.js` để demo không lệch).
2. **Nối tab CSKH với dispute API thật** — hiện tab CSKH chạy mock; state machine backend đã sẵn sàng.
3. **Ngày 30:** evaluation/metrics trên synthetic dataset (`eval/data/transactions.json`), error analysis, freeze contract, demo cuối trước 01/12.
4. **Push/merge `test/eval-dataset`** — mọi sửa chữa nói trên mới chỉ nằm ở local; GitHub CI vẫn chạy code cũ và báo lỗi `dispute_router`.

## 4. Giới hạn cố tình (prototype, không phải bug)

- Audit và dispute lưu **in-memory** — restart backend là mất (đã ghi trong `API_CONTRACT.md`).
- Không giữ/giải phóng/hoàn tiền thật; tranh chấp xử lý ở cấp giao dịch, không khóa người bán.
- Chưa có browser automation (Playwright); frontend verify bằng `node --check` + curl + test backend.

## 5. Đọc theo thứ tự

1. `docs/api/API_CONTRACT.md` — source of truth.
2. `backend/main.py` → `backend/risk/` → `backend/audit/` — pipeline.
3. `docs/demo/day29-integration-results.md` — kết quả chạy thật.
4. `docs/planning/REPORT-28-29.md` — phần frontend (scope B), nếu cần.
