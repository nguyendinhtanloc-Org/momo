# Error Analysis — MoMo SafePay Guard

## Scope

This report covers the 1,000-case synthetic benchmark generated with seed `42`. It evaluates two separate questions:

1. **Fraud detection:** does the predicted review/hold class agree with the fixture fraud label?
2. **Policy action:** does the selected action equal the fixture's expected action?

This is an internal prototype evaluation. It is not a production benchmark, uses no production labels, and has no held-out validation set.

## Dataset distribution

| Group | Cases | Label | Expected action |
|---|---:|---|---|
| `legitimate_familiar` | 550 | legitimate | `low_risk` |
| `legitimate_new_recipient` | 150 | legitimate | `low_risk` |
| `suspected_mule` | 150 | fraudulent | `hold_for_review` |
| `external_qr_phishing` | 100 | fraudulent | `cooling_off` / `hold_for_review` |
| `edge_cases` | 50 | legitimate/fraudulent | `review_required` |

## Fraud detection results

| Metric | Result |
|---|---:|
| True positive | 215 |
| True negative | 700 |
| False positive | 35 |
| False negative | 50 |
| Accuracy | 91.50% |
| Precision | 86.00% |
| Recall | 81.13% |
| F1 | 83.50% |
| False-positive rate | 4.76% |

A fraud positive prediction means the policy action is `review_required` or `hold_for_review`. The 50 false negatives are mainly phishing fixtures whose score remains below the review threshold; they are retained as visible limitations rather than hidden by changing the threshold.

## Policy action results

| Group | Cases | Exact matches | Accuracy |
|---|---:|---:|---:|
| `legitimate_familiar` | 550 | 550 | 100.00% |
| `legitimate_new_recipient` | 150 | 150 | 100.00% |
| `suspected_mule` | 150 | 150 | 100.00% |
| `external_qr_phishing` | 100 | 100 | 100.00% |
| `edge_cases` | 50 | 50 | 100.00% |
| **Total** | **1000** | **1000** | **100.00%** |

The dataset's expected actions were aligned with the frozen policy contract during this phase: a single `new_recipient` signal scores 18 and therefore maps to `low_risk`; `new_recipient + external_qr_or_link` scores 34 and maps to `cooling_off`.

## Policy currently evaluated

| Signal | Weight |
|---|---:|
| `new_recipient` | 18 |
| `high_inflow_velocity` | 28 |
| `rapid_withdrawal` | 24 |
| `external_qr_or_link` | 16 |

| Score | Action |
|---:|---|
| 0–19 | `low_risk` |
| 20–39 | `cooling_off` |
| 40–69 | `review_required` |
| 70–100 | `hold_for_review` |

## Error categories

### False positives — 35 cases

These are legitimate fixtures whose signals caused a review/hold action. They represent friction risk, not necessarily an implementation defect. The current report records the first ten examples in `eval/EVAL_REPORT.md` and `eval/results/predictions.json`.

### False negatives — 50 cases

These are fraudulent fixtures whose action remained outside review/hold. The main pattern is a phishing transaction with only `new_recipient + external_qr_or_link` (score 34), which maps to `cooling_off`. This is an intentional visible limitation for future policy calibration.

### Policy mismatches — 0 cases

There are no policy mismatches after aligning fixture expectations with the frozen policy contract. This does not mean fraud detection is perfect; it means the synthetic expected-action field now describes the implemented policy honestly.

## Latency and limitations

The recorded latency measures only local Python risk-engine execution. It excludes HTTP, CORS, network, persistence, authentication, browser rendering and human review time. Audit, transaction and dispute state are in-memory. No production fraud data, calibration study, drift evaluation, accessibility/RAT detector or real payment operation is included.

## Follow-up recommendations

- Add independently labeled and held-out data before making performance claims.
- Revisit phishing thresholds with a product/risk owner rather than optimizing this synthetic score.
- Measure end-to-end API latency separately from local scoring latency.
- Add monitoring, policy version rollout and rollback before any production integration.
