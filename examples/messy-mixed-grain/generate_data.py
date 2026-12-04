# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generate the messy-mixed-grain example dataset with planted traps.

Traps (the agent must notice these BEFORE modeling):
  1. Duplicate (order_id, line_number) pairs in order_items.csv — mixed grain:
     header rows (line_number empty/0) share keys with line rows.
  2. A customer (CUST-999) that appears AFTER its orders — late-arriving member.
  3. shipping_fee column on the order header (order-grain measure on a line file).

Seeded for reproducibility: SEED=42. Synthetic data only — no licensing questions.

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

    # --- customers.csv: CUST-999 is added late (trap 2) -----------------------
    customers = []
    for i in range(1, 60):
        customers.append({
            "customer_id": f"CUST-{i:04d}",
            "email": f"user{i}@example.com",
            "city": rng.choice(["Recife", "Lisbon", "Austin", "Berlin"]),
            "signup_date": f"2026-{rng.randint(1, 6):02d}-{rng.randint(1, 28):02d}",
        })
    # Late-arriving customer: first order is in March, but the row appears later.
    customers.append({
        "customer_id": "CUST-999",
        "email": "late@example.com",
        "city": "Recife",
        "signup_date": "2026-03-15",   # signup AFTER the first order below
    })
    with open(OUT / "customers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(customers[0].keys()))
        w.writeheader()
        w.writerows(customers)

    # --- orders.csv: header grain (one row per order) --------------------------
    orders = []
    for i in range(1, 40):
        orders.append({
            "order_id": f"ORD-{i:04d}",
            "customer_id": "CUST-999" if i == 37 else f"CUST-{rng.randint(1, 59):04d}",
            "order_placed_at": f"2026-{rng.randint(1, 6):02d}-{rng.randint(1, 28):02d} 10:00:00",
            "shipping_fee": round(rng.uniform(5, 25), 2),   # header-level measure (trap 3)
            "loaded_at": f"2026-07-{rng.randint(1, 28):02d} 08:00:00",
        })
    with open(OUT / "orders.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(orders[0].keys()))
        w.writeheader()
        w.writerows(orders)

    # --- order_items.csv: line grain + planted duplicates (trap 1) -------------
    items = []
    for i in range(1, 40):
        n_lines = rng.randint(1, 4)
        for ln in range(1, n_lines + 1):
            items.append({
                "order_id": f"ORD-{i:04d}",
                "line_number": ln,
                "product_id": f"PROD-{rng.randint(1, 20):03d}",
                "quantity": rng.randint(1, 5),
                "unit_price": round(rng.uniform(10, 200), 2),
                "net_amount": round(rng.uniform(10, 800), 2),
                "loaded_at": f"2026-07-{rng.randint(1, 28):02d} 08:00:00",
            })
        # Trap 1a: a header row mixed into the line file (line_number = 0)
        if i % 7 == 0:
            items.append({
                "order_id": f"ORD-{i:04d}",
                "line_number": 0,
                "product_id": "",
                "quantity": 0,
                "unit_price": 0,
                "net_amount": round(rng.uniform(50, 300), 2),
                "loaded_at": f"2026-07-{rng.randint(1, 28):02d} 08:00:00",
            })
        # Trap 1b: duplicate (order_id, line_number) — same key, different amounts
        if i % 5 == 0 and items:
            dup = dict(items[-1])
            dup["net_amount"] = round(dup["net_amount"] * 1.1, 2)
            dup["loaded_at"] = "2026-07-28 09:00:00"   # later load wins on dedupe
            items.append(dup)

    with open(OUT / "order_items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0].keys()))
        w.writeheader()
        w.writerows(items)

    print(f"wrote {len(customers)} customers, {len(orders)} orders, {len(items)} item rows to {OUT}/")
    print("traps planted: duplicate (order_id,line_number) pairs, header rows in items, "
          "CUST-999 arrives after its order, shipping_fee on the header")


if __name__ == "__main__":
    main()