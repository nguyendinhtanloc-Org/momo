import json
from pathlib import Path

from backend.risk.engine import score_transaction
from backend.risk.policy import POLICY_VERSION, choose_action, choose_band
from backend.simulator.schemas import TransactionCreate


FIXTURES = Path(__file__).parents[2] / "eval" / "data" / "transactions.json"


def test_eval_fixtures_match_current_contract():
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    for fixture in fixtures:
        transaction = TransactionCreate.model_validate(fixture["transaction"])
        score, _ = score_transaction(transaction.signals.model_dump())
        assert choose_action(score) == fixture["expected_action"]


def test_familiar_transaction_is_low_risk():
    score, reasons = score_transaction({})
    assert score == 0
    assert reasons == []
    assert choose_action(score) == "low_risk"
    assert choose_band(score) == "low_risk"


def test_mule_signals_require_review_or_hold():
    score, reasons = score_transaction(
        {
            "new_recipient": True,
            "high_inflow_velocity": True,
            "rapid_withdrawal": True,
        }
    )
    assert score == 70
    assert len(reasons) == 3
    assert choose_action(score) == "hold_for_review"
    assert choose_band(score) == "high_risk"


def test_band_and_action_boundaries_match_contract():
    assert choose_band(19) == "low_risk"
    assert choose_band(40) == "review_required"
    assert choose_band(69) == "review_required"
    assert choose_band(70) == "high_risk"
    assert choose_action(19) == "low_risk"
    assert choose_action(20) == "cooling_off"
    assert choose_action(39) == "cooling_off"
    assert choose_action(40) == "review_required"
    assert choose_action(69) == "review_required"
    assert choose_action(70) == "hold_for_review"
    assert POLICY_VERSION == "v0.1.0"
