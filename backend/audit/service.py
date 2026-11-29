import hashlib
import json
from datetime import datetime, timezone
from typing import Any


_events: dict[str, list[dict[str, Any]]] = {}
_fingerprints: dict[str, str] = {}


def event_fingerprint(event: dict[str, Any]) -> str:
    payload = json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def append_audit(transaction_id: str, event_name: str, **details: Any) -> dict[str, Any]:
    event = {
        "transaction_id": transaction_id,
        "event": event_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        **details,
    }
    _events.setdefault(transaction_id, []).append(event)
    return event


def get_audit(transaction_id: str) -> list[dict[str, Any]]:
    return list(_events.get(transaction_id, []))


def get_fingerprint(transaction_id: str) -> str | None:
    return _fingerprints.get(transaction_id)


def set_fingerprint(transaction_id: str, fingerprint: str) -> None:
    _fingerprints[transaction_id] = fingerprint


def clear_audit() -> None:
    _events.clear()
    _fingerprints.clear()
