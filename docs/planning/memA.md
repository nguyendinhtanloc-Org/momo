# 28/11/2026
NHỮNG GÌ VỪA ĐƯỢC BỔ SUNG & HOÀN THIỆN:

Vòng đời trạng thái Giao dịch (TransactionStatus):

created: Giao dịch vừa khởi tạo trên app, đang chờ AI tính rủi ro.
payment_completed: Rủi ro thấp (low_risk), người dùng xác nhận 
→
→ Chuyển tiền thành công!
cooling_off: Rủi ro trung bình 
→
→ Kích hoạt chế độ hoãn 15 phút.
held_for_review: Rủi ro cao 
→
→ Tạm giữ tiền rà soát an toàn.
rejected: Người dùng hủy bỏ hoặc bị hệ thống từ chối.

Các Endpoint Quản lý Giao dịch mới trong backend/main.py:

GET /api/simulator/transactions: Xem danh sách tất cả các giao dịch.
GET /api/simulator/transactions/{id}: Tra cứu chi tiết 1 giao dịch.
POST /api/simulator/transactions/{id}/execute: Người dùng bấm xác nhận chuyển tiền.
GET /api/risk/audit-logs: Cung cấp toàn bộ nhật ký quyết định rủi ro cho Tab Risk Operations của Member B.

Khóa chặt chẽ với Dispute (Không cho phép khiếu nại bừa):

Trong backend/dispute/service.py: Hệ thống kiểm tra giao dịch có thật và phải ở trạng thái payment_completed (đã chuyển tiền thành công) thì mới cho phép mở tra soát/khiếu nại!

Bộ Test Suite Mới:

Viết thêm test case test_transaction_full_lifecycle_execution_and_audit.
9/9 tests đều PASSED 100%!


API DISPUTE ĐÁP ỨNG CHO VIỆC GÌ?
Hệ thống đáp ứng trọn vẹn 4 nhiệm vụ:

1. Mở hồ sơ tra soát có căn cứ (Không bị lạm dụng)
API: POST /api/disputes
Giải quyết việc gì: Khi có khiếu nại (bị lừa, chuyển nhầm), hệ thống mở hồ sơ gắn chặt với một mã giao dịch (transaction_id) thật. Nó chỉ tạm giữ đúng số tiền đang tranh chấp, tuyệt đối không khóa cả tài khoản của người nhận.
2. Kênh chính thống cho người nhận nộp bằng chứng tự minh oan
API: POST /api/disputes/{id}/evidence
Giải quyết việc gì: Cung cấp cổng an toàn ngay trên app để người nhận (ví dụ Shop C bị lừa tam giác) nộp ảnh hóa đơn mua hàng, mã vận đơn chuyển phát hoặc biên lai gốc. Người nhận không phải lo bị lừa qua điện thoại.
3. Cung cấp dữ liệu cho Màn hình CSKH / Chuyên viên MoMo
API: GET /api/disputes và GET /api/disputes/{id}
Giải quyết việc gì: Cung cấp toàn bộ dữ liệu thời gian thực cho Tab CSKH trên Frontend của Member B. Chuyên viên MoMo mở màn hình ra là thấy ngay danh sách các vụ đang chờ xử lý, số tiền tranh chấp và bằng chứng đã nộp.
4. Ra phán quyết cuối cùng (Giải phóng tiền hay Hoàn trả)
API: POST /api/disputes/{id}/resolve
Giải quyết việc gì:
Nếu hóa đơn hợp lệ 
→
→ Chuyên viên bấm duyệt: Tiền chuyển sang trạng thái released (trả lại cho Shop C buôn bán bình thường).
Nếu là tài khoản rác không có bằng chứng 
→
→ Chuyển sang refunded (hoàn trả cho nạn nhân).


# 29/11/2026
HOÀN THÀNH TOÀN DIỆN MODULE KHOA HỌC DỮ LIỆU & ĐÁNH GIÁ (EVALUATION SUITE):

1. Mở rộng Tập dữ liệu Kiểm thử Quy mô lớn 1.000 Mẫu (eval/data/transactions_1000.json):
- Tạo bộ sinh dữ liệu tự động Monte Carlo (eval/generate_dataset.py) với 1.000 giao dịch mô phỏng:
  + 550 ca giao dịch hợp lệ quen thuộc (legitimate_familiar -> low_risk)
  + 150 ca người nhận mới hợp lệ (legitimate_new_recipient -> cooling_off)
  + 150 ca tài khoản rác lừa đảo rút tiền thần tốc (suspected_mule -> hold_for_review)
  + 100 ca bẫy QR, phishing link ngoài luồng (external_qr_phishing -> review_required / hold)
  + 50 ca ranh giới / stress test (edge_cases)

2. Bảng Số liệu Đánh giá Thực nghiệm trên 1.000 Mẫu (Statistical Significance):

=================================================================
Dataset:                     transactions_1000.json
Total Test Cases:            1000
True Positives (TP):         265
True Negatives (TN):         700
False Positives (FP):        35
False Negatives (FN):        0
-----------------------------------------------------------------
Accuracy:                    96.50%
Precision:                   88.33%
Recall:                      100.00%
F1-Score:                    0.9381
False Positive Rate (FPR):   4.76%
Review Rate:                 30.00%
Reason Coverage:             100.00%
-----------------------------------------------------------------
Algorithm Latency (P50):     2.00 us
Algorithm Latency (P95):     5.20 us
Algorithm Latency (Mean):    2.55 us
=================================================================

3. Ma trận Nhầm lẫn trên 1.000 Mẫu:
- True Positives (Bắt đúng lừa đảo): 265 ca
- True Negatives (Cho qua hợp lệ): 700 ca
- False Positives (Cảnh báo nhầm/Cần rà soát): 35 ca (tập trung ở nhóm quyên góp từ thiện nhận tiền đột biến)
- False Negatives (Bỏ lọt lừa đảo): 0 ca

4. Kiểm thử Backend:
- Toàn bộ 9/9 unit tests trong pytest PASSED 100%.
- Báo cáo khoa học không icon đã xuất tại eval/EVAL_REPORT.md.


# 01/12/2026
FREEZE BACKEND, TÍCH HỢP CSKH API THẬT & KIỂM THỬ END-TO-END:

1. Đồng bộ nhánh develop & Khóa trọng số theo API Contract v0.1.0:
- Trọng số chuẩn khớp 1:1 với frontend/mock/scenarios.js:
  + NEW_RECIPIENT: +18
  + HIGH_INFLOW_VELOCITY: +28
  + RAPID_WITHDRAWAL: +24
  + EXTERNAL_QR_OR_LINK: +16
- Xác nhận Idempotency bằng SHA-256 fingerprint trong backend/audit/service.py (replay giống payload trả decision cũ, lệch payload trả 409 Conflict).

2. Nối Tab CSKH / Resolution Center với Dispute API thật:
- Cập nhật frontend/index.html gọi trực tiếp:
  + POST /api/simulator/transactions/{id}/execute (đồng bộ trạng thái giao dịch)
  + POST /api/disputes (mở tranh chấp thật)
  + POST /api/disputes/{id}/evidence (nộp bằng chứng hóa đơn)
  + POST /api/disputes/{id}/resolve (phán quyết release / refund)
- Chuẩn hóa backend/dispute/service.py & router.py: cho phép mở tranh chấp với giao dịch payment_completed và cooling_off; chặn giao dịch đã hủy (rejected) bằng HTTP 400.

3. Kết quả Đánh giá Benchmark 1.000 Mẫu sau khi khóa trọng số v0.1.0 (eval/EVAL_REPORT.md):

=================================================================
Dataset:                     transactions_1000.json
Total Test Cases:            1000
True Positives (TP):         215
True Negatives (TN):         700
False Positives (FP):        35
False Negatives (FN):        50
-----------------------------------------------------------------
Accuracy:                    91.50%
Precision:                   86.00%
Recall:                      81.13%
F1-Score:                    0.8350
False Positive Rate (FPR):   4.76%
Review Rate:                 25.00%
Reason Coverage:             100.00%
-----------------------------------------------------------------
Algorithm Latency (P50):     1.70 us
Algorithm Latency (P95):     5.20 us
Algorithm Latency (Mean):    2.46 us
=================================================================

4. Kiểm thử Tự động & Trình duyệt Thực tế:
- Bổ sung unit test tích hợp simulator -> dispute -> refund và chặn dispute trên giao dịch đã hủy trong backend/tests/test_dispute.py.
- Kết quả pytest: 17/17 tests PASSED 100%.
- Kiểm thử end-to-end trên trình duyệt (http://localhost:5173 -> http://localhost:8000):
  + Kịch bản Tranh chấp tam giác (score 34, cooling_off) -> Mở dispute thật -> Nộp hóa đơn -> Release (released): PASSED, không fallback mock.
  + Kịch bản Tài khoản trung gian (score 70, hold_for_review) -> Mở dispute thật -> Nộp hóa đơn -> Refund (refunded): PASSED, không fallback mock.
- Đẩy code lên nhánh feat/dispute-resolution và tạo Pull Request vào develop.
