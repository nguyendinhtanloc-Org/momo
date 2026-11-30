import json
import random
from pathlib import Path

# Thiet lap seed de ket qua thong ke co the tai lap 100% (Reproducibility)
random.seed(42)

def generate_1000_transactions():
    output_dir = Path(__file__).resolve().parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "transactions_1000.json"

    dataset = []

    # 1. 550 ca hop le quen thuoc (Low risk)
    for i in range(1, 551):
        dataset.append({
            "id": f"legit-fam-{i:04d}",
            "group": "legitimate_familiar",
            "label": "legitimate",
            "expected_action": "low_risk",
            "transaction": {
                "sender_id": f"user_{random.randint(1, 500)}",
                "recipient_id": f"friend_{random.randint(1, 200)}",
                "amount": random.choice([20000, 50000, 100000, 250000, 500000, 1200000, 3000000]),
                "new_recipient": False,
                "high_inflow_velocity": False,
                "rapid_withdrawal": False,
                "external_qr_or_link": False
            }
        })

    # 2. 150 ca nguoi nhan moi hop le (Cooling-off)
    for i in range(1, 151):
        dataset.append({
            "id": f"legit-new-{i:04d}",
            "group": "legitimate_new_recipient",
            "label": "legitimate",
            "expected_action": "cooling_off",
            "transaction": {
                "sender_id": f"user_{random.randint(1, 500)}",
                "recipient_id": f"new_shop_{random.randint(1, 300)}",
                "amount": random.choice([100000, 350000, 500000, 850000, 1500000, 2000000]),
                "new_recipient": True,
                "high_inflow_velocity": False,
                "rapid_withdrawal": False,
                "external_qr_or_link": False
            }
        })

    # 3. 150 ca tai khoan rac lua dao (Hold for review)
    for i in range(1, 151):
        dataset.append({
            "id": f"mule-scam-{i:04d}",
            "group": "suspected_mule",
            "label": "fraudulent",
            "expected_action": "hold_for_review",
            "transaction": {
                "sender_id": f"victim_{random.randint(1, 400)}",
                "recipient_id": f"mule_acc_{random.randint(1, 100)}",
                "amount": random.choice([5000000, 12000000, 25000000, 48000000, 75000000]),
                "new_recipient": True,
                "high_inflow_velocity": True,
                "rapid_withdrawal": True,
                "external_qr_or_link": random.choice([True, False])
            }
        })

    # 4. 100 ca bay QR / Phishing link (Review required hoac Hold)
    for i in range(1, 101):
        is_aggressive = (i % 2 == 0)
        dataset.append({
            "id": f"phish-qr-{i:04d}",
            "group": "external_qr_phishing",
            "label": "fraudulent",
            "expected_action": "hold_for_review" if is_aggressive else "review_required",
            "transaction": {
                "sender_id": f"user_{random.randint(1, 500)}",
                "recipient_id": f"phish_dest_{random.randint(1, 80)}",
                "amount": random.choice([300000, 750000, 1800000, 4500000, 15000000]),
                "new_recipient": True,
                "high_inflow_velocity": is_aggressive,
                "rapid_withdrawal": is_aggressive,
                "external_qr_or_link": True
            }
        })

    # 5. 50 ca ranh gioi (Edge Cases / Stress test)
    for i in range(1, 51):
        # Nua quyen gop tu thien (legitimate nhung inflow cao), nua luan chuyen bat thuong
        if i <= 35:
            # Quyen gop tu thien hop le (moi + inflow cao nhung khong rut gap)
            dataset.append({
                "id": f"edge-charity-{i:04d}",
                "group": "edge_cases",
                "label": "legitimate",
                "expected_action": "review_required",
                "transaction": {
                    "sender_id": f"donor_{i}",
                    "recipient_id": "charity_fund",
                    "amount": random.choice([200000, 500000, 1000000]),
                    "new_recipient": True,
                    "high_inflow_velocity": True,
                    "rapid_withdrawal": False,
                    "external_qr_or_link": False
                }
            })
        else:
            # Lua dao dot xuat tu tai khoan quen
            dataset.append({
                "id": f"edge-compromised-{i:04d}",
                "group": "edge_cases",
                "label": "fraudulent",
                "expected_action": "review_required",
                "transaction": {
                    "sender_id": f"user_{i}",
                    "recipient_id": "compromised_friend",
                    "amount": 9500000,
                    "new_recipient": False,
                    "high_inflow_velocity": True,
                    "rapid_withdrawal": True,
                    "external_qr_or_link": False
                }
            })

    # Xao tron vi tri ngau nhien giong phan phoi thuc te
    random.shuffle(dataset)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    print(f"Successfully generated {len(dataset)} synthetic transactions at: {output_file}")


if __name__ == "__main__":
    generate_1000_transactions()
