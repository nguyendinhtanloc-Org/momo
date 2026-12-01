from pathlib import Path

from eval.run_evaluation import (
    compute_metrics,
    evaluate,
    evaluate_fixture,
    main,
)

DATASET = Path(__file__).resolve().parents[1] / "eval" / "data" / "transactions.json"


def test_evaluate_covers_all_fixtures_with_matching_actions():
    predictions = evaluate(DATASET)
    assert len(predictions) == 5
    assert all(prediction["correct"] for prediction in predictions)


def test_prediction_has_complete_fields():
    prediction = evaluate_fixture(next(f for f in __import__("json").loads(DATASET.read_text()) if f["id"] == "mule-001"))
    for field in ["id", "label", "expected_action", "actual_action", "risk_score", "risk_band", "correct", "reasons", "latency_ms"]:
        assert field in prediction
    assert prediction["risk_score"] == 70
    assert prediction["actual_action"] == "hold_for_review"
    assert len(prediction["reasons"]) == 3


def test_metrics_handle_empty_and_no_positive_datasets():
    empty = compute_metrics([])
    assert empty["accuracy"] == 0.0
    assert empty["precision"] == 0.0
    assert empty["recall"] == 0.0
    assert empty["false_positive_rate"] == 0.0

    no_positives = [
        {
            "id": "x",
            "expected_action": "low_risk",
            "actual_action": "low_risk",
            "risk_score": 0,
            "reasons": [],
            "latency_ms": 0.1,
        }
    ]
    metrics = compute_metrics(no_positives)
    assert metrics["precision"] == 0.0
    assert metrics["recall"] == 0.0
    assert metrics["accuracy"] == 1.0


def test_review_rate_and_reason_coverage():
    metrics = compute_metrics(evaluate(DATASET))
    assert metrics["review_rate"] == 0.2
    assert metrics["reason_coverage"] == 1.0
    assert metrics["synthetic_only"] is True


def test_main_writes_json_outputs(tmp_path):
    results_dir = tmp_path / "results"
    main(dataset_path=DATASET, results_dir=results_dir)

    predictions = __import__("json").loads((results_dir / "predictions.json").read_text())
    metrics = __import__("json").loads((results_dir / "metrics.json").read_text())
    assert len(predictions) == 5
    assert metrics["dataset_size"] == 5
    assert metrics["synthetic_only"] is True
