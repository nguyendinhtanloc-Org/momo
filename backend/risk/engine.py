from dataclasses import dataclass


@dataclass(frozen=True)
class RiskReason:
    code: str
    weight: int
    evidence: str


def score_transaction(tx: dict) -> tuple[int, list[RiskReason]]:
    reasons: list[RiskReason] = []
    if tx.get("new_recipient"):
        reasons.append(RiskReason("NEW_RECIPIENT", 18, "Người nhận chưa từng giao dịch với người gửi"))
    if tx.get("high_inflow_velocity"):
        reasons.append(RiskReason("HIGH_INFLOW_VELOCITY", 28, "Người nhận có nhiều nguồn tiền mới trong thời gian ngắn"))
    if tx.get("rapid_withdrawal"):
        reasons.append(RiskReason("RAPID_WITHDRAWAL", 24, "Tiền có dấu hiệu được rút nhanh sau khi nhận"))
    if tx.get("external_qr_or_link"):
        reasons.append(RiskReason("EXTERNAL_QR_OR_LINK", 16, "Giao dịch bắt đầu từ QR hoặc liên kết ngoài luồng quen thuộc"))
    return min(sum(reason.weight for reason in reasons), 100), reasons
