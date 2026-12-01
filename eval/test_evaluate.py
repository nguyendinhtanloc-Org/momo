import json
from pathlib import Path

from eval.evaluate import evaluate_dataset

DATASET = Path(__file__).parent / "data" / "transactions_1000.json"


def _fixture(fixture_id: str, group: str, label: str, expected_action: str, signals: dict) -> dict:
    return {
        "id": fixture_id,
        "group": group,
        "label": label,
        "expected_action": expected_action,
        "transaction": {
            "sender_id": "u1",
            "recipient_id": "r1",
            "amount": 100,
            "signals": signals,
        },
    }


def test_large_dataset_uses_transaction_signals_schema():
    dataset = json.loads(DATASET.read_text(encoding="utf-8"))
    assert len(dataset) == 1000
    report = evaluate_dataset(dataset)
    assert report["dataset_size"] == 1000
    assert report["synthetic_only"] is True


def test_policy_pass_with_fraud_mismatch_is_not_reported_as_policy_error():
    # new_recipient(18) + high_inflow_velocity(28) = 46 -> review_required
    dataset = [_fixture("case-a", "test", "legitimate", "review_required",
                        {"new_recipient": True, "high_inflow_velocity": True})]
    report = evaluate_dataset(dataset)
    # Action khớp expected -> khong co policy error
    assert report["policy_action_metrics"]["mismatch_count"] == 0
    assert report["policy_action_errors"] == []
    # Nhung predicted_fraud=True trong khi label=legitimate -> 1 fraud false positive
    assert report["fraud_detection_metrics"]["false_positive"] == 1
    assert len(report["fraud_errors"]) == 1


def test_policy_mismatch_with_fraud_class_match_is_reported_only_as_policy_error():
    # new_recipient(18) + high_inflow_velocity(28) = 46 -> review_required
    dataset = [_fixture("case-b", "test", "fraudulent", "cooling_off",
                        {"new_recipient": True, "high_inflow_velocity": True})]
    report = evaluate_dataset(dataset)
    # actual_action=review_required, expected=cooling_off -> 1 policy error
    assert report["policy_action_metrics"]["mismatch_count"] == 1
    assert len(report["policy_action_errors"]) == 1
    # actual_fraud=True va predicted_fraud=True -> khong co fraud error
    assert report["fraud_detection_metrics"]["false_negative"] == 0
    assert report["fraud_detection_metrics"]["false_positive"] == 0
    assert report["fraud_errors"] == []


def test_metrics_handle_empty_dataset():
    report = evaluate_dataset([])
    assert report["dataset_size"] == 0
    assert report["fraud_detection_metrics"]["accuracy"] == 0.0
    assert report["policy_action_metrics"]["exact_action_accuracy"] == 0.0
