import json
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.risk.engine import score_transaction
from backend.risk.policy import choose_action
from backend.simulator.schemas import TransactionCreate

REVIEW_ACTIONS = {"review_required", "hold_for_review"}
DEFAULT_DATASET = Path(__file__).parent / "data" / "transactions_1000.json"
REPORT_PATH = Path(__file__).parent / "EVAL_REPORT.md"
RESULTS_DIR = Path(__file__).parent / "results"


def ratio(numerator: int | float, denominator: int | float) -> float:
    return numerator / denominator if denominator else 0.0


def evaluate_fixture(item: dict) -> dict:
    transaction = TransactionCreate.model_validate(item["transaction"])
    started = time.perf_counter_ns()
    score, reasons = score_transaction(transaction.signals.model_dump())
    predicted_action = choose_action(score)
    latency_us = (time.perf_counter_ns() - started) / 1000.0
    expected_action = item["expected_action"]
    actual_fraud = item["label"] == "fraudulent"
    predicted_fraud = predicted_action in REVIEW_ACTIONS
    return {
        "id": item["id"],
        "group": item.get("group", "general"),
        "label": item["label"],
        "expected_action": expected_action,
        "actual_action": predicted_action,
        "risk_score": score,
        "reasons": [reason.__dict__ for reason in reasons],
        "latency_us": round(latency_us, 4),
        "policy_action_match": predicted_action == expected_action,
        "actual_fraud": actual_fraud,
        "predicted_fraud": predicted_fraud,
        "fraud_classification_match": actual_fraud == predicted_fraud,
    }


def _error_record(prediction: dict, error_type: str, note: str) -> dict:
    return {
        "id": prediction["id"],
        "group": prediction["group"],
        "type": error_type,
        "expected_action": prediction["expected_action"],
        "actual_action": prediction["actual_action"],
        "risk_score": prediction["risk_score"],
        "reasons": [reason["code"] for reason in prediction["reasons"]],
        "note": note,
    }


def _latency_metrics(predictions: list[dict]) -> dict:
    values = sorted(p["latency_us"] for p in predictions)
    if not values:
        return {"mean_us": 0.0, "p50_us": 0.0, "p95_us": 0.0, "max_us": 0.0}
    p50_index = min(len(values) - 1, int(len(values) * 0.50))
    p95_index = min(len(values) - 1, int(len(values) * 0.95))
    return {
        "mean_us": ratio(sum(values), len(values)),
        "p50_us": values[p50_index],
        "p95_us": values[p95_index],
        "max_us": values[-1],
    }


def evaluate_dataset(dataset: list[dict]) -> dict:
    predictions = [evaluate_fixture(item) for item in dataset]
    total = len(predictions)
    tp = sum(p["actual_fraud"] and p["predicted_fraud"] for p in predictions)
    tn = sum(not p["actual_fraud"] and not p["predicted_fraud"] for p in predictions)
    fp = sum(not p["actual_fraud"] and p["predicted_fraud"] for p in predictions)
    fn = sum(p["actual_fraud"] and not p["predicted_fraud"] for p in predictions)
    policy_errors = [
        _error_record(p, "policy_action_mismatch", "Actual action differs from expected action")
        for p in predictions if not p["policy_action_match"]
    ]
    fraud_errors = [
        _error_record(p, "fraud_classification_mismatch", "Predicted fraud class differs from fixture label")
        for p in predictions if not p["fraud_classification_match"]
    ]
    groups: dict[str, dict] = {}
    for prediction in predictions:
        group = groups.setdefault(prediction["group"], {"total": 0, "policy_action_matches": 0})
        group["total"] += 1
        group["policy_action_matches"] += prediction["policy_action_match"]
    for group in groups.values():
        group["exact_action_accuracy"] = ratio(group["policy_action_matches"], group["total"])
    scored = [p for p in predictions if p["risk_score"] > 0]
    reason_coverage = ratio(sum(bool(p["reasons"]) for p in scored), len(scored))
    return {
        "dataset_size": total,
        "positive_definitions": {
            "fraud_detection": "label == fraudulent",
            "predicted_fraud": "actual_action in {review_required, hold_for_review}",
            "policy_action": "actual_action == expected_action",
        },
        "fraud_detection_metrics": {
            "true_positive": tp,
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn,
            "accuracy": ratio(tp + tn, total),
            "precision": ratio(tp, tp + fp),
            "recall": ratio(tp, tp + fn),
            "f1": ratio(2 * tp, 2 * tp + fp + fn),
            "false_positive_rate": ratio(fp, fp + tn),
        },
        "policy_action_metrics": {
            "exact_action_accuracy": ratio(total - len(policy_errors), total),
            "mismatch_count": len(policy_errors),
            "mismatch_by_group": {
                name: data["total"] - data["policy_action_matches"] for name, data in groups.items()
            },
        },
        "group_stats": groups,
        "reason_coverage": reason_coverage,
        "review_rate": ratio(sum(p["predicted_fraud"] for p in predictions), total),
        "latency_metrics": _latency_metrics(predictions),
        "synthetic_only": True,
        "predictions": predictions,
        "policy_action_errors": policy_errors[:10],
        "fraud_errors": fraud_errors[:10],
    }


def _render_report(report: dict, dataset_name: str) -> str:
    fraud = report["fraud_detection_metrics"]
    policy = report["policy_action_metrics"]
    latency = report["latency_metrics"]
    lines = [
        "# Evaluation Report — MoMo SafePay Guard",
        "",
        f"Dataset: `{dataset_name}` ({report['dataset_size']} synthetic scenarios)",
        "",
        "> Synthetic-only internal evaluation. This is not a production benchmark and has no independent production labels or held-out validation set.",
        "",
        "## Fraud detection metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Accuracy | {fraud['accuracy']:.4f} |",
        f"| Precision | {fraud['precision']:.4f} |",
        f"| Recall | {fraud['recall']:.4f} |",
        f"| F1 | {fraud['f1']:.4f} |",
        f"| False-positive rate | {fraud['false_positive_rate']:.4f} |",
        "",
        "Positive label is `label == fraudulent`; predicted positive means action is `review_required` or `hold_for_review`.",
        "",
        "## Policy action metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Exact action accuracy | {policy['exact_action_accuracy']:.4f} |",
        f"| Action mismatches | {policy['mismatch_count']} |",
        f"| Review rate | {report['review_rate']:.4f} |",
        f"| Reason coverage | {report['reason_coverage']:.4f} |",
        "",
        "Policy errors are only cases where `actual_action != expected_action`; fraud classification errors are reported separately.",
        "",
        "## Group summary",
        "",
        "| Group | Total | Action matches | Accuracy |",
        "|---|---:|---:|---:|",
    ]
    for group, stats in report["group_stats"].items():
        lines.append(f"| `{group}` | {stats['total']} | {stats['policy_action_matches']} | {stats['exact_action_accuracy']:.4f} |")
    lines.extend([
        "",
        "## Latency",
        "",
        f"Local risk-engine latency: mean `{latency['mean_us']:.2f} us`, P50 `{latency['p50_us']:.2f} us`, P95 `{latency['p95_us']:.2f} us`, max `{latency['max_us']:.2f} us`.",
        "This excludes HTTP, CORS, network, database and browser rendering.",
        "",
        "## Limitations",
        "",
        "- All fixtures are synthetic and generated for prototype evaluation.",
        "- Expected actions are policy fixtures, not independent production labels.",
        "- No production data, drift analysis, calibration study or held-out validation set is used.",
        "- Results must not be presented as production fraud detection performance.",
        "",
        f"Policy-action errors recorded for inspection: `{len(report['policy_action_errors'])}` (first 10). Fraud classification errors recorded separately: `{len(report['fraud_errors'])}` (first 10).",
        "",
    ])
    return "\n".join(lines)


def run_evaluation(dataset_filename: str = "transactions_1000.json") -> dict:
    dataset_path = Path(__file__).parent / "data" / dataset_filename
    if not dataset_path.exists():
        dataset_path = Path(__file__).parent / "data" / "transactions.json"
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    report = evaluate_dataset(dataset)
    REPORT_PATH.write_text(_render_report(report, dataset_path.name), encoding="utf-8")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "predictions.json").write_text(
        json.dumps(report["predictions"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    metrics = {key: value for key, value in report.items() if key not in {"predictions", "policy_action_errors", "fraud_errors", "group_stats"}}
    (RESULTS_DIR / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    run_evaluation()
