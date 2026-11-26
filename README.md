# Người Thân Trong Lưới

**Cuộc thi:** MoMo Tech Contest 2026 — *"Imagine the Future Workspace (Human Centered. AI Powered)"*
**Chủ đề:** Chống lừa đảo (trọng tâm) kết hợp Trợ lý AI.

**Người Thân Trong Lưới** là trạm xác minh gia đình đa kênh giúp đưa người thân được ủy quyền vào vòng can thiệp đúng lúc khi phát hiện dấu hiệu lừa đảo (giả danh công an, ngân hàng, thuế, VNeID, báo người thân tai nạn cấp cứu…). Hệ thống kết hợp **LLM trích xuất có cấu trúc** (Text / Audio / Ảnh chụp màn hình) với **Rule Engine 2 tầng deterministic có nguồn & phiên bản**, hỗ trợ **Safety Check-in 1 chạm ("Tôi đang an toàn")** và **Timeout Fallback tại chỗ**.

---

## 1. Cấu trúc thư mục

```text
momo/
├── PROPOSAL.md         # Đề xuất sản phẩm & kiến trúc chi tiết
├── API_CONTRACT.md     # Hợp đồng REST + WebSocket + JSON Schema giữa BE & FE
├── TIMELINE.md         # Kế hoạch triển khai 8 ngày (26/11 – 03/12/2026)
├── requirements.txt    # Thư viện Python cho Backend & kiểm thử
├── .env.example        # Mẫu biến môi trường (copy thành .env trước khi chạy)
├── scripts/
│   └── test_apis.py    # Script kiểm tra kết nối Gemini, Groq, Supabase
├── backend/            # FastAPI + WebSocket + Rule Engine + STT/LLM (Người A)
├── frontend/           # React + TypeScript Web App 2 vai (Người B)
├── eval/               # Bộ kiểm thử 70 transcript + 10–15 audio + Error Analysis
└── docs/               # Slide 10 trang, PDF hướng dẫn 1 trang, kịch bản Video
```

---

## 2. Hướng dẫn cài đặt & chạy (Local)

### Bước 1: Tạo môi trường ảo Python & cài thư viện
```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows PowerShell

pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 2: Cấu hình biến môi trường
```bash
cp .env.example .env
```
Mở file `.env` và điền các API key:
- `GEMINI_API_KEY` (lấy tại https://aistudio.google.com/apikey — key AI Studio dạng `AIza...`)
- `GEMINI_API_KEY_BACKUP` *(khuyến nghị — key phụ từ Gmail thứ 2 để xoay khi gặp `429`)*
- `GROQ_API_KEY` (lấy tại https://console.groq.com/keys)
- `DATABASE_URL` (chuỗi **Session Pooler URI** `postgresql://...` từ Supabase; có thể để trống lúc dev local để tự dùng SQLite)

### Bước 3: Kiểm tra kết nối API trước khi chạy
```bash
python3 scripts/test_apis.py
```

### Bước 4: Chạy Backend (FastAPI + WebSocket)
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
- Kiểm tra nhanh: `http://localhost:8000/health`
- Tài liệu Swagger: `http://localhost:8000/docs`

### Bước 5: Chạy Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
- Truy cập Web App: `http://localhost:5173`

### Bước 6: Chạy bộ kiểm thử (Unit test Rule Engine & Evaluation)
```bash
pytest
```

---

## 3. Công nghệ & Khai báo theo Thể lệ Cuộc thi (Điều 12.4, 28.1, 28.4)

### 3.1. Công nghệ & Thư viện mã nguồn mở
- **Backend:** Python 3.11+, FastAPI (MIT), Uvicorn (BSD-3), Pydantic (MIT), SQLAlchemy (MIT), `httpx` (BSD-3), `psycopg2-binary` (LGPL), `pytest` (MIT).
- **Frontend:** React, TypeScript, Vite, Tailwind CSS (MIT).
- **Triển khai:** Vercel (Frontend), Render (Backend), Supabase PostgreSQL (Database).

### 3.2. Tài sản có sẵn (Điều 28.1)
- Bộ 12 rule chống lừa đảo được tổng hợp và trích dẫn từ các **cảnh báo công khai chính thống** của Bộ Công an, Công an các địa phương, Sở GD&ĐT và các tổ chức tài chính/bệnh viện (ghi rõ nguồn, URL và ngày xác minh trong từng rule).
- Toàn bộ mã nguồn ứng dụng, kiến trúc Rule Engine 2 tầng, giao diện Web 2 vai và kịch bản đánh giá đều được đội tự xây dựng mới trong thời gian diễn ra cuộc thi.

### 3.3. Công cụ & Dịch vụ AI đã sử dụng (Điều 28.4)
- **API vận hành trong sản phẩm:**
  - Google Gemini API (`gemini-2.5-flash`, `gemini-2.5-flash-lite`) — trích xuất dấu hiệu có cấu trúc (Text & Vision) và sinh hướng dẫn can thiệp Pha 2.
  - Groq API (`whisper-large-v3-turbo` cho STT tiếng Việt; model LLM text dự phòng).
- **Công cụ AI hỗ trợ phát triển:** AI coding assistant hỗ trợ lập trình, rà soát tài liệu và tạo biến thể câu thoại mô phỏng (toàn bộ nhãn đánh giá được 2 thành viên đội kiểm duyệt độc lập).

### 3.4. Nguồn dữ liệu, Quyền riêng tư & Căn cứ sử dụng (Điều 12.4)
- **Dữ liệu kiểm thử:** 70 tình huống transcript là **dữ liệu mô phỏng tự tạo** dựa trên các thủ đoạn cảnh báo công khai; 10–15 bản ghi audio do **chính các thành viên trong đội đóng vai thu âm** với sự đồng ý đầy đủ, không sử dụng dữ liệu cá nhân của bên thứ ba.
- **Quyền riêng tư trong sản phẩm:**
  - Phiên bảo vệ chỉ chạy khi người dùng chủ động bật và xác nhận đồng ý (consent); có nút dừng và nút xóa toàn bộ dữ liệu phiên.
  - Không lưu file audio, ảnh hoặc transcript đầy đủ theo mặc định; chỉ lưu lịch sử dấu hiệu/rule tối thiểu đã che thông tin định danh.
  - **Minh bạch nhà cung cấp AI:** Phiên bản dự thi dùng API free tier (Gemini / Groq) nên chỉ khuyến nghị dùng dữ liệu mô phỏng / đã ẩn danh; thời gian lưu trữ dữ liệu phía nhà cung cấp tuân theo chính sách của Google AI Studio và Groq.
