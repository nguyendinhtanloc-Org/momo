import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.dispute.router import router as dispute_router
from backend.audit.service import (
    append_audit,
    event_fingerprint,
    get_audit,
    get_fingerprint,
    set_fingerprint,
)
from backend.risk.service import evaluate_event
from backend.simulator.schemas import (
    PaymentCreatedEvent,
    Transaction,
    TransactionConfirm,
    TransactionCreate,
)
from backend.simulator.service import (
    create_payment_event,
    execute_transaction as execute_simulator_transaction,
    get_transaction,
    list_transactions,
)

app = FastAPI(title="MoMo SafePay Guard Prototype", version="0.1.0")

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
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


def execute_event(event: PaymentCreatedEvent) -> dict:
    payload = event.model_dump(mode="json")
    fingerprint = event_fingerprint(payload)
    existing_fingerprint = get_fingerprint(event.transaction_id)
    existing = get_audit(event.transaction_id)
    decision = next(
        (item["decision"] for item in existing if item["event"] == "risk.decision.created"),
        None,
    )
    if existing_fingerprint and existing_fingerprint != fingerprint:
        raise HTTPException(
            status_code=409,
            detail="transaction_id đã tồn tại với payload khác",
        )
    if decision is None:
        set_fingerprint(event.transaction_id, fingerprint)
        append_audit(event.transaction_id, "payment.created", payload=payload, fingerprint=fingerprint)
        append_audit(event.transaction_id, "risk.evaluation.started")
        decision = evaluate_event(event)
        append_audit(event.transaction_id, "risk.decision.created", decision=decision)
        append_audit(event.transaction_id, f"policy.{decision['policy_action']}", policy_action=decision["policy_action"])
        AUDIT_LOGS.append({"transaction_id": event.transaction_id, **decision})
    return decision


@app.post("/api/simulator/transactions")
def create_transaction(transaction: TransactionCreate) -> dict:
    return create_payment_event(transaction).model_dump(mode="json")


@app.post("/api/simulator/transactions/execute")
def execute_transaction(transaction: TransactionCreate) -> dict:
    event = create_payment_event(transaction)
    return {"event": event.model_dump(mode="json"), "decision": execute_event(event)}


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
        return execute_simulator_transaction(transaction_id, payload.action, policy_action)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/webhooks/payment-created")
def receive_payment_created(event: PaymentCreatedEvent) -> dict:
    decision = execute_event(event)
    return {"status": "accepted", "transaction_id": event.transaction_id, "decision": decision}


# ==================== RISK SCORING & AUDIT LOGS ====================


@app.post("/api/risk/score")
def risk_score(event: PaymentCreatedEvent) -> dict:
    return execute_event(event)


@app.get("/api/risk/audit-logs")
def get_risk_audit_logs() -> list[dict]:
    return AUDIT_LOGS


@app.get("/api/audit/{transaction_id}")
def audit_log(transaction_id: str) -> dict:
    events = get_audit(transaction_id)
    if not events:
        raise HTTPException(status_code=404, detail="Không tìm thấy audit của transaction này")
    return {"transaction_id": transaction_id, "events": events}
