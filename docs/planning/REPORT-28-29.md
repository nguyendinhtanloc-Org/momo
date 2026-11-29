# Báo cáo hoàn thành Người B (Frontend) — Ngày 28 & 29/11

**Branch:** `test/eval-dataset` — **Tình trạng:** hoàn thành, đã commit — **Kết quả kiểm tra:** 15 test pass, frontend chạy độc lập bằng mock và gọi được API thật.

## Tóm tắt

| Ngày | Phạm vi | Commit | Trạng thái |
|---|---|---|---|
| 28/11 | Frontend 3 tab + 4 scenario chạy độc lập bằng mock data | `5a90503` | ✅ Xong |
| 29/11 | Nối frontend với backend thật (timeout + fallback + demo 3 scenario) | `881f537` | ✅ Xong |

Frontend là HTML/JavaScript thuần, không dùng thư viện ngoài, chạy bằng static server. Không chuyển React/Vite trong critical path (theo `docs/planning/TIMELINE.md`).

## Ngày 28 — Frontend độc lập bằng mock

### Đã hoàn thành

- **3 tab:** Người dùng, Risk Operations, CSKH/Resolution Center — một app duy nhất trong `frontend/index.html`.
- **4 scenario:** legitimate, newRecipient, mule, triangularDispute — tập trung tại `frontend/mock/scenarios.js` (transaction input + decision ứng với mỗi scenario).
- **Decision renderer:** hiển thị transaction ID, số tiền, risk score, risk band, policy action, reasons/evidence, policy version.
- **Trạng thái UI:** empty → loading → success / error / mock fallback.
- **Audit timeline mock:** `payment.created → risk.evaluation.started → risk.decision.created → policy.<action>`.
- **Dispute flow mock:** chuyển trạng thái theo đúng thứ tự (`payment_completed → dispute_opened → evidence_requested → evidence_received → review_pending`), có disclaimer "không giữ/hoàn tiền thật, không khóa toàn bộ người bán".
- **Responsive:** kiểm tra ở laptop và ~390px, button không tràn, không scroll ngang.

### File của ngày 28 (commit `5a90503`)

```text
frontend/index.html
frontend/favicon.svg
frontend/mock/scenarios.js
frontend/README.md
```

## Ngày 29 — Tích hợp API thật

### Đã hoàn thành

- **Adapter gọi API thật** (`frontend/index.html`): `POST /api/simulator/transactions` rồi `POST /api/risk/score`, cả hai đi qua `postWithTimeout()`.
- **Timeout 10 giây** bằng `AbortController` — trước đó `fetch` không có timeout, có thể treo khi backend đáp chậm.
- **Fallback có thông báo rõ:** khi API lỗi/timeout, giao diện hiện "API lỗi (...). Đang hiển thị dữ liệu mô phỏng thay thế" thay vì fallback im lặng.
- **Ba tab đồng bộ** sau một lần mô phỏng, dùng chung một transaction ID.
- **Chưa sửa logic scoring trong frontend** — frontend chỉ render, mọi điểm số do backend quyết định.

### Kết quả 3 scenario chạy backend thật

Chi tiết đầy đủ (request/response JSON) tại [`docs/demo/day29-integration-results.md`](../demo/day29-integration-results.md).

| Scenario | Risk score | Risk band | Policy action |
|---|---|---|---|
| Giao dịch hợp lệ | 0 | low_risk | low_risk |
| Tài khoản trung gian | 70 | high_risk | hold_for_review |
| Tranh chấp tam giác | 34 | low_risk | cooling_off |

Kết quả khớp 1:1 với `frontend/mock/scenarios.js`, xác nhận frontend và backend dùng cùng một contract.

### File của ngày 29 (commit `881f537`)

```text
frontend/index.html
docs/demo/day29-integration-results.md
```

## Bằng chứng kiểm chứng

```text
.venv/bin/pytest -q                      → 15 passed
.venv/bin/python -m compileall backend    → pass
node --check (inline JS + scenarios.js)   → pass
Static server smoke test (index/favicon/scenarios) → pass
Curl 3 scenario qua backend thật           → kết quả khớp mock
```

## Handoff cho Người A

### Endpoints frontend đang dùng

```text
POST http://localhost:8000/api/simulator/transactions   (gửi TransactionCreate)
POST http://localhost:8000/api/risk/score               (gửi PaymentCreatedEvent)
GET  http://localhost:8000/api/audit/{transaction_id}   (audit timeline trong tab Risk Operations)
```

### Contract fields frontend đang đọc

- **`PaymentCreatedEvent`:** `transaction_id`, `sender_id`, `recipient_id`, `amount`, `status`, `created_at`, `signals`.
- **`RiskDecision`:** `risk_score`, `risk_band`, `policy_action`, `reasons[]` (code/weight/evidence), `policy_version`.
- **`Dispute` (mock, chờ API thật ngày 30):** `dispute_id`, `transaction_id`, `merchant_id`, `disputed_amount`, `status`.

### Việc còn lại phía Người B

- Đổi adapter khi Người A đổi tên endpoint hoặc schema (một chỗ duy nhất: `postWithTimeout` + 2 URL trong `frontend/index.html`).
- Nối dispute tab với API thật `/api/disputes` khi ngày 30 hoàn thành.
- Chạy demo script cuối trước 01/12.

### Việc Người A cần làm tiếp (ngày 30/11)

- Nối Resolution Center với dispute API thật (state machine đã có trong `backend/dispute/`).
- Evaluation/metrics trên synthetic dataset, error analysis.
- Freeze contract và demo cuối.

## Giới hạn & rủi ro

| Hạn chế | Mức độ | Ghi chú |
|---|---|---|
| Chưa có browser automation test | Thấp | Mới kiểm tra JS syntax + curl + test backend; chưa Playwright |
| Mock có thể lệch threshold | Trung bình | Nếu Người A đổi risk weight/threshold, `frontend/mock/scenarios.js` cần cập nhật để demo vẫn khớp |
| Chưa push lên remote | Cao | CI hiện vẫn chạy code cũ (log lỗi `dispute_router` là do remote, local đã sửa) |
| Audit lưu in-memory | Thấp (prototype) | Restart backend sẽ mất dữ liệu — đã ghi rõ trong `docs/api/API_CONTRACT.md` |
