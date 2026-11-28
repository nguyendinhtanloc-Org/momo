from datetime import datetime, timezone
from typing import Literal, Optional
from pydantic import BaseModel, Field

# Khớp 100% với trạng thái đã ghi trong docs/api/API_CONTRACT.md
DisputeStatus = Literal[
    "dispute_opened",
    "evidence_requested",
    "evidence_received",
    "review_pending",
    "released",
    "refunded",
]


class EvidenceSubmit(BaseModel):
    evidence_type: str = Field(default="invoice", description="invoice | delivery_receipt | chat_log")
    evidence_url: str = Field(description="Đường link hoặc tên file ảnh bằng chứng")
    note: Optional[str] = Field(default="", description="Ghi chú của người nộp")


class DisputeCreate(BaseModel):
    transaction_id: str = Field(min_length=1)
    merchant_id: str = Field(min_length=1)
    disputed_amount: float = Field(gt=0)
    reason: str = Field(default="Nghi ngờ giao dịch lừa đảo tam giác hoặc chuyển tiền nhầm")


class DisputeResolve(BaseModel):
    decision: Literal["release", "refund"] = Field(
        description="release: Giải phóng tiền cho merchant; refund: Hoàn trả tiền cho nạn nhân"
    )
    resolution_note: str = Field(min_length=1, description="Lý do đưa ra quyết định của CSKH/Risk")


class Dispute(BaseModel):
    dispute_id: str
    transaction_id: str
    merchant_id: str
    disputed_amount: float
    status: DisputeStatus
    reason: str
    evidence_list: list[EvidenceSubmit] = []
    resolution_note: Optional[str] = None
    created_at: datetime
    updated_at: datetime