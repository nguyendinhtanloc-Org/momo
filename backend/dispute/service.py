from datetime import datetime, timezone
import uuid

from backend.dispute.schemas import Dispute, DisputeCreate, DisputeResolve, EvidenceSubmit
from backend.simulator.service import TRANSACTIONS_DB

DISPUTES_DB: dict[str, Dispute] = {}

VALID_TRANSITIONS = {
    "dispute_opened": ["evidence_requested"],
    "evidence_requested": ["evidence_received"],
    "evidence_received": ["review_pending"],
    "review_pending": ["released", "refunded"],
    "released": [],
    "refunded": [],
}


def _transition(dispute: Dispute, next_status: str) -> Dispute:
    if next_status not in VALID_TRANSITIONS[dispute.status]:
        raise ValueError(
            f"Không thể chuyển tranh chấp từ {dispute.status} sang {next_status}"
        )
    dispute.status = next_status
    dispute.updated_at = datetime.now(timezone.utc)
    return dispute


class DisputeService:
    @staticmethod
    def create_dispute(data: DisputeCreate) -> Dispute:
        now = datetime.now(timezone.utc)
        dispute_id = f"dp_{uuid.uuid4().hex[:8]}"

        tx = TRANSACTIONS_DB.get(data.transaction_id)
        if not tx:
            raise LookupError(f"Không tìm thấy giao dịch {data.transaction_id}")
        if tx.status != "payment_completed":
            raise ValueError(
                f"Giao dịch {data.transaction_id} đang ở trạng thái '{tx.status}'. "
                "Chỉ được mở khiếu nại cho giao dịch đã hoàn tất (payment_completed)!"
            )

        dispute = Dispute(
            dispute_id=dispute_id,
            transaction_id=data.transaction_id,
            merchant_id=data.merchant_id,
            disputed_amount=data.disputed_amount,
            status="dispute_opened",
            reason=data.reason,
            evidence_list=[],
            created_at=now,
            updated_at=now,
        )
        DISPUTES_DB[dispute_id] = dispute
        return dispute

    @staticmethod
    def get_dispute(dispute_id: str) -> Dispute | None:
        return DISPUTES_DB.get(dispute_id)

    @staticmethod
    def list_disputes() -> list[Dispute]:
        return list(DISPUTES_DB.values())

    @staticmethod
    def request_evidence(dispute_id: str) -> Dispute:
        dispute = DISPUTES_DB.get(dispute_id)
        if not dispute:
            raise LookupError(f"Không tìm thấy tranh chấp {dispute_id}")
        return _transition(dispute, "evidence_requested")

    @staticmethod
    def submit_evidence(dispute_id: str, evidence: EvidenceSubmit) -> Dispute:
        dispute = DISPUTES_DB.get(dispute_id)
        if not dispute:
            raise LookupError(f"Không tìm thấy tranh chấp {dispute_id}")

        _transition(dispute, "evidence_received")
        dispute.evidence_list.append(evidence)
        return dispute

    @staticmethod
    def submit_for_review(dispute_id: str) -> Dispute:
        dispute = DISPUTES_DB.get(dispute_id)
        if not dispute:
            raise LookupError(f"Không tìm thấy tranh chấp {dispute_id}")
        return _transition(dispute, "review_pending")

    @staticmethod
    def resolve_dispute(dispute_id: str, resolution: DisputeResolve) -> Dispute:
        dispute = DISPUTES_DB.get(dispute_id)
        if not dispute:
            raise ValueError(f"Không tìm thấy tranh chấp {dispute_id}")

        next_status = "released" if resolution.decision == "release" else "refunded"
        _transition(dispute, next_status)
        dispute.resolution_note = resolution.resolution_note
        return dispute
