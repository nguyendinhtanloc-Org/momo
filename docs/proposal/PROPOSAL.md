# Proposal: MoMo SafePay Guard

**Cuộc thi:** MoMo Tech Contest 2026 — *Imagine the Future Workspace (Human Centered. AI Powered)*  
**Chủ đề:** Chống lừa đảo kết hợp trợ lý thanh toán an toàn  
**Định vị:** Explainable pre-transaction risk decision layer

> **Đừng chỉ cảnh báo sau khi tiền đã mất — hãy chọn đúng mức can thiệp trước khi giao dịch hoàn tất.**

---

## 1. Tóm tắt

Lừa đảo thanh toán thường thành công trước khi nạn nhân hoặc đơn vị vận hành kịp xác minh. Kẻ gian có thể dùng cuộc gọi thao túng tâm lý, QR giả, deep-link từ ứng dụng khác, tài khoản nhận tiền mới hoặc mạng lưới tài khoản trung gian. Khi tiền đã rời ví và bị chuyển tiếp, khả năng thu hồi giảm mạnh.

**MoMo SafePay Guard** là một lớp hỗ trợ ra quyết định trước giao dịch. Hệ thống không mặc định khóa mọi giao dịch đáng ngờ. Thay vào đó, hệ thống kết hợp các tín hiệu về người nhận, giao dịch, tốc độ dòng tiền và ngữ cảnh để:

1. Giải thích vì sao giao dịch có rủi ro.
2. Chọn mức can thiệp phù hợp.
3. Giảm giao dịch gian lận trước khi tiền rời ví.
4. Bảo vệ người bán hợp lệ trong tranh chấp tam giác.
5. Tạo audit trail để người dùng và đội vận hành kiểm tra lại quyết định.

**MVP của cuộc thi là prototype độc lập** dùng dữ liệu giao dịch mô phỏng và payment-authorization simulator. MVP không tuyên bố đã kết nối payment ledger, dữ liệu giao dịch hay hệ thống nội bộ của MoMo. Các điểm tích hợp production được mô tả ở phần roadmap.

---

## 2. Vấn đề cần giải quyết

### 2.1. Phát hiện sau khi mất tiền là quá muộn

Blacklist và báo cáo sau sự cố thường không bắt được:

- Tài khoản nhận tiền mới chưa có lịch sử.
- Tài khoản mule nhận nhiều khoản nhỏ rồi rút nhanh.
- QR hoặc deep-link dẫn đến người nhận chưa từng giao dịch.
- Nội dung chuyển khoản bị cố ý ghi sai để tránh lọc từ khóa.
- Lừa đảo tam giác, trong đó người nhận trực tiếp có thể là một shop hợp lệ.

### 2.2. Cảnh báo đơn giản thường tạo quá nhiều friction

Không phải mọi giao dịch lớn, người nhận mới hoặc shop nhận nhiều khoản đều là gian lận. Nếu khóa cứng tài khoản hoặc yêu cầu xác minh ở mọi giao dịch, hệ thống sẽ làm phiền người dùng và gây thiệt hại cho người bán hợp lệ.

Vì vậy, bài toán không phải là **“có cảnh báo hay không”**, mà là:

> **Với mức độ không chắc chắn hiện tại, hệ thống nên cho phép, yêu cầu xác minh, trì hoãn hay đưa giao dịch vào review?**

---

## 3. Đối tượng sử dụng

### 3.1. Người chuyển tiền

Cần biết giao dịch có gì bất thường, vì sao cần xác minh và có quyền hủy hoặc tiếp tục sau khi hiểu rủi ro.

### 3.2. Người nhận/người bán

Không bị khóa toàn bộ tài khoản chỉ vì một giao dịch bị tranh chấp. Có kênh chính thống để gửi hóa đơn, thông tin giao hàng và theo dõi trạng thái xử lý.

### 3.3. Đội ngũ Risk Operations

Cần xem được tín hiệu, lý do, policy, lịch sử quyết định và trạng thái dispute thay vì nhận một điểm số không giải thích được.

---

## 4. Giải pháp và phạm vi MVP

### 4.1. Luồng chính

```text
Tạo giao dịch mô phỏng
→ thu thập risk signals
→ explainable risk scoring
→ policy decision
→ cảnh báo / step-up / cooling-off / hold-for-review
→ audit log hoặc dispute flow
```

### 4.2. Các nhóm tín hiệu

| Nhóm | Ví dụ tín hiệu trong prototype |
|---|---|
| Recipient risk | Người nhận mới, tuổi tài khoản, số người gửi mới |
| Transaction risk | Số tiền bất thường, giao dịch đầu tiên, tần suất thất bại |
| Money velocity | Nhiều khoản nhận trong khoảng thời gian ngắn, rút tiền ngay sau khi nhận |
| Context risk | QR từ nguồn ngoài, referrer của deep-link, người dùng xác nhận đang trong cuộc gọi lạ |
| Device risk | Tín hiệu rủi ro thiết bị do simulator cung cấp; không tuyên bố phát hiện đầy đủ RAT/Accessibility trên web |
| History | Dispute ratio, chargeback ratio, các mẫu giao dịch liên quan trong dữ liệu mô phỏng |

Các tín hiệu chỉ là đầu vào. Không có một tín hiệu đơn lẻ nào tự động chứng minh giao dịch là lừa đảo.

### 4.3. Explainable risk score

MVP dùng scoring/policy engine có trọng số và lý do hiển thị được. Không tuyên bố huấn luyện Graph Neural Network trên dữ liệu production.

Ví dụ response:

```json
{
  "risk_score": 82,
  "risk_band": "high_risk",
  "reasons": [
    {
      "code": "NEW_RECIPIENT",
      "weight": 18,
      "evidence": "Người nhận chưa từng giao dịch với người gửi"
    },
    {
      "code": "HIGH_INFLOW_VELOCITY",
      "weight": 28,
      "evidence": "Người nhận có nhiều nguồn tiền mới trong 10 phút"
    }
  ],
  "policy_action": "cooling_off"
}
```

Khi có dữ liệu giao dịch được cấp phép và gắn nhãn, scoring layer có thể được bổ sung bằng mô hình thống kê, XGBoost hoặc graph model. Đó là hướng nâng cấp, không phải claim của MVP.

**Cơ sở tham chiếu cho thiết kế tín hiệu & can thiệp:**
- **FATF (*Cyber-Enabled Fraud & Money Mule typologies*):** cơ sở cho nhóm tín hiệu dòng tiền (`HIGH_INFLOW_VELOCITY`, `RAPID_WITHDRAWAL`).
- **UK PSR (*APP Fraud & Confirmation of Payee*, 10/2024):** cơ sở cho *Contextual & Dynamic Friction* (`cooling_off`, `hold_for_review`) nhằm giảm *Warning Fatigue*.
- **Quyết định 2345/QĐ-NHNN (01/07/2024):** cơ sở cho khoảng trống giao dịch bị thao túng tâm lý hoặc chia nhỏ dưới ngưỡng 10 triệu đồng, cần lớp AI đối chiếu ngữ cảnh & chứng từ bổ trợ.
- Trọng số cụ thể (`18 / 28 / 24 / 16`) và ngưỡng (`20 / 40 / 70`) là `heuristic baseline v0.1.0` tách rời cấu hình để hiệu chỉnh trên dữ liệu production.

### 4.4. Policy decision

| Trạng thái | Hành động MVP |
|---|---|
| `low_risk` | Cho phép giao dịch mô phỏng |
| `review_required` | Hiển thị lý do và yêu cầu người dùng xác nhận thêm |
| `cooling_off` | Trì hoãn trong simulator, cho phép hủy hoặc xác minh qua kênh tin cậy |
| `hold_for_review` | Đưa giao dịch vào hàng đợi review mô phỏng; không hoàn tất ngay |

Điểm số không trực tiếp chuyển tiền hoặc khóa tài khoản. Quyết định payment production cần được thực thi bởi payment authorization layer, ledger và quy trình Risk Operations được phê duyệt.

---

## 5. Bốn tầng bảo vệ

### Tầng 1 — Transaction and recipient signals

Phân tích người nhận, số tiền, lịch sử quan hệ và các mẫu giao dịch ngắn hạn.

### Tầng 2 — Context signals

Ghi nhận nguồn khởi tạo giao dịch như QR/deep-link và các tín hiệu ngữ cảnh do nền tảng được phép cung cấp. Prototype chỉ mô phỏng những tín hiệu không thể lấy từ browser.

### Tầng 3 — Explainable risk policy

Kết hợp tín hiệu thành risk score, risk band và các lý do kiểm tra được. Rule/policy phải có phiên bản để audit.

### Tầng 4 — Smart friction và human review

Chọn một trong các hành động: cho phép, yêu cầu xác minh, cooling-off hoặc hold-for-review. Không khóa cứng người nhận hợp lệ chỉ vì một giao dịch bị nghi ngờ.

---

## 6. Bảo vệ tranh chấp tam giác

### Tình huống

Nạn nhân bị lừa chuyển tiền cho Shop C. Shop C có thể là người bán hợp lệ và không biết nguồn tiền có vấn đề.

### Cách xử lý trong prototype

Prototype không khóa toàn bộ Shop C. Nó mở một dispute ở cấp giao dịch:

```text
payment_completed
→ dispute_opened
→ evidence_requested
→ evidence_received
→ review_pending
→ released hoặc refunded
```

Shop C nhận thông báo trong **Resolution Center mô phỏng**, không qua cuộc gọi hoặc SMS tự xưng MoMo. Shop C có thể gửi hóa đơn và bằng chứng giao hàng. Dashboard hiển thị:

- Mã giao dịch.
- Số tiền đang tranh chấp.
- Thời hạn phản hồi.
- Bằng chứng đã nhận.
- Trạng thái xử lý.

> `hold_for_review` trong MVP chỉ là trạng thái simulator. Việc earmark, release hoặc refund tiền thật cần payment ledger, policy pháp lý và quy trình vận hành nội bộ.

---

## 7. Các kịch bản demo

### Kịch bản A — Giao dịch hợp lệ

Người dùng chuyển tiền cho người quen. Lịch sử quan hệ ổn định, không có tín hiệu velocity bất thường. Hệ thống cho phép giao dịch với friction tối thiểu.

### Kịch bản B — Tài khoản mule

Người nhận mới nhận nhiều khoản từ các nguồn mới trong thời gian ngắn và có dấu hiệu rút tiền nhanh. Hệ thống hiển thị evidence, nâng risk band và đưa giao dịch vào `cooling_off` hoặc `hold_for_review`.

### Kịch bản C — Lừa đảo tam giác

Giao dịch đến Shop C hợp lệ nhưng phát sinh khiếu nại. Hệ thống không khóa toàn bộ shop; nó mở dispute đúng giao dịch, yêu cầu bằng chứng và hiển thị trạng thái review.

### Kịch bản D — Context manipulation

Giao dịch được bắt đầu từ QR/deep-link ngoài luồng quen thuộc và người dùng xác nhận đang chịu áp lực từ một cuộc gọi lạ. Đây là tín hiệu cộng thêm, không phải bằng chứng duy nhất để kết luận fraud.

Mọi kịch bản chạy qua cùng một risk engine và policy pipeline; không dùng kết quả cảnh báo dựng sẵn.

---

## 8. Dữ liệu mô phỏng và đánh giá

### 8.1. Synthetic data

Prototype tạo dữ liệu mô phỏng gồm:

- Người dùng và tuổi tài khoản.
- Giao dịch gửi/nhận, số tiền và timestamp.
- Số nguồn gửi mới trong các cửa sổ thời gian.
- Thời gian từ lúc nhận đến lúc rút.
- Dispute/chargeback ratio.
- QR/deep-link/context events.
- Nhãn `legitimate`, `suspicious`, `confirmed_fraud`.

Dữ liệu dùng để demo phải tách khỏi tập đánh giá cuối. Không gọi dữ liệu mô phỏng là dữ liệu giao dịch MoMo thật.

### 8.2. Nhóm kiểm thử

- Người nhận mới nhưng giao dịch hợp lệ.
- Shop hợp lệ nhận nhiều đơn.
- Tài khoản mule nhận nhiều khoản nhỏ.
- Giao dịch tam giác.
- QR/deep-link bất thường.
- Giao dịch số tiền lớn nhưng có lịch sử đáng tin.
- Giao dịch thiếu dữ kiện.

### 8.3. Metrics

| Chỉ số | Mục đích |
|---|---|
| Precision / Recall | Đánh giá phát hiện các case fraud mô phỏng |
| False Positive Rate | Đo mức làm phiền giao dịch hợp lệ |
| Review rate | Tỷ lệ giao dịch bị đưa vào step-up/review |
| Decision latency P50/P95 | Đo thời gian tạo quyết định |
| Friction rate | Đo giao dịch hợp lệ bị thêm bước |
| Reason coverage | Đo tỷ lệ quyết định có evidence giải thích |
| Dispute resolution time | Đo thời gian xử lý các case dispute mô phỏng |

Báo cáo metrics theo từng nhóm test, không chỉ báo một con số tổng.

---

## 9. Human-centered design

AI không tự quyết định thay người dùng một cách mù quáng. Khi rủi ro tăng, giao diện phải hiển thị:

- Điều gì bất thường.
- Bằng chứng nào tạo ra tín hiệu đó.
- Hành động hệ thống đang yêu cầu.
- Người dùng có thể hủy hoặc xác minh ở đâu.
- Quyết định nào đã được ghi vào audit log.

Trong roadmap, người dùng có thể chọn một người liên hệ tin cậy để hỗ trợ xác minh. Người này không tự động có quyền chuyển tiền, mở khóa tiền hoặc xem toàn bộ dữ liệu giao dịch. Quyền truy cập phải dựa trên consent và policy rõ ràng.

---

## 10. Kiến trúc kỹ thuật MVP

| Thành phần | Công nghệ | Vai trò |
|---|---|---|
| Demo Web App | HTML/JavaScript thuần (prototype hiện tại); React/Next.js + TypeScript + Tailwind (hướng production) | Mô phỏng payment flow, cảnh báo, Resolution Center |
| Backend | FastAPI + Uvicorn | Risk API, policy engine, simulator và audit events |
| Risk engine | Python scoring/policy module | Tính điểm, lý do và hành động có phiên bản |
| Synthetic data | JSON/SQLite/PostgreSQL local | Dữ liệu giao dịch mô phỏng và test fixtures |
| Evaluation | pytest + evaluation scripts | Test policy, metrics và negative cases |
| Production integration contract | REST/event schema | Mô tả điểm nối tương lai, không giả lập quyền nội bộ |

### Production cần bổ sung

- Payment authorization hook.
- Device-risk/native SDK signals trong phạm vi OS cho phép.
- Transaction graph và dữ liệu được cấp phép.
- Ledger hỗ trợ hold/release.
- In-app notification chính thống.
- Fraud Operations queue và appeal workflow.
- Audit, privacy, retention và access control.

---

## 11. Giới hạn và điều cần nói rõ

1. Prototype không truy cập dữ liệu giao dịch thật của MoMo.
2. Prototype không chặn, giữ, hoàn tiền hoặc mở khóa tiền thật.
3. Synthetic data không chứng minh hiệu quả production.
4. Tài khoản mới có thể thiếu dữ kiện; hệ thống phải có trạng thái uncertainty thay vì tự động kết luận fraud.
5. Người nhận mới, giao dịch lớn hoặc shop nhận nhiều khoản không tự động là gian lận.
6. Face liveness, nếu được tích hợp về sau, chỉ là step-up identity verification; không chứng minh người dùng hiểu giao dịch, không bị ép buộc hoặc không bị lừa.
7. Browser không thể đáng tin cậy phát hiện toàn bộ Accessibility service, RAT, screen mirroring hoặc cuộc gọi GSM ở ứng dụng khác. Các tín hiệu này cần native/OS integration.
8. Risk score chỉ hỗ trợ policy; production decision cần governance, audit và quy trình vận hành.

Việc nêu giới hạn là một phần của thiết kế an toàn, không phải điểm yếu của sản phẩm.

---

## 12. Roadmap tích hợp MoMo

### P0 — Prototype cuộc thi

- Synthetic transaction graph.
- Explainable score và policy engine.
- Payment authorization simulator.
- Ba kịch bản demo chính: legitimate, mule, triangular dispute.
- Resolution Center mô phỏng.
- Dashboard hiển thị evidence, policy và audit log.

### P1 — Pilot có dữ liệu được cấp phép

- Kết nối risk signal đã được phê duyệt.
- Đánh giá threshold trên dữ liệu ẩn danh/gắn nhãn.
- Đo false positive và friction theo nhóm người dùng.
- Shadow mode: chỉ chấm điểm, chưa can thiệp giao dịch.

### P2 — Production integration

- Payment authorization decision hook.
- Cooling-off/hold policy có kiểm soát.
- In-app notification và dispute workflow chính thức.
- Device-risk signals từ native app.
- Giám sát drift, appeal, audit và rollback policy.

---

## 13. Kế hoạch triển khai 8 ngày

| Ngày | Mục tiêu |
|---|---|
| 1 | Chốt schema transaction, risk signals, policy và synthetic dataset |
| 2 | Xây explainable scoring engine và test positive/negative |
| 3 | Dựng payment authorization simulator và các risk bands |
| 4 | Dựng Resolution Center và dispute state machine |
| 5 | Kết nối frontend, evidence panel và audit log |
| 6 | Chạy evaluation, đo metrics, kiểm tra false positive |
| 7 | Viết integration contract, giới hạn, privacy và chuẩn bị demo |
| 8 | Deploy, test từ máy sạch, quay video và đóng gói source |

Không đưa GNN production, Accessibility detection thật, face liveness production hoặc payment ledger thật vào critical path của cuộc thi.

---

## 14. Thành phần nộp

1. **Web App công khai:** payment-risk simulator, cảnh báo, policy actions và Resolution Center.
2. **Mã nguồn:** README, cách chạy, synthetic data design, test và giới hạn tích hợp.
3. **Slide tối đa 10 trang:** vấn đề, risk signals, policy, demo, metrics, privacy, limitations và roadmap.
4. **Video tối đa 3 phút:** giao dịch hợp lệ → mule risk → cooling-off → dispute tam giác → audit trail.

---

## 15. Kết luận

MoMo SafePay Guard không cố thay thế toàn bộ hệ thống chống gian lận của một ví điện tử. Nó chứng minh một điểm nhỏ nhưng có giá trị và có thể tích hợp:

> **Một quyết định trước giao dịch cần được giải thích, có mức can thiệp phù hợp và bảo vệ cả người chuyển tiền lẫn người nhận hợp lệ.**

MVP ưu tiên tính trung thực, khả năng kiểm chứng và trải nghiệm người dùng. Khi có dữ liệu, quyền truy cập và governance phù hợp, decision layer này có thể mở rộng thành lớp risk-control tại payment authorization của MoMo.
