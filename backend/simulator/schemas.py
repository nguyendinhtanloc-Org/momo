from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

TransactionStatus = Literal[
    "created",
    "payment_completed",
    "cooling_off",
    "held_for_review",
    "rejected",
]


class RiskSignals(BaseModel):
    new_recipient: bool = False
    high_inflow_velocity: bool = False
    rapid_withdrawal: bool = False
    external_qr_or_link: bool = False


class PaymentCreatedEvent(BaseModel):
    event: Literal["payment.created"] = "payment.created"
    transaction_id: str = Field(min_length=1)
    sender_id: str = Field(min_length=1)
    recipient_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    status: TransactionStatus = "created"
    created_at: datetime
    signals: RiskSignals = Field(default_factory=RiskSignals)


class Transaction(BaseModel):
    transaction_id: str
    sender_id: str
    recipient_id: str
    amount: float
    status: TransactionStatus
    created_at: datetime
    signals: RiskSignals


class TransactionCreate(BaseModel):
    sender_id: str = Field(min_length=1)
    recipient_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    signals: RiskSignals = Field(default_factory=RiskSignals)


class TransactionConfirm(BaseModel):
    action: Literal["confirm", "cancel"]
