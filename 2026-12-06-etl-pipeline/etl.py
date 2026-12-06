"""Idempotent ETL: extract CSV -> transform -> load into SQLite with upserts."""
import csv
import io
import logging
import sqlite3

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("etl")

RAW = """order_id,customer,amount,currency
1001, alice ,25.50,usd
1002,BOB,abc,usd
1003,carol,40,USD
1001, alice ,25.50,usd
"""


def extract(text):
    return list(csv.DictReader(io.StringIO(text)))


def transform(rows):
    clean, rejected = [], 0
    for r in rows:
        try:
            clean.append((int(r["order_id"]), r["customer"].strip().title(),
                          float(r["amount"]), r["currency"].strip().upper()))
        except ValueError:
            rejected += 1
            log.warning("Rejected row: %s", r)
    return clean, rejected


def load(db, rows):
    db.execute("""CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY, customer TEXT, amount REAL, currency TEXT)""")
    db.executemany("""INSERT INTO orders VALUES (?,?,?,?)
        ON CONFLICT(order_id) DO UPDATE SET customer=excluded.customer,
        amount=excluded.amount, currency=excluded.currency""", rows)
    db.commit()


if __name__ == "__main__":
    db = sqlite3.connect(":memory:")
    rows, rejected = transform(extract(RAW))
    load(db, rows)
    load(db, rows)  # running twice changes nothing: the pipeline is idempotent
    log.info("Loaded=%d rejected=%d", db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], rejected)
    print(db.execute("SELECT * FROM orders").fetchall())
