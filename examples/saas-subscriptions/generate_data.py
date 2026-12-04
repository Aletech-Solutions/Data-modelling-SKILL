# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generate the saas-subscriptions example dataset (snapshots, semi-additive MRR, SCD2).

Seeded for reproducibility: SEED=42. Synthetic data only.

Usage:
    uv run generate_data.py            # writes subscriptions.csv + plans.csv + accounts.csv
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

SEED = 42
OUT = Path(__file__).resolve().parent / "data"


def main() -> None:
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    accounts = []
    for i in range(1, 31):
        accounts.append({
            "account_id": f"ACC-{i:04d}",
            "name": f"Acme {i}",
            "industry": rng.choice(["tech", "finance", "retail", "health"]),
            "signup_date": f"2026-{rng.randint(1, 3):02d}-01",
        })
    with open(OUT / "accounts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(accounts[0].keys()))
        w.writeheader()
        w.writerows(accounts)

    plans = []
    for i, (name, price) in enumerate([("starter", 29), ("pro", 99), ("enterprise", 499)], start=1):
        plans.append({
            "plan_id": f"PLAN-{i:03d}",
            "plan_name": name,
            "monthly_price": price,
        })
    with open(OUT / "plans.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(plans[0].keys()))
        w.writeheader()
        w.writerows(plans)

    # Monthly snapshots: one row per subscription per month (periodic snapshot grain).
    subs = []
    for i in range(1, 21):
        account_id = f"ACC-{rng.randint(1, 30):04d}"
        plan_id = rng.choice(["PLAN-001", "PLAN-002", "PLAN-003"])
        base_price = {"PLAN-001": 29, "PLAN-002": 99, "PLAN-003": 499}[plan_id]
        for month in range(1, 7):
            subs.append({
                "subscription_id": f"SUB-{i:04d}",
                "account_id": account_id,
                "plan_id": plan_id,
                "snapshot_month": f"2026-{month:02d}-01",
                "active_seats": rng.randint(1, 50),
                "mrr": base_price * rng.randint(1, 3),   # semi-additive: sum across accounts, never across months
                "status": rng.choice(["active", "churned"]),
            })
    with open(OUT / "subscriptions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(subs[0].keys()))
        w.writeheader()
        w.writerows(subs)

    print(f"wrote {len(accounts)} accounts, {len(plans)} plans, {len(subs)} subscription-month rows to {OUT}/")


if __name__ == "__main__":
    main()