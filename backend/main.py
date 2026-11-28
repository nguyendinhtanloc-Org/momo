from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.risk.engine import score_transaction
from backend.risk.policy import choose_action
from backend.simulator.schemas import PaymentCreatedEvent, TransactionCreate
from backend.simulator.service import create_payment_event


#PHUONG
from backend.dispute.router import router as dispute_router




app = FastAPI(title="MoMo SafePay Guard Prototype", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
#router sau khi khoi tao app
app.include_router(dispute_router)

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "prototype"}


@app.post("/api/simulator/transactions")
def create_transaction(transaction: TransactionCreate) -> dict:
    event = create_payment_event(transaction)
    return event.model_dump()


@app.post("/api/webhooks/payment-created")
def receive_payment_created(event: PaymentCreatedEvent) -> dict[str, str]:
    # Webhook contract point: any module can subscribe to this event shape
    return {"status": "accepted", "transaction_id": event.transaction_id}


@app.post("/api/risk/score")
def risk_score(event: PaymentCreatedEvent) -> dict:
    signals = event.signals.model_dump()
    score, reasons = score_transaction(signals)
    return {
        "transaction_id": event.transaction_id,
        "risk_score": score,
        "risk_band": "high_risk" if score >= 70 else "review_required" if score >= 40 else "low_risk",
        "policy_action": choose_action(score),
        "reasons": [reason.__dict__ for reason in reasons],
        "policy_version": "v0.1.0",
        "prototype": True,
    }

