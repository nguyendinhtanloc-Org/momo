from datetime import datetime, timezone
from uuid import uuid4

from .schemas import PaymentCreatedEvent, TransactionCreate


def create_payment_event(transaction: TransactionCreate) -> PaymentCreatedEvent:
    return PaymentCreatedEvent(
        transaction_id=f"tx_{uuid4().hex[:10]}",
        sender_id=transaction.sender_id,
        recipient_id=transaction.recipient_id,
        amount=transaction.amount,
        created_at=datetime.now(timezone.utc),
        signals=transaction.signals,
    )
