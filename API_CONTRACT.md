# API & WebSocket Contract — "Người Thân Trong Lưới"

> **Mục đích:** Hợp đồng giao tiếp chung duy nhất giữa **Người A (`/backend`)** và **Người B (`/frontend`)**.
> Cả 2 thành viên đưa file này cho AI coding assistant để code song song không lệch schema.
>
> **Base URL (Local):** `http://localhost:8000` · **WebSocket:** `ws://localhost:8000`
> **Base URL (Prod):** `https://<render-app>.onrender.com` · **WebSocket:** `wss://<render-app>.onrender.com`

---

## 1. Quy ước chung

- **Risk Level (3 trạng thái, KHÔNG có trạng thái "an toàn"):**
  `"insufficient_evidence" | "suspicious" | "high_risk"`
- **Role (vai trò trong phiên):**
  `"protected" | "guardian"`
- **Input Type:**
  `"transcript" | "audio_chunk" | "audio_file" | "image" | "demo_scenario"`
- **UI Pipeline Status (6 bước):**
  `"received" | "processing_stt_or_vision" | "extracting_signals" | "evaluating_rules" | "alert_sent" | "enriching_guidance"`
- **Rule Version:** chuỗi phiên bản, ví dụ `"v1.0.0"`.
- **Timestamp:** ISO-8601 UTC (`"2026-11-26T09:30:00Z"`).

---

## 2. Cấu trúc dữ liệu lõi (Schemas)

### 2.1. LLM Structured Extraction (`ExtractedSignals`)
> LLM **CHỈ trích xuất**, không tự kết luận mức độ rủi ro.

```json
{
  "claimed_identity": "co_quan_dieu_tra | cong_an | toa_an | vien_kiem_sat | ngan_hang | thue | benh_vien_bac_si | truong_hoc_giao_vien | giao_hang | san_tmdt | nha_tuyen_dung | nguoi_than | unknown | null",
  "claimed_emergency_target": "con_cai | nguoi_than | ban_than | null",
  "requested_action": [
    "chuyen_tien",
    "chuyen_tien_thu",
    "dat_coc",
    "cung_cap_otp",
    "cung_cap_mat_khau",
    "cai_app_la",
    "truy_cap_link_la",
    "quet_qr_la"
  ],
  "payment_destination": "tai_khoan_ca_nhan | tai_khoan_an_toan | link_thanh_toan_la | kenh_chinh_thong | unknown | null",
  "urgency": true,
  "secrecy_instruction": true,
  "blocks_independent_verification": false,
  "sensitive_info_request": false,
  "shared_links_or_numbers": ["http://vneid-capnhat.xyz"],
  "raw_red_flags": ["doi chuyen tien vao tai khoan bac si truc de mo gap"],
  "evidence": [
    {
      "field": "payment_destination",
      "quote": "chuyển gấp 50 triệu vào tài khoản bác sĩ trực để mổ ngay",
      "confidence": 0.94
    }
  ],
  "overall_confidence": 0.91
}
```

### 2.2. Rule Match (`TriggeredRule`)

```json
{
  "rule_id": "R10",
  "rule_name": "Giả danh bệnh viện/giáo viên báo người thân tai nạn đòi chuyển tiền gấp",
  "tier": "entity_rule | partial_guardrail",
  "severity": "high_risk | suspicious",
  "rule_version": "v1.0.0",
  "source_verified": true,
  "source_label": "Cảnh báo Bộ Công an / Sở GD&ĐT (03/2026)",
  "source_url": "https://bocongan.gov.vn/...",
  "verified_date": "2026-11-26",
  "matched_evidence": [
    "cháu đang trong phòng mổ nguy kịch",
    "chuyển gấp 50 triệu vào tài khoản bác sĩ trực"
  ],
  "requires_safety_checkin": true
}
```

### 2.3. Pha 1 vs Pha 2 Alert (`AlertPayload`)

- **Pha 1 (`phase: 1`)** — Trả **ngay lập tức** từ Rule Engine deterministic (không chờ LLM viết giải thích):
```json
{
  "alert_id": "alt_01JXYZ",
  "session_id": "ses_ABC123",
  "turn_index": 3,
  "phase": 1,
  "risk_level": "high_risk",
  "triggered_rules": [],
  "requires_safety_checkin": true,
  "deterministic_action": "Bệnh viện không thu viện phí cấp cứu qua tài khoản cá nhân. Hãy xác nhận ngay với người thân hoặc gọi số chính thức của trường/bệnh viện.",
  "timeout_fallback_seconds": 20,
  "latency_ms": {
    "stt_or_vision_ms": 620,
    "llm_extract_ms": 980,
    "rule_engine_ms": 4,
    "total_phase1_ms": 1604
  },
  "created_at": "2026-11-26T09:30:05Z"
}
```

- **Pha 2 (`phase: 2`)** — Cập nhật bất đồng bộ sau đó (nếu LLM timeout thì bỏ qua, **không chặn Pha 1**):
```json
{
  "alert_id": "alt_01JXYZ",
  "session_id": "ses_ABC123",
  "phase": 2,
  "guidance_5_points": {
    "why_suspicious": "Cuộc gọi kết hợp yếu tố gây hoảng loạn (báo con bị tai nạn) và yêu cầu chuyển tiền gấp vào tài khoản cá nhân.",
    "detected_signals": ["Tự xưng bác sĩ", "Báo con đang cấp cứu", "Đòi chuyển 50 triệu vào TK cá nhân"],
    "do_now": "Bấm 'Tôi đang an toàn' ngay để trấn an ba/mẹ, đồng thời gọi trực tiếp cho ba/mẹ.",
    "official_channel": "Số điện thoại chính thức trên website bệnh viện hoặc giáo viên chủ nhiệm đã lưu sẵn.",
    "why_not_caller_contact": "Kẻ gian thường bố trí đồng bọn nghe máy ở số điện thoại chúng tự cung cấp."
  },
  "phase2_latency_ms": 1450
}
```

---

## 3. REST API Endpoints

### 3.1. Health Check (dùng cho UptimeRobot ping mỗi 10 phút)
- `GET /health`
- Response `200`:
```json
{ "status": "ok", "rule_version": "v1.0.0", "timestamp": "2026-11-26T09:30:00Z" }
```

### 3.2. Tạo phiên bảo vệ mới (Protected User)
- `POST /api/sessions`
- Request:
```json
{
  "protected_name": "Ba / Mẹ",
  "consent_accepted": true,
  "timeout_fallback_seconds": 20
}
```
- Response `201`:
```json
{
  "session_id": "ses_ABC123",
  "pair_code": "482910",
  "protected_join_url": "/protected?session=ses_ABC123",
  "guardian_join_url": "/guardian?code=482910",
  "created_at": "2026-11-26T09:30:00Z"
}
```

### 3.3. Người thân tham gia phiên bằng mã ghép cặp (hỗ trợ Multi-Guardian)
- `POST /api/sessions/join`
- Request:
```json
{
  "pair_code": "482910",
  "guardian_name": "Con trai (Minh)"
}
```
- Response `200`:
```json
{
  "session_id": "ses_ABC123",
  "guardian_id": "grd_01",
  "guardian_name": "Con trai (Minh)",
  "active_guardians_count": 1
}
```

### 3.4. Gửi lượt thoại Transcript (hỗ trợ multi-turn lũy tiến)
- `POST /api/sessions/{session_id}/analyze/text`
- Request:
```json
{
  "text": "Anh chuyển gấp 50 triệu vào tài khoản bác sĩ trực để mổ ngay, đừng gọi cho ai kẻo trễ.",
  "speaker": "remote | local | unknown",
  "source_type": "transcript | demo_scenario"
}
```
- Response `200`: trả về `AlertPayload` (Pha 1) + `turn_index` + `cumulative_risk_level` + `masked_snippet`.
- *(Backend đồng thời broadcast qua WebSocket tới toàn bộ Guardian và cập nhật Timeline cho Protected User; chạy nền Pha 2 rồi push tiếp qua WebSocket).*

### 3.5. Gửi Audio (Live Mic chunk 5–8s hoặc Upload file audio)
- `POST /api/sessions/{session_id}/analyze/audio` (`multipart/form-data`)
- Form fields:
  - `file`: binary (`.webm`, `.wav`, `.mp3`, `.m4a`, tối đa 15MB)
  - `input_mode`: `"audio_chunk" | "audio_file"`
  - `consent_confirmed`: `"true"`
- Response `200`:
```json
{
  "skipped_silence": false,
  "transcript_snippet": "Alo tôi bên bệnh viện...",
  "alert": { "...AlertPayload Pha 1..." }
}
```
> **Lưu ý tiết kiệm quota API free:** Nếu STT trả về rỗng / im lặng → trả `skipped_silence: true` và **KHÔNG gọi LLM**.

### 3.6. Gửi Ảnh chụp màn hình (tin nhắn / lệnh bắt giả / QR VNeID)
- `POST /api/sessions/{session_id}/analyze/image` (`multipart/form-data`)
- Form fields:
  - `file`: binary (`.png`, `.jpg`, `.jpeg`, `.webp`, tối đa 10MB)
  - `consent_confirmed`: `"true"`
- Response `200`: trả về `extracted_summary` + `alert` (`AlertPayload` Pha 1).

### 3.7. Lấy danh sách 4 kịch bản Demo 1 chạm (cho BGK)
- `GET /api/demo/scenarios`
- Response `200`: danh sách 4 kịch bản đa lượt (mỗi kịch bản gồm 2–3 lượt thoại gửi tuần tự qua `POST /analyze/text` thật — **không dùng kết quả dựng sẵn**):
  1. `scam_accident`: Báo con bị tai nạn cấp cứu đòi chuyển tiền gấp (`Insufficient` → `Suspicious` → `High Risk` + Safety Check-in)
  2. `scam_police_evasion`: Mạo danh công an nói vòng né từ khóa (`High Risk`)
  3. `legit_teacher_or_bank`: Giáo viên báo con sốt mời đến đón / Ngân hàng hợp lệ (không báo nhầm `High Risk`)
  4. `insufficient_info`: Cuộc gọi ngắn thiếu dữ kiện (`Insufficient Evidence`)

### 3.8. Lịch sử tối thiểu & Xóa dữ liệu (Quyền riêng tư)
- `GET /api/sessions/{session_id}/report` → trả báo cáo sau phiên (thời gian, danh sách rule kích hoạt, nguồn, bằng chứng tối thiểu đã che PII, khuyến nghị).
- `DELETE /api/sessions/{session_id}` → xóa sạch toàn bộ dữ liệu phiên, history và ngắt WebSocket.

---

## 4. WebSocket Events (`ws://.../ws/{session_id}?role=protected|guardian&client_id=...`)

### 4.1. Server → Client Events

| `type` | Người nhận | `payload` chính | Ý nghĩa |
|---|---|---|---|
| `presence_update` | Cả 2 | `{ protected_online, guardians: [{id, name}] }` | Hiển thị trạng thái *"Đang bảo vệ · N người thân đã kết nối"* |
| `pipeline_status` | Cả 2 | `{ turn_index, status }` | Cập nhật 6 bước trạng thái UI |
| `timeline_turn` | Cả 2 | `{ turn_index, masked_snippet, risk_level, triggered_rule_ids, timestamp }` | Thêm 1 mốc vào **Multi-turn Risk Timeline** |
| `alert_phase1` | Guardian (và Protected nếu mức thấp/log) | `AlertPayload (phase: 1)` | Bật cảnh báo ngay lập tức + đếm ngược `timeout_fallback_seconds` |
| `alert_phase2` | Guardian | `AlertPayload (phase: 2)` | Cập nhật giải thích 5 mục chi tiết |
| `guardian_intervention` | Protected + các Guardian khác | `{ kind: "safety_checkin" \| "support_message", guardian_name, message, timestamp }` | Hiện thẻ xanh **"Con bạn vừa xác nhận ĐANG AN TOÀN lúc HH:MM"** hoặc thẻ hỗ trợ tối giản; **hủy timer Timeout Fallback** |
| `timeout_fallback_triggered` | Protected + Guardian | `{ alert_id, reason: "no_guardian_response", fallback_card: { title, message, official_action } }` | Sau 20s không có guardian nào phản hồi (hoặc 0 guardian online) → tự bật thẻ cảnh báo hạ cánh an toàn trên máy Protected User |
| `session_ended` | Cả 2 | `{ reason: "user_stopped" \| "deleted" }` | Dừng phiên & xóa dữ liệu |

### 4.2. Client → Server Events

| `type` | Người gửi | `payload` | Ý nghĩa |
|---|---|---|---|
| `send_safety_checkin` | Guardian | `{ alert_id, guardian_name, note?: "Con đang ở trường, hoàn toàn an toàn!" }` | Bấm nút **"Tôi đang an toàn"** (hủy Timeout Fallback, broadcast `guardian_intervention`) |
| `send_support_message` | Guardian | `{ alert_id, guardian_name, message }` | Gửi tóm tắt tối giản không phán xét về máy người được bảo vệ (hủy Timeout Fallback) |
| `stop_session` | Protected | `{}` | Nút dừng phiên bảo vệ bất cứ lúc nào |

---

## 5. Quy tắc Fallback API Free (bắt buộc ở Backend)

1. **STT:** Ưu tiên **Groq `whisper-large-v3-turbo`** → nếu lỗi/rate-limit, fallback sang **Gemini Audio (`gemini-2.5-flash-lite`)**.
2. **LLM Text Extraction & Phase 2 Guidance:** Ưu tiên **Gemini `gemini-2.5-flash`** → nếu gặp `429`/timeout (>8s), tự động fallback sang **`gemini-2.5-flash-lite`** → backup cuối **Groq `llama-3.3-70b-versatile`**.
3. **LLM Vision (ảnh chụp màn hình):** **Gemini `gemini-2.5-flash`** → fallback **`gemini-2.5-flash-lite`**.
4. **Pha 2 Timeout Guard:** Nếu LLM tạo giải thích 5 mục quá 10 giây hoặc lỗi → bỏ qua Pha 2, giữ nguyên Pha 1 deterministic (không bao giờ crash request).
