# MoMo SafePay Guard

**Cuộc thi:** MoMo Tech Contest 2026 — *Imagine the Future Workspace (Human Centered. AI Powered)*  
**Định vị:** Lớp hỗ trợ ra quyết định rủi ro trước giao dịch (*explainable pre-transaction risk decision layer*)

SafePay Guard là bản mẫu hỗ trợ quyết định trước giao dịch. Hệ thống nhận các tín hiệu mô phỏng về người nhận, giao dịch, tốc độ dòng tiền và ngữ cảnh; sau đó trả về điểm rủi ro có giải thích và hành động chính sách: cho phép, yêu cầu xem xét, trì hoãn hoặc đưa vào hàng đợi xem xét.

> Đây là bản mẫu dùng dữ liệu mô phỏng. Hệ thống không kết nối sổ cái thanh toán, không giữ/hoàn tiền thật và không tuyên bố phát hiện đầy đủ mã độc điều khiển từ xa từ trình duyệt.

## Cấu trúc dự án

```text
momo/
├── docs/
│   ├── proposal/PROPOSAL.md       # Đề xuất sản phẩm
│   ├── api/API_CONTRACT.md        # Hợp đồng API
│   ├── planning/PLAN.md           # Kế hoạch thực hiện
│   ├── planning/TIMELINE.md       # Lịch công việc hai người
│   └── demo/README.md             # Tài liệu demo và phát hành
├── backend/
│   ├── main.py                    # Ứng dụng FastAPI
│   ├── risk/                      # Tính điểm và chọn hành động
│   └── tests/                     # Kiểm thử backend
├── frontend/                      # Giao diện trình duyệt tối giản
├── eval/                          # Đánh giá dữ liệu mô phỏng
│   └── data/transactions.json     # Các tình huống kiểm thử
├── scripts/                       # Công cụ phụ trợ
├── .github/workflows/ci.yml       # CI: chạy test và kiểm tra biên dịch
├── requirements.txt
└── .env.example
```

## Cài đặt môi trường ảo

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Nếu Windows chặn chạy script, chỉ áp dụng cho phiên PowerShell hiện tại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Windows Command Prompt

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Chạy backend

Sau khi kích hoạt môi trường ảo:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

- Kiểm tra hoạt động: `http://localhost:8000/health`
- Tài liệu Swagger: `http://localhost:8000/docs`
- API tính rủi ro: `POST http://localhost:8000/api/risk/score`

Ví dụ gọi API bằng macOS/Linux:

```bash
curl -X POST http://localhost:8000/api/risk/score \
  -H 'Content-Type: application/json' \
  -d '{"sender_id":"user-1","recipient_id":"recipient-1","amount":5000000,"signals":{"new_recipient":true,"high_inflow_velocity":true,"rapid_withdrawal":true,"external_qr_or_link":false}}'
```

Ví dụ gọi API bằng Windows PowerShell:

```powershell
$body = @{ sender_id = "user-1"; recipient_id = "recipient-1"; amount = 5000000; new_recipient = $true; high_inflow_velocity = $true; rapid_withdrawal = $true } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/api/risk/score -Method Post -ContentType "application/json" -Body $body
```

## Chạy giao diện trình duyệt

Mở cửa sổ terminal thứ hai tại thư mục gốc:

```bash
python3 -m http.server 5173 --directory frontend
```

Windows:

```powershell
python -m http.server 5173 --directory frontend
```

Mở `http://localhost:5173`. Bấm **Chạy kịch bản tài khoản trung gian** để gọi backend và xem điểm rủi ro, lý do và hành động chính sách.

## Chạy kiểm thử

macOS/Linux:

```bash
pytest -q
python -m compileall -q backend
```

Windows:

```powershell
python -m pytest -q
python -m compileall -q backend
```

Chạy một nhóm test:

```bash
pytest backend/tests/test_risk.py -q
pytest backend/tests/test_api.py -q
```

## Kiểm tra dịch vụ bên ngoài

Chỉ chạy khi cần kiểm tra API key hoặc cơ sở dữ liệu trong `.env`:

```bash
python3 scripts/test_apis.py       # macOS/Linux
python scripts/test_apis.py        # Windows
```

## CI

`.github/workflows/ci.yml` chạy tự động khi có `push` hoặc `pull request`:

- Python 3.11 và 3.12.
- Cài thư viện trong `requirements.txt`.
- Chạy toàn bộ test.
- Kiểm tra biên dịch mã Python.

## Phạm vi đến 01/12/2026

- Tính điểm rủi ro có giải thích và bộ chọn hành động chính sách.
- Bộ dữ liệu mô phỏng gồm tình huống hợp lệ, người nhận mới, tài khoản trung gian, tranh chấp tam giác và thiếu dữ kiện.
- Mô phỏng bước ủy quyền thanh toán.
- Nhật ký quyết định.
- Luồng Trung tâm tra soát ở cấp giao dịch.
- Chỉ số đánh giá mô phỏng: precision, recall, tỷ lệ báo nhầm, tỷ lệ đưa vào xem xét, độ phủ lý do và độ trễ.

Các tính năng production như giữ/giải phóng tiền thật, tín hiệu thiết bị native, huấn luyện mô hình trên dữ liệu thật và xác thực khuôn mặt production không nằm trong phạm vi chính của bản mẫu.

Xem [đề xuất](docs/proposal/PROPOSAL.md), [hợp đồng API](docs/api/API_CONTRACT.md), [kế hoạch](docs/planning/PLAN.md) và [timeline](docs/planning/TIMELINE.md) để biết chi tiết.
