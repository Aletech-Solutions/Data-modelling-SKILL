# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generate the retail-orders example dataset (clean star schema sources).

Seeded for reproducibility: SEED=42. Synthetic data only.

Usage:
    uv run generate_data.py            # writes orders.csv + order_items.csv + customers.csv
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

    customers = []
    for i in range(1, 51):
        customers.append({
            "customer_id": f"CUST-{i:04d}",
            "email": f"user{i}@example.com",
            "city": rng.choice(["Recife", "Lisbon", "Austin", "Berlin"]),
            "segment": rng.choice(["retail", "wholesale", "enterprise"]),
            "signup_date": f"2026-{rng.randint(1, 6):02d}-{rng.randint(1, 28):02d}",
        })
    with open(OUT / "customers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(customers[0].keys()))
        w.writeheader()
        w.writerows(customers)

    orders = []
    for i in range(1, 61):
        orders.append({
            "order_id": f"ORD-{i:04d}",
            "customer_id": f"CUST-{rng.randint(1, 50):04d}",
            "store_id": f"STORE-{rng.randint(1, 5):02d}",
            "order_placed_at": f"2026-{rng.randint(1, 6):02d}-{rng.randint(1, 28):02d} 10:00:00",
            "shipping_fee": round(rng.uniform(5, 25), 2),
            "loaded_at": f"2026-07-{rng.randint(1, 28):02d} 08:00:00",
        })
    with open(OUT / "orders.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(orders[0].keys()))
        w.writeheader()
        w.writerows(orders)

    items = []
    for i in range(1, 61):
        for ln in range(1, rng.randint(1, 5) + 1):
            items.append({
                "order_id": f"ORD-{i:04d}",
                "line_number": ln,
                "product_id": f"PROD-{rng.randint(1, 30):03d}",
                "quantity": rng.randint(1, 5),
                "unit_price": round(rng.uniform(10, 200), 2),
                "net_amount": round(rng.uniform(10, 800), 2),
                "loaded_at": f"2026-07-{rng.randint(1, 28):02d} 08:00:00",
            })
    with open(OUT / "order_items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0].keys()))
        w.writeheader()
        w.writerows(items)

    print(f"wrote {len(customers)} customers, {len(orders)} orders, {len(items)} item rows to {OUT}/")


if __name__ == "__main__":
    main()