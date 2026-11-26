# Proposal: "Người Thân Trong Lưới"

**Cuộc thi:** MoMo Tech Contest 2026 — "Imagine the Future Workspace (Human Centered. AI Powered)"
**Chủ đề:** Chống lừa đảo (trọng tâm — đề bài nêu trực tiếp "cảnh báo cuộc gọi lừa đảo"), kết hợp Trợ lý AI
**Đội:** 2 người · **Đăng ký đội:** trước 27/11/2026 · **Nộp sản phẩm:** trước 3/12/2026

---

## 1. Tóm tắt 1 trang

**Người bị thao túng trong một cuộc gọi lừa đảo khó đủ tỉnh táo tự kiểm chứng thông tin một mình dưới áp lực tâm lý — kẻ gian đang ở đầu dây bên kia. Và người thân của họ không biết chuyện đang diễn ra.**

**"Người Thân Trong Lưới"** là **trạm xác minh gia đình đa kênh** đưa **người thứ hai — người thân được chỉ định** — vào đúng khoảnh khắc đó, trang bị cho họ kết luận **có nguồn, kiểm tra được** và hành động can thiệp cụ thể:

- **Người được bảo vệ** dùng **Web App** (chạy trực tiếp trên trình duyệt PC hoặc điện thoại, không cần cài app), hỗ trợ **đa kênh đầu vào hợp pháp** vào cùng một pipeline: (1) **1 chạm "Nghe giúp tôi" (Live Mic / loa ngoài)** cắt đoạn 5–8s gửi STT theo thời gian thực; (2) **upload ảnh chụp màn hình** (lệnh bắt giả, QR VNeID, tin nhắn đe dọa) qua LLM Vision; (3) **upload file ghi âm** (VD: file ghi âm gốc trên máy) hoặc **nhập/dán transcript**. **Desktop Companion** (Windows, system loopback + microphone) là adapter P1 tùy chọn, không phải điều kiện để BGK dùng thử.
- Pipeline lũy tiến theo lượt thoại: **audio / ảnh / text → STT tiếng Việt (nếu audio) hoặc Vision (nếu ảnh) → LLM trích xuất dữ liệu có cấu trúc (kèm `confidence` & trích dẫn) → bộ máy Rule Engine 2 tầng có nguồn → đánh giá rủi ro 3 trạng thái lũy tiến theo timeline → cảnh báo hai pha qua WebSocket về Family Dashboard** của vòng người thân (Multi-Guardian), kèm cơ chế **Timeout Fallback tại chỗ sau ~20 giây** nếu không có người thân nào phản hồi.
- Người thân nhận 1 chạm gửi **bản tóm tắt tối giản, không phán xét** về phía người đang nghe ("người nhà bạn muốn xác minh cùng — gọi số này"), hoặc bấm **"Tôi đang an toàn"** (*Safety Check-in* có timestamp) khi kẻ gian bịa chuyện người thân gặp tai nạn/cấp cứu — phá vỡ kịch bản thao túng ngay lập tức. Sau phiên: **báo cáo hỗ trợ xác minh** — "N rule kích hoạt (kèm nguồn + bằng chứng trích xuất)" — hỗ trợ trình báo (không phải chứng cứ pháp lý: nội dung do AI trích xuất).

**3 điểm khác biệt cốt lõi:**

1. **Lưới gia đình hai chiều & Bảo vệ 3 lớp, không phải "app đơn lẻ của nạn nhân":** ai dùng app vừa được bảo vệ, vừa có thể canh người khác (con canh ba mẹ; ba mẹ canh con "nhận việc online"). Đặc biệt với kịch bản **báo người thân tai nạn/cấp cứu**, AI tự phân tích giỏi đến đâu cũng không biết người thân có đang gặp nạn thật hay không — **chỉ chính người thân trong lưới mới xác nhận được "Tôi đang an toàn" trong vài giây**. Khi người thân bận/đi học/ngủ, hệ thống hỗ trợ **nhiều người thân dự phòng (Multi-Guardian)** và **tự động hạ cánh an toàn tại chỗ sau ~20s (Timeout Fallback)** để không bao giờ bỏ mặc nạn nhân.
2. **Kết luận có nguồn, kiểm tra được & chống bỏ lọt:** LLM chỉ trích xuất kèm `confidence` và `quote` nguyên văn; **Rule Engine 2 tầng deterministic có phiên bản** (Tầng 1: 12 Entity Rule có nguồn; Tầng 2: Partial/Behavioral Guardrail để không bỏ lọt khi STT/LLM khuyết 1 trường) đánh giá **3 trạng thái** (`High Risk` / `Suspicious` / `Insufficient Evidence`) — không bao giờ kết luận "an toàn". "Quy trình thật quyết định, AI làm thông dịch."
3. **Đầu ra hướng đến hành động:** cảnh báo hiển thị diễn biến rủi ro theo từng lượt thoại, rule kích hoạt, bằng chứng, nguồn đã xác minh và hướng xác minh độc lập.

- **Web-first, BGK tự dùng thử trực tiếp:** link công khai mở được ngay trên PC/mobile; mở nhanh 2 vai (hoặc nhiều tab người thân); hỗ trợ nói trực tiếp qua Live Mic, upload ảnh/audio/text, và 4 nút kịch bản demo chạy lũy tiến qua pipeline thật.

> **Câu chốt về nền tảng:** Apple và Google siết chặt quyền thu âm cuộc gọi nền của app bên thứ ba trên iOS/Android. Vì vậy **pipeline phân tích + vòng can thiệp gia đình là sản phẩm**, kênh thu đầu vào là lớp linh hoạt: MVP chứng minh trọn bộ pipeline hợp pháp ngay trên Web/Mobile Browser (Live Mic loa ngoài + ảnh chụp tin nhắn/lệnh giả + file ghi âm + transcript); mở rộng bằng tích hợp SDK VoIP/họp trực tuyến, file ghi âm gốc của OS (iOS 18+), và tích hợp điểm chuyển tiền Fintech (MoMo).

## 2. Vấn đề & cơ sở (số liệu cho slide, đã ghi nguồn)

- Thiệt hại do lừa đảo công nghệ tại VN: 2024 ước tính ~18.900 tỷ đồng (Nhân Dân); 2025: 6.000–8.000 tỷ tùy nguồn (SGGP, VOV) → trình bày là khoảng, không gộp.
- 2020–2025: 24.295 vụ, gần 40.000 tỷ (HTV). **Mạo danh công an = thủ đoạn phổ biến nhất 2025** (NCA).
- **89% nạn nhân đã cảnh báo người thân nhưng chỉ 45,69% báo cơ quan chức năng (NCA) — và cảnh báo đó diễn ra SAU khi bị lừa.** Người thứ hai là tài nguyên an toàn số 1, nhưng hiện không có công cụ đưa họ vào cuộc *trong lúc sự việc diễn ra*.
- Nghiên cứu cảnh báo chồng lớp (The Behaviouralist): bank + platform cùng cảnh báo → người dùng bỏ qua nhiều hơn 37% → sản phẩm **không thêm cảnh báo vào người đang nghe**; cảnh báo đi về người canh, hành động đi qua kênh tin cậy.
- Khoảng trống (kiểm tra tháng 11/2026): nTrust kiểm tra *nhận dạng* (số, link, STK) bằng CSDL; cảnh báo ngân hàng/MoMo xuất hiện *tại giao dịch*; **chưa tìm thấy** sản phẩm nào đưa *người thân* vào loop với kết luận có nguồn khi hội thoại đang diễn ra. (Slide giữ đúng từ "chưa tìm thấy".)
- Số liệu "bắt cóc online 50 vụ" chưa xác nhận được báo cáo gốc → **không đưa vào slide**.

## 3. Đối tượng người dùng

### 3.1. Người được bảo vệ (Protected User)
Người tham gia cuộc gọi trực tuyến ít kinh nghiệm nhận diện lừa đảo (người lớn tuổi là nhóm rủi ro cao nhất; nhưng ai cũng có thể là nạn nhân). Nhu cầu: được bảo vệ khi đang gọi; không phải tự phân tích; chủ động kiểm soát việc thu âm và chia sẻ.

### 3.2. Người thân được chỉ định (Trusted Guardian)
Con cái, vợ/chồng, hoặc bất kỳ ai được ủy quyền. Nhu cầu: nhận cảnh báo đúng lúc; hiểu *vì sao* (rule + nguồn); có hướng dẫn can thiệp; xem được trạng thái mà **không đọc toàn bộ nội dung riêng tư** của cuộc hội thoại.

**Thiết kế hai chiều:** người thân được cấu hình trong phiên Web bằng mã mời/ghép cặp; protected user và guardian dùng cùng pipeline, cùng rule. Không tuyên bố có cơ chế pairing hoàn chỉnh cho đến khi được triển khai.

## 4. Cách hoạt động — 2 bề mặt, luồng xử lý 7 bước (Web MVP)

BỀ MẶT A — WEB APP (người được bảo vệ, trình duyệt PC/mobile): mở phiên → 1 chạm Live Mic (loa ngoài) hoặc upload ảnh chụp màn hình / file audio / nhập transcript → xem diễn biến rủi ro theo lượt thoại, thẻ xác nhận từ người thân, hoặc thẻ cảnh báo dự phòng (Timeout Fallback).

BỀ MẶT B — FAMILY DASHBOARD (vòng người thân — Multi-Guardian, web deploy công khai): nhiều người thân cùng kết nối mã phiên qua WebSocket → xem diễn biến rủi ro, rule/nguồn/evidence → bấm **"Tôi đang an toàn"** hoặc gửi hỗ trợ về màn hình người được bảo vệ.

DESKTOP COMPANION (Windows, P1 tùy chọn): system loopback + microphone → cùng pipeline backend; không phải MVP gate.

1. **Khởi động:** người dùng tự mở phiên bảo vệ (hoặc mở nhanh qua nút ghép cặp); cấp quyền mic nếu dùng Live Mic (`MediaRecorder` cắt đoạn 5–8s), hoặc upload ảnh chụp tin nhắn/lệnh giả, file audio, nhập transcript. Trạng thái thu hiển thị liên tục + nút dừng. Browser không tự phát hiện cuộc gọi và không thu âm cuộc gọi di động chạy nền.
2. **Phân tích đa kênh & lũy tiến:** audio Live Mic/upload → STT tiếng Việt theo từng đoạn; ảnh chụp màn hình → LLM Vision trích xuất trực tiếp; transcript → LLM trực tiếp. Các lượt thoại nối tiếp nhau được cộng dồn ngữ cảnh theo phiên để tạo **Multi-turn Risk Timeline** (`Insufficient Evidence` → `Suspicious` → `High Risk`). LLM chỉ trích xuất cấu trúc kèm `confidence` và `quote` nguyên văn, không tự kết luận.
3. **Đánh giá (Rule Engine 2 tầng):**
   - **Tầng 1 (12 Entity Rule có nguồn/phiên bản):** đủ điều kiện → trả `High Risk` / `Suspicious` kèm evidence và nguồn đã xác minh.
   - **Tầng 2 (Partial / Behavioral Guardrail):** khi STT/LLM bị khuyết 1 trường nhưng vẫn có dấu hiệu rủi ro rõ (VD: giục gấp + bí mật, hoặc báo tai nạn + đòi tiền) → đẩy lên `Suspicious` kèm hướng dẫn xác minh thay vì bỏ lọt xuống `Insufficient Evidence`.
4. **Cảnh báo hai pha:** Pha 1 gửi ngay risk state + rule + evidence + nguồn đã xác minh + hành động cơ bản theo template deterministic; Pha 2 cập nhật giải thích/hướng dẫn chi tiết sau, không chặn cảnh báo nếu LLM timeout.
5. **Can thiệp 3 lớp (Multi-Guardian + Safety Check-in + Timeout Fallback):**
   - **Lớp 1 (Multi-Guardian & Safety Check-in):** nhiều người thân (VD: con + vợ/chồng) có thể cùng join 1 mã phiên qua WebSocket. Riêng khi Rule #10 (**báo người thân tai nạn/cấp cứu**) kích hoạt, dashboard hiện nút nổi bật **"Tôi đang an toàn"** → đẩy ngay thẻ xác nhận có timestamp về màn hình người nghe để phá vỡ hoảng loạn.
   - **Lớp 2 (Timeout Fallback tại chỗ — chạy thật trong MVP):** sau **~20 giây** kể từ lúc phát cảnh báo `High Risk` nếu **không có người thân nào phản hồi** (hoặc không có guardian nào đang online), màn hình người được bảo vệ **tự động hiện thẻ cảnh báo tối giản tại chỗ** (1 câu chốt + hướng dẫn gọi số chính thức), tuyệt đối không suy ra tai nạn là thật và không bao giờ bỏ mặc nạn nhân.
   - **Lớp 3 (Roadmap Mobile/MoMo):** Critical Push Notification (xuyên chế độ im lặng) + SMS dự phòng + tín hiệu bối cảnh (*Passive Presence*).
6. **Trạng thái UI:** Đã nhận input → Đang xử lý STT/Vision → Đang trích xuất dấu hiệu → Đang đối chiếu quy tắc → Đã gửi cảnh báo (đếm ngược chờ người thân / đã chuyển sang cảnh báo tại chỗ) → Đang hoàn thiện hướng dẫn.
7. **Lịch sử:** lưu dấu hiệu/rule/nguồn/khuyến nghị tối thiểu; audio/ảnh/transcript đầy đủ không lưu mặc định; cho phép xóa.

**Chế độ dự phòng chính thức:** nhập transcript hoặc upload audio/ảnh (người upload xác nhận có quyền xử lý) → cùng pipeline/cảnh báo; file không lưu mặc định, có nút xóa.


## 5. Kiến trúc kỹ thuật

| Thành phần | Ưu tiên / công nghệ | Vai trò |
|---|---|---|
| Web App hai vai (Multi-Guardian) | **P0** — React + TypeScript | Protected User (Risk Timeline + Timeout Fallback) + Family Dashboard (Safety Check-in); deploy public |
| Backend | **P0** — FastAPI + WebSocket | Room đa người thân, timeout escalation, pipeline hai pha và history tối thiểu |
| Transcript & Vision pipeline | **P0** — LLM Extraction (Text + Vision) + Python Rule Engine 2 tầng | Text/ảnh → extraction kèm `confidence`/`quote` → quyết định deterministic có nguồn + partial guardrail |
| Live Mic & Audio STT | **P0** — Web `MediaRecorder` (chunk 5–8s) + STT API tiếng Việt | Nói trực tiếp (loa ngoài/mic) hoặc upload audio → STT → cùng rule/alert pipeline |
| Desktop Companion/System Loopback | **P1 / optional** — Electron + WASAPI | Adapter Windows, chỉ demo nếu còn thời gian sau khi Web MVP hoàn chỉnh |
| Critical Push / SMS / Passive Presence | Roadmap | Không cần mở tab/app liên tục ở bản thương mại |

## 6. Bộ rule khởi điểm (12 rule — giữ ở 12, không mở rộng trong cuộc thi)

**Tư duy:** "hành vi X → kích hoạt **dấu hiệu rủi ro Y**, cần xác minh theo nguồn Z" — không phải "hành vi X → chắc chắn lừa đảo". Mỗi rule gắn với **điều kiện kích hoạt + bằng chứng cần có + mức độ + nguồn + ngày xác minh + phiên bản**; mỗi rule có positive / negative / insufficient test riêng.

| # | Dấu hiệu kích hoạt | Hành vi cần xác minh | Nguồn |
|---|---|---|---|
| 1 | Người tự xưng cơ quan chức năng (CA/VKS/Tòa) + yêu cầu chuyển tiền, cung cấp OTP, cài app không rõ nguồn gốc, hoặc ra lệnh giữ bí mật với gia đình | Dấu hiệu nghi vấn mạo danh, cần xác minh qua kênh liên hệ chính thức (không loại trừ CA có thể gọi điện trong nghiệp vụ thông thường) | ✅ cảnh báo CA 9–10/2026 |
| 2 | Đòi chuyển tiền vào TK cá nhân ("an toàn", "đông đá") | Tiền vào TK cá nhân thay vì kênh chính thống → dấu hiệu, cần xác minh kênh chính chủ | ✅ (kèm #1) |
| 3 | Đưa link/QR VNeID không chính thức, yêu cầu tải app lạ | Link không phải vneid.gov.vn / app ngoài hệ thống → dấu hiệu, kiểm tra qua app + web chính chủ | ✅ Bộ CA 27/10/2026 |
| 4 | Tự xưng thuế + đòi chuyển khoản cá nhân | Thuế không thu qua TK cá nhân → xác minh qua số/địa chỉ cơ quan chính chủ | ✅ CA Phú Thọ 10/2026 |
| 5 | Tự xưng ngân hàng + đòi OTP/mật khẩu/cài app ngoài hệ thống | Không bao giờ giao OTP/mật khẩu cho người tự xưng; phân biệt OTP giao dịch với OTP đăng nhập | ✅ 7/2026 |
| 6 | Đòi "chuyển tiền thử" vào TK lạ để "đối soát" | Dấu hiệu đối soát giả — xác minh kênh chính chủ trước khi chuyển | ⚠️ cần chốt URL gốc |
| 7 | Đòi đặt cọc vào TK cá nhân "cửa hàng" | Kiểm tra kênh thanh toán chính thức của sàn; không phải mọi TMĐT cùng cơ chế | ⚠️ (điều khoản sàn) |
| 8 | Bưu nhân đòi phí trước / mở kiện thay / dọa "bom", kèm link thanh toán lạ | Phí/link không được xác nhận qua kênh COD/hãng thật → dấu hiệu | ⚠️ (CA địa phương) |
| 9 | "Việc online": phí gia nhập/đặt cọc + cam kết lợi nhuận + đòi tiền trước | Kết hợp nhiều dấu hiệu (không kết luận mọi khoản phí): phí bất thường + cam kết + chuyển trước | ⚠️ (dòng cảnh báo 2024–26) |
| 10 | Tự xưng bệnh viện/bác sĩ/giáo viên báo **người thân tai nạn/cấp cứu** + đòi chuyển tiền gấp vào TK cá nhân hoặc ngăn xác minh | Bệnh viện không thu viện phí cấp cứu qua TK cá nhân qua điện thoại; kích hoạt **Safety Check-in ("Tôi đang an toàn")** cho người thân + hướng dẫn gọi số chính thức của trường/bệnh viện (KHÁC với giáo viên gọi báo con sốt, mời đến đón không đòi tiền) | ⚠️ (Bộ CA / Sở GD&ĐT / bệnh viện lớn — chốt URL gốc) |
| 11 | Tổng hợp: giục gấp + lệnh bí mật + đòi tiền vào TK cá nhân (trọng số: 1/1/1, đủ 2/3) | Nâng mức cảnh báo, bất kể thực thể tự xưng | rule nội bộ (nghiên cứu hành vi) |
| 12 | Người gọi **ép buộc/ngăn cản** xác minh độc lập, kèm yêu cầu chỉ dùng số điện thoại/link do chính họ cung cấp | Dấu hiệu cô lập nạn nhân (KHÁC với việc đưa số công khai để người nghe tự kiểm tra — không phải dấu hiệu lừa) | ⚠️ (hướng dẫn ngành) |

**Cách tính Rule #11 (ghi rõ trong code + slide):**
- Ba dấu hiệu: A = giục gấp/đe dọa thời hạn, B = lệnh bí mật với gia đình, C = đòi tiền vào TK cá nhân — **trọng số bằng nhau (1/1/1), kích hoạt khi đủ 2/3**.
- Không cho LLM tự suy ra dấu hiệu: mỗi dấu hiệu phải có **bằng chứng trích xuất trực tiếp** (không suy ngầm từ ngữ cảnh chung chung); thiếu dữ kiện (VD: chưa rõ tiền chuyển vào đâu) → dấu hiệu đó = missing, không tính.
- #11 **không tự nâng lên High Risk một mình** — cần kết hợp ít nhất 1 rule thực thể khác (#1–#10) để lên High Risk; nếu chỉ có #11 → Suspicious + "xác minh kênh chính chủ".

**Quy tắc làm việc:** 6 rule đang ⚠️ (#6–#10, #12). Ngày đầu chốt URL gốc + ngày ban hành cho từng nguồn; nếu chưa xác minh được thì giữ trạng thái red flag, không trích dẫn như nguồn đã kiểm chứng. Đây là việc tài liệu, không phải mốc dừng toàn bộ sản phẩm.

**Mỗi rule kèm 3 test case:** positive (mạo danh CA đòi "TK an toàn" → kích hoạt), negative (NH thật gọi nhắc OTP đăng nhập, không đòi chuyển tiền → không High Risk), insufficient (thiếu bằng chứng → "chưa đủ dữ kiện, xác minh kênh chính chủ").

## 7. Vì sao AI là thành phần cốt lõi (đáp ứng yêu cầu đề bài)

- LLM hiểu nội dung tiếng Việt đa phương thức (cả **text/audio** lẫn **ảnh chụp màn hình** lệnh bắt giả, QR VNeID, tin nhắn đe dọa) kể cả khi kẻ gian "nói vòng": "để tránh tài sản bị phong tỏa, chuyển toàn bộ số dư sang tài khoản chúng tôi cung cấp để đối chiếu" hoặc "cháu đang trong phòng mổ nguy kịch, anh chuyển tạm ứng vào số tài khoản bác sĩ trực để kịp làm thủ tục" → nhận diện **ý định** (`claimed_identity` gồm cả `benh_vien_bac_si`/`truong_hoc_giao_vien`, `claimed_emergency_target`, `requested_action`, `payment_destination`, `urgency`, `secrecy_instruction`, kèm `confidence` và `raw_red_flags`/`quote`), không phải từ khóa. Test đối kháng (biến thể né từ khóa, §9) chứng minh điều này bằng số đo thật.
- LLM sinh **đầu ra can thiệp 5 mục** cho người thân ở Pha 2 (không chung chung, không chặn cảnh báo Pha 1): (1) vì sao tình huống đáng ngờ; (2) dấu hiệu đã xuất hiện (trích evidence); (3) việc cần làm NGAY BÂY GIỜ; (4) xác minh qua kênh nào (số/web chính chủ của đúng loại thực thể bị giả mạo); (5) vì sao **không** dùng số/link người gọi cung cấp.
- Phần **quyết định** do Rule Engine 2 tầng deterministic đảm nhận → nhất quán, trích dẫn, phiên bản, có tầng Partial/Behavioral Guardrail chống bỏ lọt khi STT/LLM khuyết 1 trường, "đơn vị vận hành đứng tên được câu trả lời" — điều chatbot tự do không làm được.

**Ví dụ minh họa (cách xử lý, không phải kết quả kiểm thử đã đạt):**

Đoạn hội thoại đầu vào (STT): *"Tôi bên cơ quan điều tra. Tài khoản của anh đang liên quan đến một vụ án. Anh cần chuyển tiền vào tài khoản an toàn để xác minh và tuyệt đối không được nói với gia đình."*

LLM trích xuất (JSON):
```json
{
  "claimed_identity": "co_quan_dieu_tra",
  "requested_action": "chuyen_tien",
  "payment_destination": "tai_khoan_ca_nhan",
  "urgency": true,
  "secrecy_instruction": true,
  "evidence": ["doi chuyen tien vao TK ca nhan", "lenh giu bi mat voi gia dinh"]
}
```
Rule engine → Rule #1 (mạo danh CA + đòi tiền), #2 (TK cá nhân), #11 (giục + bí mật, đủ 2/3) kích hoạt → **High Risk**. Cảnh báo người thân kèm nguồn + hành động: "gọi lại số công an chính chủ để xác minh, không chuyển tiền vào TK cá nhân, không click link."

## 8. Quyền riêng tư (điểm bán, 5 nguyên tắc)

1. **Chủ động đồng ý:** phiên Web chỉ chạy khi người dùng bật; mic chỉ hoạt động sau khi trình duyệt cấp quyền, trạng thái thu hiển thị liên tục và nút dừng luôn có; người thân mặc định chỉ nhận tín hiệu + rule + hành động (không thấy transcript đầy đủ). Upload cần xác nhận quyền xử lý; chi tiết bằng chứng chỉ chia sẻ tối thiểu theo consent.
2. **Thu thập tối thiểu:** chỉ xử lý audio/text người dùng chủ động cung cấp trong phiên; browser mic không đồng nghĩa thu được audio cuộc gọi; không ghi âm hoạt động máy.
3. **Bảo vệ dữ liệu:** không lưu audio theo mặc định; không lưu transcript đầy đủ theo mặc định; che thông tin định danh trước khi gửi LLM khi không cần; không huấn luyện lại mô hình bằng dữ liệu người dùng; người dùng xóa được lịch sử và thu hồi quyền chia sẻ.
4. **Mô hình "canh" là sự đồng ý:** protected user chủ động ghép cặp/ủy quyền guardian cụ thể trong phiên Web — không phải nghe lén. Không xin quyền tài khoản ngân hàng, không đọc chat.
5. **Minh bạch nhà cung cấp AI:** công bố rõ nội dung (văn bản đã che thông tin nhạy cảm) đi qua API STT/LLM, thời gian lưu trữ theo chính sách nhà cung cấp; rà soát theo Luật Bảo vệ dữ liệu cá nhân (hiệu lực 01/01/2026).

## 9. Kiểm thử & đánh giá (không thổi phồng)

**Bộ dữ liệu mô phỏng — 70 tình huống transcript (đánh giá LLM + Rule Engine):**

| Nhóm | Số lượng |
|---|---:|
| Kịch bản lừa đảo cơ bản (mạo danh CA, báo tai nạn người thân, NH, thuế, VNeID, việc làm, TMĐT) | 10 |
| Biến thể né từ khóa (10 kịch bản gốc × 3 cách viết lại né từ khóa = 30) | 30 |
| Kịch bản hợp lệ (NH, shipper, thuế, thân quen thật) — kiểm tra báo nhầm | 20 |
| Kịch bản thiếu thông tin (Insufficient Evidence) | 10 |

**Tập audio riêng (không gộp vào 70 transcript):** 10–15 bản ghi có sự đồng ý, do thành viên đội tự đóng vai hoặc nguồn được phép dùng; giọng Việt, nhiễu và một số chồng giọng nếu có thể ghi sạch. Dùng để đo STT (so transcript với bản chuẩn) và processing/alert latency P50/P95. Đây là kiểm tra pipeline audio, không phải thử nghiệm với gia đình/người dùng thật.

**Tránh data leakage (quan trọng, ghi trong slide):**
- Bộ 70 tình huống **tách khỏi** dữ liệu dùng để xây rule và prompt — không "điều chỉnh prompt rồi đo lại trên chính bộ đó".
- 30 biến thể + 10 kịch bản gốc cùng nguồn nội dung → chỉ chứng minh xử lý được **biến thể diễn đạt**, chưa phải tổng quát hóa trên kịch bản lừa đảo mới → slide phải khai báo điều này, không claim "hệ thống hiểu mọi kịch bản".
- Trước khi dùng làm holdout, khóa bộ 70 và không tune prompt/rule trên các item này; nếu đã dùng để phát triển, báo cáo là development set, không gọi là test holdout.
- Mỗi tình huống có **hai người kiểm tra nhãn độc lập**; xử lý bất đồng trước khi chấm.
- Báo cáo kết quả riêng theo từng nhóm (lừa đảo cơ bản / biến thể / hợp lệ / thiếu thông tin); tập audio riêng chỉ đánh giá STT/latency, không gộp accuracy.
- Trên 20 hợp lệ: báo cả số High Risk, Suspicious và Insufficient Evidence (mức độ thận trọng).

**Chạy song song 2 hệ thống, ghi số đo thật:** (1) baseline từ khóa, (2) LLM extraction + rule engine. Đây là giả thuyết cần kiểm chứng, không phải target cam kết; báo cáo Precision/Recall/FPR thực tế theo nhóm. Không đưa các con số kỳ vọng vào slide như kết quả đạt được.

| Chỉ số | Ý nghĩa | Cách đo |
|---|---|---|
| Precision / Recall / False Positive Rate | Chất lượng phát hiện (trên 20 hợp lệ: không case nào High Risk) | 70 tình huống §trên |
| Rule Evidence Accuracy | Rule kích hoạt khớp bằng chứng | 70 tình huống |
| STT Quality | Chất lượng trên 10–15 audio riêng, gồm giọng Việt/nhiễu/chồng giọng nếu thu được | Transcript so với bản chuẩn |
| **Processing latency** | Thời gian xử lý audio sau khi file/đoạn kết thúc | 10–15 audio; P50 + P95 |
| **Alert latency** | Từ khi dấu hiệu xuất hiện trong input đến khi dashboard người thân nhận cảnh báo | Kịch bản pipeline thật; P50 + P95, tách transcript/audio khi đủ mẫu |
| **Error Analysis (3 nguồn lỗi)** | Phân tách tỷ lệ lỗi/bỏ lọt do **STT**, do **LLM trích xuất**, hay do **Rule Engine** | Toàn bộ case lỗi trên 70 transcript + 10–15 audio |

**Khung window can thiệp (slide + trả lời phản biện):** giá trị "can thiệp trong cuộc gọi" không đồng nghĩa cảnh báo tức thì; mục tiêu là cảnh báo đủ sớm để người thân hỗ trợ xác minh trước hành vi khó đảo ngược. Đây là giả thuyết sản phẩm cần đo, không đảm bảo cho mọi tình huống. Báo P50/P95 và độ trễ thực tế; không tuyên bố đã ngăn chuyển tiền nếu chỉ đo trên kịch bản mô phỏng.

**Không có user trial gia đình trong critical path 9 ngày.** Nếu sau khi MVP ổn có usability walkthrough nội bộ, ghi rõ số người, đồng ý và giới hạn; không suy rộng thành hiệu quả thực tế.

## 10. Demo — 2 bề mặt riêng biệt

### 10.1. Video 3 phút — sản phẩm chạy thật, Web-first
Hai vai trên hai tab/thiết bị; không yêu cầu BGK cài Desktop Companion.

| Thời lượng | Cảnh |
|---|---|
| 0:00–0:30 | Mở link Web App ở hai tab/thiết bị: vai người được bảo vệ + Family Dashboard (ghép cặp tự động); chọn Live Mic (loa ngoài) hoặc kịch bản đa lượt / upload ảnh tin nhắn |
| 0:30–1:30 | Diễn biến lũy tiến theo lượt thoại (Multi-turn Risk Timeline): Lượt 1 (`Insufficient Evidence`) → Lượt 2 (`Suspicious`) → Lượt 3 (**`High Risk`**). Audio qua STT / ảnh qua Vision → LLM trích xuất → Rule Engine 2 tầng → cảnh báo Pha 1 **được backend sinh thật** qua WebSocket, không dùng JSON dựng sẵn |
| 1:30–2:15 | Người thân nhận cảnh báo, xem dấu hiệu + khuyến nghị xác minh; bấm **"Tôi đang an toàn"** (nếu kịch bản báo tai nạn) hoặc **"Gửi hỗ trợ"** → thẻ xác nhận có timestamp hiện tức thì trên tab người được bảo vệ; kèm 1 cảnh ngắn cho thấy **Timeout Fallback tại chỗ** khi người thân không phản hồi |
| 2:15–3:00 | Hiện báo cáo tối thiểu/lịch sử, bảng số đo thật + Error Analysis. Desktop Companion/WASAPI chỉ là cảnh phụ nếu kịp làm |

**Chỉ kể MỘT hướng** (con canh ba mẹ — đúng số liệu VN 2025; có thể chọn kịch bản **báo con tai nạn cấp cứu** làm điểm nhấn Safety Check-in hoặc **mạo danh công an** làm kịch bản chính). Hướng ngược (ba mẹ canh con "việc online" bị đòi cọc) = slide khả năng + roadmap, không vào video.

### 10.2. Test account web (bắt buộc "BGK truy cập trực tiếp, không phụ thuộc local")
- Link công khai mở thẳng Web App; hỗ trợ nút mở nhanh 2 vai (kèm mã ghép cặp tự động, hỗ trợ nhiều tab người thân — Multi-Guardian) trên trình duyệt PC hoặc điện thoại, không cần cài app.
- **4 nút kịch bản demo 1 chạm chạy lũy tiến theo lượt thoại** (gửi qua **cùng pipeline backend thật**, không dùng JSON dựng sẵn): (1) **báo người thân tai nạn/cấp cứu** đòi chuyển tiền gấp → `Insufficient Evidence` → `Suspicious` → **`High Risk`** + nút **Safety Check-in ("Tôi đang an toàn")**; (2) **mạo danh CA nói vòng né từ khóa** → **`High Risk`** + cảnh báo & can thiệp 2 chiều; (3) **cuộc gọi hợp lệ** (VD: giáo viên báo con sốt mời đến đón, hoặc ngân hàng gọi nhắc) → không báo nhầm High Risk; (4) **thiếu dữ kiện** → **`Insufficient Evidence`**.
- **Live Mic thật (P0):** BGK bật mic (`MediaRecorder` cắt đoạn 5–8s) nói trực tiếp vào laptop/điện thoại để kiểm chứng STT + pipeline sống; kèm upload **ảnh chụp màn hình** (tin nhắn/lệnh giả), **file audio** và **nhập transcript**.
- **Demo Timeout Fallback:** nếu BGK không bấm phản hồi ở tab Người thân (hoặc đóng tab Người thân), sau ~20 giây tab Người được bảo vệ tự động hiện thẻ cảnh báo hạ cánh an toàn tại chỗ.

### 10.3. Câu stand-in cho slide
> "Apple và Google siết chặt quyền thu âm cuộc gọi nền của app bên thứ ba. Vì vậy pipeline phân tích + vòng can thiệp gia đình là sản phẩm; MVP chứng minh trọn bộ luồng hợp pháp ngay trên Web/Mobile Browser (Live Mic loa ngoài + ảnh chụp tin nhắn/lệnh giả + file ghi âm + transcript) kèm bảo vệ 3 lớp. Mở rộng bằng tích hợp SDK VoIP, file ghi âm gốc của OS (iOS 18+) và điểm chuyển tiền Fintech (MoMo)."

## 11. Điểm yếu phải nói thẳng trong slide

1. Chưa có bằng chứng sản phẩm làm giảm thiệt hại thực tế (giới hạn tự nhiên của cuộc thi ngắn hạn).
2. MVP phụ thuộc độ trễ STT + LLM + mạng; đo processing/alert latency P50/P95 — không cam kết tức thì. Cơ chế Safety Check-in ("Tôi đang an toàn") phụ thuộc người thân có mặt/nhận cảnh báo kịp; khi không ai phản hồi sau ~20 giây, hệ thống tự chuyển sang **Timeout Fallback tại chỗ** (không suy ra tai nạn thật) — còn Critical Push/SMS và Passive Presence là roadmap thương mại.
3. Live Mic trên trình duyệt phụ thuộc quyền trình duyệt và cần bật loa ngoài khi nghe trên điện thoại (do iOS/Android chặn app bên thứ ba thu âm cuộc gọi nền); upload ảnh chụp tin nhắn/file ghi âm/transcript là kênh song song ổn định. Desktop Loopback là P1, không tự phát hiện cuộc gọi.
4. Sai số STT (giọng địa phương, tiếng ồn, hai người chồng giọng) và sai số LLM (trích xuất sai/bỏ sót) — Rule Engine 2 tầng (có Partial Guardrail) giúp giảm bỏ lọt nhưng không loại bỏ hoàn toàn; báo cáo minh bạch qua Error Analysis 3 nguồn lỗi.
5. Mạnh với mạo danh CA/NH/thuế/VNeID; yếu với lừa kết thân, đầu tư (rule #11 bù một phần).
6. Nội dung rule là của các cảnh báo chính thống (ghi công nguồn); điểm mới là **bộ máy kiểm tra có nguồn + đưa người thân vào loop + lưới hai chiều + test đối kháng**.
7. "Chưa tìm thấy sản phẩm tương tự" = kết quả kiểm tra tháng 11/2026, không phải khẳng định tuyệt đối.

## 12. Thành phần nộp (khớp 4 yêu cầu đề bài)

| Thành phần | Dạng nộp |
|---|---|
| **Sản phẩm** | **Web App công khai là sản phẩm MVP**: hai vai, demo account/session, nhập transcript + upload audio, browser mic nếu hỗ trợ. PDF 1 trang A4: link trực tiếp, cách mở hai vai, chạy demo và giới hạn đầu vào. Desktop Companion là adapter tùy chọn, không phải yêu cầu cài đặt của BGK |
| **Mã nguồn** | .zip toàn bộ source + README: cách chạy/deploy, công nghệ, **Tài sản có sẵn** (Điều 28.1), thư viện mã nguồn mở/API STT/LLM, quyền riêng tư, consent + xóa dữ liệu, giới hạn browser/provider, nguồn dữ liệu & căn cứ sử dụng (Điều 12.4) và công cụ AI đã dùng |
| **Slide** | Tối đa 10 trang theo thể lệ: (1) tên + tagline · (2) vấn đề + insight "người thứ hai" · (3) hai vai + lưới hai chiều · (4) giải pháp AI Protection + Trusted Intervention · (5) user journey web · (6) kiến trúc audio/text → STT nếu audio → LLM → rule · (7) khác biệt + giới hạn · (8) kết quả đo thật theo nhóm · (9) quyền riêng tư + điểm yếu · (10) tác động + roadmap (mobile/fintech chỉ roadmap) |
| **Video** | MP4 ≤3', luồng browser-first §10.1; desktop capture chỉ là shot phụ nếu hoàn thành |

## 13. Roadmap sau cuộc thi (1 slide)

1. **Triển khai Mobile hợp pháp (không vi phạm chính sách OS):** Không dựa vào thu âm cuộc gọi GSM chạy nền bị iOS/Android chặn; mở rộng qua **file ghi âm gốc của máy (iOS 18+)**, **phân tích ảnh chụp/tin nhắn đa phương thức**, **tích hợp SDK VoIP/tổng đài**, và kênh đánh thức **Critical Push Notification / SMS + Passive Presence** (*"Đang trong lịch học 8:00–11:00"*).
2. **Multi-platform protection:** cuộc họp online (Discord, Microsoft Teams…) — khớp chủ đề "Future Workspace".
3. **Fintech / Risk Operations:** Rule Engine có phiên bản có thể mở rộng thành công cụ cho đội Risk/Trust & Safety cập nhật rule, nguồn, ngày hiệu lực và test case mà không cần huấn luyện lại mô hình trích xuất. Không xây dashboard B2B trong MVP.
4. **Fintech integration (hệ sinh thái MoMo):** Kích hoạt *Family Check-in* ngay tại điểm phát sinh giao dịch chuyển tiền bất thường (số tiền lớn, TK lạ lần đầu) — nơi ví điện tử thực sự có quyền kiểm soát hợp pháp sau khi có API, consent và rà soát riêng; không phải khả năng MVP.

## 14. Kế hoạch 9 ngày (Web MVP trước · Desktop P1 nếu còn thời gian)

| Ngày | Anh A — pipeline/backend | Anh B — web/demo/tài liệu |
|---|---|---|
| **0** | **Không làm WASAPI trong ngày 0.** Dựng transcript-first vertical slice: Web input → LLM JSON → Rule Engine → cảnh báo hai pha qua WebSocket. Chốt 6 nguồn ⚠️ cần xác minh, không dừng sản phẩm vì nguồn chưa chốt | Dựng hai vai trên hai tab, mã ghép cặp demo, consent mic/upload/transcript, trạng thái session và nút dừng |
| **1** | Transcript & Vision extraction + structured output (gồm `claimed_emergency_target`, `confidence`, `quote`); định nghĩa schema và log latency | Family Dashboard (Multi-Guardian): nhận alert, diễn biến Risk Timeline, rule/nguồn/evidence, nút gửi hỗ trợ & nút Safety Check-in **"Tôi đang an toàn"** |
| **2** | Rule Engine 2 tầng (12 rule có nguồn gồm Rule #10 báo tai nạn + Partial Guardrail) + phiên bản + 3 test case/rule; backend room đa người thân & timer Timeout Fallback | UI protected-user: Risk Timeline lũy tiến, Live Mic (`MediaRecorder` chunk 5–8s), upload ảnh/audio/transcript, thẻ Timeout Fallback |
| **3** | STT cho Live Mic chunk & audio upload; nối pipeline thật đa kênh → LLM → Rule Engine 2 tầng → cảnh báo hai pha | Kết nối WebSocket, popup can thiệp & thẻ xác nhận Safety Check-in hai chiều, đếm ngược Timeout Fallback 20s, consent/xóa dữ liệu |
| **4** | Chốt test split, chạy 70 transcript + chuẩn bị 10–15 audio; baseline từ khóa | 4 nút kịch bản demo 1 chạm chạy lũy tiến theo lượt thoại, tài khoản/session demo, upload ảnh/audio/transcript |
| **5** | Chạy đo thật: Precision/Recall/FPR theo nhóm, Suspicious/Insufficient trên case hợp lệ, STT + P50/P95 latency + **Error Analysis 3 nguồn lỗi (STT/LLM/Rule)** | Hoàn thiện UX, README (Tài sản có sẵn, nguồn dữ liệu + căn cứ sử dụng, AI tools, provider limits, consent) |
| **6** | Sửa lỗi đo được, freeze pipeline/rule; không tune trên holdout | Slide 10 trang (bản chốt cho Chung kết 11/12, không sửa sau nộp) + PDF 1 trang link/hướng dẫn; kiểm tra hai vai từ máy sạch |
| **7** | Deploy production, kiểm tra reconnect/history, API credits và auto-sleep | Quay video Web-first (≤3 phút); Desktop shot phụ chỉ nếu ổn |
| **8** | Chốt bản nộp, tag source, backup; **freeze deployment trước 23:59:59 ngày 03/12** | Đóng gói zip, README, video, link công khai và hồ sơ trước hạn |

**Release checklist (đã đối chiếu Thể lệ chính thức):**
- **Đăng ký đội & gửi câu hỏi làm rõ đề:** trước **23:59:59, 27/11/2026** (Điều 7, 13).
- **Hạn nộp bài & freeze deployment:** trước **23:59:59, 03/12/2026** — **cấm sửa code, slide hoặc cập nhật sản phẩm đang chạy tại link đã nộp sau hạn chót** (Điều 10.1, 10.5, 31.4).
- **Duy trì link sống:** ổn định đến hết ngày Chung kết Techday **11/12/2026** (Điều 10.4) — tắt auto-sleep hoặc chọn host phù hợp; dự trù đủ credit STT/LLM cho BGK chấm độc lập; test link từ mạng/máy sạch.
- **README bắt buộc:** cách chạy, công nghệ, **Tài sản có sẵn** (Điều 28.1), thư viện mã nguồn mở, công cụ AI dùng để viết code/tạo dữ liệu (Điều 28.4), nguồn dữ liệu mô phỏng/audio do thành viên đội thu và căn cứ hợp pháp/consent (Điều 12.4).

## 15. Việc cần làm ngay

1. **Đăng ký đội trước 23:59:59, 27/11/2026** trên `techday.momo.vn` (Điều 7) và gửi câu hỏi làm rõ đề (nếu có) trước hạn cùng ngày (Điều 13).
2. Ngày 0: làm Web vertical slice hai vai, transcript → LLM JSON → Rule Engine → cảnh báo hai pha qua WebSocket; không làm WASAPI trong ngày 0.
3. Xác minh URL/ngày ban hành cho 6 rule ⚠️ (#6–#10, #12); rule chưa xác minh không trích dẫn như nguồn chính thức.
4. Tạo 70 transcript mô phỏng + tập audio riêng 10–15 mẫu có quyền xử lý; báo rõ giới hạn tổng quát hóa.
5. Giữ MoMo/payment integration ở roadmap sau cuộc thi; không tuyên bố MVP chặn hoặc gác giao dịch.
6. Số liệu "bắt cóc online 50 vụ" không đưa vào slide (chưa xác nhận được báo cáo gốc).

**Chi phí dự kiến:** STT + LLM theo lượt + backend/database (ưu tiên free tier) ≈ 1–2 triệu đồng; kiểm tra credit/giá thực tế và dự trù lượt BGK trước khi khóa triển khai.

