import json
import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.risk.engine import score_transaction
from backend.risk.policy import choose_action, choose_band
from backend.simulator.schemas import TransactionCreate

DEFAULT_DATASET = Path(__file__).parent / "data" / "transactions.json"
DEFAULT_RESULTS = Path(__file__).parent / "results"
POSITIVE_ACTION = "hold_for_review"


def evaluate_fixture(fixture: dict) -> dict:
    transaction = TransactionCreate.model_validate(fixture["transaction"])
    started = perf_counter()
    score, reasons = score_transaction(transaction.signals.model_dump())
    action = choose_action(score)
    elapsed_ms = (perf_counter() - started) * 1000
    return {
        "id": fixture["id"],
        "label": fixture["label"],
        "expected_action": fixture["expected_action"],
        "actual_action": action,
        "risk_score": score,
        "risk_band": choose_band(score),
        "correct": action == fixture["expected_action"],
        "reasons": [reason.__dict__ for reason in reasons],
        "latency_ms": round(elapsed_ms, 4),
    }


def evaluate(dataset_path: Path = DEFAULT_DATASET) -> list[dict]:
    fixtures = json.loads(dataset_path.read_text(encoding="utf-8"))
    return [evaluate_fixture(fixture) for fixture in fixtures]


def ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def compute_metrics(predictions: list[dict]) -> dict:
    total = len(predictions)
    true_positive = sum(
        p["actual_action"] == POSITIVE_ACTION and p["expected_action"] == POSITIVE_ACTION
        for p in predictions
    )
    false_positive = sum(
        p["actual_action"] == POSITIVE_ACTION and p["expected_action"] != POSITIVE_ACTION
        for p in predictions
    )
    false_negative = sum(
        p["actual_action"] != POSITIVE_ACTION and p["expected_action"] == POSITIVE_ACTION
        for p in predictions
    )
    true_negative = sum(
        p["actual_action"] != POSITIVE_ACTION and p["expected_action"] != POSITIVE_ACTION
        for p in predictions
    )
    scored = [p for p in predictions if p["risk_score"] > 0]
    covered = sum(bool(p["reasons"]) for p in scored)
    latencies = [p["latency_ms"] for p in predictions]
    return {
        "dataset_size": total,
        "positive_definition": f"policy_action == {POSITIVE_ACTION}",
        "accuracy": ratio(sum(p.get("correct", p["actual_action"] == p["expected_action"]) for p in predictions), total),
        "precision": ratio(true_positive, true_positive + false_positive),
        "recall": ratio(true_positive, true_positive + false_negative),
        "false_positive_rate": ratio(false_positive, false_positive + true_negative),
        "review_rate": ratio(sum(p["actual_action"] in {"review_required", POSITIVE_ACTION} for p in predictions), total),
        "reason_coverage": ratio(covered, len(scored)),
        "average_latency_ms": ratio(sum(latencies), total),
        "max_latency_ms": max(latencies, default=0.0),
        "synthetic_only": True,
    }


def main(dataset_path: Path = DEFAULT_DATASET, results_dir: Path = DEFAULT_RESULTS) -> None:
    predictions = evaluate(dataset_path)
    metrics = compute_metrics(predictions)
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "predictions.json").write_text(json.dumps(predictions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (results_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATASET)
