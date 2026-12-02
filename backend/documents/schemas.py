from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

DocumentType = Literal["qr", "bill", "contract", "message"]
DocumentFixtureId = Literal[
    "qr_verify_fake",
    "bill_amount_mismatch",
    "contract_recipient_mismatch",
    "clean_invoice",
]


class DocumentReason(BaseModel):
    code: Literal[
        "DOCUMENT_AMOUNT_MISMATCH",
        "DOCUMENT_RECIPIENT_MISMATCH",
        "URGENT_PAYMENT_LANGUAGE",
    ]
    weight: int
    evidence: str


class ExtractedDocumentFields(BaseModel):
    extracted_amount: float | None = None
    extracted_recipient: str | None = None
    urgent_phrases: list[str] = Field(default_factory=list)
    extraction_method: str = "prototype_rule_extraction"
    ai_provider: str = "rule_fallback"
    document_summary: str | None = None
    ai_advisory: str | None = None
    note: str = "Trích xuất chứng từ kết hợp AI và bộ quy tắc đối chiếu SafePay Pulse."


class CounterfactualItem(BaseModel):
    removed_code: str
    new_score: int
    new_policy_action: str
    explanation: str


class DocumentAnalysisResponse(BaseModel):
    document_id: str
    transaction_id: str | None = None
    document_type: DocumentType
    filename: str
    status: Literal["analyzed"] = "analyzed"
    extracted_fields: ExtractedDocumentFields
    signals: dict[str, bool]
    reasons: list[DocumentReason] = Field(default_factory=list)
    document_risk_score: int
    combined_risk_score: int
    combined_risk_band: str
    combined_policy_action: str
    counterfactuals: list[CounterfactualItem] = Field(default_factory=list)
    created_at: datetime
    prototype: bool = True
    disclaimer: str = (
        "Phân tích tài liệu mô phỏng (prototype extraction, chưa phải OCR production). "
        "Không lưu thông tin đăng nhập, OTP hay dữ liệu ngân hàng thật."
    )
