# Đánh giá

Bộ đánh giá dùng các tình huống giao dịch mô phỏng, được tách thành các nhóm: hợp lệ, người nhận mới, tài khoản trung gian, tranh chấp tam giác và thiếu dữ kiện.

Đầu ra cần có:

- precision;
- recall;
- tỷ lệ báo nhầm;
- tỷ lệ đưa vào xem xét;
- độ phủ lý do;
- độ trễ quyết định;
- bảng phân tích lỗi.

Không mô tả kết quả từ dữ liệu mô phỏng như bằng chứng về hiệu quả production.

## Chạy evaluation

```bash
python eval/run_evaluation.py
```

Kết quả được ghi vào:

```text
eval/results/predictions.json
eval/results/metrics.json
```

Evaluation chạy offline trực tiếp qua risk engine, không gọi HTTP API. Positive class là `hold_for_review`. Metrics chỉ phản ánh 5 fixture synthetic hiện tại; latency là thời gian xử lý local của risk engine, không phải latency end-to-end của API. Không dùng các con số này như bằng chứng production.
