import json
import random
from pathlib import Path

# Thiet lap seed de ket qua thong ke co the tai lap 100% (Reproducibility)
random.seed(42)

SIGNAL_KEYS = ("new_recipient", "high_inflow_velocity", "rapid_withdrawal", "external_qr_or_link")


def make_signals(new_recipient: bool = False, high_inflow_velocity: bool = False,
                 rapid_withdrawal: bool = False, external_qr_or_link: bool = False) -> dict:
    """Tao block signals theo duong contract TransactionCreate."""
    return {key: value for key, value in zip(SIGNAL_KEYS, (new_recipient, high_inflow_velocity, rapid_withdrawal, external_qr_or_link))}


def make_fixture(fixture_id: str, group: str, label: str, expected_action: str,
                 sender_id: str, recipient_id: str, amount: float, signals: dict) -> dict:
    return {
        "id": fixture_id,
        "group": group,
        "label": label,
        "expected_action": expected_action,
        "transaction": {
            "sender_id": sender_id,
            "recipient_id": recipient_id,
            "amount": amount,
            "signals": signals,
        },
    }


def generate_1000_transactions():
    output_dir = Path(__file__).resolve().parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "transactions_1000.json"

    dataset = []

    # 1. 550 ca hop le quen thuoc (Low risk)
    for i in range(1, 551):
        dataset.append(make_fixture(
            f"legit-fam-{i:04d}", "legitimate_familiar", "legitimate", "low_risk",
            f"user_{random.randint(1, 500)}", f"friend_{random.randint(1, 200)}",
            random.choice([20000, 50000, 100000, 250000, 500000, 1200000, 3000000]),
            make_signals(),
        ))

    # 2. 150 ca nguoi nhan moi hop le (Cooling-off)
    for i in range(1, 151):
        dataset.append(make_fixture(
            f"legit-new-{i:04d}", "legitimate_new_recipient", "legitimate", "cooling_off",
            f"user_{random.randint(1, 500)}", f"new_shop_{random.randint(1, 300)}",
            random.choice([100000, 350000, 500000, 850000, 1500000, 2000000]),
            make_signals(new_recipient=True),
        ))

    # 3. 150 ca tai khoan rac lua dao (Hold for review)
    for i in range(1, 151):
        dataset.append(make_fixture(
            f"mule-scam-{i:04d}", "suspected_mule", "fraudulent", "hold_for_review",
            f"victim_{random.randint(1, 400)}", f"mule_acc_{random.randint(1, 100)}",
            random.choice([5000000, 12000000, 25000000, 48000000, 75000000]),
            make_signals(new_recipient=True, high_inflow_velocity=True, rapid_withdrawal=True,
                         external_qr_or_link=random.choice([True, False])),
        ))

    # 4. 100 ca bay QR / Phishing link (Review required hoac Hold)
    for i in range(1, 101):
        is_aggressive = (i % 2 == 0)
        dataset.append(make_fixture(
            f"phish-qr-{i:04d}", "external_qr_phishing", "fraudulent",
            "hold_for_review" if is_aggressive else "review_required",
            f"user_{random.randint(1, 500)}", f"phish_dest_{random.randint(1, 80)}",
            random.choice([300000, 750000, 1800000, 4500000, 15000000]),
            make_signals(new_recipient=True, high_inflow_velocity=is_aggressive,
                         rapid_withdrawal=is_aggressive, external_qr_or_link=True),
        ))

    # 5. 50 ca ranh gioi (Edge Cases / Stress test)
    for i in range(1, 51):
        if i <= 35:
            # Quyen gop tu thien hop le (moi + inflow cao nhung khong rut gap)
            dataset.append(make_fixture(
                f"edge-charity-{i:04d}", "edge_cases", "legitimate", "review_required",
                f"donor_{i}", "charity_fund",
                random.choice([200000, 500000, 1000000]),
                make_signals(new_recipient=True, high_inflow_velocity=True),
            ))
        else:
            # Lua dao dot xuat tu tai khoan quen
            dataset.append(make_fixture(
                f"edge-compromised-{i:04d}", "edge_cases", "fraudulent", "review_required",
                f"user_{i}", "compromised_friend", 9500000,
                make_signals(high_inflow_velocity=True, rapid_withdrawal=True),
            ))

    # Xao tron vi tri ngau nhien giong phan phoi thuc te
    random.shuffle(dataset)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    print(f"Successfully generated {len(dataset)} synthetic transactions at: {output_file}")


if __name__ == "__main__":
    generate_1000_transactions()
