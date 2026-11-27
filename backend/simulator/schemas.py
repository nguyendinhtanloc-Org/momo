from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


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
    created_at: datetime
    signals: RiskSignals = Field(default_factory=RiskSignals)


class TransactionCreate(BaseModel):
    sender_id: str = Field(min_length=1)
    recipient_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    signals: RiskSignals = Field(default_factory=RiskSignals)
