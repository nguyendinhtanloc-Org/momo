# B_TASK — Nhật ký công việc Người B (Frontend/Demo/Documentation)

**Dự án:** MoMo SafePay Guard  
**Nhánh tổng hợp:** `test/eval-dataset`  
**Phạm vi:** frontend 3 tab, mock scenarios, API adapter, Resolution Center, demo và tài liệu frontend  
**Cập nhật:** 01/12/2026

> Tài liệu này là nhật ký đầy đủ theo timeline. Mỗi ngày ghi: mục tiêu, việc đã làm, lý do, bằng chứng, giới hạn và việc còn lại. Frontend chỉ mô phỏng; không thực hiện thanh toán, giữ tiền hoặc hoàn tiền thật.

## 0. Nguyên tắc giao diện

- HTML/JavaScript thuần trong critical path, chạy bằng static server.
- Backend là nguồn sự thật cho transaction status, risk decision và dispute status khi API khả dụng.
- Fallback chỉ dành cho risk demo khi backend không khả dụng; không giả lập thành công dispute/release/refund.
- Hiển thị disclaimer rõ về synthetic data, in-memory state và prototype scope.

## 1. Ngày 27/11 — Frontend shell và ba tab

### Mục tiêu

Tạo một giao diện duy nhất để Người dùng, Risk Operations và CSKH cùng xem một transaction demo.

### Đã làm

- Tạo ba tab:
  - Người dùng;
  - Risk Operations;
  - CSKH/Resolution Center.
- Tạo form/scenario để mô phỏng giao dịch.
- Tạo renderer hiển thị transaction ID, amount, risk score, band, policy action và reasons.
- Tạo audit timeline giao diện.
- Thêm responsive layout cho desktop và viewport khoảng 390px.
- Thêm favicon và mock assets.

### Vì sao làm như vậy

HTML/JS thuần giảm setup và giữ frontend độc lập với framework trong critical path. Ba tab giúp trình bày cùng một pipeline mà không cần xây dashboard production.

### Bằng chứng

- `frontend/index.html`
- `frontend/favicon.svg`
- `frontend/mock/`
- `frontend/README.md`

### Giới hạn

Audit timeline ban đầu là mock; chưa phải stream audit backend thật.

## 2. Ngày 28/11 — Mock scenarios và explainable UI

### Mục tiêu

Cho phép demo các nhánh risk mà không cần backend chạy.

### Đã làm

- Tập trung scenario trong `frontend/mock/scenarios.js`.
- Bao phủ các nhóm:
  - giao dịch quen thuộc;
  - người nhận mới;
  - tài khoản trung gian;
  - QR/link ngoài luồng.
- Hiển thị reasons gồm code, weight và evidence.
- Hiển thị policy version.
- Có trạng thái empty/loading/success/error/fallback.
- Thêm disclaimer dispute không giữ/hoàn tiền thật và không khóa merchant toàn cục.
- Kiểm tra responsive, tránh horizontal overflow.

### Vì sao làm như vậy

Mock scenario giúp UI phát triển trước khi API ổn định, đồng thời làm rõ expected user experience cho từng policy action.

### Bằng chứng

- `frontend/mock/scenarios.js`
- `frontend/mock/payment-created.json`
- `frontend/mock/risk-decision.json`
- `frontend/mock/dispute.json`

### Giới hạn

Mock data phải được cập nhật nếu weights/thresholds hoặc contract backend thay đổi.

## 3. Ngày 29/11 — Nối backend thật và fallback có kiểm soát

### Mục tiêu

Thay đường lấy decision mock bằng API thật mà không viết lại UI.

### Đã làm

- Gọi simulator API thật.
- Gọi risk score API thật.
- Gọi transaction execute API thật và lưu response vào `state.transaction`.
- Dùng `AbortController` timeout 10 giây.
- Hiển thị lỗi API rõ ràng.
- Giữ fallback cho risk decision để demo có thể chạy độc lập.
- Không tự sửa score/threshold trong frontend.

### Vì sao làm như vậy

Adapter tập trung giúp thay backend/mock ở một nơi. Timeout ngăn UI treo vô hạn. Backend mới được phép quyết định risk và transaction status.

### Bằng chứng

- `frontend/index.html`
- `frontend/README.md`
- `docs/demo/day29-integration-results.md`

### Giới hạn

Fallback risk là mock presentation, không được coi là payment completed và không được mở dispute.

## 4. Ngày 30/11 — Resolution Center gọi Dispute API

### Mục tiêu

Đưa dispute flow từ mock sang backend state machine thật.

### Đã làm

- Nút mở dispute gọi `POST /api/disputes`.
- Nút request evidence gọi `POST /api/disputes/{id}/request-evidence`.
- Nộp evidence gọi `POST /api/disputes/{id}/evidence`.
- Submit review gọi `POST /api/disputes/{id}/submit-review`.
- Release/refund gọi `POST /api/disputes/{id}/resolve`.
- Hiển thị response dispute từ backend.
- Chỉ enable mở dispute khi `state.transaction.status == payment_completed`.
- Không tự đổi dispute status khi API lỗi.
- Hiển thị thông báo lỗi và giữ nguyên state cũ nếu request thất bại.

### Vì sao làm như vậy

State machine phải được enforce ở backend; frontend chỉ là client. Nếu frontend tự chuyển status khi API lỗi, UI sẽ hiển thị thành công giả và phá auditability.

### Bằng chứng

- `frontend/index.html`
- `scripts/test_frontend_dispute.py`
- Backend log E2E:
  ```text
  create → score → execute → dispute → evidence → review → resolve
  ```

### Giới hạn

Chưa có browser automation; test frontend chủ yếu source-level, Node syntax, static server và E2E thủ công.

## 5. Ngày 01/12 — Freeze/demo và bàn giao cuối

### Đã xác nhận

- Frontend static server chạy được ở port 5173.
- Backend chạy được ở port 8000.
- Low-risk scenario đi đến `payment_completed` và mở dispute được.
- `cooling_off` và `held_for_review` bị khóa mở dispute.
- Dispute resolve lần hai bị backend từ chối `400`.
- CORS OPTIONS/POST hoạt động trong browser demo.

### Việc còn lại

- [x] Hoàn thiện browser walkthrough & kiểm chứng end-to-end 100% HTTP 200 OK.
- [x] Kiểm tra fallback risk không bật nút dispute trong mọi đường lỗi.
- [x] Đồng bộ README tổng với Document API, Dispute API, Evaluation commands và khai báo theo Thể lệ.
- [x] Xác nhận mock schema và dataset 1000 dùng cùng contract `signals`.
- [x] Hoàn thiện hướng dẫn chạy & giải thích Demo (`docs/demo/README.md`, `docs/demo/golden-path.md`).
- [ ] Commit cuối cùng và đóng gói hồ sơ nộp trước hạn 03/12.

### Definition of Done

- [x] Không còn merge marker hoặc handler mock dispute cũ.
- [x] Không có `state.dispute.status = ...` để giả lập thành công API.
- [x] Inline JS và `scenarios.js` syntax pass.
- [x] Frontend gọi đúng endpoint backend (simulator, risk, documents, audit, dispute).
- [x] Low-risk, cooling-off, review-required, hold-for-review được hiển thị bằng ngôn ngữ tự nhiên, không lộ biến backend ở màn hình người dùng.
- [x] Release/refund chỉ hiển thị sau response backend thành công.
- [x] Có disclaimer prototype rõ ràng.
- [x] Browser smoke test và full regression 41/41 pass.
- [ ] Working tree sạch sau commit cuối.

## 6. Giai đoạn 4 — Fallback, browser smoke test và demo cuối

### Đã làm

- Kiểm tra `frontend/mock/scenarios.js` bằng `node --check`.
- Kiểm tra inline JavaScript trong `frontend/index.html` bằng Node syntax check.
- Sửa fallback risk: khi backend lỗi, `state.transaction` và `state.dispute` được đặt về null, không coi mock là transaction backend.
- Khi fallback đang hiển thị hoặc transaction không ở `payment_completed`, toàn bộ nút dispute bị khóa.
- Xác nhận không còn dòng tự gán `state.dispute.status` để giả lập transition khi API lỗi.
- Chạy source smoke tests, full regression, compileall và `git diff --check`.

### Bằng chứng

```text
scripts/test_frontend_dispute.py: 2 passed
inline JS + scenarios.js syntax: pass
full regression: 24 passed
compileall: pass
git diff --check: pass
```

### Checklist smoke test trong browser (đã xác nhận chạy thực tế)

- [x] `GET http://127.0.0.1:8000/health` trả `ok`, `GET /` phục vụ giao diện HTTP 200.
- [x] Golden Path (8.000.000 ₫ + QR xác minh + lệch chứng từ): status `held_for_review`, mọi nút dispute bị khóa.
- [x] Scenario low-risk: score 0, status `payment_completed`, chạy trọn Stepper 5 bước dispute (`dispute_opened → evidence_requested → evidence_received → review_pending → released / refunded`).
- [x] Tự chuyển tiền kèm chứng từ + đối chiếu 2 cột trên Risk Console: 100% HTTP 200 OK.
- [x] Fallback khi tắt backend: khóa toàn bộ nút dispute, không tạo transaction giả.
- [x] Viewport ~390px: không có horizontal overflow.

## 7. Giai đoạn 5 (01/12) — Nâng cấp giao diện Fintech SafePay Pulse & Hoàn thiện tài liệu Demo

### Đã làm

- Tách biệt **Thanh điều khiển Demo** (tông tối) ở mép trên khỏi 3 không gian sản phẩm thật:
  1. **Ứng dụng Ví (Mobile App `390px`):** Ví SafePay Demo (`12.500.000 ₫`, ẩn/hiện số dư), chuyển tiền 3 bước (Danh bạ / Quét QR mẫu → Nhập tiền → Biên lai xác nhận & đính kèm/tải chứng từ ≤ 5 MB), hoạt ảnh kiểm tra 4 bước và màn hình Khiên cảnh báo tiếng Việt tự nhiên — xóa sạch tên biến kỹ thuật Backend khỏi giao diện người dùng.
  2. **Risk Console (2 cột):** Thang điểm rủi ro, tín hiệu nghiệp vụ, **Sơ đồ liên kết thực thể SVG**, **Bảng đối chiếu 2 cột** (*Trên lệnh chuyển* vs *Trên chứng từ*), Counterfactual và Nhật ký kiểm toán tiếng Việt.
  3. **CSKH Workspace (2 cột):** Tóm tắt hồ sơ tự động + **Stepper tiến trình 5 bước** chỉ hiện đúng nút nghiệp vụ kế tiếp.
- Bổ sung nút Golden Path 1 chạm (**"Chạy demo bảo vệ người dùng"**) và nút **"Đặt lại demo"**.
- Cập nhật đồng bộ toàn bộ tài liệu: `README.md` (đủ mục khai báo Thể lệ Điều 12.4, 28.1, 28.4), `frontend/README.md`, `eval/README.md`, `docs/README.md`, `docs/api/API_CONTRACT.md`, `docs/demo/README.md`, `docs/demo/golden-path.md` và dọn sạch các file nháp/mâu thuẫn cũ.

### Bằng chứng

```text
scripts/test_frontend_dispute.py: 3 passed
inline JS + scenarios.js syntax: pass
full regression (backend + eval + frontend): 41 passed
```
