"""Generate synthetic sales data and run a quick exploratory analysis."""
import numpy as np
import pandas as pd


def make_data(n=2000, seed=42):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D"),
        "region": rng.choice(["North", "South", "East", "West"], n),
        "product": rng.choice(["Basic", "Pro", "Enterprise"], n, p=[0.5, 0.35, 0.15]),
        "units": rng.integers(1, 20, n),
        "unit_price": rng.choice([20, 50, 120], n),
    })


def summarize(df):
    df = df.assign(revenue=df.units * df.unit_price, month=df.date.dt.to_period("M"))
    return {
        "monthly_revenue": df.groupby("month").revenue.sum(),
        "by_region": df.groupby("region").revenue.agg(["sum", "mean", "count"]),
        "by_product": df.groupby("product").revenue.sum().sort_values(ascending=False),
    }


if __name__ == "__main__":
    for name, table in summarize(make_data()).items():
        print(f"\n== {name} ==\n{table}")
