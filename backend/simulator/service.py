from datetime import datetime, timezone
from uuid import uuid4

from .schemas import PaymentCreatedEvent, Transaction, TransactionCreate

# Lưu trữ in-memory cho các giao dịch mô phỏng
TRANSACTIONS_DB: dict[str, Transaction] = {}


def create_payment_event(transaction: TransactionCreate) -> PaymentCreatedEvent:
    now = datetime.now(timezone.utc)
    transaction_id = f"tx_{uuid4().hex[:10]}"
    TRANSACTIONS_DB[transaction_id] = Transaction(
        transaction_id=transaction_id,
        sender_id=transaction.sender_id,
        recipient_id=transaction.recipient_id,
        amount=transaction.amount,
        status="created",
        created_at=now,
        signals=transaction.signals,
    )
    return PaymentCreatedEvent(
        transaction_id=transaction_id,
        sender_id=transaction.sender_id,
        recipient_id=transaction.recipient_id,
        amount=transaction.amount,
        status="created",
        created_at=now,
        signals=transaction.signals,
    )


def get_transaction(transaction_id: str) -> Transaction | None:
    return TRANSACTIONS_DB.get(transaction_id)


def list_transactions() -> list[Transaction]:
    return list(TRANSACTIONS_DB.values())


def execute_transaction(transaction_id: str, action: str, policy_action: str = "low_risk") -> Transaction:
    transaction = TRANSACTIONS_DB.get(transaction_id)
    if not transaction:
        raise ValueError(f"Không tìm thấy giao dịch {transaction_id}")
    if transaction.status != "created":
        raise ValueError(f"Giao dịch đã ở trạng thái {transaction.status}, không thể thực thi lại")
    if action == "cancel":
        transaction.status = "rejected"
    elif action == "confirm":
        transaction.status = {
            "low_risk": "payment_completed",
            "review_required": "payment_completed",
            "cooling_off": "cooling_off",
            "hold_for_review": "held_for_review",
        }.get(policy_action, "payment_completed")
    return transaction
