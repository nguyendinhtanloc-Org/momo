# Evaluation Report — MoMo SafePay Guard
Dataset: `transactions_1000.json` (1000 synthetic scenarios)

## 1. Key Performance Metrics

| Metric | Measured Value | Benchmark Target | Industry Standard |
| :--- | :---: | :---: | :--- |
| Precision | 86.00% | >= 85.0% | FinTech Tier-1 (> 85%) |
| Recall | 81.13% | >= 90.0% | Zero-Fraud Miss Target (> 90%) |
| F1-Score | 0.8350 | >= 0.8500 | Balanced Decision Quality |
| False Positive Rate (FPR) | 4.76% | <= 6.0% | Friction Budget (< 6%) |
| Reason Coverage | 100.00% | 100.0% | Explainable AI Requirement |
| Decision Latency (P95) | 5.20 us | < 50.0 ms | Sub-millisecond Execution |

## 2. Confusion Matrix

```text
                 Predicted Positive    Predicted Negative
Actual Positive:      TP = 215              FN = 50 
Actual Negative:      FP = 35               TN = 700
```

## 3. Scenario Group Breakdown

| Group | Total | Exact Policy Match | Match Rate |
| :--- | :---: | :---: | :---: |
| `legitimate_familiar` | 550 | 550 | 100.0% |
| `external_qr_phishing` | 100 | 50 | 50.0% |
| `edge_cases` | 50 | 50 | 100.0% |
| `suspected_mule` | 150 | 150 | 100.0% |
| `legitimate_new_recipient` | 150 | 0 | 0.0% |

## 4. Error & Edge-Case Analysis
Identified edge cases: 10 cases

- Case `phish-qr-0081` (False Negative):
  - Score: 34 | Predicted: `cooling_off` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, EXTERNAL_QR_OR_LINK
  - Note: Bo sot tin hieu rui ro

- Case `edge-charity-0035` (False Positive):
  - Score: 46 | Predicted: `review_required` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, HIGH_INFLOW_VELOCITY
  - Note: Giao dich hop le nhung co tin hieu can ra soat

- Case `phish-qr-0027` (False Negative):
  - Score: 34 | Predicted: `cooling_off` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, EXTERNAL_QR_OR_LINK
  - Note: Bo sot tin hieu rui ro

- Case `phish-qr-0033` (False Negative):
  - Score: 34 | Predicted: `cooling_off` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, EXTERNAL_QR_OR_LINK
  - Note: Bo sot tin hieu rui ro

- Case `edge-charity-0019` (False Positive):
  - Score: 46 | Predicted: `review_required` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, HIGH_INFLOW_VELOCITY
  - Note: Giao dich hop le nhung co tin hieu can ra soat

- Case `phish-qr-0043` (False Negative):
  - Score: 34 | Predicted: `cooling_off` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, EXTERNAL_QR_OR_LINK
  - Note: Bo sot tin hieu rui ro

- Case `edge-charity-0007` (False Positive):
  - Score: 46 | Predicted: `review_required` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, HIGH_INFLOW_VELOCITY
  - Note: Giao dich hop le nhung co tin hieu can ra soat

- Case `phish-qr-0003` (False Negative):
  - Score: 34 | Predicted: `cooling_off` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, EXTERNAL_QR_OR_LINK
  - Note: Bo sot tin hieu rui ro

- Case `phish-qr-0099` (False Negative):
  - Score: 34 | Predicted: `cooling_off` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, EXTERNAL_QR_OR_LINK
  - Note: Bo sot tin hieu rui ro

- Case `edge-charity-0033` (False Positive):
  - Score: 46 | Predicted: `review_required` | Expected: `review_required`
  - Triggered reasons: NEW_RECIPIENT, HIGH_INFLOW_VELOCITY
  - Note: Giao dich hop le nhung co tin hieu can ra soat


## 5. Methodology & Scale Disclaimer
Results benchmarked on a 1,000-sample synthetic test suite simulating realistic Vietnamese digital payment distributions (70% legitimate, 15% mule networks, 10% phishing vectors, 5% edge cases). Does not represent live MoMo production ledgers.
