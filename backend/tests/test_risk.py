from backend.risk.engine import score_transaction
from backend.risk.policy import choose_action


def test_familiar_transaction_is_low_risk():
    score, reasons = score_transaction({})
    assert score == 0
    assert reasons == []
    assert choose_action(score) == "low_risk"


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
