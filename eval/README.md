# Đánh giá (Evaluation Suite)

Thư mục này chứa hai bộ đánh giá offline trên dữ liệu **synthetic** nhằm kiểm chứng nhất quán giữa Risk Engine và Policy Contract (không dùng để tuyên bố hiệu năng production):

1. **Bộ 5 fixture contract (`eval/data/transactions.json`):** Bao phủ 5 nhóm cơ bản (hợp lệ, người nhận mới, tài khoản trung gian, tranh chấp tam giác, thiếu dữ kiện).
2. **Bộ 1.000 mẫu synthetic (`eval/data/transactions_1000.json`):** Sinh bằng `eval/generate_dataset.py` (`seed=42`), tách riêng **Fraud detection metrics** và **Policy action metrics**, kèm phân tích lỗi FP/FN.

## Lệnh chạy

```bash
# 1. Chạy đánh giá 5 fixture contract
python3 eval/run_evaluation.py

# 2. Sinh lại (nếu cần) và chạy benchmark 1.000 mẫu synthetic
python3 eval/generate_dataset.py
python3 eval/evaluate.py

# 3. Chạy unit test cho bộ đánh giá
pytest -q eval
```

## Đầu ra
- `eval/results/metrics.json` — số liệu tổng hợp (Accuracy, Precision, Recall, F1, FPR, Policy exact-action accuracy, latency local).
- `eval/results/predictions.json` — dự đoán chi tiết từng mẫu và danh sách lỗi.
- [`eval/EVAL_REPORT.md`](EVAL_REPORT.md) — báo cáo tóm tắt.
- [`docs/evaluation/error-analysis.md`](../docs/evaluation/error-analysis.md) — phân tích chi tiết các ca False Positive / False Negative.

> **Lưu ý:** Latency đo thời gian thực thi local của risk engine Python, không bao gồm HTTP/mạng/trình duyệt. Toàn bộ nhãn là dữ liệu mô phỏng, không phải nhãn production.
