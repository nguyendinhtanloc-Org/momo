# Timeline triển khai — MoMo SafePay Guard

**Thời gian:** 27/11/2026 → 01/12/2026  
**Đội:** 2 người, cùng dùng AI hỗ trợ lập trình  
**Mô hình làm việc:** Simulator-first, phát triển module độc lập, tích hợp theo contract  
**Frontend đến 01/12:** HTML/JavaScript thuần, không chuyển sang React/Vite trong critical path  
**Giao diện:** Một ứng dụng có ba tab: **Người dùng**, **Risk Operations**, **CSKH**

---

## 1. Mục tiêu cuối kỳ

Đến hết ngày 01/12, nhóm cần có một prototype chạy được theo luồng:

```text
Người dùng tạo giao dịch mô phỏng
→ Transaction Simulator tạo event payment.created
→ Risk Engine tính điểm và lý do
→ Policy chọn hành động
→ ba tab cùng hiển thị trạng thái
→ người dùng có thể mở dispute mô phỏng
→ Risk Operations/CSKH theo dõi audit và xử lý trạng thái
```

Prototype chỉ dùng dữ liệu mô phỏng. Không tuyên bố đã kết nối payment ledger, không giữ/hoàn tiền thật, không đọc dữ liệu nội bộ MoMo và không phát hiện đầy đủ RAT/Accessibility từ trình duyệt.

---

## 2. Cách chia việc để không phải chờ nhau

### Người A — Simulator, Risk Engine, API và đánh giá

Phụ trách một module backend độc lập:

```text
payment event
→ simulator/webhook
→ risk engine
→ policy decision
→ audit/dispute event
→ test và metrics
```

Người A kiểm tra bằng `pytest`, `curl` và dữ liệu trong `eval/data/`; không cần chờ giao diện.

### Người B — Ba tab giao diện, mock event và demo

Phụ trách frontend độc lập:

```text
mock event
→ hiển thị giao dịch
→ hiển thị decision/reason
→ hiển thị audit/dispute
```

Người B làm bằng mock JSON trước. Khi API thật ổn định, chỉ thay hàm lấy dữ liệu, không viết lại toàn bộ giao diện.

### Contract chung

Hai người chỉ cần thống nhất sớm ba object:

1. `PaymentCreatedEvent` — giao dịch vừa được tạo.
2. `RiskDecision` — điểm, nhóm rủi ro, lý do và hành động.
3. `Dispute` — tranh chấp ở cấp giao dịch.

Sau khi khóa contract, không tự ý đổi tên trường hoặc trạng thái. Nếu phải đổi, người thay đổi phải cập nhật mock, test và API contract cùng lúc.

---

## 3. Phân vùng file

### Người A được tự chủ

```text
backend/
eval/
```

### Người B được tự chủ

```text
frontend/
docs/demo/
```

### File chung

```text
docs/api/API_CONTRACT.md
docs/planning/PLAN.md
docs/planning/TIMELINE.md
README.md
```

File chung chỉ cập nhật vào cuối ngày sau khi hai người đã thống nhất output. AI của mỗi người không được tự ý sửa vùng của người còn lại.

---

## 4. Contract tối thiểu cần khóa ngày 27/11

### 4.1. Sự kiện giao dịch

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

### 4.2. Quyết định rủi ro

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

### 4.3. Tranh chấp

```json
{
  "dispute_id": "dp_001",
  "transaction_id": "tx_001",
  "merchant_id": "shop_001",
  "disputed_amount": 5000000,
  "status": "evidence_requested"
}
```

### 4.4. Trạng thái chính sách

```text
low_risk | review_required | cooling_off | hold_for_review
```

### 4.5. Trạng thái tranh chấp

```text
payment_completed
→ dispute_opened
→ evidence_requested
→ evidence_received
→ review_pending
→ released hoặc refunded
```

---

# 5. Timeline chi tiết

## 27/11 — Dựng simulator và ba tab độc lập

### Mục tiêu chung

Tạo “sân chơi” chung cho các module nhưng chưa cần tích hợp sâu. Cuối ngày phải có event mẫu, backend skeleton chạy được và frontend ba tab hiển thị được mock data.

### Người A — Simulator và backend skeleton

#### Việc cần làm

1. Tạo schema `PaymentCreatedEvent`.
2. Tạo schema giao dịch mô phỏng:
   - `transaction_id`;
   - `sender_id`;
   - `recipient_id`;
   - `amount`;
   - `created_at`;
   - `signals`.
3. Tạo endpoint `GET /health`.
4. Tạo endpoint `POST /api/simulator/transactions`:
   - nhận dữ liệu giao dịch;
   - sinh `transaction_id`;
   - tạo event `payment.created`;
   - trả event lại cho frontend.
5. Tạo endpoint `POST /api/webhooks/payment-created`:
   - nhận đúng object event;
   - kiểm tra `event == payment.created`;
   - trả HTTP 422 nếu thiếu trường hoặc sai kiểu.
6. Đưa 5 fixture vào `eval/data/transactions.json`:
   - giao dịch quen thuộc;
   - người nhận mới nhưng hợp lệ;
   - tài khoản trung gian;
   - giao dịch Shop C/tranh chấp tam giác;
   - thiếu dữ kiện.
7. Viết test cho schema và hai endpoint.

#### Ý nghĩa

- Simulator thay thế payment platform thật trong prototype.
- Hai người có dữ liệu chung mà không cần chờ database hoặc hệ thống MoMo.
- Webhook tạo một điểm tích hợp rõ ràng cho Risk Engine về sau.

#### Test cần chạy

```bash
pytest backend/tests/test_simulator.py -q
```

Kiểm tra tối thiểu:

- Input hợp lệ tạo được `payment.created`.
- `amount <= 0` bị từ chối.
- Thiếu `sender_id`, `recipient_id` hoặc `transaction_id` bị từ chối.
- Event sai tên bị từ chối.
- Mỗi event có `transaction_id` duy nhất.

#### Output cuối ngày

```text
backend/simulator/schemas.py
backend/simulator/service.py
backend/main.py có /health và simulator/webhook endpoint
backend/tests/test_simulator.py
eval/data/transactions.json
3 event JSON mẫu để Người B dùng
```

### Người B — Ba tab frontend bằng mock data

#### Việc cần làm

Tạo một ứng dụng HTML/JavaScript thuần có ba tab:

1. **Người dùng**
   - form người gửi, người nhận, số tiền;
   - các checkbox tín hiệu rủi ro;
   - nút “Mô phỏng chuyển tiền”.
2. **Risk Operations**
   - danh sách event;
   - transaction ID;
   - trạng thái xử lý;
   - khu vực dành cho risk score và reasons.
3. **CSKH/Resolution Center**
   - transaction ID;
   - số tiền tranh chấp;
   - trạng thái dispute;
   - danh sách bằng chứng mô phỏng.

Ban đầu dùng ba file mock:

```text
frontend/mock/payment-created.json
frontend/mock/risk-decision.json
frontend/mock/dispute.json
```

#### Ý nghĩa

- Người B không phải chờ backend.
- Nhóm nhìn thấy sớm toàn bộ sản phẩm cần có gì.
- Ba vai đều phục vụ cùng một event, không tạo ba ứng dụng riêng.

#### Test cần chạy

- Mở được `frontend/index.html` qua máy chủ tĩnh.
- Chuyển được giữa ba tab.
- Nạp mock event không lỗi.
- Hiển thị được score, reasons và dispute status.
- Có trạng thái “chưa có dữ liệu” và “lỗi dữ liệu”.

#### Output cuối ngày

```text
frontend/index.html
frontend/app.js
frontend/styles.css
frontend/mock/payment-created.json
frontend/mock/risk-decision.json
frontend/mock/dispute.json
```

### Việc hai người làm chung cuối ngày

- So sánh object backend với mock frontend.
- Chốt tên trường và trạng thái.
- Ghi contract vào `docs/api/API_CONTRACT.md`.
- Không thêm dashboard nâng cao, đăng nhập, phân quyền hoặc database production.

### Không làm ngày 27/11

- Không làm GNN.
- Không làm device detection thật.
- Không làm Face Liveness.
- Không làm giữ tiền thật.
- Không làm upload file thật.
- Không làm authentication.
- Không chuyển sang React/Vite.

---

## 28/11 — Phát triển độc lập Risk Engine và giao diện

### Mục tiêu chung

Hai người làm song song trên mock/fixture đã khóa. Cuối ngày mỗi module tự chạy được mà chưa cần ghép trực tiếp.

### Người A — Risk Engine và policy

#### Việc cần làm

1. Tạo hàm `score_transaction(event)`.
2. Tạo các reason có trọng số:
   - `NEW_RECIPIENT`;
   - `HIGH_INFLOW_VELOCITY`;
   - `RAPID_WITHDRAWAL`;
   - `EXTERNAL_QR_OR_LINK`.
3. Tạo `choose_action(score)`.
4. Thống nhất threshold:
   - `0–19`: `low_risk`;
   - `20–39`: `cooling_off`;
   - `40–69`: `review_required`;
   - `70–100`: `hold_for_review`.
5. Trả `RiskDecision` đầy đủ:
   - transaction ID;
   - score;
   - risk band;
   - policy action;
   - reasons/evidence;
   - policy version;
   - prototype marker.

#### Test

- Giao dịch quen thuộc → `low_risk`.
- Chỉ có người nhận mới → không được tự động thành `hold_for_review`.
- Người nhận mới + vận tốc dòng tiền cao + rút nhanh → `hold_for_review`.
- QR ngoài hệ thống tạo thêm reason nhưng không tự nó kết luận fraud.
- Cùng input cho cùng output.
- Mọi reason đều có evidence.

#### Output

```text
backend/risk/engine.py
backend/risk/policy.py
backend/tests/test_risk.py
RiskDecision JSON mẫu cho frontend
```

### Người B — Hoàn thiện ba tab bằng mock

#### Việc cần làm

1. Trang Người dùng:
   - form đầy đủ;
   - 4 nút scenario;
   - hiển thị đang xử lý;
   - hiển thị kết quả.
2. Trang Risk Operations:
   - bảng event;
   - decision card;
   - reason/evidence list;
   - policy version;
   - audit timeline giả lập.
3. Trang CSKH:
   - mở dispute;
   - yêu cầu bằng chứng;
   - nhận bằng chứng mô phỏng;
   - đổi trạng thái trên giao diện.
4. Tạo adapter duy nhất:

```javascript
getRiskDecision(transaction)
```

Ngày này adapter dùng mock. Không để code gọi API rải rác ở nhiều component.

#### Test

- Chạy được 4 scenario không cần backend.
- Scenario hợp lệ không hiển thị cảnh báo đỏ.
- Scenario mule hiển thị action `hold_for_review`.
- Scenario tranh chấp hiển thị đúng các bước dispute.
- Tắt backend vẫn xem được mock demo.

#### Output

```text
Ba tab hoàn chỉnh bằng mock data
4 scenario buttons
Evidence panel
Audit timeline
Resolution Center mock flow
```

### Việc chung cuối ngày

- Không đổi contract.
- Đối chiếu 3 event JSON và tên trạng thái.
- Ghi mọi thay đổi cần tích hợp vào một file `INTEGRATION_NOTES.md` trong `docs/demo/`.

---

## 29/11 — Tích hợp simulator → risk decision → audit

### Mục tiêu chung

Lần đầu chạy luồng thật từ giao diện đến API, nhưng vẫn giữ mock fallback để hai module không bị phụ thuộc tuyệt đối.

### Người A — Nối simulator với Risk Engine

#### Việc cần làm

1. Khi nhận `payment.created`, gọi Risk Engine.
2. Tạo endpoint `POST /api/risk/score` theo event contract.
3. Tạo endpoint `POST /api/simulator/transactions/execute`:
   - tạo event;
   - chấm điểm;
   - trả `RiskDecision`.
4. Tạo audit event:
   - event name;
   - transaction ID;
   - decision;
   - reasons;
   - policy version;
   - timestamp.
5. Tạo `GET /api/audit/{transaction_id}`.
6. Thêm CORS cho giao diện cục bộ `http://localhost:5173`.

#### Test

- Một request tạo đúng một transaction ID.
- Một request tạo decision và audit event tương ứng.
- Audit giữ nguyên reasons và policy version.
- Request lặp lại không làm mất audit cũ.
- CORS cho phép frontend cục bộ.
- Input lỗi trả lỗi rõ ràng, không trả stack trace.

#### Output

```text
payment.created → RiskDecision → audit event chạy được
GET /api/audit/{transaction_id}
API smoke tests
CORS local
```

### Người B — Thay mock bằng API thật qua adapter

#### Việc cần làm

1. Sửa `getRiskDecision(transaction)` để gọi API thật.
2. Giữ mock fallback khi backend không chạy.
3. Hiển thị loading, timeout và lỗi mạng.
4. Đồng bộ cả ba tab sau một lần mô phỏng:
   - Người dùng thấy action;
   - Risk Operations thấy decision/audit;
   - CSKH thấy transaction ID để mở dispute.
5. Không sửa logic scoring ở frontend.

#### Test

- Bấm nút Người dùng tạo event thật.
- Kết quả thật hiển thị đúng với `curl`.
- Tắt backend thì mock fallback hoạt động.
- Backend trả lỗi thì giao diện báo lỗi dễ hiểu.
- Refresh không làm mất dữ liệu mock demo cần thiết.

#### Output

```text
Frontend gọi backend thật
Ba tab dùng chung transaction ID
Mock fallback
Thông báo loading/error
```

### Điểm tích hợp cuối ngày

Chạy theo thứ tự:

```bash
# Terminal 1
uvicorn backend.main:app --reload --port 8000

# Terminal 2
python3 -m http.server 5173 --directory frontend
```

Sau đó chạy 3 scenario và lưu kết quả vào `docs/demo/`.

---

## 30/11 — Dispute, evaluation và hoàn thiện demo

### Mục tiêu chung

Hoàn thành phần tạo khác biệt của proposal: xử lý tranh chấp ở cấp giao dịch, không khóa toàn bộ Shop C; đồng thời có số liệu mô phỏng và giao diện đủ ổn để quay demo.

### Người A — Dispute API và đánh giá

#### Việc cần làm

1. Tạo dispute state machine:

```text
payment_completed
→ dispute_opened
→ evidence_requested
→ evidence_received
→ review_pending
→ released/refunded
```

2. Tạo các endpoint tối thiểu:
   - `POST /api/disputes`;
   - `POST /api/disputes/{id}/request-evidence`;
   - `POST /api/disputes/{id}/evidence`;
   - `GET /api/disputes/{id}`.
3. Tạo test không cho nhảy trạng thái sai.
4. Chạy evaluation trên toàn bộ fixture:
   - precision;
   - recall;
   - tỷ lệ báo nhầm;
   - tỷ lệ xem xét;
   - độ phủ lý do;
   - độ trễ.
5. Ghi error analysis cho false positive và false negative.

#### Output

```text
Dispute API
Dispute transition tests
eval/run_evaluation.py
metrics.json
error-analysis.md
```

### Người B — Resolution Center và demo polish

#### Việc cần làm

1. Nối CSKH vào dispute API.
2. Hiển thị:
   - transaction ID;
   - dispute ID;
   - disputed amount;
   - merchant ID;
   - deadline;
   - evidence;
   - trạng thái hiện tại.
3. Thêm nút chuyển trạng thái đúng quyền của prototype.
4. Làm responsive cho ba tab.
5. Thêm thông báo rõ:
   - “Đây là dữ liệu mô phỏng”;
   - “Không có tiền thật bị giữ”;
   - “Không khóa toàn bộ tài khoản người bán”.
6. Viết kịch bản demo 2–3 phút.

#### Output

```text
Resolution Center chạy với API thật
Ba tab đồng bộ
Demo script
Giao diện responsive cơ bản
```

### Test chung

- Kịch bản hợp lệ chạy không bị chặn sai.
- Kịch bản mule tạo `hold_for_review`.
- Kịch bản Shop C mở dispute ở cấp transaction.
- Không có UI nào nói tiền thật đã bị giữ.
- API, frontend và dữ liệu mô phỏng dùng cùng transaction ID.

---

## 01/12 — Freeze, kiểm tra sạch và đóng gói

### Mục tiêu chung

Không thêm tính năng mới. Chỉ sửa lỗi làm hỏng demo, tài liệu hoặc contract.

### Người A — Freeze backend

#### Việc cần làm

1. Khóa version contract và policy, ví dụ `v0.1.0`.
2. Chạy:

```bash
pytest -q
python -m compileall -q backend scripts
```

3. Kiểm tra toàn bộ endpoint bằng dữ liệu mô phỏng.
4. Kiểm tra validation, duplicate request, audit completeness và dispute transitions.
5. Xuất test report và danh sách giới hạn.

#### Output

```text
Backend release candidate
Test report
API contract v0.1.0
Danh sách known limitations
```

### Người B — Freeze giao diện và tài liệu

#### Việc cần làm

1. Chạy frontend từ máy sạch.
2. Kiểm tra cả macOS và Windows nếu có máy tương ứng.
3. Chạy lại 3 demo bắt buộc:
   - giao dịch hợp lệ;
   - tài khoản trung gian;
   - tranh chấp Shop C.
4. Kiểm tra README, hướng dẫn chạy, demo guide và slide outline.
5. Kiểm tra không có API key thật, `.env`, cache hoặc file build trong gói nộp.
6. Quay video hoặc ghi lại thao tác demo.

#### Output

```text
Frontend release candidate
Demo guide
Slide outline
Gói source sạch
```

### Test tích hợp cuối

```bash
pytest -q
python -m compileall -q backend scripts
```

Kiểm tra thủ công:

1. Mở tab Người dùng.
2. Chạy giao dịch hợp lệ.
3. Chạy kịch bản mule.
4. Mở Risk Operations để xem decision/audit.
5. Mở CSKH để tạo và xử lý dispute Shop C.
6. Xác nhận các trạng thái và lý do khớp API contract.

---

# 6. Thứ tự ưu tiên nếu bị trễ

## P0 — Bắt buộc giữ

1. `payment.created` event.
2. Risk Engine có lý do.
3. Policy action.
4. Tab Người dùng.
5. Tab Risk Operations.
6. Ba scenario chạy được.
7. Test backend.
8. README chạy được.

## P1 — Làm sau P0

1. Audit API.
2. Tab CSKH.
3. Dispute state machine.
4. Evaluation metrics.
5. Responsive polish.

## P2 — Bỏ khỏi critical path nếu thiếu thời gian

1. Upload bằng chứng thật.
2. Đăng nhập và phân quyền đầy đủ.
3. Database production.
4. GNN.
5. Device-risk thật.
6. Face Liveness.
7. Payment hold thật.
8. Dashboard quản trị nâng cao.
9. React/Vite migration.

**Quy tắc:** Không làm P1 khi P0 chưa chạy trọn luồng. Không làm P2 trước ngày freeze.

---

# 7. Definition of Done ngày 01/12

- Có một frontend HTML/JavaScript với ba tab.
- Có Transaction Simulator tạo `payment.created`.
- Có Risk Engine trả score, band, reasons, evidence và action.
- Có audit timeline tối thiểu.
- Có Resolution Center/dispute flow tối thiểu.
- Có fixture hợp lệ, người nhận mới, tài khoản trung gian, Shop C và thiếu dữ kiện.
- Người A và Người B có thể test module riêng bằng mock/fixture.
- Luồng tích hợp thật chạy được trên máy cục bộ.
- Tất cả test CI pass.
- README có hướng dẫn macOS và Windows.
- Tài liệu rõ đây là prototype dùng dữ liệu mô phỏng, không phải hệ thống payment production.
