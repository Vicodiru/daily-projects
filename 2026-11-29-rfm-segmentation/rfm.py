"""RFM (Recency, Frequency, Monetary) customer segmentation."""
import numpy as np
import pandas as pd


def make_transactions(n=3000, seed=7):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "customer_id": rng.integers(1, 301, n),
        "date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 330, n), unit="D"),
        "amount": rng.gamma(2.0, 40.0, n).round(2),
    })


def rfm(tx: pd.DataFrame) -> pd.DataFrame:
    now = tx.date.max() + pd.Timedelta(days=1)
    t = tx.groupby("customer_id").agg(
        recency=("date", lambda d: (now - d.max()).days),
        frequency=("date", "count"),
        monetary=("amount", "sum"),
    )
    t["R"] = pd.qcut(t.recency.rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
    t["F"] = pd.qcut(t.frequency.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    t["M"] = pd.qcut(t.monetary.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    t["score"] = t.R + t.F + t.M
    t["segment"] = pd.cut(t.score, [0, 5, 8, 10, 12], labels=["At risk", "Regular", "Loyal", "Champion"])
    return t


if __name__ == "__main__":
    result = rfm(make_transactions())
    print(result.segment.value_counts())
    print(result.groupby("segment", observed=True)[["recency", "frequency", "monetary"]].mean().round(1))
