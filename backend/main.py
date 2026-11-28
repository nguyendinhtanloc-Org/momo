from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.dispute.router import router as dispute_router
from backend.risk.engine import score_transaction
from backend.risk.policy import choose_action
from backend.simulator.schemas import PaymentCreatedEvent, Transaction, TransactionConfirm, TransactionCreate
from backend.simulator.service import (
    create_payment_event,
    execute_transaction,
    get_transaction,
    list_transactions,
)

app = FastAPI(title="MoMo SafePay Guard Prototype", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Gắn router của Dispute
app.include_router(dispute_router)

# Lưu trữ audit logs cho Tab Risk Operations
AUDIT_LOGS: list[dict] = []


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "prototype"}


# ==================== TRANSACTION SIMULATOR APIS ====================


@app.post("/api/simulator/transactions")
def create_transaction(transaction: TransactionCreate) -> dict:
    event = create_payment_event(transaction)
    return event.model_dump()


@app.get("/api/simulator/transactions", response_model=list[Transaction])
def get_transactions() -> list[Transaction]:
    return list_transactions()


@app.get("/api/simulator/transactions/{transaction_id}", response_model=Transaction)
def get_transaction_by_id(transaction_id: str) -> Transaction:
    tx = get_transaction(transaction_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Không tìm thấy giao dịch")
    return tx


@app.post("/api/simulator/transactions/{transaction_id}/execute", response_model=Transaction)
def execute_transaction_by_id(
    transaction_id: str, payload: TransactionConfirm, policy_action: str = "low_risk"
) -> Transaction:
    try:
        return execute_transaction(transaction_id, payload.action, policy_action)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/webhooks/payment-created")
def receive_payment_created(event: PaymentCreatedEvent) -> dict[str, str]:
    return {"status": "accepted", "transaction_id": event.transaction_id}


# ==================== RISK SCORING & AUDIT LOGS ====================


@app.post("/api/risk/score")
def risk_score(event: PaymentCreatedEvent) -> dict:
    signals = event.signals.model_dump()
    score, reasons = score_transaction(signals)
    policy_act = choose_action(score)
    decision = {
        "transaction_id": event.transaction_id,
        "risk_score": score,
        "risk_band": "high_risk" if score >= 70 else "review_required" if score >= 40 else "low_risk",
        "policy_action": policy_act,
        "reasons": [reason.__dict__ for reason in reasons],
        "policy_version": "v0.1.0",
        "prototype": True,
    }
    # Ghi nhận vào nhật ký kiểm toán cho Risk Ops
    AUDIT_LOGS.append({
        "transaction_id": event.transaction_id,
        "event": event.model_dump(),
        "decision": decision,
    })
    return decision


@app.get("/api/risk/audit-logs")
def get_audit_logs() -> list[dict]:
    return AUDIT_LOGS
