# Evaluation Report — MoMo SafePay Guard

Dataset: `transactions_1000.json` (1000 synthetic scenarios)

> Synthetic-only internal evaluation. This is not a production benchmark and has no independent production labels or held-out validation set.

## Fraud detection metrics

| Metric | Value |
|---|---:|
| Accuracy | 0.9150 |
| Precision | 0.8600 |
| Recall | 0.8113 |
| F1 | 0.8350 |
| False-positive rate | 0.0476 |

Positive label is `label == fraudulent`; predicted positive means action is `review_required` or `hold_for_review`.

## Policy action metrics

| Metric | Value |
|---|---:|
| Exact action accuracy | 1.0000 |
| Action mismatches | 0 |
| Review rate | 0.2500 |
| Reason coverage | 1.0000 |

Policy errors are only cases where `actual_action != expected_action`; fraud classification errors are reported separately.

## Group summary

| Group | Total | Action matches | Accuracy |
|---|---:|---:|---:|
| `legitimate_familiar` | 550 | 550 | 1.0000 |
| `external_qr_phishing` | 100 | 100 | 1.0000 |
| `edge_cases` | 50 | 50 | 1.0000 |
| `suspected_mule` | 150 | 150 | 1.0000 |
| `legitimate_new_recipient` | 150 | 150 | 1.0000 |

## Latency

Local risk-engine latency: mean `1.81 us`, P50 `1.00 us`, P95 `2.21 us`, max `486.75 us`.
This excludes HTTP, CORS, network, database and browser rendering.

## Limitations

- All fixtures are synthetic and generated for prototype evaluation.
- Expected actions are policy fixtures, not independent production labels.
- No production data, drift analysis, calibration study or held-out validation set is used.
- Results must not be presented as production fraud detection performance.

Policy-action errors recorded for inspection: `0` (first 10). Fraud classification errors recorded separately: `10` (first 10).
