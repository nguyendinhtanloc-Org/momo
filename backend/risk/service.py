from typing import Any

from backend.risk.engine import score_transaction
from backend.risk.policy import POLICY_VERSION, choose_action, choose_band
from backend.simulator.schemas import PaymentCreatedEvent


def evaluate_event(event: PaymentCreatedEvent) -> dict[str, Any]:
    score, reasons = score_transaction(event.signals.model_dump())
    return {
        "transaction_id": event.transaction_id,
        "risk_score": score,
        "risk_band": choose_band(score),
        "policy_action": choose_action(score),
        "reasons": [reason.__dict__ for reason in reasons],
        "policy_version": POLICY_VERSION,
        "prototype": True,
    }
