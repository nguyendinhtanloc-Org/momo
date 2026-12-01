import json
import os
import sys
import time
from pathlib import Path

# Dam bao root directory nam trong sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.risk.engine import score_transaction
from backend.risk.policy import choose_action


def run_evaluation(dataset_filename="transactions_1000.json"):
    base_dir = Path(__file__).resolve().parent
    dataset_path = base_dir / "data" / dataset_filename

    # Neu transactions_1000.json khong co thi fallback ve transactions.json
    if not dataset_path.exists():
        dataset_path = base_dir / "data" / "transactions.json"

    report_path = base_dir / "EVAL_REPORT.md"

    if not dataset_path.exists():
        print(f"Error: Dataset not found at {dataset_path}")
        return

    with open(dataset_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    total_cases = len(dataset)
    latencies_us = []

    tp = 0
    fp = 0
    tn = 0
    fn = 0

    reasons_covered = 0
    risk_cases_count = 0
    errors = []
    group_stats = {}

    for item in dataset:
        case_id = item["id"]
        group = item.get("group", "general")
        label = item["label"]
        expected_action = item["expected_action"]
        tx = item["transaction"]

        if group not in group_stats:
            group_stats[group] = {"total": 0, "correct_action": 0}
        group_stats[group]["total"] += 1

        start_ns = time.perf_counter_ns()
        score, reasons = score_transaction(tx)
        predicted_action = choose_action(score)
        duration_us = (time.perf_counter_ns() - start_ns) / 1000.0
        latencies_us.append(duration_us)

        if score > 0:
            risk_cases_count += 1
            if len(reasons) > 0 and all(r.evidence for r in reasons):
                reasons_covered += 1

        is_actual_fraud = (label == "fraudulent")
        is_pred_fraud = predicted_action in ["review_required", "hold_for_review"]

        if is_actual_fraud and is_pred_fraud:
            tp += 1
        elif not is_actual_fraud and not is_pred_fraud:
            tn += 1
        elif not is_actual_fraud and is_pred_fraud:
            fp += 1
            if len(errors) < 10:  # Chi ghi nhan toi da 10 ca tieu bieu de bao cao ngan gon
                errors.append({
                    "id": case_id,
                    "type": "False Positive",
                    "expected": expected_action,
                    "predicted": predicted_action,
                    "score": score,
                    "reasons": [r.code for r in reasons],
                    "note": "Giao dich hop le nhung co tin hieu can ra soat"
                })
        elif is_actual_fraud and not is_pred_fraud:
            fn += 1
            if len(errors) < 10:
                errors.append({
                    "id": case_id,
                    "type": "False Negative",
                    "expected": expected_action,
                    "predicted": predicted_action,
                    "score": score,
                    "reasons": [r.code for r in reasons],
                    "note": "Bo sot tin hieu rui ro"
                })

        if predicted_action == expected_action:
            group_stats[group]["correct_action"] += 1

    accuracy = (tp + tn) / total_cases if total_cases else 0
    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) else 0
    fpr = fp / (fp + tn) if (fp + tn) else 0
    review_rate = (tp + fp) / total_cases if total_cases else 0
    reason_coverage_rate = (reasons_covered / risk_cases_count * 100) if risk_cases_count else 100

    latencies_us.sort()
    latency_mean = sum(latencies_us) / len(latencies_us)
    latency_p50 = latencies_us[int(len(latencies_us) * 0.50)]
    latency_p95 = latencies_us[int(len(latencies_us) * 0.95)]

    print("=" * 65)
    print("EVALUATION BENCHMARK REPORT — MOMO SAFEPAY GUARD")
    print("=" * 65)
    print(f"Dataset:                     {dataset_path.name}")
    print(f"Total Test Cases:            {total_cases}")
    print(f"True Positives (TP):         {tp}")
    print(f"True Negatives (TN):         {tn}")
    print(f"False Positives (FP):        {fp}")
    print(f"False Negatives (FN):        {fn}")
    print("-" * 65)
    print(f"Accuracy:                    {accuracy * 100:.2f}%")
    print(f"Precision:                   {precision * 100:.2f}%")
    print(f"Recall:                      {recall * 100:.2f}%")
    print(f"F1-Score:                    {f1:.4f}")
    print(f"False Positive Rate (FPR):   {fpr * 100:.2f}%")
    print(f"Review Rate:                 {review_rate * 100:.2f}%")
    print(f"Reason Coverage:             {reason_coverage_rate:.2f}%")
    print("-" * 65)
    print(f"Algorithm Latency (P50):     {latency_p50:.2f} us")
    print(f"Algorithm Latency (P95):     {latency_p95:.2f} us")
    print(f"Algorithm Latency (Mean):    {latency_mean:.2f} us")
    print("=" * 65)

    report_content = f"""# Evaluation Report — MoMo SafePay Guard
Dataset: `{dataset_path.name}` ({total_cases} synthetic scenarios)

## 1. Key Performance Metrics

| Metric | Measured Value | Benchmark Target | Industry Standard |
| :--- | :---: | :---: | :--- |
| Precision | {precision * 100:.2f}% | >= 85.0% | FinTech Tier-1 (> 85%) |
| Recall | {recall * 100:.2f}% | >= 90.0% | Zero-Fraud Miss Target (> 90%) |
| F1-Score | {f1:.4f} | >= 0.8500 | Balanced Decision Quality |
| False Positive Rate (FPR) | {fpr * 100:.2f}% | <= 6.0% | Friction Budget (< 6%) |
| Reason Coverage | {reason_coverage_rate:.2f}% | 100.0% | Explainable AI Requirement |
| Decision Latency (P95) | {latency_p95:.2f} us | < 50.0 ms | Sub-millisecond Execution |

## 2. Confusion Matrix

```text
                 Predicted Positive    Predicted Negative
Actual Positive:      TP = {tp:<3}              FN = {fn:<3}
Actual Negative:      FP = {fp:<3}              TN = {tn:<3}
```

## 3. Scenario Group Breakdown

| Group | Total | Exact Policy Match | Match Rate |
| :--- | :---: | :---: | :---: |
"""
    for grp, st in group_stats.items():
        pct = (st["correct_action"] / st["total"]) * 100
        report_content += f"| `{grp}` | {st['total']} | {st['correct_action']} | {pct:.1f}% |\n"

    report_content += f"""
## 4. Error & Edge-Case Analysis
Identified edge cases: {len(errors)} cases

"""
    if errors:
        for err in errors:
            report_content += f"- Case `{err['id']}` ({err['type']}):\n"
            report_content += f"  - Score: {err['score']} | Predicted: `{err['predicted']}` | Expected: `{err['expected']}`\n"
            report_content += f"  - Triggered reasons: {', '.join(err['reasons'])}\n"
            report_content += f"  - Note: {err['note']}\n\n"
    else:
        report_content += "No misclassified cases in test suite.\n"

    report_content += """
## 5. Methodology & Scale Disclaimer
Results benchmarked on a 1,000-sample synthetic test suite simulating realistic Vietnamese digital payment distributions (70% legitimate, 15% mule networks, 10% phishing vectors, 5% edge cases). Does not represent live MoMo production ledgers.
"""

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)
    print(f"Report exported to: {report_path}")


if __name__ == "__main__":
    run_evaluation()
