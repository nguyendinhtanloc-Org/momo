# SafePay Pulse (MoMo SafePay Guard)

**Cuộc thi:** MoMo Tech Contest 2026 — *Imagine the Future Workspace (Human Centered. AI Powered)*
**Đội thi:** Joxas (`TD26-5HY4ME`)
**Bản Demo trực tuyến (Live):** https://safepay-pulse.vercel.app (Swagger API: https://safepay-pulse.vercel.app/docs)
**Chủ đề:** Chống lừa đảo kết hợp trợ lý thanh toán an toàn
**Định vị:** Lớp hỗ trợ ra quyết định rủi ro trước giao dịch có giải thích (explainable pre-transaction risk decision layer), đối chiếu chứng từ tự động và xử lý khiếu nại ở cấp giao dịch.

> **Ranh giới Prototype:** Đây là ứng dụng mô phỏng độc lập dùng dữ liệu tổng hợp (synthetic). Hệ thống **không** kết nối hệ thống thanh toán thật, **không** trừ/giữ/hoàn tiền thật, **không** thu thập thông tin đăng nhập hay dữ liệu ngân hàng thật, và **không** đại diện cho hiệu năng production.

---

## 1. Kiến trúc & Cấu trúc thư mục

```text
momo/
├── api/
│   └── index.py                     # Entrypoint ASGI cho Vercel Python Runtime
├── backend/
│   ├── main.py                      # FastAPI app, CORS/PNA, Security Headers, mount static frontend
│   ├── simulator/                   # Payment authorization simulator & trạng thái giao dịch
│   ├── risk/                        # Rule-based explainable scoring & policy engine (v0.1.0)
│   ├── documents/                   # Đối chiếu chứng từ (fixture + upload ≤5MB) & Counterfactual
│   ├── audit/                       # Audit trail in-memory & SHA-256 idempotency fingerprint
│   ├── dispute/                     # State machine khiếu nại cấp giao dịch (5 bước)
│   └── tests/                       # 29 unit & integration tests (pytest)
├── frontend/                        # Nguồn giao diện Web 3 góc nhìn (Ví, Risk Console, CSKH)
│   ├── index.html
│   ├── mock/scenarios.js            # Dữ liệu người nhận mẫu, QR demo, chứng từ & kịch bản
│   └── README.md
├── public/                          # Bản tĩnh phục vụ trực tiếp trên Vercel Edge CDN
├── eval/
│   ├── data/                        # 5 fixture contract + 1.000 synthetic benchmark cases
│   ├── run_evaluation.py            # Đánh giá bộ 5 fixture
│   ├── evaluate.py                  # Đánh giá benchmark 1.000 mẫu (tách Fraud vs Policy)
│   └── EVAL_REPORT.md               # Báo cáo số liệu đánh giá mới nhất
├── scripts/
│   └── test_frontend_dispute.py     # Kiểm thử invariant giao diện & dispute gating
├── docs/
│   ├── proposal/PROPOSAL.md         # Đề xuất sản phẩm
│   ├── api/API_CONTRACT.md          # Hợp đồng API nguồn sự thật
│   ├── demo/                        # Hướng dẫn chạy, kịch bản Golden Path & ảnh bill mẫu
│   ├── evaluation/error-analysis.md # Phân tích lỗi FP/FN trên tập 1.000 mẫu
│   └── planning/                    # PLAN.md, TIMELINE.md, A_TASK.md, B_TASK.md
├── vercel.json                      # Cấu hình deploy Vercel FastAPI
├── requirements.txt
└── .env.example
```

---

## 2. Cài đặt & Chạy nhanh (1 lệnh duy nhất)

Prototype chạy hoàn toàn độc lập, **không cần cấu hình API key hay database bên ngoài**.

### Bước 1: Tạo môi trường ảo & cài thư viện
**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Bước 2: Khởi chạy ứng dụng (Backend + Frontend chung cổng `8000`)
```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Mở trình duyệt tại:
- **Ứng dụng Demo (3 góc nhìn):** `http://127.0.0.1:8000`
- **Tài liệu API (Swagger UI):** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

*(Tùy chọn: nếu muốn chạy tách Frontend bằng static server ở cổng `5173`, chạy thêm `python3 -m http.server 5173 --directory frontend --bind 127.0.0.1` và mở `http://127.0.0.1:5173`. Backend đã cấu hình sẵn CORS & Private Network Access.)*

---

## 3. Luồng nghiệp vụ & Demo nhanh

Xem hướng dẫn chi tiết từng bước và giải thích ý nghĩa nghiệp vụ tại [`docs/demo/README.md`](docs/demo/README.md) và [`docs/demo/golden-path.md`](docs/demo/golden-path.md).

- **Ứng dụng Ví (Khách hàng):** Chọn người nhận / Quét QR demo → Nhập số tiền → Biên lai xác nhận & đính kèm chứng từ mẫu hoặc tải file (`.pdf/.png/.jpg/.txt ≤ 5MB`) → Kiểm tra an toàn 4 bước → Cảnh báo 3 mức (*An toàn / Kiểm tra lại / Khoan chuyển tiền*) bằng tiếng Việt tự nhiên.
- **Risk Console:** Sơ đồ liên kết thực thể (`Chủ ví → Lệnh chuyển → Thụ hưởng → Chứng từ → Quyết định`), thang điểm rủi ro, **Bảng đối chiếu 2 cột** (*Trên lệnh chuyển* vs *Trên chứng từ*), phân tích giả định (**Counterfactual**) và Nhật ký kiểm toán (Audit Trail).
- **CSKH Workspace:** Tóm tắt hồ sơ khách hàng tự động + **Stepper tiến trình 5 bước** xử lý tranh chấp cấp giao dịch (chỉ mở khóa khi giao dịch ở trạng thái `payment_completed`, không khóa toàn bộ tài khoản người bán).

---

## 4. Kiểm thử & Đánh giá

### Chạy toàn bộ bộ test (41 tests)
```bash
source .venv/bin/activate
pytest -q
pytest -q eval scripts/test_frontend_dispute.py
python3 -m compileall -q backend eval scripts
node --check frontend/mock/scenarios.js
```

### Chạy đánh giá mô phỏng (Evaluation)
```bash
# Bộ 5 fixture contract
python3 eval/run_evaluation.py

# Benchmark 1.000 mẫu synthetic
python3 eval/generate_dataset.py
python3 eval/evaluate.py
```
Kết quả được xuất tại `eval/results/metrics.json`, `eval/results/predictions.json` và [`eval/EVAL_REPORT.md`](eval/EVAL_REPORT.md). Xem phân tích lỗi chi tiết tại [`docs/evaluation/error-analysis.md`](docs/evaluation/error-analysis.md).

---

## 5. Cơ sở tham chiếu & Nguồn uy tín

> **Minh bạch cấu hình:** Các trọng số cụ thể (`18 / 28 / 24 / 16`) và ngưỡng điểm (`20 / 40 / 70`) trong prototype là **cấu hình khởi điểm (`heuristic baseline v0.1.0`)**, tách rời để đội Risk Ops có thể hiệu chỉnh (*calibrate*) trên dữ liệu thật theo khẩu vị rủi ro của từng tổ chức. Riêng **nhóm tín hiệu hành vi và cơ chế can thiệp phân tầng** được xây dựng dựa trên các khung chuẩn uy tín:

| Thành phần trong SafePay Pulse | Cơ sở / Nguồn tham chiếu | Ý nghĩa thiết kế |
|---|---|---|
| `HIGH_INFLOW_VELOCITY` & `RAPID_WITHDRAWAL` | **FATF** (*Cyber-Enabled Fraud & Money Mule typologies*) | Hai dấu hiệu điển hình của tài khoản trung gian (nhận tiền dồn dập từ nhiều nguồn lạ + rút/tẩu tán tức thì), đòi hỏi can thiệp thời gian thực. |
| Đối chiếu thông tin & Can thiệp phân tầng (`cooling_off`, `hold_for_review`) | **UK PSR** (*APP Fraud & Confirmation of Payee*, hiệu lực 10/2024) | Khắc phục hiện tượng *Warning Fatigue* (mệt mỏi cảnh báo) bằng *Contextual & Dynamic Friction*: chỉ tạm hoãn/chặn có mục tiêu khi có bằng chứng ngữ cảnh. |
| AI đọc chứng từ & ngữ cảnh cho giao dịch dưới 10 triệu (VD: `8.000.000 ₫`) | **Quyết định 2345/QĐ-NHNN** (NHNN Việt Nam, hiệu lực 01/07/2024) | QĐ 2345 siết xác thực sinh trắc học cho giao dịch > 10 triệu đồng; SafePay Pulse bổ trợ đúng khoảng trống lừa đảo thao túng tâm lý (chính chủ tự xác thực hoặc chia nhỏ dưới 10 triệu). |
| Báo cáo `FPR` riêng & giải trình `Counterfactual` | Chuẩn Fraud Ops & **Explainable AI (XAI)** | Minh bạch tỷ lệ làm phiền khách hàng thật (`FPR`) và cho phép kiểm chứng quyết định khi loại trừ từng tín hiệu. |

---

## 6. Khai báo theo Thể lệ Cuộc thi (Điều 12.4, 28.1, 28.4)

### 6.1. Thư viện mã nguồn mở & Công nghệ
- **Backend:** Python 3.11+, FastAPI (MIT), Uvicorn (BSD-3), Pydantic (MIT), `python-multipart` (Apache-2.0), `httpx` (BSD-3), `certifi` (MPL-2.0), `pytest` (MIT).
- **Frontend:** HTML5 / CSS3 / Vanilla JavaScript (không phụ thuộc framework build), Google Fonts (`Be Vietnam Pro`, `JetBrains Mono` — OFL).

### 6.2. Tài sản có sẵn (Điều 28.1)
- Không sử dụng sản phẩm hoặc mã nguồn dự án phát triển trước cuộc thi. Toàn bộ simulator, risk scoring engine, multimodal document analyzer, dispute state machine, bộ dữ liệu synthetic và giao diện 3 góc nhìn được đội xây dựng mới trong thời gian diễn ra MoMo Tech Contest 2026.

### 6.3. Công cụ & Dịch vụ AI đã sử dụng (Điều 28.4)
- **AI vận hành trực tiếp trong sản phẩm (Multi-Model Free Waterfall có Smart Cooldown 60s & Rule Fallback):**
  - **OpenRouter Free Vision** (`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` → `google/gemma-4-31b-it:free` → `google/gemma-4-26b-a4b-it:free` → `openrouter/free`): đọc trực tiếp nội dung ảnh chụp hóa đơn/chứng từ PNG/JPG.
  - **Groq Free LLM** (`qwen/qwen3.8-27b` → `openai/gpt-oss-120b` → `openai/gpt-oss-20b`): phân tích ngữ nghĩa tiếng Việt, phát hiện câu nói vòng né từ khóa và sinh lời khuyên tự nhiên.
- **AI hỗ trợ phát triển:** Sử dụng AI coding assistant trong quá trình lập trình, rà soát tài liệu và tạo test case; toàn bộ mã nguồn, logic chính sách và kiểm thử đều được 2 thành viên kiểm duyệt và chạy xác nhận thực tế.

### 6.4. Nguồn dữ liệu & Căn cứ sử dụng (Điều 12.4)
- **100% dữ liệu tổng hợp (synthetic):** Bộ 5 fixture (`eval/data/transactions.json`), bộ 1.000 giao dịch mô phỏng (`eval/data/transactions_1000.json`, sinh bằng `eval/generate_dataset.py` với `seed=42`) và các chứng từ/ảnh mẫu trong `docs/demo/samples/` đều do đội tự tạo cho mục đích kiểm thử.
- Không sử dụng dữ liệu cá nhân, dữ liệu giao dịch thật hay tài nguyên nội bộ của MoMo hoặc bất kỳ bên thứ ba nào.
- Tệp tải lên trong tính năng đối chiếu chứng từ được xử lý trực tiếp trên bộ nhớ (không lưu raw file, không lưu mật khẩu/OTP/thông tin ngân hàng thật).

---

## 7. Giới hạn Prototype

- Lưu trữ giao dịch, chứng từ, audit và dispute ở bộ nhớ tạm (in-memory); khởi động lại server sẽ làm mới dữ liệu.
- Trích xuất chứng từ sử dụng Multi-Model AI free tier kết hợp quy tắc dự phòng (rule fallback), phụ thuộc giới hạn rate-limit của nhà cung cấp miễn phí khi chạy online.
- Chưa có xác thực đăng nhập, phân quyền CSKH production hay tích hợp sổ cái thanh toán thật.
- Độ trễ đánh giá trong `EVAL_REPORT.md` chỉ đo thời gian chạy local của risk engine, không bao gồm mạng/HTTP/AI API/trình duyệt.

---

## 8. Danh mục Tài liệu

- [`docs/proposal/PROPOSAL.md`](docs/proposal/PROPOSAL.md) — Đề xuất sản phẩm.
- [`docs/demo/README.md`](docs/demo/README.md) — Hướng dẫn chạy & giải thích chi tiết các kịch bản Demo.
- [`docs/demo/golden-path.md`](docs/demo/golden-path.md) — Kịch bản thuyết trình Golden Path (2–3 phút).
- [`docs/api/API_CONTRACT.md`](docs/api/API_CONTRACT.md) — Hợp đồng API đầy đủ.
- [`docs/evaluation/error-analysis.md`](docs/evaluation/error-analysis.md) — Phân tích benchmark 1.000 mẫu.
- [`docs/planning/A_TASK.md`](docs/planning/A_TASK.md) — Nhật ký công việc Người A (Backend/Risk/Eval).
- [`docs/planning/B_TASK.md`](docs/planning/B_TASK.md) — Nhật ký công việc Người B (Frontend/Demo/Docs).
