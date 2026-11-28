from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.audit.service import (
    append_audit,
    event_fingerprint,
    get_audit,
    get_fingerprint,
    set_fingerprint,
)
from backend.risk.service import evaluate_event
from backend.simulator.schemas import PaymentCreatedEvent, TransactionCreate
from backend.simulator.service import create_payment_event

app = FastAPI(title="MoMo SafePay Guard Prototype", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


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
    return decision


@app.post("/api/simulator/transactions")
def create_transaction(transaction: TransactionCreate) -> dict:
    return create_payment_event(transaction).model_dump(mode="json")


@app.post("/api/simulator/transactions/execute")
def execute_transaction(transaction: TransactionCreate) -> dict:
    event = create_payment_event(transaction)
    return {"event": event.model_dump(mode="json"), "decision": execute_event(event)}


@app.post("/api/webhooks/payment-created")
def receive_payment_created(event: PaymentCreatedEvent) -> dict:
    decision = execute_event(event)
    return {"status": "accepted", "transaction_id": event.transaction_id, "decision": decision}


@app.post("/api/risk/score")
def risk_score(event: PaymentCreatedEvent) -> dict:
    return execute_event(event)


@app.get("/api/audit/{transaction_id}")
def audit_log(transaction_id: str) -> dict:
    events = get_audit(transaction_id)
    if not events:
        raise HTTPException(status_code=404, detail="Không tìm thấy audit của transaction này")
    return {"transaction_id": transaction_id, "events": events}
