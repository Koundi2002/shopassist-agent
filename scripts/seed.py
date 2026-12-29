import os
from datetime import date
from pathlib import Path

import psycopg

DB_URL = os.environ.get("DATABASE_URL", "postgresql://shop:shop@localhost:5432/shopassist")

CUSTOMERS = [
    (1, "Anna Müller", "anna@example.com"),
    (2, "Daan de Vries", "daan@example.com"),
    (3, "Priya Rao", "priya@example.com"),
    (4, "Lukas Schmidt", "lukas@example.com"),
]

PRODUCTS = [
    ("P001", "Trail Running Shoes", "footwear", 89.00),
    ("P002", "Running Socks (3-pack)", "apparel", 14.00),
    ("P003", "Hydration Vest", "gear", 120.00),
    ("P004", "Headlamp", "gear", 35.00),
    ("P005", "Rain Jacket", "apparel", 75.00),
]

# (order_id, customer_id, status, ordered_at, delivered_at, [(product_id, qty)])
ORDERS = [
    ("ORD-1001", 1, "delivered", date(2027, 1, 2), date(2027, 1, 5), [("P002", 1)]),  # cheap, in window -> auto refund
    ("ORD-1002", 1, "delivered", date(2027, 1, 3), date(2027, 1, 6), [("P003", 1)]),  # >€50, in window -> needs approval
    ("ORD-1003", 2, "delivered", date(2026, 11, 20), date(2026, 11, 25), [("P001", 1)]),  # outside window -> refuse
    ("ORD-1004", 2, "shipped", date(2027, 1, 12), None, [("P004", 1)]),  # not delivered -> no return, no cancel
    ("ORD-1005", 3, "processing", date(2027, 1, 14), None, [("P005", 1)]),  # can be cancelled
    ("ORD-1006", 3, "cancelled", date(2026, 12, 28), None, [("P002", 2)]),  # already cancelled
    ("ORD-1007", 4, "delivered", date(2026, 12, 16), date(2026, 12, 16), [("P004", 1)]),  # exactly 30 days -> boundary
    ("ORD-1008", 4, "delivered", date(2027, 1, 8), date(2027, 1, 10), [("P001", 1), ("P002", 1)]),  # multi-item, €103
]


def main() -> None:
    schema = Path(__file__).resolve().parent.parent / "db" / "schema.sql"
    with psycopg.connect(DB_URL) as conn, conn.cursor() as cur:
        cur.execute(schema.read_text())
        cur.executemany("INSERT INTO customers (id, name, email) VALUES (%s, %s, %s)", CUSTOMERS)
        cur.executemany("INSERT INTO products VALUES (%s, %s, %s, %s)", PRODUCTS)
        prices = {p[0]: p[3] for p in PRODUCTS}
        for oid, cid, status, ordered, delivered, items in ORDERS:
            total = sum(prices[pid] * qty for pid, qty in items)
            cur.execute(
                "INSERT INTO orders VALUES (%s, %s, %s, %s, %s, %s)",
                (oid, cid, status, ordered, delivered, total),
            )
            for pid, qty in items:
                cur.execute(
                    "INSERT INTO order_items VALUES (%s, %s, %s, %s)",
                    (oid, pid, qty, prices[pid]),
                )
    print(f"Seeded {len(CUSTOMERS)} customers, {len(PRODUCTS)} products, {len(ORDERS)} orders.")


if __name__ == "__main__":
    main()
