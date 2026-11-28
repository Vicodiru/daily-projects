"""SQL analytics on SQLite: revenue trends, top customers, running totals."""
import random
import sqlite3

SCHEMA = """
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, country TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT, amount REAL,
                     FOREIGN KEY (customer_id) REFERENCES customers(id));
"""

QUERIES = {
    "Monthly revenue": """
        SELECT substr(order_date, 1, 7) AS month, ROUND(SUM(amount), 2) AS revenue
        FROM orders GROUP BY month ORDER BY month""",
    "Top 5 customers": """
        SELECT c.name, ROUND(SUM(o.amount), 2) AS total
        FROM orders o JOIN customers c ON c.id = o.customer_id
        GROUP BY c.id ORDER BY total DESC LIMIT 5""",
    "Running total by month": """
        WITH m AS (SELECT substr(order_date, 1, 7) AS month, SUM(amount) AS rev FROM orders GROUP BY month)
        SELECT month, ROUND(rev, 2), ROUND(SUM(rev) OVER (ORDER BY month), 2) AS running_total FROM m""",
}


def build_db(seed=1):
    random.seed(seed)
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO customers VALUES (?,?,?)",
                   [(i, f"Customer {i}", random.choice(["NG", "GH", "KE", "ZA"])) for i in range(1, 51)])
    db.executemany("INSERT INTO orders (customer_id, order_date, amount) VALUES (?,?,?)",
                   [(random.randint(1, 50), f"2025-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
                     round(random.uniform(10, 500), 2)) for _ in range(500)])
    return db


if __name__ == "__main__":
    db = build_db()
    for title, q in QUERIES.items():
        print(f"\n== {title} ==")
        for row in db.execute(q):
            print(row)
