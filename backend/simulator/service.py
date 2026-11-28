from datetime import datetime, timezone
from uuid import uuid4

from .schemas import PaymentCreatedEvent, Transaction, TransactionCreate

# Lưu trữ in-memory cho các giao dịch mô phỏng
TRANSACTIONS_DB: dict[str, Transaction] = {}


def create_payment_event(transaction: TransactionCreate) -> PaymentCreatedEvent:
    now = datetime.now(timezone.utc)
    tx_id = f"tx_{uuid4().hex[:10]}"

    # Lưu vào database nội bộ
    tx = Transaction(
        transaction_id=tx_id,
        sender_id=transaction.sender_id,
        recipient_id=transaction.recipient_id,
        amount=transaction.amount,
        status="created",
        created_at=now,
        signals=transaction.signals,
    )
    TRANSACTIONS_DB[tx_id] = tx

    return PaymentCreatedEvent(
        transaction_id=tx_id,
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
    tx = TRANSACTIONS_DB.get(transaction_id)
    if not tx:
        raise ValueError(f"Không tìm thấy giao dịch {transaction_id}")

    if tx.status != "created":
        raise ValueError(f"Giao dịch đã ở trạng thái {tx.status}, không thể thực thi lại")

    if action == "cancel":
        tx.status = "rejected"
    elif action == "confirm":
        if policy_action in ["low_risk", "review_required"]:
            tx.status = "payment_completed"
        elif policy_action == "cooling_off":
            tx.status = "cooling_off"
        elif policy_action == "hold_for_review":
            tx.status = "held_for_review"
        else:
            tx.status = "payment_completed"

    return tx
