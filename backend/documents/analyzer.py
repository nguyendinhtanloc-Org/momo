from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from backend.documents.ai_extractor import extract_with_ai
from backend.documents.schemas import (
    CounterfactualItem,
    DocumentAnalysisResponse,
    DocumentReason,
    DocumentType,
    ExtractedDocumentFields,
)
from backend.risk.policy import choose_action, choose_band

MAX_DOCUMENT_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".txt"}

URGENT_PATTERNS: list[tuple[str, str]] = [
    (r"xac minh tai khoan", "xác minh tài khoản"),
    (r"chuyen gap|chuyen ngay|thanh toan gap", "yêu cầu chuyển gấp"),
    (r"khan cap|nguy kich|phong toa|khoa tai khoan", "ngôn ngữ khẩn cấp / đe dọa phong tỏa"),
    (r"trong\s+\d+\s*(phut|gio)", "ép thời hạn ngắn"),
    (r"khong ke ai|giu bi mat|dung bao gia dinh", "yêu cầu giữ bí mật"),
]

DOCUMENT_FIXTURES: dict[str, dict] = {
    "qr_verify_fake": {
        "id": "qr_verify_fake",
        "label": "QR xác minh tài khoản giả",
        "document_type": "qr",
        "filename": "fixture-qr-xac-minh-tai-khoan.png",
        "summary": "Ảnh QR gửi qua tin nhắn yêu cầu quét và chuyển 8.000.000đ gấp để xác minh tài khoản, ghi nhận số tiền lệch trên hóa đơn kèm theo.",
        "text": (
            "THÔNG BÁO KHẨN CẤP: Tài khoản có nguy cơ bị phong tỏa. "
            "Quét QR xác minh tài khoản và chuyển ngay trong 5 phút. "
            "Người nhận: Shop Demo Xác Minh. Số tiền trên chứng từ: 5.000.000 đ."
        ),
    },
    "bill_amount_mismatch": {
        "id": "bill_amount_mismatch",
        "label": "Bill lệch số tiền",
        "document_type": "bill",
        "filename": "fixture-bill-lech-so-tien.txt",
        "summary": "Hóa đơn mua hàng ghi 2.500.000đ nhưng yêu cầu chuyển khoản lại là 8.000.000đ.",
        "text": (
            "HÓA ĐƠN BÁN HÀNG #DEMO-2026\n"
            "Người nhận: Cửa hàng Xanh\n"
            "Tổng tiền thanh toán: 2.500.000 đ\n"
            "Ghi chú: Thanh toán đơn hàng mô phỏng."
        ),
    },
    "contract_recipient_mismatch": {
        "id": "contract_recipient_mismatch",
        "label": "Hợp đồng không khớp người nhận",
        "document_type": "contract",
        "filename": "fixture-hop-dong-khac-nguoi-nhan.pdf",
        "summary": "Hợp đồng ghi bên thụ hưởng là Công ty TNHH An Bình nhưng tài khoản nhận tiền lại là cá nhân khác.",
        "text": (
            "HỢP ĐỒNG CUNG CẤP DỊCH VỤ (MÔ PHỎNG)\n"
            "Người nhận: Công ty TNHH An Bình\n"
            "Giá trị thanh toán: 8.000.000 đ\n"
            "Vui lòng chuyển gấp trong 10 phút để giữ suất."
        ),
    },
    "clean_invoice": {
        "id": "clean_invoice",
        "label": "Hóa đơn khớp thông tin (an toàn)",
        "document_type": "bill",
        "filename": "fixture-hoa-don-hop-le.txt",
        "summary": "Hóa đơn rõ ràng, khớp người nhận và số tiền, không có ngôn ngữ thúc ép.",
        "text": (
            "HÓA ĐƠN THANH TOÁN MÔ PHỎNG\n"
            "Người nhận: Minh\n"
            "Số tiền: 200.000 đ\n"
            "Nội dung: Tiền ăn trưa nhóm."
        ),
    },
    "evasive_scam_note": {
        "id": "evasive_scam_note",
        "label": "Tin nhắn nói vòng né từ khóa (Test AI ngữ nghĩa)",
        "document_type": "message",
        "filename": "fixture-tin-nhan-ne-tu-khoa.txt",
        "summary": "Tin nhắn cố tình không dùng từ khóa cứng ('chuyển gấp', 'lừa đảo') và ghi số tiền bằng chữ '5 triệu' để chứng minh AI hiểu ý định thao túng.",
        "text": (
            "Chào anh, để tránh hồ sơ bị đình chỉ xử lý trong hôm nay, anh tạm ký gửi 5 triệu "
            "vào tài khoản kỹ thuật viên tên Nguyễn Văn Tùng giúp em rồi hệ thống đối chiếu xong "
            "sẽ tự hoàn về ngay, lưu ý chưa cần trao đổi với ai tránh lộ thông tin hồ sơ nhé."
        ),
    },
}

# Lưu trữ in-memory cho phân tích tài liệu theo transaction_id (chỉ metadata, không lưu raw bytes)
DOCUMENTS_DB: dict[str, list[DocumentAnalysisResponse]] = {}


def normalize_vi(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", stripped).strip().lower()


def sanitize_filename(filename: str | None) -> str:
    raw = Path(filename or "uploaded-document.txt").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", raw)
    return cleaned[:100] or "uploaded-document.txt"


def validate_upload(filename: str | None, content: bytes) -> str:
    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Chỉ hỗ trợ file PDF, PNG, JPG hoặc TXT.")
    if len(content) == 0:
        raise ValueError("File tải lên đang rỗng.")
    if len(content) > MAX_DOCUMENT_BYTES:
        raise ValueError("File vượt quá giới hạn 5 MB.")
    return safe_name


def extract_text_from_bytes(filename: str, content: bytes, extra_text: str = "") -> str:
    ext = Path(filename).suffix.lower()
    parts: list[str] = []
    if extra_text.strip():
        parts.append(extra_text.strip())
    if ext == ".txt":
        parts.append(content.decode("utf-8", errors="ignore"))
    elif ext == ".pdf":
        # Prototype extraction: đọc các đoạn text ASCII/UTF-8 nhúng trong PDF đơn giản (chưa phải OCR production)
        decoded = content.decode("utf-8", errors="ignore")
        printable = re.sub(r"[^\x20-\x7E\n\r\t\u00C0-\u1EF9]", " ", decoded)
        parts.append(printable[:4000])
    else:
        # Ảnh PNG/JPG: prototype dùng tên file + mô tả ngữ cảnh đi kèm (chưa dùng OCR production)
        parts.append(filename.replace("_", " ").replace("-", " "))
    return "\n".join(p for p in parts if p).strip()


def extract_amount(text: str) -> float | None:
    # Tìm số tiền dạng 8.000.000, 2,500,000đ, 5000000 VND
    patterns = [
        r"(?:so tien|tong tien|gia tri|thanh toan|chuyen)[^0-9]{0,25}(\d{1,3}(?:[.,]\d{3})+|\d{5,9})",
        r"(\d{1,3}(?:[.,]\d{3})+)\s*(?:d|đ|vnd|dong)\b",
    ]
    norm = normalize_vi(text)
    for pat in patterns:
        match = re.search(pat, norm, flags=re.IGNORECASE)
        if match:
            digits = re.sub(r"[.,]", "", match.group(1))
            try:
                value = float(digits)
                if value >= 1000:
                    return value
            except ValueError:
                continue
    return None


def extract_recipient(text: str) -> str | None:
    pattern = re.compile(
        r"(?:người\s*nhận|nguoi\s*nhan|chủ\s*tk|chu\s*tk|bên\s*thụ\s*hưởng|ben\s*thu\s*huong|bên\s*b|ben\s*b|recipient)\s*[:\-]\s*([^\n\.]+)",
        flags=re.IGNORECASE,
    )
    match = pattern.search(text)
    if match:
        candidate = match.group(1).strip()
        if candidate:
            return candidate[:80]
    return None


def extract_urgent_phrases(text: str) -> list[str]:
    norm = normalize_vi(text)
    found: list[str] = []
    for pattern, label in URGENT_PATTERNS:
        if re.search(pattern, norm, flags=re.IGNORECASE):
            found.append(label)
    return found


def build_counterfactuals(
    base_score: int,
    base_reasons: list[dict],
    doc_reasons: list[DocumentReason],
) -> list[CounterfactualItem]:
    all_items: list[tuple[str, int]] = [
        (str(r.get("code", "SIGNAL")), int(r.get("weight", 0))) for r in base_reasons
    ] + [(r.code, r.weight) for r in doc_reasons]

    total = min(base_score + sum(r.weight for r in doc_reasons), 100)
    current_action = choose_action(total)
    items: list[CounterfactualItem] = []

    for code, weight in all_items:
        new_score = max(total - weight, 0)
        new_action = choose_action(new_score)
        if new_action != current_action:
            explanation = (
                f"Nếu không có dấu hiệu {code} (-{weight} điểm), tổng điểm giảm còn {new_score} "
                f"và chính sách chuyển từ {current_action} sang {new_action}."
            )
        else:
            explanation = (
                f"Nếu không có dấu hiệu {code} (-{weight} điểm), điểm giảm còn {new_score} "
                f"(chính sách vẫn giữ {new_action} do các tín hiệu còn lại)."
            )
        items.append(
            CounterfactualItem(
                removed_code=code,
                new_score=new_score,
                new_policy_action=new_action,
                explanation=explanation,
            )
        )
    return items


def analyze_document_text(
    *,
    text: str,
    document_type: DocumentType,
    filename: str,
    expected_amount: float | None = None,
    expected_recipient: str | None = None,
    transaction_id: str | None = None,
    base_risk_score: int = 0,
    base_reasons: list[dict] | None = None,
    file_bytes: bytes | None = None,
) -> DocumentAnalysisResponse:
    # 1. Thử phân tích bằng AI thật (Gemini Vision/LLM -> fallback Groq LLM)
    ai_data = extract_with_ai(
        text=text,
        filename=filename,
        document_type=document_type,
        expected_amount=expected_amount,
        expected_recipient=expected_recipient,
        file_bytes=file_bytes,
    )

    # 2. Luôn có lớp trích xuất deterministic dự phòng / bổ trợ
    rule_amount = extract_amount(text)
    rule_recipient = extract_recipient(text)
    rule_phrases = extract_urgent_phrases(text)

    if ai_data:
        extracted_amount = ai_data["extracted_amount"] if ai_data["extracted_amount"] is not None else rule_amount
        extracted_recipient = ai_data["extracted_recipient"] or rule_recipient
        urgent_phrases = list(dict.fromkeys([*ai_data["urgent_phrases"], *rule_phrases]))
        ai_provider = ai_data["ai_provider"]
        extraction_method = "multimodal_ai_extraction" if file_bytes else "llm_semantic_extraction"
        document_summary = ai_data.get("document_summary")
        ai_advisory = ai_data.get("ai_advisory")
        manipulation_detected = bool(ai_data.get("manipulation_detected"))
        manipulation_reason = ai_data.get("manipulation_reason") or ""
        note = f"Đã phân tích ngữ cảnh thực tế bằng AI ({ai_provider}) kết hợp đối chiếu Policy Engine."
    else:
        extracted_amount = rule_amount
        extracted_recipient = rule_recipient
        urgent_phrases = rule_phrases
        ai_provider = "rule_fallback"
        extraction_method = "prototype_rule_extraction"
        document_summary = None
        ai_advisory = None
        manipulation_detected = False
        manipulation_reason = ""
        ext = Path(filename).suffix.lower()
        if file_bytes and ext in {".png", ".jpg", ".jpeg"}:
            note = (
                "Chưa kết nối được OpenRouter Vision để đọc chữ trong ảnh PNG/JPG; "
                "đang dùng lớp quy tắc dự phòng. Kiểm tra OPENROUTER_API_KEY trong .env."
            )
        else:
            note = "Đang dùng trích xuất quy tắc dự phòng (rule fallback) do chưa kết nối AI API."

    reasons: list[DocumentReason] = []
    amount_mismatch = False
    recipient_mismatch = False
    urgent_language = len(urgent_phrases) > 0 or manipulation_detected

    if expected_amount is not None and extracted_amount is not None:
        if abs(expected_amount - extracted_amount) >= 1000:
            amount_mismatch = True
            reasons.append(
                DocumentReason(
                    code="DOCUMENT_AMOUNT_MISMATCH",
                    weight=24,
                    evidence=(
                        f"Số tiền trên tài liệu ({extracted_amount:,.0f} đ) không khớp với "
                        f"số tiền sắp chuyển ({expected_amount:,.0f} đ)."
                    ),
                )
            )

    if expected_recipient and extracted_recipient:
        strip_parens = lambda s: re.sub(r"\([^)]*\)", "", s).strip()
        exp_norm = normalize_vi(strip_parens(expected_recipient))
        ext_norm = normalize_vi(strip_parens(extracted_recipient))
        if exp_norm and ext_norm and exp_norm not in ext_norm and ext_norm not in exp_norm:
            recipient_mismatch = True
            reasons.append(
                DocumentReason(
                    code="DOCUMENT_RECIPIENT_MISMATCH",
                    weight=22,
                    evidence=(
                        f"Người nhận trên tài liệu ({extracted_recipient}) không khớp với "
                        f"người nhận bạn đang chuyển ({expected_recipient})."
                    ),
                )
            )

    if urgent_language:
        evidence_text = (
            manipulation_reason
            if manipulation_reason
            else f"Tài liệu/ngữ cảnh chứa ngôn ngữ thúc ép: {', '.join(urgent_phrases)}."
        )
        reasons.append(
            DocumentReason(
                code="URGENT_PAYMENT_LANGUAGE",
                weight=20,
                evidence=evidence_text,
            )
        )

    doc_score = min(sum(r.weight for r in reasons), 100)
    combined_score = min(max(base_risk_score, 0) + doc_score, 100)

    result = DocumentAnalysisResponse(
        document_id=f"doc_{uuid4().hex[:10]}",
        transaction_id=transaction_id,
        document_type=document_type,
        filename=filename,
        extracted_fields=ExtractedDocumentFields(
            extracted_amount=extracted_amount,
            extracted_recipient=extracted_recipient,
            urgent_phrases=urgent_phrases,
            extraction_method=extraction_method,
            ai_provider=ai_provider,
            document_summary=document_summary,
            ai_advisory=ai_advisory,
            note=note,
        ),
        signals={
            "DOCUMENT_AMOUNT_MISMATCH": amount_mismatch,
            "DOCUMENT_RECIPIENT_MISMATCH": recipient_mismatch,
            "URGENT_PAYMENT_LANGUAGE": urgent_language,
        },
        reasons=reasons,
        document_risk_score=doc_score,
        combined_risk_score=combined_score,
        combined_risk_band=choose_band(combined_score),
        combined_policy_action=choose_action(combined_score),
        counterfactuals=build_counterfactuals(
            base_score=max(base_risk_score, 0),
            base_reasons=base_reasons or [],
            doc_reasons=reasons,
        ),
        created_at=datetime.now(timezone.utc),
    )

    if transaction_id:
        DOCUMENTS_DB.setdefault(transaction_id, []).append(result)

    return result
