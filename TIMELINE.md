# Kế Hoạch 8 Ngày — "Người Thân Trong Lưới" (26/11 – 03/12/2026)

> **Đội:** 2 thành viên (full-time, dùng AI hỗ trợ code) · **Đã đăng ký đội:** ✅
> **Hạn chót nộp bài & Freeze Deploy:** `23:59:59, Thứ Năm 03/12/2026` (Điều 10.1, 31.4)
> **Duy trì link sống ổn định:** đến hết `11/12/2026` (Điều 10.4)
> **Slide 10 trang PDF nộp ngày 03/12:** dùng thẳng cho Chung kết `11/12`, **không được sửa sau khi nộp**.

---

## Phân công rạch ròi (0% Git Conflict)

- **File chung duy nhất:** [API_CONTRACT.md](file:///Users/nguyendinhtanloc/Documents/momo/momo/API_CONTRACT.md)
- **Người A — `/backend` & `/eval`:** FastAPI, WebSocket room (Multi-Guardian + Timeout Fallback 20s), STT (Groq Whisper), LLM Text/Vision (Gemini + fallback), Rule Engine 2 tầng (12 rule + Partial Guardrail), chạy bộ test 70 transcript + 15 audio + Error Analysis, deploy Backend + UptimeRobot.
- **Người B — `/frontend` & `/docs`:** React + TypeScript (2 vai + mở nhanh ghép cặp), Live Mic (`MediaRecorder`), Upload Ảnh/Audio/Transcript, Multi-turn Risk Timeline, Safety Check-in UI, Timeout Fallback UI, 4 nút Demo 1 chạm, viết 70 transcript + thu audio mẫu, deploy Vercel, làm Slide 10 trang, PDF 1 trang A4, README và quay Video ≤ 3 phút.

---

## Stack Free Tối Ưu & Chống Sập (04/12 – 11/12)

- **Frontend:** **Vercel Free** (HTTPS sẵn cho Live Mic, không sleep).
- **Backend:** **Render Free** + cài **UptimeRobot / Cron-job.org** (free) ping `GET /health` mỗi **10 phút** để không bao giờ ngủ *(hoặc dùng Azure for Students / GitHub Student Pack bằng email `.edu` nếu có)*.
- **Database:** **Supabase Free** / **Neon Free** (PostgreSQL) — hoặc SQLite nếu chạy VPS persistent.
- **STT:** **Groq API Free** (`whisper-large-v3-turbo`).
- **LLM (Text + Vision):** **Gemini API Free** (`gemini-2.5-flash` → tự fallback `gemini-2.5-flash-lite` → backup Groq `llama-3.3-70b-versatile` cho text khi gặp `429`).

---

## Chi tiết từng ngày (26/11 → 03/12)

### Ngày 1 — Thứ Năm 26/11: Vertical Slice Sống
- **Người A (`/backend`):**
  - [ ] Khởi tạo FastAPI + CORS + `GET /health` + WebSocket room theo `API_CONTRACT.md`.
  - [ ] Tích hợp Gemini `gemini-2.5-flash` Structured JSON Output (kèm fallback `2.5-flash-lite`).
  - [ ] Code khung Rule Engine với 3 rule lõi trước (**#1 Mạo danh CA**, **#2 TK cá nhân**, **#10 Báo người thân tai nạn**).
  - [ ] Nối luồng `POST /analyze/text` → bắn `alert_phase1` qua WebSocket.
- **Người B (`/frontend`):**
  - [ ] Khởi tạo React + TypeScript + Tailwind (Vite).
  - [ ] Làm trang chủ chọn vai + nút **"Mở nhanh 2 vai (Demo)"** tự tạo phiên và sinh link/mã ghép cặp.
  - [ ] Dựng giao diện thô Tab A (Protected User: nhập text, trạng thái kết nối) & Tab B (Family Dashboard: nhận `alert_phase1` qua WebSocket).
- **Mốc chốt cuối ngày:** Nhập 1 câu báo tai nạn ở Tab A → Tab B nhảy cảnh báo thật qua WebSocket.

---

### Ngày 2 — Thứ Sáu 27/11: Đủ 12 Rule + Bảo vệ 3 lớp + Risk Timeline
- **Người A (`/backend`):**
  - [ ] Hoàn thiện **Rule Engine 2 tầng**: đủ **12 rule có phiên bản** + **Partial/Behavioral Guardrail** + 3 unit test/rule (positive / negative / insufficient).
  - [ ] Chốt URL gốc + ngày ban hành cho 6 rule `⚠️` (`#6, #7, #8, #9, #10, #12`); nguồn chưa xác minh giữ trạng thái `source_verified: false` (red flag).
  - [ ] Code **Multi-Guardian** (nhiều người thân cùng join 1 `pair_code`), **Pha 2 async** (giải thích 5 mục không chặn Pha 1), và **Timeout Fallback timer 20s** (tự bắn `timeout_fallback_triggered` nếu chưa ai bấm phản hồi).
- **Người B (`/frontend`):**
  - [ ] Dựng **Multi-turn Risk Timeline** (hiển thị lũy tiến `Insufficient Evidence` → `Suspicious` → `High Risk` theo từng lượt thoại).
  - [ ] Hoàn thiện **Family Dashboard**: thẻ cảnh báo Pha 1 + cập nhật Pha 2 5 mục, nút **"Tôi đang an toàn"** (Safety Check-in khi Rule #10 kích hoạt) & nút **"Gửi hỗ trợ"**.
  - [ ] Hoàn thiện **Protected User UI**: thẻ xác nhận xanh *"Con bạn vừa xác nhận ĐANG AN TOÀN lúc HH:MM"* và thẻ **Timeout Fallback** tự bật sau 20s nếu không có người thân phản hồi.
- **Mốc chốt cuối ngày:** Test trọn vẹn 2 chiều: (1) Bấm *"Tôi đang an toàn"* → Tab A hiện thẻ xanh; (2) Tắt Tab B → sau 20s Tab A tự bật thẻ cảnh báo dự phòng.

---

### Ngày 3 — Thứ Bảy 28/11: Đa kênh (Live Mic + Ảnh + Audio) & Staging Deploy
- **Người A (`/backend`):**
  - [ ] Tích hợp **Groq Whisper** (`POST /analyze/audio`) + tự bỏ qua đoạn im lặng (`skipped_silence: true`).
  - [ ] Tích hợp **Gemini Vision** (`POST /analyze/image`) cho ảnh chụp tin nhắn / lệnh bắt giả / QR VNeID vào cùng Rule Engine.
  - [ ] Làm API `GET /api/demo/scenarios` (4 kịch bản đa lượt), `GET /report` (lịch sử tối thiểu đã che PII) và `DELETE /api/sessions/{id}`.
  - [ ] Deploy bản **Staging Backend** lên Render/VPS.
- **Người B (`/frontend`):**
  - [ ] Làm **Live Mic P0** (`MediaRecorder` cắt đoạn 8s gửi `/analyze/audio`, kèm chỉ báo đang thu + nút dừng rõ ràng).
  - [ ] Làm Upload **ảnh chụp màn hình** & **file audio** (kèm checkbox xác nhận quyền xử lý), thanh trạng thái 6 bước, báo cáo sau phiên & nút xóa dữ liệu.
  - [ ] Làm **4 nút kịch bản Demo 1 chạm** chạy lũy tiến từng lượt thoại thật qua backend.
  - [ ] Deploy bản **Staging Frontend** lên Vercel → test thực tế bằng **1 laptop + 1 điện thoại (loa ngoài)**.
- **Mốc chốt cuối ngày:** Toàn bộ tính năng P0 chạy thật trên link public (PC + điện thoại).

---

### Ngày 4 — Chủ Nhật 29/11: Tạo Dữ Liệu & Chạy Đánh Giá
- **Người B (`/docs` + data):**
  - [ ] Hoàn thiện **70 transcript** (10 lừa đảo cơ bản + 30 biến thể né từ khóa + 20 hợp lệ + 10 thiếu thông tin) — tách khỏi prompt/rule (holdout).
  - [ ] Cùng Người A **đóng vai thu âm 10–15 mẫu audio tiếng Việt** (có nhiễu/chồng giọng) + gán nhãn độc lập 2 người, chốt nhãn chuẩn.
- **Người A (`/eval`):**
  - [ ] Viết script chạy song song **(1) Baseline từ khóa** vs **(2) LLM + Rule Engine 2 tầng** trên 70 transcript.
  - [ ] Ghi số đo thật theo từng nhóm: Precision, Recall, FPR, Rule Evidence Accuracy, phân bố High Risk / Suspicious / Insufficient trên 20 case hợp lệ.
  - [ ] Chạy script đo **10–15 audio**: chất lượng STT + P50/P95 processing & alert latency.
- **Mốc chốt cuối ngày:** Có trọn bộ bảng số liệu thật (không suy đoán).

---

### Ngày 5 — Thứ Hai 30/11: Error Analysis, Polish UX & Freeze Code
- **Người A (`/backend` & `/eval`):**
  - [ ] Làm **Error Analysis tách 3 nguồn lỗi** (lỗi STT / lỗi LLM trích xuất / lỗi Rule) để đưa lên slide.
  - [ ] Sửa lỗi kỹ thuật (không tune trên bộ holdout 70), stress-test rate-limit fallback (`429`), kiểm tra xóa dữ liệu rác.
  - [ ] **Deploy bản Production cuối cùng** + cài **UptimeRobot** ping `/health` mỗi 10 phút.
- **Người B (`/frontend` & `/docs`):**
  - [ ] Tối ưu UX/UI gọn đẹp, responsive trên điện thoại (để BGK mở điện thoại test ngay được), xử lý thông báo lỗi mạng/reconnect rõ ràng.
  - [ ] Viết **README.md** đầy đủ theo **Điều 12.4, 28.1, 28.4**: cách chạy, công nghệ, **Tài sản có sẵn**, thư viện mã nguồn mở, **công cụ AI đã dùng** (code/data/API), nguồn dữ liệu mô phỏng + căn cứ hợp pháp (tự tạo/tự thu có đồng ý), giới hạn quyền riêng tư Gemini free tier.
- **Mốc chốt cuối ngày:** **Code Freeze** — bản Production chạy mượt trên link public.

---

### Ngày 6 — Thứ Ba 01/12: Slide 10 Trang (Bản Chung Kết) & PDF 1 Trang
- **Người B (`/docs`):**
  - [ ] Thiết kế **Slide tối đa 10 trang (PDF)** theo đúng dàn ý Mục 12 `PROPOSAL.md`, điền đầy đủ số đo thật + Error Analysis + 7 điểm yếu + Roadmap hợp pháp (VoIP/iOS 18+/MoMo).
  - [ ] Thiết kế **PDF hướng dẫn sử dụng tối đa 1 trang A4** (link trực tiếp, cách mở 2 vai, 4 nút demo 1 chạm, cách thử Live Mic / upload ảnh & giới hạn).
- **Người A:**
  - [ ] Review chéo toàn bộ số liệu & lập luận kỹ thuật trên Slide (nhớ: **Slide nộp ngày 03/12 dùng luôn cho Chung kết 11/12, không được sửa**).
  - [ ] Test toàn bộ link Production từ mạng 4G & máy tính sạch (Chrome + Safari).
- **Mốc chốt cuối ngày:** Hoàn chỉnh Slide 10 trang PDF + PDF 1 trang A4.

---

### Ngày 7 — Thứ Tư 02/12: Quay Video ≤ 3 Phút & Đóng Gói
- **Người B + Người A:**
  - [ ] **Quay & dựng Video giới thiệu ≤ 3 phút (MP4)** — lưu ý phần vượt quá 3 phút sẽ không được xem:
    - `0:00–0:30`: Mở link public 2 thiết bị (laptop + điện thoại), bật phiên bảo vệ.
    - `0:30–1:30`: Chạy kịch bản lũy tiến (báo con tai nạn cấp cứu / Live Mic nói thật) → Risk Timeline nhảy `Insufficient` → `Suspicious` → `High Risk` → WebSocket bắn cảnh báo thật sang điện thoại con.
    - `1:30–2:15`: Con bấm **"Tôi đang an toàn"** → thẻ xanh hiện tức thì trên màn hình ba/mẹ + 1 cảnh ngắn cho thấy **Timeout Fallback** khi người thân không phản hồi.
    - `2:15–3:00`: Báo cáo sau phiên + bảng kết quả đo thật & Error Analysis.
  - [ ] Kiểm tra thời lượng video đúng `≤ 2:55` (chừa 5 giây an toàn).
  - [ ] Đóng gói file `.zip` mã nguồn (nhớ **xóa `.env`, API key thật, `node_modules`, `__pycache__`**, giữ `.env.example` và `README.md`).
- **Mốc chốt cuối ngày:** Đủ 100% 4 thành phần nộp bài, test giải nén `.zip` sạch sẽ.

---

### Ngày 8 — Thứ Năm 03/12: Kiểm Tra Cuối & Nộp Bài Trước 18:00
- **Cả 2 thành viên:**
  - [ ] Test lại toàn bộ 4 nút demo + Live Mic + Upload ảnh trên link Production lần cuối.
  - [ ] Xóa hết session rác trong DB trước khi nộp.
  - [ ] Trưởng nhóm nộp đủ 4 thành phần lên `techday.momo.vn` **trước 18:00** (chừa 6 tiếng dự phòng trước hạn chót `23:59:59`).
  - [ ] **FREEZE HOÀN TOÀN** (Điều 31.4): **TUYỆT ĐỐI KHÔNG** push code, không redeploy Vercel/Render, không sửa link từ sau `23:59:59, 03/12/2026` cho đến hết `11/12/2026`.
  - [ ] Theo dõi UptimeRobot & quota API hằng ngày từ `04/12` đến `11/12` để đảm bảo link luôn sống.
