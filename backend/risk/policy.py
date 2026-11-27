def choose_action(score: int) -> str:
    if score >= 70:
        return "hold_for_review"
    if score >= 40:
        return "review_required"
    if score >= 20:
        return "cooling_off"
    return "low_risk"
